"""The hard-task set: maths and 10-option scoring, the sandboxed code grader, the builder,
and how code grades reach training."""

import json
import os
import subprocess
import sys

import pytest

from app.core.routing.calibration import normalize_math, score_item, score_math
from app.evaluation import code_grading
from app.evaluation import router_v2_training as T
from app.evaluation.judge import JUDGE_VERSION

BACKEND = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(BACKEND, "scripts"))


# ------------------------------------------------------------------ maths


@pytest.mark.parametrize("answer,gold,expected", [
    ("... so the result is \\boxed{\\frac{3}{4}}.", "\\frac34", 1.0),
    ("\\boxed{\\dfrac{3}{4}}", "\\frac{3}{4}", 1.0),
    ("\\boxed{0.75}", "\\frac{3}{4}", 1.0),
    ("First \\boxed{2}, but correcting: \\boxed{5}", "5", 1.0),  # the last boxed answer counts
    ("\\boxed{-\\frac{1}{2}}", "-\\frac{1}{2}", 1.0),
    ("\\boxed{90^\\circ}", "90", 1.0),
    ("\\boxed{\\text{(C)}}", "\\text{(C)}", 1.0),
    ("The answer is 12", "12", 1.0),  # no box: the last number
    ("\\boxed{13}", "12", 0.0),
    ("I am not sure.", "12", 0.0),
])
def test_math_answers(answer, gold, expected):
    assert score_math(answer, gold) == expected
    assert score_item({"kind": "math", "golds": [gold]}, answer) == expected


def test_math_normalisation_is_stable():
    assert normalize_math("$\\left( 3, \\frac12 \\right)$") == "(3,\\frac{1}{2})"


# ---------------------------------------------------------- multiple choice


def test_ten_options_need_an_explicit_choice():
    item = {"kind": "mc", "golds": ["I"], "n_options": 10}
    assert score_item(item, "Step by step... The answer is (I).") == 1.0
    assert score_item(item, "I think it is option C. The answer is (C)") == 0.0  # "I" is a pronoun
    assert score_item(item, "I would say so.") == 0.0
    assert score_item({**item, "golds": ["J"]}, "Final: \\boxed{J}") == 1.0
    # the last explicit statement wins
    assert score_item({**item, "golds": ["F"]}, "The answer is (B)? No. The answer is (F).") == 1.0


def test_five_option_items_keep_the_original_rule():
    item = {"kind": "mc", "golds": ["B"]}
    assert score_item(item, "B) because ...") == 1.0
    assert score_item(item, "The answer is B.") == 1.0
    assert score_item({**item, "n_options": None}, "B") == 1.0


def test_training_passes_the_option_count_to_the_scorer():
    item = {"kind": "mc", "golds": ["H"], "n_options": 10}
    assert T.scoring_item(item, "mc")["n_options"] == 10
    assert score_item(T.scoring_item(item, "mc"), "The answer is (H)") == 1.0


# ---------------------------------------------------------------- code

HUMANEVAL = {"kind": "code", "tests": {
    "style": "humaneval", "entry_point": "add",
    "prompt": "def add(a, b):\n    \"\"\"Return a + b.\"\"\"\n",
    "test": "def check(candidate):\n    assert candidate(2, 3) == 5\n    assert candidate(-1, 1) == 0\n"}}
MBPP = {"kind": "code", "tests": {"style": "mbpp", "imports": ["import math"],
                                  "asserts": ["assert area(1) == math.pi", "assert area(0) == 0"]}}


def test_the_grader_refuses_without_the_sandbox_flag(monkeypatch):
    monkeypatch.delenv(code_grading.ENV_FLAG, raising=False)
    with pytest.raises(PermissionError):
        code_grading.run_program("print(1)")


def test_code_extraction_and_programs():
    answer = "Sure:\n```python\ndef add(a, b):\n    return a + b\n```\nDone."
    assert code_grading.extract_code(answer) == "def add(a, b):\n    return a + b"
    program = code_grading.program_for(HUMANEVAL, "```python\n    return a + b\n```")  # body only
    assert "def add(a, b):" in program and "check(add)" in program
    assert program.rstrip().endswith(f"print({code_grading.PASS_MARKER!r})")


@pytest.fixture
def sandbox(monkeypatch):
    monkeypatch.setenv(code_grading.ENV_FLAG, "1")


def test_passing_and_failing_code(sandbox):
    assert code_grading.grade(HUMANEVAL, "```python\ndef add(a, b):\n    return a + b\n```") == (True, "passed")
    ok, why = code_grading.grade(HUMANEVAL, "```python\ndef add(a, b):\n    return a - b\n```")
    assert not ok and "AssertionError" in why
    assert code_grading.grade(MBPP, "```python\nimport math\ndef area(r):\n    return math.pi * r * r\n```")[0]
    assert code_grading.grade(HUMANEVAL, "I cannot write code.")[0] is False
    assert code_grading.grade(HUMANEVAL, "") == (False, "no code")


def test_code_that_exits_before_the_tests_does_not_pass(sandbox):
    sneaky = "```python\nimport sys\ndef add(a, b):\n    return 0\nsys.exit(0)\n```"
    assert code_grading.grade(HUMANEVAL, sneaky) == (False, "exited before the tests finished")


def test_full_functions_keep_the_prompt_imports(sandbox):
    item = {"kind": "code", "tests": {
        "style": "humaneval", "entry_point": "first",
        "prompt": 'from typing import List\n\n\ndef first(xs: List[int]) -> int:\n    """First item."""\n',
        "test": "def check(candidate):\n    assert candidate([4, 5]) == 4\n"}}
    # a complete function without the import line, as chat models often reply
    assert code_grading.grade(item, "```python\ndef first(xs: List[int]) -> int:\n    return xs[0]\n```")[0]


def test_runaway_code_is_stopped(sandbox):
    assert code_grading.run_program("while True:\n    pass\n", timeout_s=1) == (False, "timeout")


def test_the_program_does_not_see_the_environment(sandbox, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "secret-value")
    program = "import os, sys\nsys.exit(0 if 'GITHUB_TOKEN' not in os.environ else 1)\n"
    assert code_grading.run_program(program)[0]


# ------------------------------------------------------------ builder


def test_builder_items(monkeypatch):
    import random

    import build_hard_set as B

    rows = {
        "HuggingFaceH4/MATH-500": [{"problem": f"P{i}", "answer": a, "level": 1 + i % 5, "subject": "Algebra"}
                                   for i, a in enumerate(["5", "\\frac{1}{2}", "x^2+1", "\\sqrt{2}", "12"] * 4)],
        "TIGER-Lab/MMLU-Pro": [{"question": "Q", "options": [f"o{i}" for i in range(10)], "answer": "G",
                                "category": "law"}] * 5,
        "openai/openai_humaneval": [{"prompt": "def f():\n", "test": "def check(c): pass", "entry_point": "f"}] * 3,
        "google-research-datasets/mbpp": [{"prompt": "Write f.", "test_list": ["assert f() == 1"],
                                           "test_imports": []}] * 3,
    }
    monkeypatch.setattr(B, "_load", lambda name, config=None, split="test": rows[name])
    rng = random.Random(0)
    maths = B.math_items(5, rng)
    assert all(m["kind"] == "math" and normalize_math(m["golds"][0]) in {"5", "\\frac{1}{2}", "12"} for m in maths)
    assert "step by step" in maths[0]["prompt"] and "\\boxed{}" in maths[0]["prompt"]
    pro = B.mmlu_pro_items(2, rng)
    assert pro[0]["n_options"] == 10 and "(J) o9" in pro[0]["prompt"] and pro[0]["golds"] == ["G"]
    code = B.humaneval_items(2, rng) + B.mbpp_items(2, rng)
    assert {c["tests"]["style"] for c in code} == {"humaneval", "mbpp"} and all(c["kind"] == "code" for c in code)


# ------------------------------------------------- code grades reach training


def test_code_grades_flow_into_training_rows(tmp_path, monkeypatch):
    items = {"hard_code-0001": {"item_id": "hard_code-0001", "split": "train", "kind": "code", "task": "chat",
                                "golds": [], **{k: v for k, v in HUMANEVAL.items() if k != "kind"}}}
    workload = tmp_path / "hard.jsonl"
    workload.write_text(json.dumps(items["hard_code-0001"]) + "\n", encoding="utf-8")
    outcomes = tmp_path / "outcomes.jsonl"
    rows = [{"item_id": "hard_code-0001", "model": slot, "vendor": "ollama", "model_id": mid, "status": "ok",
             "answer": ans, "qf": [0.0] * len(T.qfeatures.NAMES), "features": []}
            for slot, mid, ans in (("local-default", "good", "```python\ndef add(a, b):\n    return a + b\n```"),
                                   ("cheap", "bad", "```python\ndef add(a, b):\n    return 0\n```"))]
    outcomes.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    grades = tmp_path / "code_grades.jsonl"
    env = dict(os.environ, **{code_grading.ENV_FLAG: "1"})
    r = subprocess.run([sys.executable, "scripts/grade_code.py", "--outcomes", str(outcomes), "--workload",
                        str(workload), "--out", str(grades)], cwd=BACKEND, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    graded = [json.loads(line) for line in grades.read_text(encoding="utf-8").splitlines()]
    assert {g["model_id"]: g["score"] for g in graded} == {"good": 5, "bad": 1}
    assert all(g["judge_model"] == "unit-tests" and g["judge_version"] == JUDGE_VERSION for g in graded)
    built, _ = T.build_rows([(str(outcomes), [str(grades)])], items, embedding_dim=0)
    assert {b.model_key: b.y for b in built} == {"ollama:good": 1.0, "ollama:bad": 0.0}
    # The LLM judges skip code answers.
    assert "code" in T.NO_JUDGE_KINDS and "code" not in T.AUTO_KINDS


# --------------------------------------------------------- hard documents


@pytest.mark.parametrize("answer,gold,expected", [
    (r"so the change is \boxed{14.1\%}", 0.14136, 1.0),       # ratio given as a percentage
    (r"\boxed{0.1414}", 0.14136, 1.0),
    (r"The total is $1,234.5 million, so \boxed{1234.5}", 1234.5, 1.0),
    (r"\boxed{1240}", 1234.5, 1.0),                              # within 1% (reports round)
    (r"\boxed{1300}", 1234.5, 0.0),
    (r"\boxed{-3.2}", -3.2, 1.0),
    (r"Revenue was 120 in 2019; the answer is \boxed{0.2} after 3 steps", 0.2, 1.0),  # the box wins
    ("no number here", 5.0, 0.0),
])
def test_finance_answers(answer, gold, expected):
    assert score_item({"kind": "finance", "golds": [gold]}, answer) == expected


def _quality_rows():
    rows = []
    for a in range(4):
        for q in range(5):
            rows.append({"article_id": f"art{a}", "title": f"Story {a}", "article": f"Long article {a}. " * 50,
                         "question": f"Q{a}.{q}?", "options": ["w", "x", "y", "z"], "gold": q % 4, "hard": q != 4})
    return rows


def test_quality_items_are_hard_document_questions(tmp_path, monkeypatch):
    import random

    import build_hard_set as B

    monkeypatch.setattr(B, "DOCS_DIR", str(tmp_path))
    items = B.quality_items(7, random.Random(0), rows=_quality_rows())
    assert len(items) == 7
    per_doc = {}
    for it in items:
        per_doc[it["doc_id"]] = per_doc.get(it["doc_id"], 0) + 1
        assert it["task"] == "doc_qa" and it["kind"] == "mc" and it["n_options"] == 4
        assert it["golds"][0] in "ABCD" and "(D) z" in it["prompt"] and "The answer is (X)" in it["prompt"]
    assert max(per_doc.values()) <= B.QUALITY_PER_ARTICLE
    for doc_id in per_doc:
        text = (tmp_path / f"{doc_id}.txt").read_text(encoding="utf-8")
        assert text.startswith("Story") and "Long article" in text
    # Only the hard questions (q != 4 here) are used.
    assert not any(it["prompt"].startswith("Q0.4") for it in items)


def test_finqa_items_keep_numeric_answers_and_the_table(tmp_path, monkeypatch):
    import random

    import build_hard_set as B

    monkeypatch.setattr(B, "DOCS_DIR", str(tmp_path))
    rows = [{"filename": "ABC/2019/page_3.pdf", "pre_text": ["revenue grew ."], "post_text": ["end ."],
             "table": [["", "2019", "2018"], ["revenue", "$ 120", "$ 100"]],
             "qa": {"question": "what was the growth?", "exe_ans": 0.2}},
            {"filename": "ABC/2019/page_3.pdf", "pre_text": ["revenue grew ."], "post_text": [], "table": [],
             "qa": {"question": "did revenue grow?", "exe_ans": "yes"}},  # not numeric: left out
            {"filename": "XYZ/2017/page_9.pdf", "pre_text": ["costs ."], "post_text": [], "table": [["a", "1"]],
             "qa": {"question": "what were costs?", "exe_ans": "1,500"}}]
    items = B.finqa_items(10, random.Random(0), rows=rows)
    assert sorted(float(it["golds"][0]) for it in items) == [0.2, 1500.0]
    assert all(isinstance(it["golds"][0], str) for it in items)
    assert all(it["kind"] == "finance" and it["task"] == "doc_qa" for it in items)
    doc = (tmp_path / "finqa-ABC_2019_page_3_pdf.txt").read_text(encoding="utf-8")
    assert "Table:" in doc and "revenue | $ 120 | $ 100" in doc


def test_questions_on_one_document_share_a_split():
    import random

    import build_hard_set as B

    items = [{"source": "quality", "doc_id": f"d{i % 10}"} for i in range(60)] + \
            [{"source": "math500"} for _ in range(50)]
    out = B.split_hard(items, random.Random(1))
    by_doc = {}
    for it in out:
        if it.get("doc_id"):
            by_doc.setdefault(it["doc_id"], set()).add(it["split"])
    assert all(len(s) == 1 for s in by_doc.values())
    assert {it["split"] for it in out if it["source"] == "math500"} == {"train", "validation", "test"}


def test_question_types_for_the_report():
    from app.evaluation.router_v2_eval import group_of

    assert group_of({"category": "doc_qa"}) == "documents"
    assert group_of({"category": "hard_doc_quality"}) == "hard documents"
    assert group_of({"category": "hard_code"}) == "hard"
    assert group_of({"category": "general_math"}) == "general"


def test_a_quality_question_goes_through_the_document_path(tmp_path, monkeypatch, db):
    """Build the set with fake downloads, then prepare a QuALITY question like collection does:
    the article is ingested, retrieved and shown to the model as evidence."""
    import build_hard_set as B

    from app.core import pipeline
    from app.evaluation.workload import ensure_documents, ensure_eval_user, request_for

    rows = _quality_rows()
    rows[0]["article"] = ("The lighthouse keeper, Mara, kept a red notebook of every passing ship. " * 30
                          + "In the end Mara burned the notebook to keep warm. " * 5)
    monkeypatch.setattr(B, "DOCS_DIR", str(tmp_path / "docs"))
    monkeypatch.setattr(B, "quality_rows", lambda: rows)
    monkeypatch.setattr(B, "finqa_rows", lambda: [])
    out = tmp_path / "hard.jsonl"
    monkeypatch.setattr(sys, "argv", ["build_hard_set.py", "--finqa", "0", "--math", "0", "--mmlu-pro", "0",
                                      "--humaneval", "0", "--mbpp", "0", "--quality", "6", "--out", str(out)])
    B.main()
    items = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(items) == 6 and all(it["task"] == "doc_qa" and it["doc_id"] and it["max_tokens"] == 2048
                                   for it in items)
    item = next(it for it in items if it["doc_id"] == "quality-art0") if any(
        it["doc_id"] == "quality-art0" for it in items) else items[0]
    user = ensure_eval_user(db)
    doc_map = ensure_documents(db, user, {item["doc_id"]}, str(tmp_path / "docs"))
    plan = pipeline.prepare(db, request_for(item, user, doc_map, str(tmp_path / "docs")))
    assert plan.draft.evidence, "the article must be retrieved as evidence"
    assert plan.out_cap == 2048
    assert plan.qf is not None


def test_collection_runs_end_to_end_on_every_hard_kind(tmp_path):
    """The real collect_outcomes.py (mock models) on one item of each hard kind, including a
    FinQA item whose reference is a number, as in the file saved by the 30 November run."""
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "quality-a1.txt").write_text("The keeper kept a red notebook. " * 60, encoding="utf-8")
    (docs / "finqa-p1.txt").write_text("revenue grew .\n\nTable:\nrevenue | $ 120 | $ 100\n", encoding="utf-8")
    base = {"unanswerable": False, "mode": "none", "max_tokens": 2048, "split": "train"}
    items = [
        {**base, "item_id": "hard_math-0001", "doc_id": None, "category": "hard_math", "task": "chat",
         "kind": "math", "source": "math500", "prompt": "1+1? Put it in \boxed{}.", "golds": ["2"]},
        {**base, "item_id": "hard_reasoning-0002", "doc_id": None, "category": "hard_reasoning", "task": "chat",
         "kind": "mc", "n_options": 10, "source": "mmlu_pro", "prompt": "Pick (A)...(J)", "golds": ["C"]},
        {**base, "item_id": "hard_code-0003", "doc_id": None, "category": "hard_code", "task": "chat",
         "kind": "code", "source": "humaneval", "prompt": "Write add.", "golds": [],
         "tests": HUMANEVAL["tests"]},
        {**base, "item_id": "hard_doc_quality-0004", "doc_id": "quality-a1", "category": "hard_doc_quality",
         "task": "doc_qa", "kind": "mc", "n_options": 4, "source": "quality", "prompt": "Colour? (A) red",
         "golds": ["A"]},
        {**base, "item_id": "hard_doc_finqa-0005", "doc_id": "finqa-p1", "category": "hard_doc_finqa",
         "task": "doc_qa", "kind": "finance", "source": "finqa", "prompt": "Growth?", "golds": [0.2]},
    ]
    workload = tmp_path / "hard.jsonl"
    workload.write_text("".join(json.dumps(i) + "\n" for i in items), encoding="utf-8")
    out = tmp_path / "outcomes.jsonl"
    env = dict(os.environ, SMARTROUTE_DATABASE_URL=f"sqlite:///{(tmp_path / 'run.db').as_posix()}",
               SMARTROUTE_SEED_MOCK_MODELS="true", SMARTROUTE_EMBEDDINGS_ENABLED="false")
    r = subprocess.run([sys.executable, "scripts/collect_outcomes.py", "--workload", str(workload), "--docs-dir",
                        str(docs), "--out", str(out), "--models", "mock-local", "mock-cheap", "--budget-usd", "100",
                        "--by-model"], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-3000:]
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 10 and all(row["qf"] is not None for row in rows)
    by_item = {row["item_id"]: row for row in rows}
    assert by_item["hard_doc_quality-0004"]["status"] == "ok"
    # Every row can be scored by training (code rows need the unit-test grades, given here).
    grades = tmp_path / "grades.jsonl"
    grades.write_text("".join(json.dumps({"item_id": row["item_id"], "model": row["model"], "judge_model": "unit-tests",
                                          "judge_version": JUDGE_VERSION, "score": 1}) + "\n"
                              for row in rows if row["item_id"] == "hard_code-0003"), encoding="utf-8")
    built, stats = T.build_rows([(str(out), [str(grades)])], {i["item_id"]: i for i in items}, embedding_dim=0)
    assert stats.rows == 10, stats.__dict__
