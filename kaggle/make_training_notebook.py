"""Writes kaggle/router_v2_training.ipynb. Edit this file, then run: python kaggle/make_training_notebook.py"""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "router_v2_training.ipynb")
cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)})


def code(text):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                  "source": text.strip("\n").splitlines(keepends=True)})


md("""
# SmartRoute Router v2: data collection and training (Kaggle)

Phase 2 of `docs/plan_router_v2.md`. Collects answers from four local models of different
strength, grades the free-form answers with two judges, trains Router v2 and builds the
calibration bank. The work takes several sessions, so it runs in **stages**: every run
continues where the last one stopped and saves its state in the notebook output.

**Each run**
1. Settings: Accelerator **GPU T4 ×2**, Internet **On**. Secret `GITHUB_TOKEN` attached (as for the backend notebook).
2. From the second run on: *Add Input → Your Work →* this notebook's previous version, so its `state/` is restored.
3. **Save Version → Save & Run All (Commit)**. It runs in the background for up to ~11 hours and saves `/kaggle/working`.
4. Read the last cell's log: it says which stages are done. Repeat until `train`, `evaluate` and `snapshot` are done.
   Attaching the 29 November output (the private dataset) reuses its answers: only the hard set
   (about 600 items: QuALITY and FinQA documents, MATH-500, MMLU-Pro, HumanEval, MBPP) is collected
   from the four models, graded by answer or unit tests (no judge models), then training reruns.
   Expect about 6–8 hours; if the session ends first, the next run continues.
   A run that only has `evaluate` left needs no GPU (Accelerator **None** is fine).

**Outputs** (in the final version's output): `state/backend/artifacts/router_v2.json`,
`state/backend/artifacts/calibration_bank.json`, `state/backend/data/router_v2_training_report.json`,
`state/backend/data/router_v2_eval.md` (the E1–E3 results)
and a `results/` snapshot. Download those and give them to Claude to commit.

Measured on T4 ×2: collection of all four models took under 5 hours. Grading runs 4 answers in parallel, so collection, grading and training should fit in one run; if not, the next run continues.

**The first minutes check every model** (download, with retries and close alternatives). If one cannot be downloaded, the run stops right away with the reason, instead of failing after hours.
""")

code(r'''
# 1. Configuration: change only this cell
STAGES = ["data", "collect_r1", "collect_r2", "judge", "grade_code", "train", "evaluate", "snapshot"]  # run in this order, done stages are skipped
SESSION_MINUTES = 650            # stop starting new work after this (a commit run may last 12 h)
PAPERS = 120                     # QASPER papers (60/20/20 by paper), same size as the baseline
GENERAL = dict(mmlu=80, arc=40, gsm8k=80, open=60)
# The hard set, graded without judges: hard documents (QuALITY, FinQA: through the document
# path like QASPER), maths (MATH-500), reasoning (MMLU-Pro) and code (HumanEval, MBPP).
HARD = {"quality": 120, "finqa": 120, "math": 100, "mmlu-pro": 100, "humaneval": 80, "mbpp": 80}
WORKLOADS = ["data/workload.jsonl", "data/general.jsonl", "data/hard.jsonl"]
ROUNDS = {                       # a tier holds one model at a time, so models are collected in rounds
    "r1": {"local": "gpt-oss:20b", "cheap": "qwen3.5:9b", "strong": "phi4:14b"},
    "r2": {"local": "llama3.2:3b"},
}
JUDGES = {"gemma4:26b": 1.0, "mistral-small:24b": 0.3}   # judge -> share it grades; families not among the graded models
''')

code(r'''
# 2. Secrets, settings and code
import os, subprocess, time, glob, shutil, json
from kaggle_secrets import UserSecretsClient

START = time.time()
GITHUB_TOKEN = UserSecretsClient().get_secret("GITHUB_TOKEN")
WORK = "/kaggle/working"
REPO = f"{WORK}/smartroute"
BACKEND = f"{REPO}/backend"
os.environ.update({
    "SMARTROUTE_ENV": "development",
    "SMARTROUTE_DATABASE_URL": f"sqlite:///{WORK}/state/smartroute_train.db",
    "SMARTROUTE_SEED_MOCK_MODELS": "false",
    "SMARTROUTE_OLLAMA_BASE_URL": "http://127.0.0.1:11434",
    # All models here are local and the data is public, so the privacy gate cannot change any
    # routing; the ML detectors stay off to leave GPU memory to the models.
    "SMARTROUTE_PII_PRESIDIO": "false", "SMARTROUTE_PII_GLINER": "false",
    "SMARTROUTE_EMBEDDINGS_ENABLED": "true", "SMARTROUTE_OCR_BACKEND": "off",
    "SMARTROUTE_REQUEST_TIMEOUT_S": "300",
    "HF_HOME": "/tmp/hf-cache", "OLLAMA_MODELS": "/tmp/ollama-models", "OLLAMA_KEEP_ALIVE": "30m",
})
os.makedirs(f"{WORK}/state", exist_ok=True)
if not os.path.isdir(REPO):
    url = f"https://x-access-token:{GITHUB_TOKEN}@github.com/maarijimran/smartroute.git"
    r = subprocess.run(["git", "clone", "--depth", "1", url, REPO], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr.replace(GITHUB_TOKEN, "***"))
    subprocess.run(["git", "-C", REPO, "remote", "set-url", "origin", "https://github.com/maarijimran/smartroute.git"])
print(subprocess.run(["git", "-C", REPO, "log", "--oneline", "-1"], capture_output=True, text=True).stdout)
!pip install -q -r {BACKEND}/requirements.txt -r {BACKEND}/requirements-ml.txt
!python -m spacy download en_core_web_lg > /dev/null
''')

code(r'''
# 3. Restore the previous run's state (attach the previous version's output as input)
DONE_FILE = f"{WORK}/state/stages_done.txt"
done = set()
# The previous run saves state/ at the end; if it crashed before that, its working copy
# of the repository (smartroute/backend/data) still holds everything collected so far.
# Kaggle mounts inputs at different depths, so search the whole input tree.
print("inputs attached:")
for root, dirs, files in os.walk("/kaggle/input"):
    depth = root[len("/kaggle/input"):].count(os.sep)
    if depth <= 3:
        print("  ", root)
    if depth >= 3:
        dirs[:] = []
sources = sorted({os.path.dirname(os.path.dirname(os.path.dirname(p)))
                  for p in glob.glob("/kaggle/input/**/backend/data/workload.jsonl", recursive=True)})
sources = [p for p in sources if os.path.basename(p) in ("smartroute", "state")] +           sorted({os.path.dirname(p) for p in glob.glob("/kaggle/input/**/state/stages_done.txt", recursive=True)})
for src in sources:
    base = os.path.dirname(src)
    db = f"{base}/state/smartroute_train.db"
    if os.path.exists(db) and not os.path.exists(f"{WORK}/state/smartroute_train.db"):
        shutil.copy(db, f"{WORK}/state/smartroute_train.db")
    for sub in ("backend/data", "backend/artifacts"):
        if os.path.isdir(f"{src}/{sub}"):
            shutil.copytree(f"{src}/{sub}", f"{REPO}/{sub}", dirs_exist_ok=True)
    if os.path.exists(f"{src}/stages_done.txt"):
        done |= set(open(f"{src}/stages_done.txt").read().split())
    print("restored from", src)
if not sources:
    print("first run: nothing to restore")
print("stages recorded as done:", sorted(done))
''')

code(r'''
# 4. Ollama, and resilient model downloads
!apt-get -qq update > /dev/null && apt-get -qq install -y zstd pciutils > /dev/null
!curl -fsSL https://ollama.com/install.sh | sh > /dev/null
import urllib.request

ollama = None
def start_ollama(parallel=1):
    # (Re)starts the Ollama server. Collection uses 1 request at a time (fair latency);
    # grading uses several in parallel (latency does not matter there).
    global ollama
    if ollama is not None:
        ollama.terminate()
        try:
            ollama.wait(timeout=30)
        except Exception:
            ollama.kill()
    env = dict(os.environ, OLLAMA_NUM_PARALLEL=str(parallel))
    ollama = subprocess.Popen(["ollama", "serve"], env=env, stdout=open("/tmp/ollama.log", "a"), stderr=subprocess.STDOUT)
    for _ in range(120):
        try:
            urllib.request.urlopen("http://127.0.0.1:11434/api/version", timeout=2)
            print(f"Ollama running ({parallel} parallel)", flush=True)
            return
        except Exception:
            time.sleep(1)
    raise RuntimeError("Ollama did not start; last log lines: " + " | ".join(open("/tmp/ollama.log").read().splitlines()[-5:]))

start_ollama(1)

def disk_free_gb(path="/tmp"):
    return shutil.disk_usage(path).free / 1e9

# Close alternatives, tried in order if a tag cannot be downloaded.
ALTERNATIVES = {
    "gemma4:26b": ["gemma3:27b"],
    "mistral-small:24b": ["mistral-small3.2:24b", "mistral-small3.1:24b"],
    "phi4:14b": ["phi4:latest"],
    "llama3.2:3b": ["llama3.2:latest"],
}
RESOLVED = {}  # requested tag -> tag actually downloaded

def _pull(tag):
    last = ""
    for attempt in range(3):
        r = subprocess.run(["ollama", "pull", tag], capture_output=True, text=True)
        if r.returncode == 0:
            return True, ""
        last = " | ".join((r.stderr or r.stdout or "").strip().splitlines()[-3:])
        print(f"   attempt {attempt + 1} for {tag} failed: {last}", flush=True)
        time.sleep(15 * (attempt + 1))
    return False, last

def pull(tag):
    # Downloads a model (or its first available alternative); returns the tag used.
    if tag in RESOLVED:
        return RESOLVED[tag]
    reasons = []
    for candidate in [tag] + ALTERNATIVES.get(tag, []):
        print(f"$ ollama pull {candidate}   ({disk_free_gb():.0f} GB free on /tmp)", flush=True)
        ok, why = _pull(candidate)
        if ok:
            if candidate != tag:
                print(f"   using {candidate} instead of {tag}", flush=True)
            RESOLVED[tag] = candidate
            return candidate
        reasons.append(f"{candidate}: {why}")
    raise RuntimeError(f"no downloadable model for {tag} ({'; '.join(reasons)})")

def remove_models(tags):
    for tag in tags:
        subprocess.run(["ollama", "rm", RESOLVED.get(tag, tag)], capture_output=True)
        RESOLVED.pop(tag, None)
    print(f"removed {', '.join(tags)}; {disk_free_gb():.0f} GB free on /tmp", flush=True)
''')

code(r'''
# 5. Stages
def minutes_left():
    return SESSION_MINUTES - (time.time() - START) / 60

def run(*args, env=None):
    """Runs a backend script; returns its exit code (3 = stopped at the time limit)."""
    print("$", " ".join(args), flush=True)
    # -u: unbuffered, so progress lines reach the log as they happen (not only when a script ends)
    return subprocess.run(["python", "-u", *args], cwd=BACKEND, env=dict(os.environ, **(env or {}))).returncode

def round_files(n):
    """The outcome file of a round and its grade files (judges, and unit tests if any)."""
    files = [f"data/outcomes_{n}.jsonl", f"data/judgements_{n}.jsonl"]
    if os.path.exists(f"{BACKEND}/data/code_grades_{n}.jsonl"):
        files.append(f"data/code_grades_{n}.jsonl")
    return ["--run", *files]

def stage_data():
    if not os.path.exists(f"{BACKEND}/data/workload.jsonl"):
        assert run("scripts/build_workload.py", "--papers", str(PAPERS)) == 0
    if not os.path.exists(f"{BACKEND}/data/general.jsonl"):
        assert run("scripts/build_general_set.py", *sum(([f"--{k}", str(v)] for k, v in GENERAL.items()), [])) == 0
    if not os.path.exists(f"{BACKEND}/data/hard.jsonl"):
        assert run("scripts/build_hard_set.py", *sum(([f"--{k}", str(v)] for k, v in HARD.items()), [])) == 0
    return True

def jsonl_pairs(path):
    if not os.path.exists(path):
        return set()
    return {(r["item_id"], r["model"]) for r in map(json.loads, filter(str.strip, open(path)))}

def collect_complete(name):
    """Every question of both workloads has an answer row from every model of the round."""
    out = f"{BACKEND}/data/outcomes_{name}.jsonl"
    if not all(os.path.exists(f"{BACKEND}/{w}") for w in WORKLOADS):
        return False
    items = [json.loads(l)["item_id"] for w in WORKLOADS for l in open(f"{BACKEND}/{w}") if l.strip()]
    rows = {}
    for item_id, model in jsonl_pairs(out):
        rows.setdefault(model, set()).add(item_id)
    return bool(items) and len(rows) >= len(ROUNDS[name]) and all(len(v) >= len(items) for v in rows.values())

def stage_collect(name):
    if collect_complete(name):
        print(f"outcomes_{name}.jsonl already has every answer")
        return True
    tiers = {tier: pull(tag) for tier, tag in ROUNDS[name].items()}
    assert run("scripts/set_tiers.py", *sum(([f"--{t}", tag] for t, tag in tiers.items()), [])) == 0
    out = f"data/outcomes_{name}.jsonl"
    for workload in WORKLOADS:
        code = run("scripts/collect_outcomes.py", "--workload", workload, "--models", *tiers.keys(), "--by-model",
                   "--budget-usd", "1000000", "--out", out, "--max-minutes", str(max(minutes_left(), 1)))
        if code == 3:
            return False  # time limit: the next run continues
        if code != 0:  # a crash is reported as a failure, not as the time limit
            raise RuntimeError(f"collect_outcomes.py exited with code {code} on {workload}; see the traceback above")
    return True

def stage_judge():
    remove_models(sorted({t for r in ROUNDS.values() for t in r.values()}))
    start_ollama(parallel=4)
    try:
        for judge, share in JUDGES.items():
            name = pull(judge)
            for rnd in ROUNDS:
                run("scripts/judge_outcomes.py", "--judge", name, "--outcomes", f"data/outcomes_{rnd}.jsonl",
                    "--workload", *WORKLOADS, "--out", f"data/judgements_{rnd}.jsonl",
                    "--skip-auto", "--sample", str(share), "--workers", "4", "--max-minutes", str(max(minutes_left(), 1)))
                if minutes_left() < 5:
                    return False
            subprocess.run(["ollama", "stop", name])
    finally:
        start_ollama(parallel=1)
    return True

def stage_grade_code():
    # Runs the models' code against the unit tests. Only here, in the disposable Kaggle
    # container (the flag is set for this script alone); CPU only, a few minutes.
    for n in ROUNDS:
        open(f"{BACKEND}/data/code_grades_{n}.jsonl", "a").close()
        assert run("scripts/grade_code.py", "--outcomes", f"data/outcomes_{n}.jsonl", "--workload", *WORKLOADS,
                   "--out", f"data/code_grades_{n}.jsonl", env={"SMARTROUTE_ALLOW_CODE_EXEC": "1"}) == 0
    return True

def stage_train():
    runs = sum((round_files(n) for n in ROUNDS), [])
    assert run("scripts/train_router_v2.py", *runs, "--workload", *WORKLOADS) == 0
    assert run("scripts/build_calibration_bank.py", "--workload", *WORKLOADS) == 0
    return True

def stage_evaluate():
    # E1-E3 on the test split, from the collected answers (CPU only, a few minutes).
    runs = sum((round_files(n) for n in ROUNDS), [])
    assert run("scripts/evaluate_router_v2.py", *runs, "--workload", *WORKLOADS) == 0
    if "snapshot" in done:  # an earlier run snapshotted before this stage existed
        run("scripts/snapshot_results.py", "--name", "router_v2_eval", "--note", "Router v2 evaluation E1-E3")
    return True

def stage_snapshot():
    return run("scripts/snapshot_results.py", "--name", "router_v2_hard", "--note",
               "Router v2 with the hard set (maths, reasoning, code) on Kaggle T4x2") == 0

def save_state():
    """Saved after every stage, so a later failure never loses finished work."""
    for sub in ("backend/data", "backend/artifacts"):
        if os.path.isdir(f"{REPO}/{sub}"):
            shutil.copytree(f"{REPO}/{sub}", f"{WORK}/state/{sub}", dirs_exist_ok=True)
    if os.path.isdir(f"{REPO}/results"):
        shutil.copytree(f"{REPO}/results", f"{WORK}/state/results", dirs_exist_ok=True)
    open(DONE_FILE, "w").write("\n".join(s for s in STAGES if s in done))

STAGE_FN = {"data": stage_data, "collect_r1": lambda: stage_collect("r1"), "collect_r2": lambda: stage_collect("r2"),
            "judge": stage_judge, "grade_code": stage_grade_code, "train": stage_train,
            "evaluate": stage_evaluate, "snapshot": stage_snapshot}
# Re-check the data instead of trusting the restored list: a workload added since the last
# run (hard.jsonl) re-opens collection, and everything after it, for the new items only
# (collection and grading skip answers they already have). Judging stays done: the new
# items are graded without judges.
if all(os.path.exists(f"{BACKEND}/{w}") for w in WORKLOADS):
    done.add("data")
else:
    done.discard("data")
for name in ROUNDS:
    if collect_complete(name):
        done.add(f"collect_{name}")
    else:
        done.discard(f"collect_{name}")
if any(f"collect_{n}" not in done for n in ROUNDS) or "grade_code" not in done:
    done -= {"grade_code", "train", "evaluate", "snapshot"}
print("stages to run:", [s for s in STAGES if s not in done])
# Preflight: download every model the remaining stages need, before any long work.
needed = [t for rnd, tags in ROUNDS.items() if f"collect_{rnd}" not in done for t in tags.values()]
needed += list(JUDGES) if "judge" not in done else []
preflight_error = None
print("\n===== preflight: models for the remaining stages =====", flush=True)
for tag in needed:
    try:
        pull(tag)
    except Exception as exc:
        preflight_error = str(exc)
        break
if preflight_error:
    print("PREFLIGHT FAILED, nothing was run:", preflight_error)
    STAGES_TO_RUN = []
else:
    print("all models available:", RESOLVED)
    STAGES_TO_RUN = STAGES
for stage in STAGES_TO_RUN:
    if stage in done:
        print(f"[{stage}] already done"); continue
    if minutes_left() < 20:
        print(f"[{stage}] not started: session time used up"); break
    print(f"\n===== {stage} ({minutes_left():.0f} min left) =====", flush=True)
    try:
        finished = STAGE_FN[stage]()
    except Exception as exc:  # report, keep what was done, stop this run
        print(f"[{stage}] FAILED: {type(exc).__name__}: {exc}")
        save_state()
        break
    if finished:
        done.add(stage)
        print(f"[{stage}] done")
        save_state()
    else:
        print(f"[{stage}] stopped at the time limit; the next run continues it")
        save_state()
        break
save_state()
''')

code(r'''
# 6. Summary (state is already saved after every stage)
save_state()
print("stages done:", [s for s in STAGES if s in done])
print("remaining:", [s for s in STAGES if s not in done])
for f in sorted(glob.glob(f"{WORK}/state/backend/data/outcomes_*.jsonl")):
    print(f, sum(1 for _ in open(f)), "answers")
''')

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(nb, fh, indent=1, ensure_ascii=False)
print("wrote", OUT, len(cells), "cells")
