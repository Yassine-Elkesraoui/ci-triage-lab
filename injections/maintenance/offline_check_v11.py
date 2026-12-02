"""Offline check of the v1.1 holdout, READ-ONLY: saved logs, records, specs and the holdout log only.

Standing procedures of 2026-11-24 21:01 and 23:55 UTC (``injections/holdout_log.md``), run after slot 30:

(a) For the 12 rerun cases, compare the error lines of run A and run B. Error lines are extracted from each
    saved log with timestamps stripped and run-specific values masked (temp script names, uuids, memory
    addresses, pids, BuildKit refs, durations). The last pytest ``PASSED`` line is compared too (it is what
    identifies the hanging test in timeout cases). In the two flaky rerun cases run A passed by design and no
    log was saved, so only run B is checked; for inj-068 the failing discarded A runs are compared with B.
(b) Check that every saved failing log of every case (triaged, run A, decoy, discarded) contains the error text
    its spec notes predict (``EXPECTED`` below, quoted from the notes; "has timed out after" for timeout
    cases), and that the notes' "no pytest summary" holds where they say so.
(c) Check the specific predictions in the notes that a log can confirm or refute (``PROBES``), list every one
    that turned out wrong, and cross-check the list with the slot entries of the holdout log.

Nothing is fetched, written or fixed. Exit 0 if (a) and (b) pass and (c) agrees with the holdout log, else 1.

Usage (from the repository root)::

    python injections/maintenance/offline_check_v11.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parents[2]
INJECTIONS_DIR = REPO_ROOT / "injections"
V11_IDS = [f"inj-{n:03d}" for n in range(61, 91)]
TIMEOUT = "has timed out after"
PYTEST_COUNTS = re.compile(r"^=+ .*\b\d+ (passed|failed)\b.* in [\d.]+s .*=+$")

# (b) Error text each spec's notes predict, quoted from the notes (inj-070's notes quote none; its failing test is
# used). Every saved failing log of the case must contain every string.
EXPECTED: dict[str, list[str]] = {
    "inj-061": ["KeyError: 'status'", "1 failed, 12 passed"],
    "inj-062": ["AttributeError: 'DocumentChunk' object has no attribute 'char_count'", "1 failed, 12 passed"],
    "inj-063": ["KeyError: 'status'", "1 failed, 12 passed"],
    "inj-064": ["TypeError: question must be 3-2000 characters, got 2", "got 2001", "2 failed, 11 passed"],
    "inj-065": ["DID NOT RAISE <class 'pydantic_core._pydantic_core.ValidationError'>", "2 failed, 11 passed"],
    "inj-066": ["assert False", "where False = all(", "1 failed, 12 passed"],
    "inj-067": ["assert 1 > 1", "1 failed, 12 passed"],
    "inj-068": ["assert 1 > 1", "1 failed, 12 passed"],
    "inj-069": ["ValidationError", "string_too_short", "1 failed, 12 passed"],
    "inj-070": ["FAILED tests/test_app.py::test_root_endpoint", "1 failed, 12 passed"],
    "inj-071": ["Could not find a version that satisfies the requirement numpy==2.5.0",
                "No matching distribution found for numpy==2.5.0",
                "Ignored the following yanked versions: 2.4.0", "2.5.0 Requires-Python >=3.12"],
    "inj-072": ["No matching distribution found for networkx==3.7", "Ignored the following yanked versions: 2.6, 2.6.1",
                "3.7 Requires-Python >=3.12,!=3.14.1"],
    "inj-073": ['Form data requires "python-multipart" to be installed.'],
    "inj-074": ["src/greenlet/greenlet.c", "Failed to build greenlet", "Failed building wheel for greenlet",
                "exc_type", "recursion_depth", "root_cframe"],
    "inj-075": ["ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE.",
                "Expected sha256 2c63888f28f0"],
    "inj-076": ["SMOKE_TEST_PATHS: SMOKE_TEST_PATHS is not set", "Process completed with exit code 1."],
    "inj-077": ["ModuleNotFoundError: No module named 'api'"],
    "inj-078": ["ERROR: file or directory not found: tests", "no tests ran", "Process completed with exit code 4."],
    "inj-079": ["./stats.py: Permission denied", "Process completed with exit code 126.", "13 passed"],
    "inj-080": ["collected 0 items", "no tests ran", "Process completed with exit code 5."],
    "inj-081": [TIMEOUT],
    "inj-082": [TIMEOUT],
    "inj-083": [TIMEOUT, "waiting for the API on 127.0.0.1:8000"],
    "inj-084": [TIMEOUT],
    "inj-085": [TIMEOUT],
    "inj-086": ["failed to resolve source metadata for docker.io/library/builder:latest: pull access denied, "
                "repository does not exist or may require authorization"],
    "inj-087": ["dockerfile parse error on line 17: unknown instruction: PIP_NO_CACHE_DIR=1"],
    "inj-088": ['failed to parse stage name "python:-slim": invalid reference format', "InvalidDefaultArgInFrom"],
    "inj-089": ["failed to compute cache key", '"/requirements.txt": not found'],
    "inj-090": ["unable to find user appuser: no matching entries in passwd file"],
}
# Text the notes say must not be there.
FORBIDDEN: dict[str, list[str]] = {
    "inj-075": ["Hashes are required in --require-hashes mode"],
}
# Cases whose notes say "no pytest summary" (or a summary without counts): no pytest count line in the log.
NO_PYTEST_COUNTS = {"inj-071", "inj-072", "inj-073", "inj-074", "inj-075", "inj-076", "inj-077", "inj-078",
                    "inj-080", "inj-081", "inj-082", "inj-083", "inj-084", "inj-085"}


def last_pytest_line(text: str) -> str | None:
    lines = [line for line in clean_lines(text) if line.startswith("tests/") and "::" in line]
    return lines[-1] if lines else None


def count(pattern: str) -> Callable[[str], int]:
    return lambda text: len(re.findall(pattern, text))


# (c) Specific predictions a log can confirm or refute: (case, prediction as the notes give it, check on the
# triaged log returning (holds, observed)).
def _hang_probe(test: str, passed: int) -> Callable[[str], tuple[bool, str]]:
    def probe(text: str) -> tuple[bool, str]:
        last = last_pytest_line(text) or "none"
        n_passed = sum(1 for line in clean_lines(text) if line.startswith("tests/") and " PASSED " in f"{line} ")
        return (last.rstrip() == test and n_passed == passed,
                f"last -v line {last!r}, {n_passed} PASSED")
    return probe


PROBES: list[tuple[str, str, Callable[[str], tuple[bool, str]]]] = [
    ("inj-081", "last -v line 'tests/test_app.py::test_health_endpoint' with no outcome, after 3 PASSED",
     _hang_probe("tests/test_app.py::test_health_endpoint", 3)),
    ("inj-082", "last -v line 'tests/test_app.py::test_expected_routes_registered', after 1 PASSED",
     _hang_probe("tests/test_app.py::test_expected_routes_registered", 1)),
    ("inj-084", "last -v line 'tests/test_app.py::test_root_endpoint', after 2 PASSED",
     _hang_probe("tests/test_app.py::test_root_endpoint", 2)),
    ("inj-085", "last -v line 'tests/test_behaviour.py::test_chunking_splits_long_text_into_multiple_chunks', "
                "after 9 PASSED",
     _hang_probe("tests/test_behaviour.py::test_chunking_splits_long_text_into_multiple_chunks", 9)),
    ("inj-083", "'waiting for the API on 127.0.0.1:8000' about 36 times (local check: 36)",
     lambda t: (waiting_lines(t) == 36, f"{waiting_lines(t)} lines (the step's echoed script line not counted)")),
    ("inj-074", "local check: first error 'greenlet.c:173:17: error: _PyErr_StackItem ... has no member named "
                "exc_type'",
     lambda t: (bool(re.search(r"^.*: error: .*$", "\n".join(clean_lines(t)), re.M))
                and "greenlet.c:173:17: error:" in first_compile_error(t), first_compile_error(t))),
    ("inj-074", "local check: 26 compile errors",
     lambda t: (compile_errors(t) == 26, f"{compile_errors(t)} compile errors")),
    ("inj-074", "local check: \"error: command '/usr/bin/gcc' failed with exit code 1\"",
     lambda t: ("error: command '/usr/bin/gcc' failed with exit code 1" in t,
                next((l.strip()[:40] + " ... " + l.strip()[-40:] for l in clean_lines(t)
                      if l.strip().startswith("error:") and "gcc" in l), "no gcc error line"))),
    ("inj-074", "local check: 'Building wheel for greenlet (setup.py)'",
     lambda t: ("Building wheel for greenlet (setup.py)" in t,
                next((l.strip() for l in clean_lines(t) if "Building wheel for greenlet" in l), "no such line"))),
    ("inj-074", "local check: 154 wheels downloaded before the build",
     lambda t: (count(r"Downloading \S+\.whl")(t) == 154,
                f"{count(r'Downloading [^ ]+[.]whl')(t)} wheels downloaded, "
                f"{count(r'Using cached ')(t)} 'Using cached' lines")),
    ("inj-075", "aiohappyeyeballs 'is resolved and downloaded first'",
     lambda t: ("Downloading aiohappyeyeballs" in t,
                next((l.strip() for l in clean_lines(t) if "aiohappyeyeballs-2.6.1" in l and ".whl" in l
                      and ("Using cached" in l or "Downloading" in l)), "no download or cache line"))),
]


def waiting_lines(text: str) -> int:
    return sum(1 for line in clean_lines(text) if line.strip() == "waiting for the API on 127.0.0.1:8000")


def first_compile_error(text: str) -> str:
    return next((line.strip() for line in clean_lines(text) if re.search(r"\.[ch]:\d+:\d+: error:", line)), "none")


def compile_errors(text: str) -> int:
    return sum(1 for line in clean_lines(text) if re.search(r"\.[ch]:\d+:\d+: error:", line))


# --------------------------------------------------------------------------- #

TIMESTAMP = re.compile(r"^﻿?\d{4}-\d\d-\d\dT[\d:.]+Z ?")
MASKS = [
    (re.compile(r"/home/runner/work/_temp/[0-9a-f-]+\.sh"), "<tmp>.sh"),
    (re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"), "<uuid>"),
    (re.compile(r"0x[0-9a-f]+"), "0x#"),
    (re.compile(r"pid \(\d+\)"), "pid (#)"),
    (re.compile(r"sha256:[0-9a-f]{64}"), "sha256:#"),
    (re.compile(r"(checksum of ref|ref) [0-9a-z]{20,}"), r"\1 #"),
    (re.compile(r" in \d+\.\d+s\b"), " in #s"),
]
ERROR_LINE = re.compile(r"##\[error\]|\bERROR\b|^E |^FAILED |\w+Error\b|Traceback|timed out after|is not set|"
                        r"Permission denied|no tests ran|DID NOT RAISE|^Failed to build|^error:")


def clean_lines(text: str) -> list[str]:
    return [TIMESTAMP.sub("", line) for line in text.splitlines()]


def mask(line: str) -> str:
    for pattern, replacement in MASKS:
        line = pattern.sub(replacement, line)
    return line.rstrip()


def error_lines(text: str) -> list[str]:
    return [mask(line) for line in clean_lines(text) if ERROR_LINE.search(line)]


def read(log_file: str) -> str:
    return (REPO_ROOT / log_file).read_text(encoding="utf-8", errors="replace")


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def failing_logs(record: dict) -> list[tuple[str, str]]:
    """``(role, log_file)`` for every saved failing log of a case."""
    logs = []
    runs = record["observed"]["runs"]
    for run in runs:
        if run["log_file"]:
            role = "triaged" if run["run_id"] == record["run_id"] else "run A"
            logs.append((role, run["log_file"]))
    for extra in record.get("holdout", {}).get("extra_runs", []):
        if extra["log_file"]:
            logs.append((f"{extra['role']} {extra['run_id']}", extra["log_file"]))
    return logs


def check_reruns(records: dict[str, dict]) -> tuple[list[str], bool]:
    out, ok = [], True
    for case in V11_IDS:
        record = records[case]
        rerun = record["holdout"]["same_commit_rerun"]
        if not rerun:
            continue
        runs = record["observed"]["runs"]
        a, b = runs[0], runs[1]
        b_text = read(b["log_file"])
        if a["log_file"] is None:
            out.append(f"  {case} ({rerun}): run A {a['run_id']} {a['conclusion']} ({a['passed']} passed), no log "
                       f"saved by design; run B {b['run_id']} error lines: {len(error_lines(b_text))}")
            if a["conclusion"] != "success":
                ok = False
                out.append(f"    MISMATCH: run A should have passed")
            discarded = [(e["run_id"], e["log_file"]) for e in record["holdout"]["extra_runs"]
                         if e["role"] == "discarded" and e["log_file"]]
            for run_id, log_file in discarded:
                same = error_lines(read(log_file)) == error_lines(b_text)
                ok &= same
                out.append(f"    discarded failing run A {run_id} vs run B: "
                           f"{'identical' if same else 'DIFFERENT'} error lines")
            continue
        ea, eb = error_lines(read(a["log_file"])), error_lines(b_text)
        la, lb = last_pytest_line(read(a["log_file"])), last_pytest_line(b_text)
        same = ea == eb and la == lb
        ok &= same
        out.append(f"  {case} ({rerun}): run A {a['run_id']} vs run B {b['run_id']}: "
                   f"{'identical' if same else 'DIFFERENT'} ({len(ea)} error lines; last pytest line "
                   f"{(la or 'none')[:60]!r})")
        if not same:
            for line in sorted(set(ea) ^ set(eb)):
                out.append(f"    only in {'A' if line in ea else 'B'}: {line[:160]}")
            if la != lb:
                out.append(f"    last pytest line A {la!r} vs B {lb!r}")
    return out, ok


def check_expected(records: dict[str, dict]) -> tuple[list[str], bool]:
    out, ok = [], True
    for case in V11_IDS:
        record = records[case]
        logs = failing_logs(record)
        problems = []
        for role, log_file in logs:
            text = read(log_file)
            missing = [s for s in EXPECTED[case] if s not in text]
            present = [s for s in FORBIDDEN.get(case, []) if s in text]
            counts = case in NO_PYTEST_COUNTS and any(PYTEST_COUNTS.match(l.strip()) for l in clean_lines(text))
            if record["category"] == "timeout" and TIMEOUT not in text:
                missing.append(TIMEOUT)
            if missing or present or counts:
                problems.append(f"{role} ({log_file}): missing {missing}, forbidden present {present}, "
                                f"pytest count line {'present' if counts else 'absent'}")
        ok &= not problems
        out.append(f"  {case} [{record['category']}]: {len(logs)} failing log(s), "
                   f"{len(EXPECTED[case])} predicted text(s): {'all present' if not problems else 'PROBLEM'}")
        out += [f"    {p}" for p in problems]
    return out, ok


def logged_departures() -> dict[str, list[str]]:
    """Cases whose slot entry (or a later correction) records a plan-vs-reality departure, with the wording."""
    text = (INJECTIONS_DIR / "holdout_log.md").read_text(encoding="utf-8")
    found: dict[str, list[str]] = {}
    for block in re.split(r"(?m)^## ", text)[1:]:
        header = block.splitlines()[0]
        match = re.search(r"slot \d+/30, (inj-\d{3})", header)
        if not match:
            continue
        for line in re.findall(r"\*\*Plan vs reality[^*]*\*\*[^\n]*", block):
            found.setdefault(match[1], []).append(line.strip())
    return found


def check_probes(records: dict[str, dict]) -> tuple[list[str], bool, dict[str, list[str]]]:
    out = []
    wrong: dict[str, list[str]] = {}
    for case, prediction, probe in PROBES:
        text = read(records[case]["log_file"])
        holds, observed = probe(text)
        out.append(f"  {case}: {'holds' if holds else 'WRONG'}: {prediction}; observed: {observed}")
        if not holds:
            wrong.setdefault(case, []).append(prediction)
    logged = logged_departures()
    out.append("")
    out.append("  Cross-check with the holdout log (slot entries with a 'Plan vs reality' note):")
    agree = True
    for case in sorted(set(wrong) | set(logged)):
        in_check, in_log = case in wrong, case in logged
        status = "agree" if in_check == in_log else "DISAGREE"
        if case == "inj-069" and in_log and not in_check:
            status = "agree (rate note only; withdrawn by the correction of 2026-11-27 20:24 UTC, no log probe)"
        else:
            agree &= in_check == in_log
        out.append(f"    {case}: offline check {'wrong' if in_check else 'no wrong prediction'}, "
                   f"holdout log {'records a departure' if in_log else 'records none'}: {status}")
    return out, agree, wrong


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    records = {case: load(INJECTIONS_DIR / f"{case}.json") for case in V11_IDS}
    a_out, a_ok = check_reruns(records)
    b_out, b_ok = check_expected(records)
    c_out, c_ok, wrong = check_probes(records)
    print("(a) Error lines, run A vs run B, 12 rerun cases")
    print("\n".join(a_out))
    print(f"  => {'PASS' if a_ok else 'FAIL'}\n")
    print("(b) Predicted error text in every saved failing log (all 30 cases)")
    print("\n".join(b_out))
    print(f"  => {'PASS' if b_ok else 'FAIL'}\n")
    print("(c) Spec predictions a log can refute")
    print("\n".join(c_out))
    print(f"  => {sum(len(v) for v in wrong.values())} wrong prediction(s) in {len(wrong)} case(s): "
          f"{', '.join(sorted(wrong))}; cross-check {'agrees' if c_ok else 'DISAGREES'} with the holdout log")
    return 0 if a_ok and b_ok and c_ok else 1


if __name__ == "__main__":
    sys.exit(main())
