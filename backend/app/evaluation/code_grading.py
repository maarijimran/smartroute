"""Grading code answers by running the dataset's unit tests (HumanEval, MBPP).

The model's code is untrusted, so it runs only where SMARTROUTE_ALLOW_CODE_EXEC=1 is set
(the disposable Kaggle container), never in the gateway: code items are left out of the
calibration bank, and nothing in app/core imports this module. Each program runs in its
own Python process (-I: no user site, no environment variables honoured), in an empty
temporary folder, with an almost empty environment and limits on time, memory, output
file size and processes.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile

ENV_FLAG = "SMARTROUTE_ALLOW_CODE_EXEC"
TIMEOUT_S = 10
MEMORY_BYTES = 1 << 30  # 1 GiB
FILE_BYTES = 10 << 20  # 10 MiB

_FENCE = re.compile(r"```(?:python|py|Python)?[ \t]*\n(.*?)```", re.S)


def allowed() -> bool:
    return os.environ.get(ENV_FLAG) == "1"


def extract_code(answer: str) -> str:
    """The longest fenced code block of the answer, else the answer itself."""
    blocks = _FENCE.findall(answer or "")
    if blocks:
        return max(blocks, key=len).strip("\n")
    return (answer or "").strip()


def program_for(item: dict, answer: str) -> str:
    """The test program for one answer: the model's code followed by the item's tests."""
    code = extract_code(answer)
    tests = item["tests"]
    if tests["style"] == "humaneval":
        entry = tests["entry_point"]
        if not re.search(rf"^\s*def\s+{re.escape(entry)}\s*\(", code, re.M):
            # The model wrote only the body: put it under the given signature.
            body = "\n".join(("    " + line if line.strip() else line) for line in code.splitlines())
            code = tests["prompt"].rstrip() + "\n" + body
        return f"{code}\n\n{tests['test']}\n\ncheck({entry})\n"
    if tests["style"] == "mbpp":
        imports = "\n".join(tests.get("imports") or [])
        asserts = "\n".join(tests["asserts"])
        return f"{imports}\n{code}\n\n{asserts}\n"
    raise ValueError(f"unknown test style {tests['style']!r}")


def _limits() -> None:  # runs in the child before exec (POSIX only)
    import resource

    resource.setrlimit(resource.RLIMIT_CPU, (TIMEOUT_S, TIMEOUT_S))
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_BYTES, MEMORY_BYTES))
    resource.setrlimit(resource.RLIMIT_FSIZE, (FILE_BYTES, FILE_BYTES))
    resource.setrlimit(resource.RLIMIT_NPROC, (64, 64))
    os.setsid()


def run_program(program: str, timeout_s: float = TIMEOUT_S) -> tuple[bool, str]:
    """(passed, reason). Passed means the process exited with 0 within the time limit."""
    if not allowed():
        raise PermissionError(f"Running model code is disabled; set {ENV_FLAG}=1 only in a disposable sandbox.")
    with tempfile.TemporaryDirectory(prefix="sr-code-") as tmp:
        path = os.path.join(tmp, "candidate.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(program)
        env = {"PATH": "/usr/bin:/bin", "HOME": tmp, "TMPDIR": tmp}
        if os.name == "nt":  # tests on a Windows laptop: Python cannot start without SYSTEMROOT
            env["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", r"C:\Windows")
        try:
            r = subprocess.run(
                [sys.executable, "-I", path], cwd=tmp, env=env, capture_output=True, text=True,
                timeout=timeout_s + 2, stdin=subprocess.DEVNULL,
                preexec_fn=_limits if os.name == "posix" else None,
            )
        except subprocess.TimeoutExpired:
            return False, "timeout"
        if r.returncode == 0:
            return True, "passed"
        last = (r.stderr or "").strip().splitlines()[-1:] or [f"exit {r.returncode}"]
        return False, last[0][:200]


def grade(item: dict, answer: str) -> tuple[bool, str]:
    if not extract_code(answer):
        return False, "no code"
    return run_program(program_for(item, answer))
