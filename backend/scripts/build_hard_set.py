"""Router v2: build the hard-task set (maths, reasoning, code), graded without judges.

    python scripts/build_hard_set.py                       # ~440 items -> data/hard.jsonl
    python scripts/build_hard_set.py --math 150 --mmlu-pro 150 --humaneval 120 --mbpp 120

Sources (Hugging Face, downloaded on Kaggle or the server, never on the laptop):
  HuggingFaceH4/MATH-500 (test)            competition maths, levels 1-5     MIT
  TIGER-Lab/MMLU-Pro (test)                hard multiple choice, 10 options  MIT
  openai/openai_humaneval (test)           Python functions + unit tests     MIT
  google-research-datasets/mbpp (sanitized) Python tasks + unit tests        CC BY 4.0

Why: models of different strength differ far more on hard maths, reasoning and code than
on document questions, which is where a router can show its value, and it gives Router v2's
skills something to separate. Grading is automatic: maths by the final answer (only items
whose answer is a number or a fraction, so grading is reliable), MMLU-Pro by the chosen
letter, code by running the unit tests (scripts/grade_code.py, sandbox only).
A source that cannot be downloaded is skipped with a warning; the others still build.
Items are split 60/20/20 within each source, as in build_general_set.py.
"""

import argparse
import json
import random
import sys

import _common
from build_general_set import _load, split_items  # same folder: one style of item and split

from app.core.routing.calibration import _math_value, normalize_math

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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--math", type=int, default=120)
    parser.add_argument("--mmlu-pro", type=int, default=120)
    parser.add_argument("--humaneval", type=int, default=100)
    parser.add_argument("--mbpp", type=int, default=100)
    parser.add_argument("--seed", type=int, default=31)
    parser.add_argument("--out", default=_common.data_path("hard.jsonl"))
    args = parser.parse_args()
    rng = random.Random(args.seed)

    items, skipped = [], []
    for name, fn, n in (("MATH-500", math_items, args.math), ("MMLU-Pro", mmlu_pro_items, args.mmlu_pro),
                        ("HumanEval", humaneval_items, args.humaneval), ("MBPP", mbpp_items, args.mbpp)):
        if n <= 0:
            continue
        try:
            items += fn(n, rng)
        except Exception as exc:  # one unavailable source must not stop the others
            skipped.append(name)
            print(f"WARNING: {name} skipped: {type(exc).__name__}: {exc}")
    if not items:
        sys.exit("No hard items could be built.")
    items = split_items(items, rng)
    with open(args.out, "w", encoding="utf-8") as fh:
        for i, it in enumerate(items, start=1):
            # max_tokens: step-by-step working needs more room than the chat cap of 1,024 tokens;
            # a cut-off answer would count as a failure. 2,048 is the tiers' limit on Kaggle.
            row = {"item_id": f"{it['category']}-{i:04d}", "doc_id": None, "split": it["split"],
                   "category": it["category"], "task": "chat", "prompt": it["prompt"], "golds": it["golds"],
                   "unanswerable": False, "mode": "none", "kind": it["kind"], "source": it["source"],
                   "max_tokens": 2048}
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
