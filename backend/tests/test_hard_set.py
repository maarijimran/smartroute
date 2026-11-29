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
    assert "def add(a, b):" in program and program.rstrip().endswith("check(add)")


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
