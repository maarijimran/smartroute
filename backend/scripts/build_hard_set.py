"""Router v2: build the hard set (hard documents, maths, reasoning, code), graded without judges.

    python scripts/build_hard_set.py                       # ~600 items -> data/hard.jsonl
    python scripts/build_hard_set.py --quality 150 --finqa 150 --math 120 --mmlu-pro 120 --humaneval 100 --mbpp 100

Sources (downloaded on Kaggle or the server, never on the laptop):
  QuALITY v1.0.1 (nyu-mll/quality, GitHub)  long articles, 4 options, hard subset   CC BY 4.0
  FinQA (czyssrs/FinQA, GitHub)             financial reports: text + table, numbers MIT
  HuggingFaceH4/MATH-500 (test)             competition maths, levels 1-5            MIT
  TIGER-Lab/MMLU-Pro (test)                 hard multiple choice, 10 options         MIT
  openai/openai_humaneval (test)            Python functions + unit tests            MIT
  google-research-datasets/mbpp (sanitized) Python tasks + unit tests                CC BY 4.0

Why: on the QASPER questions every model scored about the same (many answers are one fact
that all models find), so a router had little to choose between. Models differ far more on
hard documents, maths, reasoning and code, and Router v2's skills get something to separate.
QuALITY and FinQA documents go through SmartRoute's own document path (stored, chunked,
retrieved), like QASPER; their questions stay in the split of their document.
Grading is automatic: letters (QuALITY, MMLU-Pro), numbers (FinQA, within 1%), the final
boxed answer (MATH-500, number or fraction answers only) and unit tests for code
(scripts/grade_code.py, sandbox only). A source that cannot be downloaded is skipped with a
warning; the others still build. Splits are 60/20/20 within each source.
"""

import argparse
import hashlib
import io
import json
import os
import random
import re
import sys
import urllib.request
import zipfile

import _common
from build_general_set import _load  # same folder: one style of item

from app.core.routing.calibration import _math_value, normalize_math

DOCS_DIR = os.path.dirname(_common.data_path("docs", "x"))
QUALITY_URL = "https://github.com/nyu-mll/quality/raw/main/data/v1.0.1/QuALITY.v1.0.1.zip"
FINQA_URLS = ["https://raw.githubusercontent.com/czyssrs/FinQA/main/dataset/test.json",
              "https://raw.githubusercontent.com/czyssrs/FinQA/main/dataset/dev.json"]
QUALITY_SUFFIX = ('\n\nAnswer from the document. Think briefly, then finish with "The answer is (X)" '
                  "where X is the letter of the correct option.")
FINQA_SUFFIX = ("\n\nAnswer from the document (its text and table). Show the calculation briefly, then put "
                "the final answer as a number in \\boxed{} (a percentage as a number with %).")
QUALITY_PER_ARTICLE = 3  # at most this many questions per article, so many articles are covered

LETTERS10 = "ABCDEFGHIJ"
# Ask for the working: with a bare "give the answer" prompt, qwen3.5:9b (thinking off) replied to
# GSM8K with a single guessed number and scored 0.16 against 0.93 for the others.
MATH_SUFFIX = "\n\nSolve the problem step by step, then put the final answer in \\boxed{}."
PRO_SUFFIX = '\n\nThink step by step, then finish with "The answer is (X)" where X is the letter of the correct option.'
CODE_SUFFIX = "\n\nWrite the Python code in a ```python code block."


def math_items(n: int, rng: random.Random) -> list[dict]:
    rows = [r for r in _load("HuggingFaceH4/MATH-500") if _math_value(normalize_math(str(r["answer"]))) is not None]
    # Even spread over difficulty levels 1-5.
    by_level: dict[int, list] = {}
    for r in rows:
        by_level.setdefault(int(r["level"]), []).append(r)
    picked = []
    levels = sorted(by_level)
    for i, level in enumerate(levels):
        want = n // len(levels) + (1 if i < n % len(levels) else 0)
        picked += rng.sample(by_level[level], min(want, len(by_level[level])))
    return [{"source": "math500", "category": "hard_math", "kind": "math",
             "prompt": r["problem"].strip() + MATH_SUFFIX, "golds": [str(r["answer"])],
             "subject": r.get("subject", ""), "level": int(r["level"])} for r in picked]


def mmlu_pro_items(n: int, rng: random.Random) -> list[dict]:
    rows = [r for r in _load("TIGER-Lab/MMLU-Pro") if 2 <= len(r["options"]) <= len(LETTERS10)]
    out = []
    for r in rng.sample(rows, n):
        lines = [r["question"].strip(), ""] + [f"({LETTERS10[i]}) {o}" for i, o in enumerate(r["options"])]
        out.append({"source": "mmlu_pro", "category": "hard_reasoning", "kind": "mc",
                    "prompt": "\n".join(lines) + PRO_SUFFIX, "golds": [str(r["answer"]).strip().upper()],
                    "n_options": len(r["options"]), "subject": r.get("category", "")})
    return out


def humaneval_items(n: int, rng: random.Random) -> list[dict]:
    rows = list(_load("openai/openai_humaneval"))
    out = []
    for r in rng.sample(rows, min(n, len(rows))):
        prompt = ("Complete this Python function. Reply with the complete function.\n\n```python\n"
                  + r["prompt"] + "```" + CODE_SUFFIX)
        out.append({"source": "humaneval", "category": "hard_code", "kind": "code", "prompt": prompt, "golds": [],
                    "tests": {"style": "humaneval", "prompt": r["prompt"], "test": r["test"],
                              "entry_point": r["entry_point"]}})
    return out


def mbpp_items(n: int, rng: random.Random) -> list[dict]:
    rows = list(_load("google-research-datasets/mbpp", "sanitized"))
    out = []
    for r in rng.sample(rows, min(n, len(rows))):
        prompt = f"{r['prompt'].strip()}\nYour code should pass this test:\n{r['test_list'][0]}{CODE_SUFFIX}"
        out.append({"source": "mbpp", "category": "hard_code", "kind": "code", "prompt": prompt, "golds": [],
                    "tests": {"style": "mbpp", "imports": list(r.get("test_imports") or []),
                              "asserts": list(r["test_list"])}})
    return out


# ------------------------------------------------------------- hard documents


def _download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "smartroute-benchmark-builder"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def _safe_id(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", str(text)).strip("_")[:80]


def write_doc(doc_id: str, text: str) -> None:
    os.makedirs(DOCS_DIR, exist_ok=True)
    with open(os.path.join(DOCS_DIR, f"{doc_id}.txt"), "w", encoding="utf-8") as fh:
        fh.write(text)


def quality_rows() -> list[dict]:
    """QuALITY questions as {article_id, title, article, question, options, gold (0-based), hard}.
    The official release first (train + dev: the test answers are not public), then a
    Hugging Face copy."""
    try:
        z = zipfile.ZipFile(io.BytesIO(_download(QUALITY_URL)))
        out = []
        for name in z.namelist():
            if not name.endswith(("htmlstripped.train", "htmlstripped.dev")):
                continue
            # split("\n"), not splitlines(): articles contain characters such as U+2028 that
            # splitlines() treats as line breaks, which cuts JSON records in half.
            for line in z.read(name).decode("utf-8").split("\n"):
                if not line.strip():
                    continue
                a = json.loads(line)
                for q in a["questions"]:
                    if q.get("gold_label") in (None, 0) or len(q["options"]) != 4:
                        continue
                    out.append({"article_id": a["article_id"], "title": a.get("title", ""), "article": a["article"],
                                "question": q["question"], "options": q["options"], "gold": int(q["gold_label"]) - 1,
                                "hard": bool(q.get("difficult"))})
        if out:
            return out
        raise ValueError("no questions in the official release")
    except Exception as exc:
        print(f"  QuALITY official release unavailable ({type(exc).__name__}: {exc}); trying Hugging Face")
    out = []
    for split in ("train", "validation"):
        for r in _load("emozilla/quality", split=split):
            if len(r["options"]) != 4:
                continue
            out.append({"article_id": r.get("article_id") or hashlib.sha1(r["article"][:2000].encode()).hexdigest()[:16],
                        "title": r.get("title", ""), "article": r["article"], "question": r["question"],
                        "options": list(r["options"]), "gold": int(r["answer"]),
                        "hard": bool(r.get("hard", r.get("difficult", False)))})
    return out


def quality_items(n: int, rng: random.Random, rows: list[dict] | None = None) -> list[dict]:
    """Hard QuALITY questions, at most QUALITY_PER_ARTICLE per article."""
    rows = [r for r in (rows if rows is not None else quality_rows()) if r["hard"]]
    by_article: dict[str, list[dict]] = {}
    for r in rows:
        by_article.setdefault(r["article_id"], []).append(r)
    articles = sorted(by_article)
    rng.shuffle(articles)
    out = []
    for aid in articles:
        if len(out) >= n:
            break
        doc_id = f"quality-{_safe_id(aid)}"
        qs = by_article[aid]
        rng.shuffle(qs)
        write_doc(doc_id, (qs[0]["title"] + "\n\n" if qs[0]["title"] else "") + qs[0]["article"])
        for r in qs[: min(QUALITY_PER_ARTICLE, n - len(out))]:
            lines = [r["question"].strip(), ""] + [f"({LETTERS10[i]}) {o}" for i, o in enumerate(r["options"])]
            out.append({"source": "quality", "category": "hard_doc_quality", "kind": "mc", "task": "doc_qa",
                        "doc_id": doc_id, "prompt": "\n".join(lines) + QUALITY_SUFFIX,
                        "golds": [LETTERS10[r["gold"]]], "n_options": 4})
    return out


def finqa_rows() -> list[dict]:
    rows = []
    for url in FINQA_URLS:
        rows += json.loads(_download(url).decode("utf-8"))
    return rows


def _number(value) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        return float(str(value).replace(",", "").replace("%", "").strip())
    except ValueError:
        return None


def finqa_items(n: int, rng: random.Random, rows: list[dict] | None = None) -> list[dict]:
    """FinQA questions with a numeric answer, at most 2 per report page."""
    rows = rows if rows is not None else finqa_rows()
    by_doc: dict[str, list[dict]] = {}
    for r in rows:
        qa = r.get("qa") or {}
        if _number(qa.get("exe_ans")) is None or not qa.get("question"):
            continue
        by_doc.setdefault(f"finqa-{_safe_id(r.get('filename') or r.get('id'))}", []).append(r)
    docs = sorted(by_doc)
    rng.shuffle(docs)
    out = []
    for doc_id in docs:
        if len(out) >= n:
            break
        page = by_doc[doc_id]
        first = page[0]
        table = "\n".join(" | ".join(str(c) for c in row) for row in first.get("table") or [])
        write_doc(doc_id, "\n".join(first.get("pre_text") or []) + "\n\nTable:\n" + table + "\n\n"
                  + "\n".join(first.get("post_text") or []))
        for r in page[: min(2, n - len(out))]:
            out.append({"source": "finqa", "category": "hard_doc_finqa", "kind": "finance", "task": "doc_qa",
                        "doc_id": doc_id, "prompt": r["qa"]["question"].strip() + FINQA_SUFFIX,
                        # as text, like every other source; score_finance reads it as a number
                        "golds": [repr(_number(r["qa"]["exe_ans"]))]})
    return out


def split_hard(items: list[dict], rng: random.Random) -> list[dict]:
    """60/20/20 within each source; questions on the same document stay in one split."""
    by_source: dict[str, list[dict]] = {}
    for it in items:
        by_source.setdefault(it["source"], []).append(it)
    out = []
    for source in sorted(by_source):
        group = by_source[source]
        units = sorted({it.get("doc_id") or f"_item{i}" for i, it in enumerate(group)})
        unit_of = {id(it): it.get("doc_id") or f"_item{i}" for i, it in enumerate(group)}
        rng.shuffle(units)
        n_train, n_val = int(0.6 * len(units)), int(0.2 * len(units))
        split = {u: "train" if k < n_train else "validation" if k < n_train + n_val else "test"
                 for k, u in enumerate(units)}
        for it in group:
            it["split"] = split[unit_of[id(it)]]
            out.append(it)
    return out


# ---------------------------------------------------------------------- main


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--quality", type=int, default=120)
    parser.add_argument("--finqa", type=int, default=120)
    parser.add_argument("--math", type=int, default=100)
    parser.add_argument("--mmlu-pro", type=int, default=100)
    parser.add_argument("--humaneval", type=int, default=80)
    parser.add_argument("--mbpp", type=int, default=80)
    parser.add_argument("--seed", type=int, default=31)
    parser.add_argument("--out", default=_common.data_path("hard.jsonl"))
    args = parser.parse_args()
    rng = random.Random(args.seed)

    items, skipped = [], []
    for name, fn, n in (("QuALITY", quality_items, args.quality), ("FinQA", finqa_items, args.finqa),
                        ("MATH-500", math_items, args.math), ("MMLU-Pro", mmlu_pro_items, args.mmlu_pro),
                        ("HumanEval", humaneval_items, args.humaneval), ("MBPP", mbpp_items, args.mbpp)):
        if n <= 0:
            continue
        try:
            got = fn(n, rng)
            items += got
            print(f"  {name}: {len(got)} items")
        except Exception as exc:  # one unavailable source must not stop the others
            skipped.append(name)
            print(f"WARNING: {name} skipped: {type(exc).__name__}: {exc}")
    if not items:
        sys.exit("No hard items could be built.")
    items = split_hard(items, rng)
    with open(args.out, "w", encoding="utf-8") as fh:
        for i, it in enumerate(items, start=1):
            # max_tokens: step-by-step working needs more room than the chat cap of 1,024 tokens;
            # a cut-off answer would count as a failure. 2,048 is the tiers' limit on Kaggle.
            row = {"item_id": f"{it['category']}-{i:04d}", "doc_id": it.get("doc_id"), "split": it["split"],
                   "category": it["category"], "task": it.get("task", "chat"), "prompt": it["prompt"],
                   "golds": it["golds"], "unanswerable": False, "mode": "none", "kind": it["kind"],
                   "source": it["source"], "max_tokens": 2048}
            for key in ("n_options", "tests", "subject", "level"):
                if key in it:
                    row[key] = it[key]
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    counts: dict[str, int] = {}
    for it in items:
        counts[f"{it['source']}/{it['split']}"] = counts.get(f"{it['source']}/{it['split']}", 0) + 1
    print(f"{len(items)} items -> {args.out}" + (f" (skipped: {', '.join(skipped)})" if skipped else ""))
    for key in sorted(counts):
        print(f"  {key:22} {counts[key]}")


if __name__ == "__main__":
    main()
