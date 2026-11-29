"""Grade the code answers (HumanEval, MBPP) by running the items' unit tests.

    SMARTROUTE_ALLOW_CODE_EXEC=1 python scripts/grade_code.py \
        --outcomes data/outcomes_r1.jsonl --workload data/hard.jsonl --out data/code_grades_r1.jsonl

ONLY in a disposable sandbox (the Kaggle container): the code was written by models and
is run as it is, with limits on time, memory and files (app/evaluation/code_grading.py).
Writes one line per answer in the judgement format (judge_model "unit-tests", grade 5 =
all tests pass, 1 = not), so train_router_v2.py and evaluate_router_v2.py read the file as
one more judgement file of the round: --run outcomes_r1.jsonl judgements_r1.jsonl code_grades_r1.jsonl
Re-running continues where it stopped.
"""

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import _common  # noqa: F401

from app.evaluation import code_grading
from app.evaluation.judge import JUDGE_VERSION

JUDGE = "unit-tests"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--outcomes", required=True)
    parser.add_argument("--workload", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if not code_grading.allowed():
        sys.exit(f"Refusing to run model code: set {code_grading.ENV_FLAG}=1, and only in a disposable sandbox.")
    # Self-check before grading anything: if the sandbox misbehaves on this machine, stop
    # with the reason instead of quietly marking every answer as failed.
    good = code_grading.run_program(f"assert 1 + 1 == 2\nprint({code_grading.PASS_MARKER!r})\n")
    bad = code_grading.run_program(f"assert 1 + 1 == 3\nprint({code_grading.PASS_MARKER!r})\n")
    if good != (True, "passed") or bad[0]:
        sys.exit(f"Sandbox self-check failed (passing program: {good}, failing program: {bad}); nothing graded.")

    items = {}
    for path in args.workload:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    it = json.loads(line)
                    if it.get("kind") == "code":
                        items[it["item_id"]] = it
    done = set()
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as fh:
            done = {(j["item_id"], j["model"]) for j in map(json.loads, filter(str.strip, fh))}
    todo = []
    with open(args.outcomes, encoding="utf-8") as fh:
        for r in map(json.loads, filter(str.strip, fh)):
            if r["item_id"] in items and (r["item_id"], r["model"]) not in done and r.get("status") != "abstained":
                todo.append(r)
    print(f"{len(todo)} code answers to grade ({len(done)} already graded)", flush=True)

    def one(r):
        if r.get("status") != "ok":
            return r, False, f"no answer ({r.get('status')})"
        try:
            ok, why = code_grading.grade(items[r["item_id"]], r.get("answer", ""))
        except Exception as exc:  # a broken program must not stop the others
            ok, why = False, f"grader error: {type(exc).__name__}"
        return r, ok, why

    passed = n = 0
    with open(args.out, "a", encoding="utf-8") as out, ThreadPoolExecutor(max_workers=args.workers) as pool:
        for r, ok, why in pool.map(one, todo):
            out.write(json.dumps({
                "item_id": r["item_id"], "model": r["model"], "model_id": r.get("model_id"),
                "judge_model": JUDGE, "judge_version": JUDGE_VERSION, "score": 5 if ok else 1, "reason": why,
            }) + "\n")
            out.flush()
            n += 1
            passed += ok
            if n % 50 == 0:
                print(f"  {n}/{len(todo)} graded, {passed} passed", flush=True)
    by_model: dict[str, list[int]] = {}
    with open(args.out, encoding="utf-8") as fh:
        for j in map(json.loads, filter(str.strip, fh)):
            by_model.setdefault(j.get("model_id") or j["model"], []).append(j["score"] == 5)
    print(f"Graded {n} new answers. Pass rate by model:")
    for model, v in sorted(by_model.items()):
        print(f"  {model:24} {sum(v)}/{len(v)} = {sum(v) / len(v):.2f}")


if __name__ == "__main__":
    main()
