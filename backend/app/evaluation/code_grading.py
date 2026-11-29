"""Grading code answers by running the dataset's unit tests (HumanEval, MBPP).

The model's code is untrusted, so it runs only where SMARTROUTE_ALLOW_CODE_EXEC=1 is set
(the disposable Kaggle container), never in the gateway: code items are left out of the
calibration bank, and nothing in app/core imports this module. Each program runs in its
own Python process (-I: no user site, no PYTHON* variables), started by a small launcher
that limits CPU time, memory and file size before the code runs (no preexec_fn, which is
unsafe while the grader's threads run). It gets an empty temporary folder as working
directory and home, an almost empty environment (no tokens or keys), no input, and its
output goes to files capped by the size limit. A program passes only if it exits with 0
AND prints a marker placed after the last test, so code that exits early cannot pass.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import textwrap

ENV_FLAG = "SMARTROUTE_ALLOW_CODE_EXEC"
TIMEOUT_S = 10
MEMORY_BYTES = 2 << 30  # 2 GiB of address space (1 GiB breaks some numeric imports)
FILE_BYTES = 10 << 20  # 10 MiB per file, output included
PASS_MARKER = "__SMARTROUTE_ALL_TESTS_PASSED__"

_FENCE = re.compile(r"```(?:python|py|Python)?[ \t]*\n(.*?)```", re.S)

# Runs in the child: set the limits, start a new session (so a timeout can end the whole
# group), then run the candidate as __main__.
_LAUNCHER = """
import os, runpy, sys
path, cpu, mem, fsize = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
    resource.setrlimit(resource.RLIMIT_FSIZE, (fsize, fsize))
    os.setsid()
except ImportError:  # Windows (tests on the laptop): no resource limits
    pass
sys.argv = [path]
runpy.run_path(path, run_name="__main__")
"""


def allowed() -> bool:
    return os.environ.get(ENV_FLAG) == "1"


def extract_code(answer: str) -> str:
    """The longest fenced code block of the answer, else the answer itself."""
    blocks = _FENCE.findall(answer or "")
    if blocks:
        return max(blocks, key=len).strip("\n")
    return (answer or "").strip()


def program_for(item: dict, answer: str) -> str:
    """The test program for one answer: the model's code, the item's tests, then the marker."""
    code = extract_code(answer)
    tests = item["tests"]
    if tests["style"] == "humaneval":
        entry = tests["entry_point"]
        prompt = tests["prompt"].rstrip()
        if re.search(rf"^\s*def\s+{re.escape(entry)}\s*\(", code, re.M):
            # A complete function: keep the prompt first, for its imports (List in type hints)
            # and helper functions; the prompt alone is valid Python (a function whose body is
            # its docstring), and the model's definition then replaces it. Without the prompt,
            # 12 of 80 sampled items failed with NameError on correct answers.
            code = prompt + "\n\n\n" + code
        else:
            # Only the body: put it under the given signature.
            code = prompt + "\n" + textwrap.indent(textwrap.dedent(code), "    ")
        tail = f"{tests['test']}\n\ncheck({entry})\n"
    elif tests["style"] == "mbpp":
        imports = "\n".join(tests.get("imports") or [])
        code = f"{imports}\n{code}"
        tail = "\n".join(tests["asserts"]) + "\n"
    else:
        raise ValueError(f"unknown test style {tests['style']!r}")
    return f"{code}\n\n{tail}\nprint({PASS_MARKER!r})\n"


def run_program(program: str, timeout_s: float = TIMEOUT_S) -> tuple[bool, str]:
    """(passed, reason). A program that contains the pass marker must also print it."""
    if not allowed():
        raise PermissionError(f"Running model code is disabled; set {ENV_FLAG}=1 only in a disposable sandbox.")
    with tempfile.TemporaryDirectory(prefix="sr-code-") as tmp:
        path = os.path.join(tmp, "candidate.py")
        launcher = os.path.join(tmp, "launcher.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(program)
        with open(launcher, "w", encoding="utf-8") as fh:
            fh.write(_LAUNCHER)
        env = {"PATH": "/usr/bin:/bin", "HOME": tmp, "TMPDIR": tmp,
               "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}
        if os.name == "nt":  # tests on a Windows laptop: Python cannot start without SYSTEMROOT
            env["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", r"C:\Windows")
        out_path, err_path = os.path.join(tmp, "stdout.txt"), os.path.join(tmp, "stderr.txt")
        cmd = [sys.executable, "-I", launcher, path, str(int(timeout_s)), str(MEMORY_BYTES), str(FILE_BYTES)]
        with open(out_path, "w") as out, open(err_path, "w") as err:
            try:
                code = subprocess.run(cmd, cwd=tmp, env=env, stdout=out, stderr=err, stdin=subprocess.DEVNULL,
                                      timeout=timeout_s + 2).returncode
            except subprocess.TimeoutExpired:
                return False, "timeout"
        with open(out_path, encoding="utf-8", errors="replace") as fh:
            stdout = fh.read()[-100_000:]
        with open(err_path, encoding="utf-8", errors="replace") as fh:
            stderr = fh.read()[-100_000:]
        if code == 0 and (PASS_MARKER not in program or PASS_MARKER in stdout):
            return True, "passed"
        if code == 0:
            return False, "exited before the tests finished"
        last = stderr.strip().splitlines()[-1:] or [f"exit {code}"]
        return False, last[0][:200]


def grade(item: dict, answer: str) -> tuple[bool, str]:
    if not extract_code(answer):
        return False, "no code"
    return run_program(program_for(item, answer))
