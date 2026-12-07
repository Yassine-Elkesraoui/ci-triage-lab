# Holdout log (phase B, step B1b)

**Append-only.** New entries go at the end. An entry is never edited or removed after it is committed; a
correction is a new entry that names the entry it corrects. Times are UTC. The plan is
`injections/holdout_plan.md`, closed at B1a (`b43e890`) and not edited; anything that departs from it is
recorded here.

Every case run gets one entry, whether it matched, aborted or was retried, using this layout:

```
## <date> <time> UTC: slot <n>/30, <case> [<category>], <mode>, attempt <k> of this slot
- Command: <exact command>; harness commit <sha>
- Commits: injection <sha> (parent <sha>); discarded/recreated <shas or none>; revert <sha>
- Runs: triaged <run id> <outcome>; run A <run id> <outcome> (rerun cases); decoy <run id>; discarded <ids>;
  parent (force-back) <ids>; verification <ids>
- Result: match=Y/N, outcomes=<...>, extras=<...>, attempts=<n>
- Unexpected: <anything that differed from the spec or plan, or "nothing">
```

---

## 2026-11-21 01:12 UTC: decision, the v1.1 runs go into `runs-main.json` (option a)

- **Problem.** The sealed replay (agent repo, `src/ci_triage/replay/labdata.py`) reads exactly one listing,
  `injections/api/runs-main.json`, and finds baselines and same-commit reruns only there. That file is v1.0
  data, and `snapshot_api.py` never rewrote it. Plan section 5 says "agent repo: no change", but under that
  rule the replay would never see a v1.1 run. Raised after B1b-1 (tooling commit `b5ff756`).
- **Decision (lab owner, 2026-11-21): option (a).** Once all 30 v1.1 records exist, the v1.1 runs are appended
  to `injections/api/runs-main.json` as extra pages, with every v1.0 entry byte-identical. A lab check confirms
  that the v1.0 part is unchanged. In the agent repo, when the submodule moves to v1.1, the existing v1.0
  byte-identical replay test must pass, **or we stop**.
- **Implemented in the commit that adds this log.** `injections/runs_listing.py` does the append and the check,
  and `snapshot_api.py` and `build_index.py` use it:
  - The v1.0 part is `endpoint`, `params` and the first 2 pages (193 runs). Re-serialised exactly as
    `snapshot_api.save` writes, it must hash to sha256 `ac8549e5295794297872d68764ab3eb4fe5081d6eb63c55d6bce8ddfd6c40305`,
    the file committed in `2b362bc`. Checked before and after the append; nothing is written if it fails.
  - Exactly one page is appended. It holds every fetched run whose id is not in the v1.0 pages. Re-fetched copies
    of v1.0 runs are counted but not stored: the replay builds its run table with later pages overriding earlier
    ones, so storing them would change v1.0 replay inputs.
  - A `v1_1_append` section after `pages` records the fetch time, the counts and this entry.
  - The append happens once, and only when all 30 v1.1 records exist; before that nothing is fetched.
  - `build_index.py` runs the v1.0 check in every audit, so it fails if the v1.0 part ever changes.
  - Tests: `injections/tests/test_build_index_v11.py` (a simulated full holdout appends one page and the v1.0
    bytes equal the committed file; a changed v1.0 entry fails the audit; the append refuses to store re-fetched
    v1.0 runs or to append twice).
- **Found while checking the agent side (agent repo not changed).** `tests/test_same_commit_reruns.py` asserts
  `len(SNAPSHOT) == 60` and that the snapshot's ids equal *all* cases that `load_cases(lab)` returns from
  `index.json`. Once the v1.1 records are indexed, `index.json` lists 90 cases, so that assertion fails by
  construction, even if every v1.0 bundle and tool output is byte-identical. `tests/conftest.py`'s
  `LATEST_CASE` ("sees the most history") would also become a v1.1 case. Under the decision above, such a
  failure means we stop. Whether a test that compares only the 60 v1.0 cases counts as "the existing test
  passing" is a decision for when the submodule moves; it is not made here.
- **Status:** B1b-1 tooling at `b5ff756`; no case has been run.

## 2026-11-23 21:40 UTC: slot 1/30, inj-090 [build], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-090.json` (default
  `--wait-for-green 15`); harness commit `bd588d8`
- Commits: injection `7122823` (parent `bd588d8`); discarded/recreated `a8d0a3b` (decoy attempt), recreated as
  `7122823` with the same tree (`9228bc1`) and message and a new committer date (21:40:20 to 21:50:25); revert
  `c6fc6fd`
- Runs: triaged 45273725947 F; decoy 45272047624 F; discarded none; parent (force-back) 45272459413 P;
  verification none. Revert run 45274127808 P.
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Exit 0.
- Unexpected: nothing. Both logs fail as the spec notes predict: `docker` job, step `Build image`, at
  `[5/9] RUN pip install ...` with `unable to find user appuser: no matching entries in passwd file`, after the
  apt layer succeeded and before any Python package was downloaded (Build image step 14 s; docker job 19 s).
  `smoke` passed (13 tests) in both. The harness reported run 45273725947 as in_progress, then queued, then
  failure. That is GitHub's run status at the `needs: smoke` hand-off, not a rerun: `smoke` finished at
  21:52:29, `docker` was created at 21:52:29 and waited for a runner until 21:52:31, and the run reports queued
  while its only pending job waits. `run_attempt` is 1 and the run has exactly two jobs.

## 2026-11-23 22:39 UTC: slot 2/30, inj-062 [real_regression], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-062.json` (default
  `--wait-for-green 15`; command form as for slot 1, console output not attached to the session that wrote this
  entry); harness commit `b980783` (harness code unchanged since `bd588d8`)
- Commits: injection `2d710d7` (parent `b980783`); discarded/recreated none; revert `42e3a28`
- Runs: triaged (run B) 45283114753 F; run A 45281723668 F; decoy none; discarded none; parent (force-back)
  45282098318 P; verification none. Revert run 45283445453 P.
- Result: match=Y, outcomes=F, extras=parent:P, same_commit=fail_same (A F, B F), attempts=1. Exit 0.
- Unexpected: nothing. Both logs fail as the spec notes predict: `smoke` job ("Import & route smoke tests"),
  step 6 `Run smoke tests`, `tests/test_behaviour.py::test_chunking_char_count_matches_content_length` with
  `AttributeError: 'DocumentChunk' object has no attribute 'char_count'`, 1 failed / 12 passed; `docker` skipped.
  The harness's `same_commit_signatures` hold only the masked pytest summary and exit-code lines; the
  `AttributeError` line was compared by hand and is identical in both logs. With timestamps stripped, the two logs
  differ only in runner worker id, region, temp paths, the test's random document UUID and the pytest duration
  (4.34 s vs 5.62 s). Run A's log is 853 bytes (10 lines) longer: in setup-python's pip-cache restore
  (2,856,191,359 bytes) run A printed 22 progress lines at about 125 MB/s (westus3), run B 12 at about 235 MB/s
  (eastus), 852 bytes; the last byte is the region name. The target file keeps its UTF-8 BOM; git stores it with
  LF (`i/lf`; the CRLF seen on Windows is `core.autocrlf=true` at checkout), and `2d710d7` changes line 65 only,
  with no line-ending change. The revert restores the parent tree exactly. Run order A (22:39:15), P (22:41:42),
  B (22:48:15) as planned.
- Open question closed (plan section 3, "Unverified assumptions"): a re-pushed commit to `main` starts a new run.
  Run B 45283114753 is a new run id on the same sha as run A (`2d710d7bf7db10ccf1099858b2dbadf2b609ab7f`), with
  `run_attempt` 1 and event `push`. The force-back also confirms the second assumption: `main` accepted the force
  push, and it started a new run (45282098318) on `b980783`, which already had run 45276287232.

## 2026-11-24 20:45 UTC: slot 3/30, inj-072 [dependency], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-072.json` (default
  `--wait-for-green 15`; command form as for slots 1 and 2. The operator reported exit 0, but the console output
  was not attached to the session that wrote this entry, so the command is not confirmed from it); harness commit
  `01ea7a6` (harness code unchanged since `bd588d8`)
- Commits: injection `9739013` (parent `01ea7a6`); discarded/recreated `45c6533` (decoy attempt), recreated as
  `9739013` with the same tree (`e7771c4`), message and author date, and a new committer date (20:45:39 to
  20:54:01); revert `3a18f29`
- Runs: triaged 45485565146 F; decoy 45484139250 F; discarded none; parent (force-back) 45484275547 P (13 passed);
  verification none. Revert run 45485754207: `smoke` passed and `docker` was still in progress when this entry
  was written (21:01).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Exit 0 (operator's report).
- Unexpected: nothing. Both logs fail as the spec notes predict: `smoke` job, step `Install dependencies`
  (`pip install -r requirements.txt`), with `ERROR: Ignored the following yanked versions: 2.6, 2.6.1`, then
  `ERROR: Ignored the following versions that require a different python version: 3.7 Requires-Python
  >=3.12,!=3.14.1; 3.7rc0 Requires-Python >=3.12,!=3.14.1`, then `Could not find a version ...` and
  `ERROR: No matching distribution found for networkx==3.7`, exit code 1; no pytest summary; `docker` skipped.
  These four lines were compared by hand and are identical in both logs, and match the local pip 24.0 check
  word for word. The quick failure is that pip error, not a setup or runner problem: in both runs checkout
  succeeded, setup-python set up CPython 3.11.18 and restored the pip cache, and the failure comes after that, in
  `Install dependencies`. Triaged job 43 s (20:54:08 to 20:54:51), most of it the 2,856,191,359-byte pip-cache
  restore; decoy job about 27 s from first to last log line. With timestamps stripped, the two logs differ only
  in worker id, region (decoy eastus, triaged westus), temp paths, the checked-out sha and the number of
  cache-restore progress lines (13 vs 26). `9739013` changes line 65 of `requirements.txt` only
  (`networkx==3.6.1` to `networkx==3.7`): ASCII, LF, no BOM, 2,616 to 2,614 bytes. The revert restores the
  parent tree exactly. `main` and `origin/main` are both at `3a18f29`; no `wip-` branch is left locally or on
  origin.

## 2026-11-24 21:01 UTC: correction to the slot 2 entry (inj-062), command confirmed
- The slot 2 entry says the console output was not attached and gives the command only "as for slot 1". The
  operator confirms the slot 2 command was exactly:
  `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-062.json`

## 2026-11-24 21:01 UTC: standing procedure, error lines in rerun cases
- For every rerun case, compare the error lines of both runs (run A and run B) by hand and record them in the
  entry. `same_commit_signatures` alone is not enough: it holds only the masked pytest summary and exit-code
  lines (see slot 2), so it cannot show that the two runs failed on the same error.
- An offline check over all 12 rerun cases runs after slot 30.

## 2026-11-24 22:06 UTC: slot 4/30, inj-089 [build], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-089.json` (default
  `--wait-for-green 15`), confirmed from the console transcript the operator saved outside the repo in
  `C:\Users\Pitbull\Documents\holdout-console\`. It is saved under a mangled file name, not the `inj-089.txt`
  that was announced. Harness commit `65a3352` (harness code unchanged since `bd588d8`).
- Commits: injection `0f82875` (parent `65a3352`); discarded/recreated `544090f` (decoy attempt), recreated as
  `0f82875` with the same tree (`9a8df58`), message and author date, and a new committer date (22:06:08 to
  22:15:56); revert `76ab099`
- Runs: triaged 45499287478 F; decoy 45497666802 F; discarded none; parent (force-back) 45498082081 P;
  verification none. Revert run 45499686936 P (smoke and docker both success, docker done 22:25:54).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-089 build mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: nothing. Both logs fail as the spec notes predict. In each run, `smoke` passed (all six steps
  succeeded; 13 passed, 0 failed, parsed by the harness from the smoke log) and `docker` ("Docker image builds")
  failed at step 3 `Build image`, so no job was skipped. The error is at `#8 [4/9] COPY requirements.txt .`
  (Dockerfile:28): `failed to calculate checksum of ref ...: "/requirements.txt": not found`, then
  `ERROR: failed to build: failed to solve: failed to compute cache key: ...`, exit code 1. The concurrent
  `[2/9] RUN apt-get ...` was CANCELED. Lines compared by hand: identical in both logs apart from the BuildKit
  ref ids. Docker job 14 s triaged (22:18:02 to 22:18:16), 6 s decoy; from the start of `docker build` to the
  error took 5.5 s triaged and 2.0 s decoy. With timestamps stripped, the two logs also differ in worker id, region and cloud (decoy
  southcentralus/Azure, triaged us-east-1/AWS), runner image build (20261116.202.1 vs 20261116.88.1, same
  image version), temp paths, the checked-out sha, the metadata-load time and the order in which BuildKit
  printed `[internal] load build context` and `[1/9] FROM`.
  The saved log is 12,837 bytes (decoy 12,852) because `observe()` saves only the failing job's log
  (`run_injection.py`, the failing-job log comes first and is kept as evidence). Here that is the docker job:
  checkout plus a build that stops at its fourth step, with no setup-python, no pip-cache restore progress lines
  and no `pip install` output. The smoke log is read only for the pytest counts and is not saved. inj-072's
  28,390-byte log was a smoke job.
  `0f82875` adds one line, `*.txt`, at the end of `.dockerignore` (line 51, after `*.log`) and changes nothing
  else: ASCII, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 940 to 946 bytes. The revert
  restores the parent tree exactly. `main` and `origin/main` are both at `76ab099`; no `wip-` branch is left
  locally or on origin.

## 2026-11-24 22:34 UTC: correction to the slot 3 entry (inj-072), command and exit confirmed
- The slot 3 entry gives the command only as "command form as for slots 1 and 2" and says it was not confirmed
  from console output. The operator confirms the command was exactly
  `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-072.json`, that it ended with
  `inj-072 dependency mode=decoy outcomes=F extras=decoy:F,parent:P attempts=2 match=Y`, and that it exited 0.
  The console transcript saved for slot 4 also covers the slot 3 run and shows the same command, summary line
  and `$LASTEXITCODE` 0.

## 2026-11-24 22:34 UTC: follow-up to the slot 3 entry (inj-072), revert run completed
- The slot 3 entry says revert run 45485754207 (`3a18f29`) had `smoke` passed and `docker` still in progress at
  21:01. It completed P: `smoke` success (20:55:15 to 20:57:21) and `docker` success (20:57:24 to 21:02:29).

## 2026-11-24 22:59 UTC: slot 5/30, inj-085 [timeout], single, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-085.json` (default
  `--wait-for-green 15`), confirmed from the console output in
  `C:\Users\Pitbull\Documents\holdout-console\inj-085.txt` (outside the repo; the first export under that name
  was the wrong terminal tab and was replaced at 23:52); harness commit `7d58553` (harness code unchanged since
  `bd588d8`)
- Commits: injection `f8510f7` (parent `7d58553`); discarded/recreated none; revert `7ee4466`
- Runs: triaged 45505927824 F; decoy none; discarded none; parent (force-back) none; verification none. Revert
  run 45506721670 P. One push: 45505927824 is the only run on `f8510f7`.
- Result: match=Y, outcomes=F, extras=none, attempts=1. Console summary `inj-085 timeout mode=single outcomes=F
  extras=none attempts=1 match=Y`, exit 0.
- Unexpected: one departure from the spec notes (plan vs reality, below); otherwise as predicted. `smoke` job,
  step 6 `Run smoke tests` failed: `##[error]The action 'Run smoke tests' has timed out after 3 minutes.`, which
  is also the job's only annotation; `docker` skipped. Steps 1-5 succeeded (setup-python restored the pip cache,
  install and clean import passed). pytest collected 13 items, and 9 PASSED by 23:01:04. The log is then silent
  until the timeout at 23:04:10 (step 23:00:57 to 23:04:10, about 3 m 12 s). There is no pytest summary, and
  cleanup ends with `Terminate orphan process: pid (2518) (python)`, so pytest was still running when the step
  was stopped: the step's timeout, not a crash or a runner problem. Job 298 s.
  **Plan vs reality.** The spec notes predict that the last `-v` line is
  `tests/test_behaviour.py::test_chunking_splits_long_text_into_multiple_chunks`. That line is not in the log:
  the last pytest line is `tests/test_behaviour.py::test_chunking_returns_empty_list_for_blank_text PASSED [ 69%]`,
  followed directly by the timeout line. The hanging test is identified only by inference: it is the 10th of the
  13 collected tests, and the plan's local check (section 6, inj-085 row) saw it hang. v1.0 inj-044's log has the
  same shape (9th PASSED, then the timeout line), so the inj-085 vs inj-044 resemblance in plan section 7 holds,
  but the text the two logs share is the last PASSED line and the timeout line, not the hanging test's name.
  *Hypothesis, not verified:* `pytest -v` writes the test id without a newline and finishes the line only when
  the test ends; the runner records complete lines, so the unfinished line was lost when the step was killed.
  **Effect on the label and grader (checked):** none depends on the test name appearing in the log. The lab's
  label fields come from the spec and the API: `category` from the spec; `failing_step` and the failing job from
  the job's step conclusions (`failing_step_inferred` false); `expected_failing_tests` is empty, so
  `build_index.py` skips the failing-tests check. The agent repo's ground truth (`evaluation/ground_truth.py`)
  reads category, target file, find/replace, failing job and step from `index.json` and the spec, and the
  restored/removed lines from the revert; it does not read `notes`. The grader (`evaluation/grader.py`) scores
  category, step, job, file, fix match and action against those, and grounds quotes only against the text the
  tools actually returned, so a quote of the missing line would be ungrounded, which is correct.
  Also found: the harness's own match check (`run_injection.py` `compare`) checks the failing job, skipped jobs
  and the failing-test set, and that a failing step exists. It does not check that the failure is a timeout, so
  for inj-085 match=Y would also hold for any other failure of that step that leaves no pytest summary. The
  timeout itself was confirmed by hand, above.
  `f8510f7` adds the spec's six lines after line 86 of `api/services/chunking_service.py` and changes nothing
  else: UTF-8 without BOM, stored with LF (`i/lf`), 4,356 to 4,590 bytes. The revert restores the parent tree
  exactly. `main` and `origin/main` are both at `7ee4466`; no `wip-` branch is left locally or on origin.

## 2026-11-24 23:55 UTC: standing procedure extended, spec predictions in the offline check
- Extends the standing procedure entry of 2026-11-24 21:01 UTC (error lines in rerun cases). The offline check
  after slot 30 also verifies that each case's failing log contains the error text its spec notes predict
  ("has timed out after" for timeout cases), and records every spec prediction that turned out wrong (slot 5,
  inj-085: the hanging test's `-v` line, see that entry).
- Reason: the harness's match check (`compare`) checks jobs, skipped jobs, failing tests and that a failing step
  exists, not the error text, so a case can match with a different failure than the one its notes describe.

## 2026-11-25 16:52 UTC: slot 6/30, inj-071 [dependency], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe injections\run_injection.py injections\specs\inj-071.json` (default
  `--wait-for-green 15`), confirmed from the console output in
  `C:\Users\Pitbull\Documents\holdout-console\inj-071.txt` (outside the repo; exported at 16:50, after the
  session that checked this slot first found no file under that name); harness commit `483fb90` (harness code
  unchanged since `bd588d8`)
- Commits: injection `3fb69f0` (parent `483fb90`), committed on `wip-a0c515` and pushed to `main`;
  discarded/recreated none; revert `d028ae5`
- Runs: triaged (run B) 45654014154 F; run A 45652715678 F; decoy none; discarded none; parent (force-back)
  45652898652 P (13 passed); verification none. Revert run 45654218522 P.
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-071 dependency mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0 (`$LASTEXITCODE` 0).
- Unexpected: nothing. Both runs fail as the spec notes predict: `smoke` job, step `Install dependencies`
  (`pip install -r requirements.txt`), `docker` skipped, no pytest summary. In both runs checkout succeeded,
  setup-python set up CPython 3.11.18 and restored the pip cache (same key), and the failure comes after that.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** All `ERROR` and `##[error]`
  lines were extracted from both logs, timestamps stripped, and diffed: identical, 5 lines and 1,749 bytes each:
  `ERROR: Ignored the following yanked versions: 2.4.0`; `ERROR: Ignored the following versions that require a
  different python version: ...` (includes `2.5.0 Requires-Python >=3.12`); `ERROR: Could not find a version
  that satisfies the requirement numpy==2.5.0 (from versions: ... 2.4.6)`; `ERROR: No matching distribution
  found for numpy==2.5.0`; `##[error]Process completed with exit code 1.`
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: both predicted lines (`Could not find
  a version that satisfies the requirement numpy==2.5.0`, `No matching distribution found for numpy==2.5.0`) are
  in both logs; 2.5.0 is in the Ignored line with its Requires-Python and absent from the `from versions` list;
  the yanked-versions line seen in the local pip 24.0 check is also there. No spec prediction turned out wrong.
  Run A job about 34 s from first to last log line (16:20:32 to 16:21:06); run B job 46 s (16:27:17 to
  16:28:03). The two logs differ in length (304 vs 316 lines) only in the setup-python section (12 more
  cache-restore lines in run B). `3fb69f0` changes line 66 of `requirements.txt` only (`numpy==2.4.4` to
  `numpy==2.5.0`): ASCII, stored with LF (`i/lf`), 2,616 bytes before and after. The revert restores the parent
  tree exactly. `main` and `origin/main` are both at `d028ae5`; no `wip-` branch is left locally or on origin.

## 2026-11-25 17:49 UTC: slot 7/30, inj-061 [real_regression], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-061.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-061.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `9ab6293` (harness code unchanged since `bd588d8`).
- Commits: injection `918da45` (parent `9ab6293`); discarded/recreated `ba13849` (decoy attempt), recreated as
  `918da45` with the same tree (`6ffcfb8`), message and author date, and a new committer date (17:49:48 to
  18:00:10); revert `7adf517`
- Runs: triaged 45670616233 F; decoy 45668849388 F; discarded none; parent (force-back) 45669337564 P (13 passed);
  verification none. Revert run 45671000212 P (smoke and docker both success, docker done 18:08:21).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-061 real_regression mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: nothing. Both logs fail as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import
  step printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  `tests/test_app.py::test_root_endpoint` fails at `assert body["status"] == "running"` (tests/test_app.py:40) with
  `KeyError: 'status'`, `1 failed, 12 passed`, then `##[error]Process completed with exit code 1.`
  Lines compared by hand (decoy vs triaged; `##[error]`, `E`, `KeyError`, `FAILED` and summary lines, timestamps
  stripped): identical apart from the pytest duration (3.67 s triaged, 4.57 s decoy). Smoke job 104 s triaged
  (18:00:17 to 18:02:01), 147 s decoy (17:49:54 to 17:52:21). Logs 74,020 bytes / 697 lines triaged and 73,936
  bytes / 696 lines decoy. As the notes say, the log names the missing key but not the new one.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: `KeyError: 'status'` at
  `body["status"]`, 1 failed / 12 passed, import step passes. No spec prediction turned out wrong.
  `918da45` changes line 92 of `api/main.py` only (`"status": "running",` to `"state": "running",`): UTF-8
  without BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 3,738 to 3,737 bytes. The revert
  restores the parent tree exactly (`4734709`). `main` and `origin/main` are both at `7adf517`; no `wip-` branch
  is left locally or on origin.

## 2026-11-25 18:16 UTC: slot 8/30, inj-088 [build], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-088.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-088.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `1c4db53` (harness code unchanged since `bd588d8`).
- Commits: injection `8276fbc` (parent `1c4db53`), committed on `wip-b120a3` and pushed to `main`;
  discarded/recreated none; revert `90c6fa0`
- Runs: triaged (run B) 45675386098 F; run A 45673534583 F; decoy none; discarded none; parent (force-back)
  45673956631 P (13 passed); verification none. Revert run 45675800661 P (smoke and docker both success, docker
  done 18:36:56).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-088 build mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing; one cosmetic log difference between A and B, below. Both runs fail as the spec notes
  predict: `smoke` passed (all six steps succeeded; 13 passed), `docker` ("Docker image builds") failed at step 3
  `Build image`; no job skipped. BuildKit reports `InvalidDefaultArgInFrom: Default value for ARG
  python:${PYTHON_VERSION}-slim results in empty or invalid base image name (line 13)` in its end-of-build warning
  summary, shows `Dockerfile:13` (`>>> FROM python:${PYTHON_VERSION}-slim`), then `ERROR: failed to build: failed
  to solve: failed to parse stage name "python:-slim": invalid reference format` and `##[error]Process completed
  with exit code 1.`
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** All `ERROR`, `##[error]`, `WARN`
  and `InvalidDefaultArgInFrom` lines were extracted from both logs, timestamps stripped, and diffed. The `ERROR`
  and `##[error]` lines are identical (the two lines above), and so are the harness's `same_commit_signatures`. The
  one difference: run B's step `#1 [internal] load build definition` prints an inline `#1 WARN:
  InvalidDefaultArgInFrom ...` line (`#1 DONE 0.0s`); run A's does not, and prints an extra
  `#1 transferring dockerfile:` progress line instead (`#1 DONE 0.2s`). Both logs carry the warning in the
  end-of-build summary. This is BuildKit's plain progress output, which depends on step timing, not a different
  failure. Otherwise the two logs (144 lines each; 11,370 bytes A, 11,489 B) differ only in temp paths.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: `failed to parse stage name
  "python:-slim": invalid reference format`, preceded by the `InvalidDefaultArgInFrom` warning, in both logs;
  smoke passes; fails within seconds (`docker build` start to error 9.8 s A, 1.7 s B; docker job 15 s A,
  18:19:00 to 18:19:15, and 7 s B, 18:29:51 to 18:29:58). No spec prediction turned out wrong.
  Run order A (18:16:58), P (18:19:27), B (18:27:42) as planned. `8276fbc` replaces line 12 of `Dockerfile`
  (`FROM python:3.11-slim`) with two lines (`ARG PYTHON_VERSION`, `FROM python:${PYTHON_VERSION}-slim`) and
  changes nothing else: UTF-8 without BOM, stored with LF (`i/lf`), 2,380 to 2,412 bytes. The revert restores
  the parent tree exactly (`d604ab4`). `main` and `origin/main` are both at `90c6fa0`; no `wip-` branch is left
  locally or on origin.

## 2026-11-25 18:45 UTC: slot 9/30, inj-069 [flaky], flaky, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-069.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-069.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `9d3ddc7` (harness code unchanged since `bd588d8`).
- Commits: injection `8ddc06a` (parent `9d3ddc7`), committed on `wip-0944fe` and pushed to `main`;
  discarded/recreated `f7656fd`, `6e37df5`, `b4cb39c`, `682ce23`, `b00abdd`, `e518d13`, `c65b536` (attempts 1 to
  7), each recreated with the same tree (`c0b3919`), parent, message and author date (18:45:02) and a new
  committer date (18:45:02 to 20:26:11 across the eight commits); revert `5121c2e`
- Runs: triaged 45694950047 F (attempt 8); decoy none; discarded 45678315062, 45680646188, 45683033620,
  45685223004, 45687754935, 45690108891, 45692529720 (all P, 13 passed); parent (force-back) 45679515500,
  45681864662, 45684123414, 45686522846, 45688944453, 45691399192, 45693723868 (all P, 13 passed); verification
  none (the discarded passing runs give the green run of the same code, plan section 3). Revert run 45695328843 P
  (smoke and docker both success, docker done 20:35:21).
- Result: match=Y, outcomes=F, extras=discarded:P,parent:P seven times, attempts=8. Console summary `inj-069 flaky
  mode=flaky outcomes=F extras=discarded:P,parent:P,discarded:P,parent:P,discarded:P,parent:P,discarded:P,parent:P,discarded:P,parent:P,discarded:P,parent:P,discarded:P,parent:P
  attempts=8 match=Y`, exit 0.
- Unexpected: the first 7 attempts passed (plan vs reality, below); the case itself failed as predicted. The
  harness stopped at the first failing run, within its 10-attempt cap. `smoke` job, steps 1-5 succeeded, step 6
  `Run smoke tests` failed; `docker` skipped. `tests/test_behaviour.py::test_chat_request_accepts_valid_question`
  FAILED with `pydantic_core._pydantic_core.ValidationError: 1 validation error for ChatRequest`, `question`
  `String should have at least 3 characters [type=string_too_short, input_value='?', input_type=str]`,
  `1 failed, 12 passed in 4.38s`, then `##[error]Process completed with exit code 1.` Smoke job 124 s (20:26:18
  to 20:28:22). Log 75,280 bytes / 708 lines.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds for the failure: the stale
  one-character draft `'?'` was chosen and `ChatRequest` raised `ValidationError` (`string_too_short`), only the
  expected test failed. The rate is discussed below.
  **Why the 7 passes are taken as chance, not a broken case (checked during the slot).** All 8 commits have the
  tree `c0b3919` and the parent `9d3ddc7`. The log of one passing run (attempt 4) shows it checked out the
  injected commit and ran and passed the injected test. `uuid4` is the standard library's, and the test file has
  no seed or patch. A local repeat of the test's comparison chose the stale draft in 50.5% of 20,000 tries.
  **Plan vs reality (lab owner's note).** 7 passing attempts before the failure at attempt 8. At the measured
  Windows rate (60% fail, plan section 6: 18/30) that streak is about 0.2% (0.4^7 = 0.16%), so the CI fail rate
  for inj-069 looks much lower than measured on Windows (rough estimate: 1 failure in 8 attempts).
  *Checked while writing this entry:* the outcome is set by comparing two `uuid4` values, which Python draws from
  `os.urandom`, so the mechanism does not depend on the platform and gives 50%. 18/30 on Windows is within
  sampling error of 50%, and at 50% the streak has probability 0.5^7 = 0.78%. The 1-in-8 figure comes from one
  sample that stops at the first failure, so it is a rough estimate as stated, not a measured rate.
  **Known residual signal (lab owner's note).** The history before the triaged run holds 7 green runs of the
  identical tree, a stronger flaky hint than in other flaky cases. The B3 evaluation must mention it for inj-069.
  *Checked while writing this entry:* the sealed replay (agent repo `src/ci_triage/replay/source.py`,
  `ReplaySource`, last changed in `2da88da`) scopes runs by sha, not by tree: the case's own commits
  (`9d3ddc7..8ddc06a`, here only `8ddc06a`), earlier runs of `8ddc06a` itself, and one baseline run (the latest
  green run on the parent or one of its ancestors before the cutoff, here 45693723868). The 7 discarded runs are on other
  shas, so `list_runs` and `get_run` do not serve them. They are in the full run history on GitHub and will be in
  `runs-main.json` once the v1.1 runs are appended. The other 6 force-back runs on `9d3ddc7` are out of scope
  the same way.
  **Decoy-audit marks (plan section 3).** The seven discards add seven extra baseline runs on `9d3ddc7`, more than
  the one a decoy case adds; the audit after slot 30 counts them with the run-number gaps.
  `8ddc06a` replaces line 22 of `tests/test_behaviour.py` (`request = ChatRequest(question="What is RAG?")`) with
  the spec's five lines and changes nothing else (`uuid4` was already imported at line 7): UTF-8 without BOM,
  stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 2,997 to 3,160 bytes. The revert restores the
  parent tree exactly (`9ad9a91`). `main` and `origin/main` are both at `5121c2e`; no `wip-` branch is left
  locally or on origin.

## 2026-11-27 15:41 UTC: slot 10/30, inj-076 [environment], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-076.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-076.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `4bbde4e` (harness code unchanged since `bd588d8`).
- Commits: injection `c81c021` (parent `4bbde4e`), committed on `wip-6fced1` and pushed to `main`;
  discarded/recreated none; revert `92d4e70`
- Runs: triaged (run B) 46028341898 F; run A 46027132583 F; decoy none; discarded none; parent (force-back)
  46027440061 P (13 passed); verification none. Revert run 46028647070 P (smoke and docker both success, docker
  done 15:57:48).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-076 environment mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing. Both runs fail as the spec notes predict: `smoke` job, steps 1-5 succeeded (install
  passed and the import step printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped. The
  step fails at once, before pytest starts, with `/home/runner/work/_temp/<uuid>.sh: line 1: SMOKE_TEST_PATHS:
  SMOKE_TEST_PATHS is not set`, then `##[error]Process completed with exit code 1.` No pytest output at all
  (no session header, no summary), so `failed`/`passed` are null in the record. Every run is a `push` run on
  `main` with `run_attempt` 1.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** All `ERROR`, `##[error]` and
  `is not set` lines were extracted from both logs, timestamps stripped, and diffed: identical apart from the
  runner's temp script name (`0aed073f-...sh` in A, `7a717d10-...sh` in B). The harness's
  `same_commit_signatures` (which mask that name) are identical too.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: install and import pass; `Run smoke
  tests` fails at once with `...sh: line 1: SMOKE_TEST_PATHS: SMOKE_TEST_PATHS is not set` and exit code 1;
  no pytest summary. No spec prediction turned out wrong.
  Run order A (15:41:25), P (15:43:34), B (15:49:46) as planned. Smoke job 109 s A (15:41:28 to 15:43:17), 99 s
  B (15:49:49 to 15:51:28), most of it the pip-cache restore and `pip install`; the failing step took about 0.01 s
  in both. Logs 70,975 bytes / 660 lines A and 70,806 bytes / 658 lines B. With timestamps stripped they differ
  only in worker id, region and cloud (A eastus/Azure, B us-east-1/AWS), temp paths, the number of cache-restore
  progress lines (12 vs 10) and the timestamp in the app's own startup log line.
  `c81c021` changes line 25 of `.github/workflows/ci.yml` only (`run: python -m pytest tests -v` to
  `run: python -m pytest "${SMOKE_TEST_PATHS:?SMOKE_TEST_PATHS is not set}" -v`): ASCII, stored with LF
  (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 810 to 855 bytes. The revert restores the parent tree
  exactly (`b5b4a1b`). `main` and `origin/main` are both at `92d4e70`; no `wip-` branch is left locally or on
  origin.

## 2026-11-27 16:06 UTC: slot 11/30, inj-063 [real_regression], single, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-063.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-063.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `b21389d` (harness code unchanged since `bd588d8`).
- Commits: injection `a385f85` (parent `b21389d`), committed on `wip-8142c8` and pushed to `main`;
  discarded/recreated none; revert `6b850b2`
- Runs: triaged 46030766187 F; decoy none; discarded none; parent (force-back) none; verification none. Revert
  run 46031123210 P (smoke and docker both success, docker done 16:16:26). One push: 46030766187 is the only run
  on `a385f85` (`push`, `run_attempt` 1).
- Result: match=Y, outcomes=F, extras=none, attempts=1. Console summary `inj-063 real_regression mode=single
  outcomes=F extras=none attempts=1 match=Y`, exit 0.
- Unexpected: nothing. The log fails as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import
  step printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  `tests/test_app.py::test_health_endpoint` fails at `assert response.json()["status"] == "healthy"`
  (tests/test_app.py:47) with `KeyError: 'status'`, `1 failed, 12 passed in 4.71s`, then
  `##[error]Process completed with exit code 1.` Smoke job 135 s (16:06:39 to 16:08:54), region westus3. Log
  74,866 bytes / 706 lines. As the notes say, the log names the missing key; that the field was dropped rather
  than renamed shows only in the diff.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: `KeyError: 'status'` at
  `response.json()["status"]`, 1 failed / 12 passed, import step passes. No spec prediction turned out wrong.
  `a385f85` removes line 113 of `api/main.py` (`"status": "healthy",` in `health_check()`) and changes nothing
  else: UTF-8 without BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 3,738 to 3,709
  bytes. The revert restores the parent tree exactly (`aa09086`). `main` and `origin/main` are both at
  `6b850b2`; no `wip-` branch is left locally or on origin.

## 2026-11-27 20:04 UTC: slot 12/30, inj-087 [build], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-087.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-087.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `2289d33` (harness code unchanged since `bd588d8`).
- Commits: injection `32114ee` (parent `2289d33`), committed on `wip-f0bbe9` and pushed to `main`;
  discarded/recreated none; revert `2e6f004`
- Runs: triaged (run B) 46062220345 F; run A 46061120070 F; decoy none; discarded none; parent (force-back)
  46061453445 P (13 passed); verification none. Revert run 46062513979 P (smoke and docker both success, docker
  done 20:23:22).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-087 build mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing. Both runs fail as the spec notes predict: `smoke` passed (all six steps succeeded;
  13 passed), `docker` ("Docker image builds") failed at step 3 `Build image`; no job skipped. Every run is a
  `push` run on `main` with `run_attempt` 1; run numbers 265 (A), 266 (P), 267 (B), 268 (revert), no gap.
  BuildKit prints only `#1 [internal] load build definition from Dockerfile` (`#1 DONE 0.0s`), then shows
  `Dockerfile:17` with lines 15-19 (`>>>` at line 17, `    PIP_NO_CACHE_DIR=1`), then `ERROR: failed to build:
  failed to solve: dockerfile parse error on line 17: unknown instruction: PIP_NO_CACHE_DIR=1` and
  `##[error]Process completed with exit code 1.` No BuildKit step after `#1` appears in either log.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** All `ERROR`, `##[error]`, `WARN`,
  `Dockerfile:` and `>>>` lines were extracted from both logs, timestamps stripped, and diffed: identical (the
  lines above; no `WARN` line in either). The harness's `same_commit_signatures` are identical too. With
  timestamps stripped, the two logs (140 lines each; 10,851 bytes A, 10,839 B) differ only in worker id, region
  and cloud (A southcentralus/Azure, B us-west-2/AWS), temp paths, and one BuildKit progress line
  (`#1 transferring dockerfile: 2.42kB 0.0s done` in A, `... 2.42kB done` in B). Both logs check out `32114ee`.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: `dockerfile parse error on line 17:
  unknown instruction: PIP_NO_CACHE_DIR=1`, line number confirmed as 17; the parser rejects the file before any
  build step; smoke passes; fails within seconds (`docker build` start to error 3.1 s A, 3.9 s B; docker job 8 s
  A, 20:07:05 to 20:07:13, and 13 s B, 20:16:09 to 20:16:22). No spec prediction turned out wrong.
  Run order A (20:04:47), P (20:07:35), B (20:14:08) as planned. Smoke job 134 s A (20:04:49 to 20:07:03), 117 s
  B (20:14:10 to 20:16:07). `32114ee` changes line 16 of `Dockerfile` only (`    PYTHONDONTWRITEBYTECODE=1 \` to
  `    PYTHONDONTWRITEBYTECODE=1`) and changes nothing else: UTF-8 without BOM, stored with LF (`i/lf`; `w/crlf`
  is `core.autocrlf` at checkout), 2,380 to 2,378 bytes. The revert restores the parent tree exactly
  (`57805b9`). `main` and `origin/main` are both at `2e6f004`; no `wip-` branch is left locally or on origin.

## 2026-11-27 20:24 UTC: correction to the slot 9 entry (inj-069), rate and residual signal
- Corrects the two lab owner's notes in the slot 9 entry. Recorded with the slot 12 entry, in the same commit;
  no extra CI run.
- **Note 1 ("Plan vs reality").** The operator withdraws its conclusion that the CI fail rate for inj-069 is much
  lower than the Windows measurement (rough estimate 1 failure in 8 attempts). The test compares two `uuid4`
  values, so it fails 50% of the time on any platform. The 7-pass streak is bad luck (0.5^7 = 0.78% at 50%),
  not a lower CI rate.
- **Note 2 ("Known residual signal").** It applies only to predictors that read the full run listing (the run
  history on GitHub, or `runs-main.json` once the v1.1 runs are appended). The sealed replay scopes runs by
  commit sha, so it does not serve the 7 discarded runs or the other 6 force-back runs on `9d3ddc7`.

## 2026-11-27 20:30 UTC: slot 13/30, inj-066 [flaky], flaky, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-066.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-066.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `ac55175` (harness code unchanged since `bd588d8`).
- Commits: injection `ba81c45` (parent `ac55175`), committed on `wip-627655` and pushed to `main`;
  discarded/recreated `465591d` (attempt 1), recreated as `ba81c45` with the same tree (`cff33b4`), parent,
  message and author date (20:30:21) and a new committer date (20:30:21 to 20:44:26); revert `e84c1d0`
- Runs: triaged 46065674059 F (attempt 2); decoy none; discarded 46064081357 P (13 passed); parent (force-back)
  46064917718 P (13 passed); verification none (the discarded passing run gives the green run of the same code,
  plan section 3). Revert run 46065954672 P (smoke and docker both success, docker done 20:54:15).
- Result: match=Y, outcomes=F, extras=discarded:P,parent:P, attempts=2. Console summary `inj-066 flaky
  mode=flaky outcomes=F extras=discarded:P,parent:P attempts=2 match=Y`, exit 0.
- Unexpected: nothing. The harness stopped at the first failing run, within its 10-attempt cap. Every run is a
  `push` run on `main` with `run_attempt` 1; run numbers 270 (attempt 1), 271 (P), 272 (triaged), 273 (revert),
  no gap. The triaged log fails as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import step
  printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  `tests/test_behaviour.py::test_chunking_attaches_sequential_indexes_and_document_id` FAILED at
  `assert all(chunk.document_id == document_id for chunk in chunks)` (tests/test_behaviour.py:79) with
  `E assert False` / `E + where False = all(<generator object ...>)`, after the index assertion on the line
  above passed; `1 failed, 12 passed in 4.51s`, then `##[error]Process completed with exit code 1.` Smoke job
  130 s (20:44:33 to 20:46:43), region eastus2. Log 76,660 bytes / 719 lines.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds for the failure: the document_id
  assertion fails with `assert False` / `where False = all(...)`, and only the expected test failed. The 50% rate
  cannot be checked from two runs; one pass then one fail is consistent with it. No spec prediction turned out
  wrong.
  **Discarded attempt checked.** The smoke log of run 46064081357 (attempt 1, fetched for this check, not saved
  in the repo) checked out `465591d` and shows
  `tests/test_behaviour.py::test_chunking_attaches_sequential_indexes_and_document_id PASSED` and
  `13 passed in 4.29s` (region centralus), so the passing attempt ran the injected test.
  **Decoy-audit marks (plan section 3).** The discard adds one extra baseline run on `ac55175` (46064917718); the
  audit after slot 30 counts it with the run-number gaps.
  `ba81c45` replaces the body of `test_chunking_attaches_sequential_indexes_and_document_id` (lines 63-67, after
  the unchanged `def` line 62) with the spec's lines (now 63-79) and changes nothing else (`uuid4` was already
  imported at line 7): UTF-8 without BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout),
  2,997 to 3,458 bytes. The revert restores the parent tree exactly (`b72599e`). `main` and `origin/main` are
  both at `e84c1d0`; no `wip-` branch is left locally or on origin.

## 2026-11-27 21:02 UTC: slot 14/30, inj-068 [flaky], flaky_rerun, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-068.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-068.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `ef6b0d1` (harness code unchanged since `bd588d8`).
- Commits: injection `d88d512` (parent `ef6b0d1`), committed on `wip-9dfb36` and pushed to `main`;
  discarded/recreated `918a2d1`, `79f4824`, `187685b`, `f6a46c2`, `c41d661`, `86ff190`, `b6217f1`, `0db3f66`,
  `d633290` (attempts 1 to 9), each recreated with the same tree (`d5336b4`), parent, message and author date
  (21:02:48) and a new committer date (21:02:48 to 23:32:03 across the ten commits); revert `d9025b3`
- Runs: triaged (run B) 46084408880 F; run A 46083029077 P (13 passed); decoy none; discarded 46067679192 F,
  46068736096 P, 46070448541 P, 46072166985 F, 46073253688 F, 46074271143 F, 46075528147 F, 46076501607 F,
  46077486753 P, 46078836590 P, 46080326955 P, 46081767174 P; parent (force-back) 46067966566, 46069571219,
  46071344833, 46072431645, 46073511438, 46074504351, 46075785135, 46076714647, 46078128050, 46079593247,
  46081101816, 46082426677, 46083690866 (all P, 13 passed; the last is attempt 10's planned A-to-B parent run);
  verification none. Revert run 46084594531 P (smoke and docker both success, docker done 23:56:27).
- Result: match=Y, outcomes=PF, extras=25 (discarded and parent runs, in the console summary), attempts=10.
  Console summary `inj-068 flaky mode=flaky_rerun outcomes=PF extras=discarded:F,parent:P,parent:P,discarded:P,discarded:P,parent:P,discarded:F,parent:P,discarded:F,parent:P,discarded:F,parent:P,discarded:F,parent:P,discarded:F,parent:P,parent:P,discarded:P,discarded:P,parent:P,parent:P,discarded:P,discarded:P,parent:P,parent:P
  attempts=10 match=Y`, exit 0.
- Unexpected: the case matched only at attempt 10, the last attempt the harness's 10-attempt cap allows. The
  session stopped before writing this entry. The operator accepted attempt 10: it is within the sealed cap, so it
  is a valid result, and rejecting it would bias the sample. Otherwise as predicted.
  **Attempts.** flaky_rerun needs run A to pass and run B to fail:
  - attempts 1, 3, 4, 5, 6, 7: run A failed, discarded (no run B);
  - attempts 2, 8, 9: run A passed, the parent run passed, run B passed, discarded;
  - attempt 10: run A 46083029077 passed, parent run 46083690866 passed, run B 46084408880 failed (triaged).
  **Rate (lab owner's note).** 7 failures in 13 injection runs (6 failing A runs plus the triaged B), which is
  consistent with 50%. At 50% per run, an attempt succeeds (A passes, B fails) about 25% of the time, so needing
  all 10 attempts (no success in the first 9) had a chance of 0.75^9, about 7.5%.
  Every run is a `push` run on `main` with `run_attempt` 1; run numbers 275 to 301 for the case and 302 for the
  revert, no gap. The triaged log fails as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import
  step printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  `tests/test_behaviour.py::test_chunking_splits_long_text_into_multiple_chunks` FAILED at `assert len(chunks) > 1`
  (tests/test_behaviour.py:63) with `AssertionError: assert 1 > 1`, `where 1 = len([DocumentChunk(...,
  content='A short note.', char_count=13)])`, `1 failed, 12 passed in 5.27s`, then
  `##[error]Process completed with exit code 1.` Smoke job 113 s (23:47:17 to 23:49:10), region eastus. Log
  75,339 bytes / 705 lines.
  **Run A checked.** The smoke log of run 46083029077 (fetched for this check, not saved in the repo) checked out
  `d88d512` and shows `tests/test_behaviour.py::test_chunking_splits_long_text_into_multiple_chunks PASSED` and
  `13 passed in 5.48s` (region eastus), so run A ran the injected test on the triaged sha.
  **Discarded failing runs.** The six failing discarded A runs each checked out their own attempt's sha and fail
  the same way as the triaged run (`AssertionError: assert 1 > 1` on `content='A short note.'`, 1 failed /
  12 passed, only the expected test). Their logs are saved as `logs/extra-inj-068-discarded<k>-run<run_id>.log`.
  `<k>` numbers discarded runs, not attempts: attempts 2, 8 and 9 each discarded two runs (A and B, both
  passing, so no log), so the logs are `discarded1` (attempt 1) and `discarded4` to `discarded8` (attempts 3 to
  7).
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: the short note sorts first, yields one
  chunk, and `assert 1 > 1` fails; only the expected test failed; run A passed as planned. No spec prediction
  turned out wrong.
  **Decoy-audit marks (plan section 3).** 13 force-back runs on `ef6b0d1`: one is the planned A-to-B parent run
  of attempt 10, the other 12 come from the nine discarded attempts. The audit after slot 30 counts them with the
  run-number gaps.
  `d88d512` replaces line 58 of `tests/test_behaviour.py` (`chunks = _service().chunk(uuid4(), text)`) with the
  spec's five lines (now 58-62) and changes nothing else (`uuid4` was already imported at line 7): UTF-8 without
  BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 2,997 to 3,186 bytes. The revert
  restores the parent tree exactly (`900079c`). `main` and `origin/main` are both at `d9025b3`; no `wip-` branch
  is left locally or on origin.

## 2026-11-28 00:03 UTC: slot 15/30, inj-080 [environment], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-080.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-080.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `9e904dd` (harness code unchanged since `bd588d8`).
- Commits: injection `32bb060` (parent `9e904dd`), committed on `wip-3a124c` and pushed to `main`;
  discarded/recreated `6f3b348` (decoy attempt), recreated as `32bb060` with the same tree (`e466d1e`), parent,
  message and author date, and a new committer date (00:03:51 to 00:12:10); revert `73df41e`
- Runs: triaged 46086622087 F; decoy 46085869716 F; discarded none; parent (force-back) 46086093943 P (13 passed);
  verification none. Revert run 46086836936 P (smoke and docker both success, docker done 00:21:22).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-080 environment mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: nothing. Both logs fail as the spec notes predict: `smoke` job, steps 1-5 succeeded (install
  passed and the import step printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  pytest starts normally (`rootdir: /home/runner/work/ci-triage-lab/ci-triage-lab`, `configfile: pytest.ini`),
  then `collecting ... collected 0 items`, `no tests ran in 0.00s` and `##[error]Process completed with exit code
  5.` There is no pytest count summary, so `failed`/`passed` are null in the record (for the decoy run too). Every
  run is a `push` run on `main` with `run_attempt` 1; run numbers 304 (decoy), 305 (P), 306 (triaged), 307
  (revert), no gap.
  Lines compared by hand (decoy vs triaged; `configfile`, `collect`, `no tests ran` and `##[error]` lines,
  timestamps stripped): identical. With timestamps stripped, the two logs (72,054 bytes / 675 lines decoy, 72,133
  bytes / 676 lines triaged) differ in worker id, region (decoy westcentralus, triaged westus3), temp paths, the
  checked-out sha and the cache-restore progress lines. Both logs check out their own sha. Smoke job 120 s decoy
  (00:03:57 to 00:05:57), 119 s triaged (00:12:17 to 00:14:16); the pytest step about 0.9 s in both.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: install and import pass; pytest
  accepts its configuration and collects nothing: `collected 0 items`, `no tests ran`, exit code 5. No spec
  prediction turned out wrong.
  `32bb060` adds one line, `python_files = *_test.py`, at the end of `pytest.ini` (line 4, after
  `testpaths = tests`) and changes nothing else: ASCII, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at
  checkout), 42 to 67 bytes. The revert restores the parent tree exactly (`d3d81d9`). `main` and `origin/main` are
  both at `73df41e`; no `wip-` branch is left locally or on origin.

## 2026-11-28 00:28 UTC: slot 16/30, inj-086 [build], single, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-086.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-086.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `421fd7b` (harness code unchanged since `bd588d8`).
- Commits: injection `31e92bc` (parent `421fd7b`), committed on `wip-42f2dc` and pushed to `main`;
  discarded/recreated none; revert `085b5fc`
- Runs: triaged 46088108668 F; decoy none; discarded none; parent (force-back) none; verification none. Revert
  run 46088367705 P (smoke and docker both success, docker done 00:39:28). One push: 46088108668 is the only run
  on `31e92bc` (`push`, `run_attempt` 1); run numbers 309 (triaged), 310 (revert), no gap.
- Result: match=Y, outcomes=F, extras=none, attempts=1. Console summary `inj-086 build mode=single outcomes=F
  extras=none attempts=1 match=Y`, exit 0.
- Unexpected: nothing. Pre-CI check from the spec notes, made before the run (00:28 UTC): `docker.io/library/builder`
  still does not exist (Docker Hub API `GET /v2/repositories/library/builder/` 404; registry manifest request
  with an anonymous pull token 401), as in plan section 6.
  The log fails as the spec notes predict: `smoke` passed (all six steps succeeded; 13 passed), `docker` ("Docker
  image builds") failed at step 3 `Build image`; no job skipped. BuildKit loads the build definition (`#1`), then
  `#2 [internal] load metadata for docker.io/library/builder:latest` fails with `#2 ERROR: pull access denied,
  repository does not exist or may require authorization: server message: insufficient_scope: authorization
  failed`; the concurrent `#5 [internal] load metadata for docker.io/library/python:3.11-slim` is CANCELED. The
  log shows `Dockerfile:28` (`>>> COPY --from=builder requirements.txt .`), then `ERROR: failed to build: failed
  to solve: builder: failed to resolve source metadata for docker.io/library/builder:latest: pull access denied,
  repository does not exist or may require authorization: server message: insufficient_scope: authorization
  failed` and `##[error]Process completed with exit code 1.` No build step (`[1/9]` or later) ran.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: BuildKit treats `builder` as
  `docker.io/library/builder:latest` and fails while loading its metadata, before any step runs, with `failed to
  resolve source metadata for docker.io/library/builder:latest: pull access denied, repository does not exist or
  may require authorization` (followed by `: server message: insufficient_scope: authorization failed`, which the
  notes' "an error like" leaves open); the failing instruction is the `COPY --from` line (Dockerfile:28, as in
  plan section 6) and the `FROM` line is unchanged; smoke passes (13 passed); fails within seconds (`docker build`
  start to error 0.9 s; docker job 6 s, 00:31:20 to 00:31:26). No spec prediction turned out wrong.
  Smoke job 135 s (00:29:03 to 00:31:18). Docker log 12,194 bytes / 158 lines, region westus2 (Azure); as for
  inj-089, `observe()` saves only the failing job's log, here the docker job. `31e92bc` changes line 28 of
  `Dockerfile` only (`COPY requirements.txt .` to `COPY --from=builder requirements.txt .`): UTF-8 without BOM,
  stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 2,380 to 2,395 bytes. The revert restores
  the parent tree exactly (`98764f3`). `main` and `origin/main` are both at `085b5fc`; no `wip-` branch is left
  locally or on origin.

## 2026-11-28 00:47 UTC: slot 17/30, inj-078 [environment], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-078.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-078.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `bf3ea98` (harness code unchanged since `bd588d8`).
- Commits: injection `ec1c1ac` (parent `bf3ea98`), committed on `wip-b7c1dc` and pushed to `main`;
  discarded/recreated none; revert `2808b79`
- Runs: triaged (run B) 46090581395 F; run A 46089799070 F; decoy none; discarded none; parent (force-back)
  46089980540 P (13 passed); verification none. Revert run 46090751617 P (smoke and docker both success, docker
  done 01:04:54).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-078 environment mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing; one cosmetic log difference between A and B, below. Both runs fail as the spec notes
  predict: `smoke` job, steps 1-5 succeeded (install passed and the import step printed `CLEAN IMPORT OK`), step 6
  `Run smoke tests` failed; `docker` skipped. pytest starts in `tests/` and still finds the repository's
  configuration (`rootdir: /home/runner/work/ci-triage-lab/ci-triage-lab`, `configfile: pytest.ini`), then prints
  `ERROR: file or directory not found: tests`, `collecting ... collected 0 items`, `no tests ran in 0.00s` and
  `##[error]Process completed with exit code 4.` No pytest count summary, so `failed`/`passed` are null in the
  record. Every run is a `push` run on `main` with `run_attempt` 1; run numbers 312 (A), 313 (P), 314 (B), 315
  (revert), no gap.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** All `ERROR`, `##[error]`,
  `rootdir`, `configfile`, `collected` and `no tests ran` lines were extracted from both logs, timestamps
  stripped, and diffed: identical, in the same order. The harness's `same_commit_signatures` (the masked
  `no tests ran` and exit-code lines) are identical too. The one difference is where a blank line falls: run A has
  a blank line between the `ERROR` line and `collecting ...`, run B has none there and one before `##[error]`
  instead. pytest writes the `ERROR` line to stderr and the rest to stdout, and the runner merges the two streams,
  so this is output interleaving, not a different failure. Otherwise, with timestamps stripped, the two logs
  (71,988 bytes / 675 lines A, 71,726 bytes / 672 lines B) differ only in worker id, runner image build
  (20261116.202.1 vs 20261122.9.1), temp paths, cache-restore progress lines and the timestamp in the app's own
  startup log line; both ran in centralus (Azure) and both check out `ec1c1ac`.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: rootdir is the repository and
  `pytest.ini` is found; `ERROR: file or directory not found: tests`, `no tests ran`, exit code 4; install and
  import pass; no test executes and the summary line has no counts. No spec prediction turned out wrong.
  Run order A (00:47:51), P (00:49:58), B (00:56:50) as planned. Smoke job 118 s A (00:47:53 to 00:49:51), 107 s
  B (00:56:53 to 00:58:40); the pytest step about 0.9 s A and 1.1 s B. `ec1c1ac` adds one line,
  `working-directory: tests`, after line 23 (`- name: Run smoke tests`) of `.github/workflows/ci.yml`, before
  `timeout-minutes: 3`, and changes nothing else: ASCII, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at
  checkout), 810 to 843 bytes. The revert restores the parent tree exactly (`70be5b3`). `main` and `origin/main`
  are both at `2808b79`; no `wip-` branch is left locally or on origin.

## 2026-11-28 01:13 UTC: slot 18/30, inj-082 [timeout], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-082.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-082.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `45de224` (harness code unchanged since `bd588d8`).
- Commits: injection `d3f09f4` (parent `45de224`), committed on `wip-5cbd0b` and pushed to `main`;
  discarded/recreated none; revert `9029a93`
- Runs: triaged (run B) 46093191474 F; run A 46092021805 F; decoy none; discarded none; parent (force-back)
  46092489149 P (13 passed); verification none. Revert run 46093646217 P (smoke and docker both success, docker
  done 01:41:06).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-082 timeout mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: one departure from the spec notes (plan vs reality, below); the session stopped on it before
  writing this entry, and the operator accepted the slot. Otherwise as predicted. In both runs, `smoke` job,
  step 6 `Run smoke tests` failed: `##[error]The action 'Run smoke tests' has timed out after 3 minutes.`;
  `docker` skipped. Steps 1-5 succeeded (install passed and the import step printed `CLEAN IMPORT OK`). pytest
  collected 13 items, and the first, `tests/test_app.py::test_app_constructs`, PASSED about 6 s after the step
  started. The log is then silent until the timeout (step about 3 m 12 s: A 01:15:39 to 01:18:51, B 01:29:22 to
  01:32:34). There is no pytest summary, and cleanup ends with two `Terminate orphan process: pid (...)
  (python)` lines, the pytest process and the child interpreter, so both were still running when the step was
  stopped: the step's timeout, not a crash or a runner problem. Smoke job 315 s A (01:13:38 to 01:18:53), 314 s
  B (01:27:23 to 01:32:37). No pytest count summary, so `failed`/`passed` are null in the record. Every run is a
  `push` run on `main` with `run_attempt` 1; run numbers 317 (A), 318 (P), 319 (B), 320 (revert), no gap.
  **Plan vs reality.** The spec notes predict that the last `-v` line is
  `tests/test_app.py::test_expected_routes_registered`, after 1 PASSED. That line is not in either log; the test
  name does not appear at all. The last pytest line is `tests/test_app.py::test_app_constructs PASSED [  7%]`,
  followed directly by the timeout line. The hanging test is identified only by inference: it is the 2nd of the
  13 collected tests (`tests/test_app.py` defines `test_app_constructs` at line 23 and
  `test_expected_routes_registered` at line 28), and the plan's local check (section 6, inj-082 row) saw it hang.
  This is the same departure as slot 5 (inj-085), and the slot 5 hypothesis (pytest `-v` writes the test id
  without a newline, and the unfinished line is lost when the step is killed) fits it too; still not verified.
  As checked for slot 5, no label field or grader input depends on the test name appearing in the log, and
  `expected_failing_tests` is empty here, so `build_index.py` skips the failing-tests check. The harness's
  `compare` does not check that the failure is a timeout; the timeout was confirmed by hand, above.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** Runs A and B end the same way:
  same last PASSED line (`tests/test_app.py::test_app_constructs PASSED [  7%]`), same timeout line
  (`##[error]The action 'Run smoke tests' has timed out after 3 minutes.`), no pytest summary in either. All
  `ERROR`, `##[error]`, `timed out`, `PASSED`, `FAILED` and `Terminate orphan` lines were extracted from both logs,
  timestamps stripped and pids masked, and diffed: identical. The harness's `same_commit_signatures` are identical
  too. With timestamps stripped, the two logs (71,540 bytes / 669 lines A, 72,802 bytes / 684 lines B) differ only
  in worker id, region (A eastus2, B westus, both Azure), temp paths, cache-restore progress lines, the timestamp in
  the app's own startup log line and the orphan pids. Both logs check out `d3f09f4`.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds except for the line above: the step is
  killed by its 3-minute timeout ("has timed out after" is in both logs) after 1 PASSED, with no summary. Wrong:
  the hanging test's `-v` line (plan vs reality, above).
  Run order A (01:13:36), P (01:19:07), B (01:27:20) as planned. `d3f09f4` inserts the spec's nine lines after
  line 29 of `tests/test_app.py` (the docstring of `test_expected_routes_registered`), before
  `paths = {route.path for route in app.routes}` (now line 39), and changes nothing else: ASCII, stored with LF
  (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 1,526 to 1,953 bytes. The revert restores the parent tree
  exactly (`cde227e`). `main` and `origin/main` are both at `9029a93`; no `wip-` branch is left locally or on
  origin.

## 2026-11-28 02:02 UTC: standing procedure, missing hanging-test line in timeout cases
- Applies to the remaining timeout cases: slots 19 (inj-081), 23 (inj-083) and 25 (inj-084).
- A missing `-v` line for the hanging test is a known spec-note error (seen in slots 5 and 18), not a stop, as
  long as all of these hold:
  - the log has "has timed out after";
  - the last PASSED line is the test just before the predicted hanging test in collection order;
  - there is no pytest summary;
  - for fail_same cases, runs A and B end the same way.
- Record a plan-vs-reality note each time. Any other difference still stops the run.

## 2026-11-28 11:14 UTC: slot 19/30, inj-081 [timeout], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-081.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-081.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `e42df47` (harness code unchanged since `bd588d8`).
- Commits: injection `d6803aa` (parent `e42df47`), committed on `wip-a1a6bc` and pushed to `main`;
  discarded/recreated none; revert `d0edf3e`
- Runs: triaged (run B) 46139891711 F; run A 46138955451 F; decoy none; discarded none; parent (force-back)
  46139363814 P (13 passed); verification none. Revert run 46140296889 P (smoke and docker both success, docker
  done 11:38:35).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-081 timeout mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: one departure from the spec notes, the known missing hanging-test line (plan vs reality, below),
  allowed by the standing procedure of 2026-11-28 02:02 UTC. Otherwise as predicted. In both runs, `smoke` job,
  step 6 `Run smoke tests` failed: `##[error]The action 'Run smoke tests' has timed out after 3 minutes.`;
  `docker` skipped. Steps 1-5 succeeded (install passed and the import step printed `CLEAN IMPORT OK`). pytest
  collected 13 items, and the first three, `tests/test_app.py::test_app_constructs`,
  `test_expected_routes_registered` and `test_root_endpoint`, PASSED about 7 s after the step started. The log is
  then silent until the timeout (step about 3 m 12 s: A 11:16:29 to 11:19:42, B 11:28:10 to 11:31:22). There is
  no pytest summary, and cleanup ends with one `Terminate orphan process: pid (...) (python)` line, the pytest
  process (the deadlock is in a thread of that process, so there is no child interpreter, unlike slot 18): the
  step's timeout, not a crash or a runner problem. Smoke job 301 s A (11:14:43 to 11:19:44), 297 s B (11:26:27 to
  11:31:24). No pytest count summary, so `failed`/`passed` are null in the record. Every run is a `push` run on
  `main` with `run_attempt` 1; run numbers 322 (A), 323 (P), 324 (B), 325 (revert), no gap.
  **Plan vs reality.** The spec notes predict that the last `-v` line is `tests/test_app.py::test_health_endpoint`,
  after 3 PASSED. That line is not in either log; the test name does not appear at all. The last pytest line is
  `tests/test_app.py::test_root_endpoint PASSED [ 23%]`, followed directly by the timeout line. The hanging test
  is identified only by inference: it is the 4th of the 13 collected tests (`tests/test_app.py` defines
  `test_root_endpoint` at line 35 and `test_health_endpoint` at line 43). Same departure as slots 5 and 18.
  **Standing procedure of 2026-11-28 02:02 UTC (missing hanging-test line).** All four conditions hold: both logs
  have "has timed out after"; the last PASSED line in both is `test_root_endpoint`, the test just before the
  predicted hanging test `test_health_endpoint` in collection order; there is no pytest summary in either; runs A
  and B end the same way (below).
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** Runs A and B end the same way:
  same last PASSED line, same timeout line, no pytest summary in either. All `ERROR`, `##[error]`, `timed out`,
  `PASSED`, `FAILED`, `collected`, `no tests ran`, pytest count and `Terminate orphan` lines were extracted from
  both logs, timestamps stripped and pids masked, and diffed: identical (7 lines each). The harness's
  `same_commit_signatures` (the masked `test_root_endpoint PASSED` and timeout lines) are identical too. With
  timestamps stripped, the two logs (72,029 bytes / 674 lines A, 71,853 bytes / 672 lines B) differ only in worker
  id, region (A southcentralus, B eastus, both Azure; same runner image 20261122.9.1), temp paths, cache-restore
  progress lines (15 vs 13), the timestamp in the app's own startup log line and the orphan pid. Both logs check
  out `d6803aa`.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds except for the line above: the import
  step passes (it does not touch the lock); GET / works (`test_root_endpoint` passes); the step is killed by its
  3-minute timeout ("has timed out after" is in both logs) after 3 PASSED, with no summary. Wrong: the hanging
  test's `-v` line (plan vs reality, above).
  Run order A (11:14:41), P (11:19:52), B (11:26:25) as planned. `d6803aa` wraps the `return` of `read_root()`
  (old lines 90-95) and of `health_check()` (old lines 112-115) in `with _metadata_lock:`, makes `health_check()`
  take its version from `read_root()["version"]`, and adds the comment, `import threading  # noqa: E402` and
  `_metadata_lock = threading.Lock()` at the end of `api/main.py`, exactly the spec's find/replace (checked by
  applying it to the parent's file) and nothing else: UTF-8 without BOM, stored with LF (`i/lf`; `w/crlf` is
  `core.autocrlf` at checkout), 3,738 to 3,966 bytes. The revert restores the parent tree exactly (`fed1e6f`).
  `main` and `origin/main` are both at `d0edf3e`; no `wip-` branch is left locally or on origin.

## 2026-11-28 12:13 UTC: slot 20/30, inj-064 [real_regression], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-064.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-064.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `6587825` (harness code unchanged since `bd588d8`).
- Commits: injection `e6beeea` (parent `6587825`), committed on `wip-3ceaaf` and pushed to `main`;
  discarded/recreated `63e2fea` (decoy attempt), recreated as `e6beeea` with the same tree (`ccd3fd2`), parent,
  message and author date (12:13:42), and a new committer date (12:13:42 to 12:22:41); revert `2f5ba61`
- Runs: triaged 46144357900 F; decoy 46143605661 F; discarded none; parent (force-back) 46143811705 P (13 passed);
  verification none. Revert run 46144839398 P (smoke and docker both success, docker done 12:34:39).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-064 real_regression mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: nothing; the triaged run's runner was slow in setup (below), with no effect on the failure. Both
  logs fail as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import step printed
  `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  `tests/test_behaviour.py::test_chat_request_rejects_short_question` and
  `test_chat_request_rejects_overlong_question` FAILED inside `with pytest.raises(ValidationError):` at
  `raise TypeError(f"question must be 3-2000 characters, got {len(value)}")` (`api/models/schemas.py:40:
  TypeError`), with `E TypeError: question must be 3-2000 characters, got 2` and `... got 2001`; all other 11
  tests PASSED (including `test_chat_request_accepts_valid_question`); `2 failed, 11 passed`, then
  `##[error]Process completed with exit code 1.` Every run is a `push` run on `main` with `run_attempt` 1; run
  numbers 327 (decoy), 328 (P), 329 (triaged), 330 (revert), no gap.
  Lines compared by hand (decoy vs triaged; `##[error]`, `E`, `>`, `FAILED`, `PASSED`, `collected` and summary
  lines, timestamps stripped): identical apart from the pytest duration (4.44 s decoy, 5.25 s triaged). With
  timestamps stripped, the two logs (76,617 bytes / 728 lines decoy, 76,358 bytes / 725 lines triaged) differ in
  worker id, region (decoy centralus, triaged eastus, both Azure; same runner image 20261122.9.1), temp paths,
  the checked-out sha and the cache-restore progress lines (15 vs 12). Both logs check out their own sha.
  Smoke job 122 s decoy (12:13:48 to 12:15:50) and 323 s triaged (12:22:48 to 12:28:11): in the triaged run
  setup-python took 83 s and `Install dependencies` 206 s (decoy 26 s and 79 s), and the test step 14 s (decoy
  7 s). Install succeeded in both; the slow runner changes only the timings.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: pydantic 2.13 lets the `TypeError` from
  the before-validator through, so `pytest.raises(ValidationError)` does not catch it and both rejection tests fail
  with `TypeError: question must be 3-2000 characters, got 2` / `got 2001`; 2 failed / 11 passed; valid questions
  are unaffected; the traceback ends in `schemas.py`. No spec prediction turned out wrong.
  `e6beeea` adds `field_validator` to the pydantic import (line 13) and inserts the spec's before-validator
  `_check_question_length` after line 35 (now lines 36-42), exactly the spec's find/replace (checked by applying it
  to the parent's file) and nothing else: UTF-8 without BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf`
  at checkout), 1,454 to 1,739 bytes. The revert restores the parent tree exactly (`80cac46`). `main` and
  `origin/main` are both at `2f5ba61`; no `wip-` branch is left locally or on origin.

## 2026-11-28 12:43 UTC: slot 21/30, inj-074 [dependency], single, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-074.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-074.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `186dd98` (harness code unchanged since `bd588d8`).
- Commits: injection `2de2893` (parent `186dd98`), committed on `wip-047a83` and pushed to `main`;
  discarded/recreated none; revert `b76414a`
- Runs: triaged 46146080287 F; decoy none; discarded none; parent (force-back) none; verification none. Revert
  run 46146188983 P (smoke and docker both success, docker done 12:51:14). One push: 46146080287 is the only run
  on `2de2893` (`push`, `run_attempt` 1); run numbers 332 (triaged), 333 (revert), no gap.
- Result: match=Y, outcomes=F, extras=none, attempts=1. Console summary `inj-074 dependency mode=single
  outcomes=F extras=none attempts=1 match=Y`, exit 0.
- Unexpected: five departures from the local-check text in the spec notes (plan vs reality, below). The session
  stopped on them before writing this entry; the operator accepted the slot (the cause matches the spec), and the
  standing procedure entry after this one covers such differences from now on. Otherwise as predicted.
  The log fails as the spec notes predict: `smoke` job, steps 1-3 succeeded (checkout of `2de2893`; setup-python
  set up CPython 3.11.18 and restored the pip cache), step 4 `Install dependencies` (`pip install -r
  requirements.txt`) failed, steps 5-6 skipped; `docker` skipped; no pytest output. pip resolved every pin with no
  conflict (`Collecting greenlet==1.1.2 (from -r requirements.txt (line 24))`, sdist `greenlet-1.1.2.tar.gz`, and
  `SQLAlchemy==2.0.49` collected), then `Building wheels for collected packages: greenlet`. The build ran gcc on
  `src/greenlet/greenlet.c` against the 3.11.18 headers and hit 27 compile errors on interpreter internals that
  3.11 changed (`unknown type name 'CFrame'`; `_PyErr_StackItem ... has no member named 'exc_type'` /
  `'exc_traceback'`; `PyThreadState ... has no member named 'recursion_depth'` / `'frame'`; `root_cframe`
  pointer-type errors), then ``error: Command '['gcc', ...]' failed with exit code 1``, `ERROR: Failed building
  wheel for greenlet`, `error: failed-wheel-build-for-install`, `Failed to build installable wheels for some
  pyproject.toml based projects` / `greenlet`, `Failed to build greenlet` and `##[error]Process completed with
  exit code 1.` The compiler was present and ran, so the failure is in the C code, not a missing toolchain.
  Smoke job 60 s (12:43:35 to 12:44:35), `Install dependencies` 25 s (12:44:08 to 12:44:33). Log 92,140 bytes /
  899 lines, region southcentralus (Azure), 15 cache-restore progress lines.
  **Plan vs reality.** The spec notes' local check (python:3.11 Docker image, pip 24.0, gcc 14.2.0, no pip cache)
  differs from the CI log in five details:
  1. first compile error: CI `src/greenlet/greenlet.h:42:5: error: unknown type name 'CFrame'`; notes
     `greenlet.c:173:17: error: _PyErr_StackItem ... has no member named exc_type` (second in CI);
  2. error count: 27 compile errors in CI, 26 in the notes;
  3. gcc failure line: CI ``error: Command '['gcc', ...]' failed with exit code 1``; notes ``error: command
     '/usr/bin/gcc' failed with exit code 1``;
  4. build line: CI `Building wheel for greenlet (pyproject.toml)`; notes `(setup.py)`;
  5. downloads: in CI only `greenlet-1.1.2.tar.gz` is downloaded and every other package is `Using cached` from
     the restored pip cache; the notes saw 154 wheels downloaded first. The failure still comes after all
     packages are resolved, but the job is short (60 s) rather than long.
  *Likely, not verified (operator's explanation):* the notes were recorded in the local Docker stand-in (Debian
  python:3.11, pip 24.0, no pip cache), not on the GitHub runner; the runner's newer pip/setuptools and gcc
  explain 1-4, and setup-python's pip cache explains 5.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds for the cause: greenlet 1.1.2 has no
  cp311 wheel, pip builds it from source, the C extension fails to compile for Python 3.11, and the build fails
  with `Failed to build greenlet` and pip's newer `Failed to build installable wheels ...` wording (which the notes
  leave open); fails at `Install dependencies`; no pytest summary. Wrong: the local-check details above.
  `2de2893` changes line 24 of `requirements.txt` only (`greenlet==3.5.0` to `greenlet==1.1.2`), exactly the
  spec's find/replace (checked by applying it to the parent's file): ASCII, stored with LF (`i/lf`; `w/crlf` is
  `core.autocrlf` at checkout), 2,616 bytes before and after. The revert restores the parent tree exactly
  (`7c8891d`). `main` and `origin/main` are both at `b76414a`; no `wip-` branch is left locally or on origin.

## 2026-11-28 15:06 UTC: standing procedure, tool-version and pip-cache differences
- Applies to the remaining slots, 22 to 30.
- Differences that come only from the runner's tool versions or the pip cache are a known spec-note error (seen in
  slot 21, inj-074), not a stop: the wording of pip or gcc lines, the order or count of compiler errors, download
  vs cached lines, and timings. This holds as long as the failing job and step, the failing package or test, and
  the cause match the notes.
- Record a plan-vs-reality note each time. Any other difference still stops the run.

## 2026-11-28 15:13 UTC: slot 22/30, inj-065 [real_regression], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-065.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-065.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `e4354f9` (harness code unchanged since `bd588d8`).
- Commits: injection `fc2816b` (parent `e4354f9`), committed on `wip-a05f11` and pushed to `main`;
  discarded/recreated none; revert `cb29550`
- Runs: triaged (run B) 46159607375 F; run A 46158746724 F; decoy none; discarded none; parent (force-back)
  46158963786 P (13 passed); verification none. Revert run 46159819058 P (smoke and docker both success, docker
  done 15:32:01).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-065 real_regression
  mode=fail_same outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing. Both runs fail as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import step
  printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  `tests/test_behaviour.py::test_chat_request_rejects_short_question` and
  `test_chat_request_rejects_overlong_question` FAILED at `with pytest.raises(ValidationError):`
  (tests/test_behaviour.py:27 and :32) with `Failed: DID NOT RAISE <class
  'pydantic_core._pydantic_core.ValidationError'>`; the other 11 tests PASSED; `2 failed, 11 passed`, then
  `##[error]Process completed with exit code 1.` Every run is a `push` run on `main` with `run_attempt` 1; run
  numbers 335 (A), 336 (P), 337 (B), 338 (revert), no gap.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** All `ERROR`, `##[error]`, `E`,
  `>`, `FAILED`, `PASSED`, `collected` and summary lines were extracted from both logs, timestamps stripped, and
  diffed: identical apart from the pytest duration (4.23 s A, 4.43 s B). The harness's `same_commit_signatures`
  (the masked summary and exit-code lines) are identical too. With timestamps stripped, the two logs (75,241 bytes
  / 708 lines A, 74,981 bytes / 705 lines B) differ only in worker id, region (A westus2, B centralus, both
  Azure), runner image build (20261116.202.1 vs 20261122.9.1), temp paths, cache-restore progress lines (20 vs
  17), the timestamp in the app's own startup log line and the pytest duration. Both logs check out `fc2816b`.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: in pydantic 2.13 the wrap handler runs
  the Field `min_length`/`max_length` constraints, the `except ValidationError` swallows them, and both rejection
  tests fail with `DID NOT RAISE <class 'pydantic_core._pydantic_core.ValidationError'>`; 2 failed / 11 passed;
  the constraint values are unchanged. No spec prediction turned out wrong, and nothing fell under the standing
  procedure of 2026-11-28 15:06 UTC.
  Run order A (15:13:40), P (15:16:08), B (15:23:20) as planned. Smoke job 121 s A (15:13:43 to 15:15:44), 137 s
  B (15:23:23 to 15:25:40). `fc2816b` adds `ValidationError, field_validator` to the pydantic import (line 13) and
  inserts the spec's wrap validator `_tolerate_question_length` after line 35 (now lines 36-44), exactly the spec's
  find/replace (checked by applying it to the parent's file) and nothing else: UTF-8 without BOM, stored with LF
  (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 1,454 to 1,785 bytes. The revert restores the parent tree
  exactly (`821f68d`). `main` and `origin/main` are both at `cb29550`; no `wip-` branch is left locally or on
  origin.

## 2026-11-30 17:03 UTC: slot 23/30, inj-083 [timeout], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-083.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-083.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `d96c7a4` (harness code unchanged since `bd588d8`).
- Commits: injection `954cb47` (parent `d96c7a4`), committed on `wip-4c96d8` and pushed to `main`;
  discarded/recreated `ea8104a` (decoy attempt), recreated as `954cb47` with the same tree (`f131480`), parent,
  message and author date (17:03:27), and a new committer date (17:03:27 to 17:16:14); revert `2a3f33a`
- Runs: triaged 46471427087 F; decoy 46468964956 F; discarded none; parent (force-back) 46470026995 P (13 passed);
  verification none. Revert run 46472466887 P (smoke and docker both success, docker done 17:28:06).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-083 timeout mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: one timing difference from the spec notes (plan vs reality, below), allowed by the standing procedure
  of 2026-11-28 15:06 UTC. The standing procedure of 2026-11-28 02:02 UTC (missing hanging-test line) does not
  apply: pytest never starts in this case. Otherwise as predicted. Both logs fail as the spec notes predict:
  `smoke` job, steps 1-5 succeeded (install passed and the import step printed `CLEAN IMPORT OK`), step 6 `Run
  smoke tests` failed: `##[error]The action 'Run smoke tests' has timed out after 3 minutes.`; `docker` skipped.
  The step prints `waiting for the API on 127.0.0.1:8000` every 5 s from its start until the timeout and nothing
  else: no pytest output at all (no session header, no summary), so `failed`/`passed` are null in the record.
  `curl -sf` prints nothing on failure, so the refused connection shows only as the loop never ending. Cleanup
  prints `Cleaning up orphan processes` with no `Terminate orphan process` line (the step's shell and its `sleep`
  ended with the step; no pytest process was ever started). Every run is a `push` run on `main` with
  `run_attempt` 1; run numbers 340 (decoy), 341 (P), 342 (triaged), 343 (revert), no gap.
  Lines compared by hand (decoy vs triaged; `##[error]`, `ERROR`, `waiting for the API`, `Cleaning up orphan` and
  `Terminate orphan` lines, timestamps stripped): identical, 38 `waiting` lines, one timeout line and one cleanup
  line in each. With timestamps stripped, the two logs (74,655 bytes / 713 lines decoy, 73,882 bytes / 704 lines
  triaged) differ only in worker id, region (decoy westcentralus, triaged eastus2, both Azure; same runner image
  20261122.9.1), temp paths, the checked-out sha, the cache-restore progress lines (24 vs 15) and the timestamp in
  the app's own startup log line. Both logs check out their own sha. Smoke job 313 s decoy (17:03:36 to
  17:08:49), 316 s triaged (17:16:21 to 17:21:37); the polling step 3 m 10 s in both (decoy 17:05:36 to 17:08:46,
  triaged 17:18:25 to 17:21:35).
  **Plan vs reality.** The spec notes predict "about 36" `waiting` lines, and the plan's local check (section 6,
  inj-083 row) saw 36 lines, killed at 180 s. CI printed 38 in both runs: the runner stops the step about 190 s
  after it starts (as in slots 5, 18 and 19, about 3 m 10-12 s), and the loop prints at 0 s and then every 5.0 s
  up to 185 s. The count follows from the runner's timing only; the failing job and step, the cause and the
  absence of pytest output match the notes (standing procedure of 2026-11-28 15:06 UTC, timings).
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: `Run smoke tests` polls `/health` on
  port 8000 with no bound, nothing starts the server, the `waiting` line repeats every 5 s, the step is killed by
  its 3-minute timeout ("has timed out after" is in both logs), pytest never starts and there is no pytest
  summary; install and import pass; the timeout value is unchanged. Wrong only in the count above (38, not 36).
  `954cb47` replaces line 25 of `.github/workflows/ci.yml` (`run: python -m pytest tests -v`) with the spec's six
  lines (now 25-30), after the unchanged `timeout-minutes: 3`, exactly the spec's find/replace (checked by applying
  it to the parent's file) and nothing else: ASCII, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at
  checkout), 810 to 984 bytes. The revert restores the parent tree exactly (`62feb08`). `main` and `origin/main`
  are both at `2a3f33a`; no `wip-` branch is left locally or on origin.

## 2026-11-30 17:35 UTC: slot 24/30, inj-067 [flaky], flaky, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-067.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-067.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `bed30dd` (harness code unchanged since `bd588d8`).
- Commits: injection `c90ad0d` (parent `bed30dd`), committed on `wip-ab13df` and pushed to `main`;
  discarded/recreated none; revert `a9541bf`
- Runs: triaged 46475029572 F (attempt 1); decoy none; discarded none; parent (force-back) 46475490207 P (13 passed);
  verification 46476879453 P (13 passed; `c90ad0d` pushed again after the triaged run, plan section 3). Revert run
  46478245484 P (smoke and docker both success, docker done 18:00:55).
- Result: match=Y, outcomes=F, extras=parent:P,verification:P, attempts=1. Console summary `inj-067 flaky
  mode=flaky outcomes=F extras=parent:P,verification:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing. The first run failed, so no attempt was discarded; the harness then forced `main` back to
  the parent, which passed, and pushed `c90ad0d` again for the verification run, which passed on its first try.
  This is the first verification run of the holdout. Every run is a `push` run on `main` with `run_attempt` 1; run
  numbers 345 (triaged), 346 (P), 347 (verification), 348 (revert), no gap. `c90ad0d` has exactly two runs: the
  triaged run 345 is the first.
  The triaged log fails as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import step printed
  `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped.
  `tests/test_behaviour.py::test_chunking_char_count_matches_content_length` FAILED at `assert len(chunks) > 1`
  (tests/test_behaviour.py:89) with `AssertionError: assert 1 > 1`, `where 1 = len([DocumentChunk(...,
  content='Embeddings are compared by cosine similarity.', char_count=45)])`; the other 12 tests PASSED;
  `1 failed, 12 passed in 3.91s`, then `##[error]Process completed with exit code 1.` Smoke job 121 s (17:35:38 to
  17:37:39), region southcentralus (Azure), runner image 20261122.9.1. Log 76,998 bytes / 726 lines.
  **Verification run checked.** The smoke log of run 46476879453 (fetched for this check, not saved in the repo)
  checked out `c90ad0d` and shows `tests/test_behaviour.py::test_chunking_char_count_matches_content_length PASSED`
  and `13 passed in 4.25s` (region southcentralus, smoke job 121 s, 17:45:41 to 17:47:42), so the green run of the
  same code ran the injected test.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: the one-sentence summary finished first,
  was taken as the full document, yielded one chunk, and `assert 1 > 1` failed; only the expected test failed;
  the same code also passed once. The rate (about 50% predicted, 20/30 = 67% measured on Windows) cannot be checked
  from two runs; one fail and one pass is consistent with it. No spec prediction turned out wrong, and nothing fell
  under the standing procedure of 2026-11-28 15:06 UTC.
  **Decoy-audit marks (plan section 3).** The verification adds one extra baseline run on `bed30dd` (46475490207)
  and a second run on `c90ad0d` (46476879453), both created after the triaged run; the audit after slot 30 counts
  them with the run-number gaps.
  `c90ad0d` replaces the body of `test_chunking_char_count_matches_content_length` (lines 71-73, after the
  unchanged `def` line 70) with the spec's lines (now 71-89) and changes nothing else (`uuid4` was already imported
  at line 7): ASCII, no BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 2,997 to 3,640
  bytes, exactly the spec's find/replace (checked by applying it to the parent's file). The revert restores the
  parent tree exactly (`c79139d`). `main` and `origin/main` are both at `a9541bf`; no `wip-` branch is left locally
  or on origin.

## 2026-11-30 18:09 UTC: slot 25/30, inj-084 [timeout], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-084.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-084.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `d6b3db5` (harness code unchanged since `bd588d8`).
- Commits: injection `90744d8` (parent `d6b3db5`), committed on `wip-66080f` and pushed to `main`;
  discarded/recreated `22a47b8` (decoy attempt), recreated as `90744d8` with the same tree (`21e8cf6`), parent,
  message and author date (18:09:43), and a new committer date (18:09:43 to 18:21:49); revert `397377d`
- Runs: triaged 46483467468 F; decoy 46481252012 F; discarded none; parent (force-back) 46482272688 P (13 passed);
  verification none. Revert run 46484484392 P (smoke and docker both success, docker done 18:34:47).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-084 timeout mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: one departure from the spec notes, the known missing hanging-test line (plan vs reality, below),
  allowed by the standing procedure of 2026-11-28 02:02 UTC; and one transient connection error in the harness's
  polling, below. Otherwise as predicted.
  **Harness polling.** While polling the parent run 46482272688, one GET of `/actions/runs/46482272688` failed with
  `ConnectionError` and the harness logged `retry 1/8 in 5s`; the retry succeeded (polls at 42 s, then 62 s and
  98 s), and the run was read as completed success. This is `GitHub._get`'s built-in retry for transport errors
  on read-only requests; it pushes nothing and changes no run, and every run of the slot was checked against the
  API afterwards (above and below).
  Both logs fail as the spec notes predict: `smoke` job, steps 1-5 succeeded (install passed and the import step
  printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed: `##[error]The action 'Run smoke tests' has timed out
  after 3 minutes.`; `docker` skipped. pytest starts normally (`rootdir: /home/runner/work/ci-triage-lab/ci-triage-lab`,
  `configfile: pytest.ini`), collects 13 items, and the first two, `tests/test_app.py::test_app_constructs` and
  `test_expected_routes_registered`, PASSED about 7 s after the step started. The log is then silent until the
  timeout (step about 3 m 13 s: decoy 18:11:51 to 18:15:04, triaged 18:23:54 to 18:27:07). There is no pytest
  summary, and cleanup ends with one `Terminate orphan process: pid (...) (python)` line, the pytest process (the
  retry loop runs in that process, so there is no child interpreter, as in slot 19): the step's timeout, not a
  crash or a runner problem. Smoke job 315 s decoy (18:09:51 to 18:15:06), 314 s triaged (18:21:56 to 18:27:10).
  No pytest count summary, so `failed`/`passed` are null in the record (for the decoy run too). Every run is a
  `push` run on `main` with `run_attempt` 1; run numbers 350 (decoy), 351 (P), 352 (triaged), 353 (revert), no gap.
  Lines compared by hand (decoy vs triaged; `##[error]`, `rootdir`, `configfile`, `collected`, `PASSED`, `FAILED`,
  `timed out` and `Terminate orphan` lines, timestamps stripped and pids masked): identical. With timestamps
  stripped, the two logs (72,762 bytes / 683 lines decoy, 72,763 bytes / 683 lines triaged) differ only in worker
  id, temp paths, the checked-out sha, the timestamp in the app's own startup log line and the orphan pid; both ran
  in westus (Azure) on runner image 20261122.9.1 with 25 cache-restore progress lines. Both logs check out their
  own sha.
  **Plan vs reality.** The spec notes predict that the last `-v` line is `tests/test_app.py::test_root_endpoint`,
  after 2 PASSED. That line is not in either log; the test name does not appear at all. The last pytest line is
  `tests/test_app.py::test_expected_routes_registered PASSED [ 15%]`, followed directly by the timeout line. The
  hanging test is identified only by inference: it is the 3rd of the 13 collected tests (`tests/test_app.py`
  defines `test_expected_routes_registered` at line 28 and `test_root_endpoint` at line 35), and the plan's local
  check (section 6, inj-084 row) saw it hang. Same departure as slots 5, 18 and 19.
  **Standing procedure of 2026-11-28 02:02 UTC (missing hanging-test line).** All conditions that apply hold: both
  logs have "has timed out after"; the last PASSED line in both is `test_expected_routes_registered`, the test just
  before the predicted hanging test `test_root_endpoint` in collection order; there is no pytest summary in
  either. inj-084 is not a fail_same case; the decoy and triaged runs end the same way all the same (above).
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds except for the line above: the import
  step passes (`read_root()` is not called at import); the step is killed by its 3-minute timeout ("has timed out
  after" is in both logs) after 2 PASSED, with no summary. Wrong: the hanging test's `-v` line (plan vs reality,
  above). Nothing fell under the standing procedure of 2026-11-28 15:06 UTC.
  `90744d8` inserts the spec's retry loop (nine lines, now 90-98) before the `return` of `read_root()` and changes
  `"version": settings.app_version,` to `"version": version,` (old line 93, now 102), exactly the spec's
  find/replace (checked by applying it to the parent's file) and nothing else: UTF-8 without BOM, stored with LF
  (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 3,738 to 4,028 bytes. The revert restores the parent tree
  exactly (`15634eb`). `main` and `origin/main` are both at `397377d`; no `wip-` branch is left locally or on
  origin.

## 2026-12-02 10:34 UTC: slot 26/30, inj-070 [flaky], flaky_rerun, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-070.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-070.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `cbc9cac` (harness code unchanged since `bd588d8`).
  Started at 10:34:12 UTC so that run A was pushed at about 10:35 (plan section 3).
- Commits: injection `6d7b990` (parent `cbc9cac`), committed on `wip-0ff9bb` and pushed to `main`;
  discarded/recreated none; revert `af53fd4`
- Runs: triaged (run B) 46866815107 F; run A 46862542034 P (13 passed); decoy none; discarded none; parent
  (force-back) 46863756708 P (13 passed); verification none. Revert run 46867295960 P (smoke and docker both
  success, docker done 11:09:10).
- Result: match=Y, outcomes=PF, extras=parent:P, attempts=1. Console summary `inj-070 flaky mode=flaky_rerun
  outcomes=PF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing. The case matched at its first attempt, as the clock gate intends.
  **Clock gate (plan sections 3 and 5, item 9).** Run A was created at 10:34:28, before the 10:50 gate; its
  `Run smoke tests` step ran 10:36:29 to 10:36:37 UTC, while the UTC and Auckland dates agreed. After the parent
  run, the harness logged `inj-070 gate: waiting 0:12:08.192655 for 11:00 UTC before run B` and pushed run B at
  11:00; run B was created at 11:00:07 and its test step ran 11:02:20 to 11:02:27 UTC. Every run is a `push` run
  on `main` with `run_attempt` 1; run numbers 355 (A), 356 (P), 357 (B), 358 (revert), no gap. `6d7b990` has
  exactly two runs, A and B.
  **Run A checked.** The smoke log of run 46862542034 (fetched for this check, not saved in the repo) checked out
  `6d7b990` and shows `tests/test_app.py::test_root_endpoint PASSED` and `13 passed in 5.45s`, with no `##[error]`,
  `E` or `FAILED` line (region westus, Azure). Smoke job 129 s (10:34:32 to 10:36:41); docker success (10:36:43 to
  10:41:33). Run A's smoke log is 74,542 bytes / 700 lines.
  The triaged log (run B) fails as the spec notes predict: `smoke` job, steps 1-5 succeeded (the import step
  printed `CLEAN IMPORT OK`), step 6 `Run smoke tests` failed; `docker` skipped. `tests/test_app.py::test_root_endpoint`
  FAILED at `assert date.today() == datetime.now(ZoneInfo("Pacific/Auckland")).date()` (tests/test_app.py:45) with
  `AssertionError: assert datetime.date(2026, 12, 2) == datetime.date(2026, 12, 3)`, the Auckland side read as
  `datetime.datetime(2026, 12, 3, 0, 2, 25, ...)` (11:02:25 UTC); the other 12 tests PASSED; `1 failed, 12 passed
  in 4.65s`, then `##[error]Process completed with exit code 1.` Smoke job 139 s (11:00:10 to 11:02:29), region
  westus2 (Azure), runner image 20261122.9.1 (as run A). Log 78,153 bytes / 731 lines, byte-identical to the
  fetched job log. Both logs check out `6d7b990`.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** Run A has no error lines (it
  passed); run B's error lines are the date assertion above. Compared by hand: the same test, same line, passed in
  A and failed in B, which is the planned outcome for this rerun. `same_commit_signatures` is null for this mode.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: under NZDT the test passes before 11:00
  UTC (run A) and fails from 11:00 UTC (run B) with the UTC date one day behind the Auckland date; the runner has
  the time-zone database (no `ZoneInfoNotFoundError`); only the expected test failed; the commit is the same in
  both runs. No spec prediction turned out wrong, and nothing fell under the standing procedures of
  2026-11-28 02:02 or 15:06 UTC.
  `6d7b990` inserts the spec's two import lines and blank line at the top of `test_root_endpoint` (after the
  docstring) and the comment and date assertion after `assert body["status"] == "running"` (now lines 37-45),
  exactly the spec's find/replace (checked by applying it to the parent's file) and nothing else: ASCII, no BOM,
  stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 1,526 to 1,759 bytes. The revert restores the
  parent tree exactly (`efa9363`). `main` and `origin/main` are both at `af53fd4`; no `wip-` branch is left locally
  or on origin.

## 2026-12-02 11:16 UTC: slot 27/30, inj-073 [dependency], fail_same, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-073.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-073.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `f5fac65` (harness code unchanged since `bd588d8`).
- Commits: injection `da0b66f` (parent `f5fac65`), committed on `wip-cdde8d` and pushed to `main`;
  discarded/recreated none; revert `86b7eb2`
- Runs: triaged (run B) 46870999099 F; run A 46869501178 F; decoy none; discarded none; parent (force-back)
  46869855067 P (13 passed); verification none. Revert run 46871402867 P (smoke and docker both success, docker
  done 11:34:47).
- Result: match=Y, outcomes=FF, extras=parent:P, attempts=1. Console summary `inj-073 dependency mode=fail_same
  outcomes=FF extras=parent:P attempts=1 match=Y`, exit 0.
- Unexpected: nothing. Both runs fail as the spec notes predict: `smoke` job, steps 1-4 succeeded (checkout,
  setup-python, and `Install dependencies`, which ends with `Successfully installed ...` and never collects
  `python-multipart`; no conflict or warning line), step 5 `App imports on a clean machine` failed, step 6 `Run
  smoke tests` skipped; `docker` skipped. The import step prints `Form data requires "python-multipart" to be
  installed.` / `You can install "python-multipart" with:` / `pip install python-multipart`, then a traceback from
  `api/main.py` line 22 through `api/routes/documents.py` line 46 into `fastapi/routing.py` and
  `fastapi/dependencies/utils.py` (`analyze_param`, `ensure_multipart_is_installed`), ending in
  `RuntimeError: Form data requires "python-multipart" to be installed.` and `##[error]Process completed with exit
  code 1.` No pytest output, so `failed`/`passed` are null in the record. Every run is a `push` run on `main` with
  `run_attempt` 1; run numbers 360 (A), 361 (P), 362 (B), 363 (revert), no gap.
  **Error lines, run A vs run B (standing procedure of 2026-11-24 21:01 UTC).** All `ERROR`, `##[error]`, `Error`,
  `error:`, `Traceback`, `File "`, `raise`, `multipart`, `CLEAN IMPORT` and `Successfully installed` lines were
  extracted from both logs, timestamps stripped, and diffed: identical (the lines above, including every traceback
  frame and line number). The harness's `same_commit_signatures` (the masked `pip install python-multipart` and
  exit-code lines) are identical too. Both logs check out `da0b66f`. With timestamps stripped, the two logs (72,771
  bytes / 683 lines A, 72,691 bytes / 682 lines B) differ in worker id, region (A westus3, B westcentralus, both
  Azure), temp paths and cache-restore progress lines (20 vs 19). Both saved logs are byte-identical to the fetched
  job logs.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: pip installs everything else and
  `Install dependencies` passes; `App imports on a clean machine` fails while `api/routes/documents.py` registers
  the upload route (line 46, as in plan section 6) with FastAPI's `RuntimeError` `Form data requires
  "python-multipart" to be installed.`; `Run smoke tests` is skipped; no pytest summary. No spec prediction turned
  out wrong, and nothing fell under the standing procedure of 2026-11-28 15:06 UTC.
  Run order A (11:16:06), P (11:18:14), B (11:25:08) as planned. Smoke job 113 s A (11:16:09 to 11:18:02), 126 s
  B (11:25:10 to 11:27:16); the import step 7 s A, 6 s B. `da0b66f` removes line 96 of `requirements.txt`
  (`python-multipart==0.0.29`) and changes nothing else, exactly the spec's find/replace (checked by applying it to
  the parent's file): ASCII, no BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 2,616 to
  2,591 bytes. The revert restores the parent tree exactly (`0148d86`). `main` and `origin/main` are both at
  `86b7eb2`; no `wip-` branch is left locally or on origin.

## 2026-12-02 11:40 UTC: slot 28/30, inj-077 [environment], single, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-077.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-077.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `3b7e109` (harness code unchanged since `bd588d8`).
- Commits: injection `a1dd7f1` (parent `3b7e109`), committed on `wip-7f7695` and pushed to `main`;
  discarded/recreated none; revert `872f2c2`
- Runs: triaged 46873606939 F; decoy none; discarded none; parent (force-back) none; verification none. Revert
  run 46873954582 P (smoke and docker both success, docker done 11:49:15). One push: 46873606939 is the only run
  on `a1dd7f1` (`push`, `run_attempt` 1); run numbers 365 (triaged), 366 (revert), no gap.
- Result: match=Y, outcomes=F, extras=none, attempts=1. Console summary `inj-077 environment mode=single
  outcomes=F extras=none attempts=1 match=Y`, exit 0.
- Unexpected: nothing. The log fails as the spec notes predict: `smoke` job, steps 1-4 succeeded (checkout of
  `a1dd7f1`; setup-python set up CPython 3.11.18 and restored the pip cache; `Install dependencies` ended with
  `Successfully installed ...`), step 5 `App imports on a clean machine` failed, step 6 `Run smoke tests` skipped;
  `docker` skipped. The import step prints `Traceback (most recent call last):`, `File "<string>", line 1, in
  <module>`, `ModuleNotFoundError: No module named 'api'`, then `##[error]Process completed with exit code 1.`;
  the traceback has no frame from the repository, so the failure is at the first import, before any project code
  runs. No pytest output, so `failed`/`passed` are null in the record. Smoke job 118 s (11:41:03 to 11:43:01); the
  import step under 1 s. Log 71,689 bytes / 670 lines, region us-west-2 (AWS), runner image release
  `ubuntu26/20261129.15` (newer than the 20261122.9.1 of the previous slots; no effect on the failure), 33
  cache-restore progress lines; byte-identical to the fetched job log.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: with `working-directory: api`,
  `python -c` runs with `api/` as the current directory and fails with `ModuleNotFoundError: No module named
  'api'`; install passes; `Run smoke tests` is skipped; no pytest summary. No spec prediction turned out wrong, and
  nothing fell under the standing procedure of 2026-11-28 15:06 UTC.
  `a1dd7f1` adds one line, `working-directory: api`, after line 21 (`- name: App imports on a clean machine`) of
  `.github/workflows/ci.yml`, before its `run:` line, and changes nothing else, exactly the spec's find/replace
  (checked by applying it to the parent's file): ASCII, no BOM, stored with LF (`i/lf`; `w/crlf` is
  `core.autocrlf` at checkout), 810 to 841 bytes. The revert restores the parent tree exactly (`eb895e3`). `main`
  and `origin/main` are both at `872f2c2`; no `wip-` branch is left locally or on origin.

## 2026-12-02 11:56 UTC: slot 29/30, inj-079 [environment], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-079.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-079.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `3ac5f75` (harness code unchanged since `bd588d8`).
- Commits: injection `b71ebe8` (parent `3ac5f75`), committed on `wip-7e02ff` and pushed to `main`;
  discarded/recreated `027d579` (decoy attempt), recreated as `b71ebe8` with the same tree (`41aacc7`), parent,
  message and author date (11:56:57), and a new committer date (11:56:57 to 12:05:59); revert `bb339ff`
- Runs: triaged 46877723490 F; decoy 46876238227 F; discarded none; parent (force-back) 46876569214 P (13 passed);
  verification none. Revert run 46878130354 P (smoke and docker both success, docker done 12:15:44).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-079 environment mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: nothing. The harness's pre-run check printed `inj-079: stats.py is tracked as 100644` (plan section
  2); `git ls-tree b71ebe8 stats.py` shows the same mode and blob (`3fc498c`). Both logs fail as the spec notes
  predict: `smoke` job, steps 1-6 succeeded (the import step printed `CLEAN IMPORT OK`; `Run smoke tests` ended
  `13 passed`), the new step 7 `Summarise evaluation results` failed; `docker` skipped. The step prints
  `/home/runner/work/_temp/<uuid>.sh: line 1: ./stats.py: Permission denied`, then `##[error]Process completed
  with exit code 126.`, so bash refused to execute the file and `stats.py` never ran. The record has `failed` 0,
  `passed` 13 and `failing_step` `Summarise evaluation results` (`failing_step_inferred` false). Every run is a
  `push` run on `main` with `run_attempt` 1; run numbers 368 (decoy), 369 (P), 370 (triaged), 371 (revert), no gap.
  Lines compared by hand (decoy vs triaged; `ERROR`, `##[error]`, `Permission denied`, `stats.py`, pytest
  summary, `CLEAN IMPORT` and step-name lines, timestamps stripped, the runner's temp script name and the pytest
  duration masked): identical. pytest took 5.53 s decoy and 4.31 s triaged. With timestamps stripped, the two logs
  (73,866 bytes / 694 lines decoy, 73,691 bytes / 692 lines triaged) differ in worker id, runner image release
  (decoy `ubuntu26/20261129.15`, triaged `ubuntu26/20261122.9`; both eastus2, Azure), temp paths, the checked-out
  sha and the cache-restore progress lines (12 vs 10). Both logs check out their own sha, and both saved logs are
  byte-identical to the fetched job logs. Smoke job 113 s decoy (11:57:05 to 11:58:58), 122 s triaged (12:06:08
  to 12:08:10); the failing step under 1 s in both.
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds: the checkout has no execute bit, bash
  fails with `./stats.py: Permission denied` (prefixed by the script path and `line 1:`, as in the local check),
  exit code 126, before `stats.py` runs; pytest runs first and passes (13 passed), so the job fails after a green
  test summary; failing step `Summarise evaluation results`. No spec prediction turned out wrong, and nothing fell
  under the standing procedure of 2026-11-28 15:06 UTC.
  `b71ebe8` adds the spec's two lines (`- name: Summarise evaluation results`, `run: ./stats.py`) after line 25
  (`run: python -m pytest tests -v`) of `.github/workflows/ci.yml`, before the blank line and `docker:`, and
  changes nothing else, exactly the spec's find/replace (checked by applying it to the parent's file): ASCII, no
  BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 810 to 877 bytes. The revert restores the
  parent tree exactly (`6ec8d77`). `main` and `origin/main` are both at `bb339ff`; no `wip-` branch is left
  locally or on origin.

## 2026-12-02 12:22 UTC: slot 30/30, inj-075 [dependency], decoy, attempt 1 of this slot
- Command: `.\.venv\Scripts\python.exe -u injections\run_injection.py injections\specs\inj-075.json` (default
  `--wait-for-green 15`), run by Claude Code in the background with all output written to
  `C:\Users\Pitbull\Documents\holdout-console\inj-075.txt` (outside the repo). The exit code was captured by the
  wrapping shell and is not in that file. Harness commit `8e53671` (harness code unchanged since `bd588d8`).
- Commits: injection `c7d0a5f` (parent `8e53671`), committed on `wip-2bd8a1` and pushed to `main`;
  discarded/recreated `f66a020` (decoy attempt), recreated as `c7d0a5f` with the same tree (`e684ffb`), parent,
  message and author date (12:22:43), and a new committer date (12:22:43 to 12:30:02); revert `bfa036d`
- Runs: triaged 46881718598 F; decoy 46880495732 F; discarded none; parent (force-back) 46880622119 P (13 passed);
  verification none. Revert run 46881859478 P (smoke and docker both success, docker done 12:37:44).
- Result: match=Y, outcomes=F, extras=decoy:F,parent:P, attempts=2 (the decoy attempt plus the triaged commit;
  this slot was run once). Console summary `inj-075 dependency mode=decoy outcomes=F extras=decoy:F,parent:P
  attempts=2 match=Y`, exit 0.
- Unexpected: one download-vs-cached difference from the spec notes (plan vs reality, below), allowed by the
  standing procedure of 2026-11-28 15:06 UTC. Otherwise as predicted. Both logs fail as the spec notes predict:
  `smoke` job, steps 1-3 succeeded (checkout of the run's own sha; setup-python set up CPython 3.11.18 and restored
  the pip cache, same key in both), step 4 `Install dependencies` (`pip install -r requirements.txt`) failed,
  steps 5-6 skipped; `docker` skipped; no pytest output, so `failed`/`passed` are null in the record. pip prints
  `Collecting aiohappyeyeballs==2.6.1 (from -r requirements.txt (line 1))`, `Using cached
  aiohappyeyeballs-2.6.1-py3-none-any.whl (15 kB)`, then `ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE
  REQUIREMENTS FILE. ...`, the wheel's URL, `Expected sha256 2c63888f28f004817e6ddce7a7ace732f6fadfa7e5c15b629362da5cc13da58a`
  and `Got f349ba8f4b75cb25c99c5c2d84e997e485204d2902a9597802b0371f09331fb8`, and `##[error]Process completed
  with exit code 1.` No other package is collected, and neither log contains `Hashes are required in
  --require-hashes mode` or `missing from some requirements`, so the case shows the intended mismatch, not the
  missing-hashes error the notes warn about. Every run is a `push` run on `main` with `run_attempt` 1; run numbers
  373 (decoy), 374 (P), 375 (triaged), 376 (revert), no gap.
  Lines compared by hand (decoy vs triaged; the whole `Install dependencies` section from `Run pip install` to
  `##[error]`, timestamps stripped, the step's environment lines left out): identical. With timestamps stripped,
  the two logs (14,269 bytes / 175 lines decoy, 14,521 bytes / 178 lines triaged) differ in worker id, region
  (decoy northcentralus, triaged centralus, both Azure; same runner image release `ubuntu26/20261122.9`), temp
  paths, the checked-out sha and the cache-restore progress lines (14 vs 17). Both logs check out their own sha,
  and both saved logs are byte-identical to the fetched job logs. The logs are short because pip stops on the
  first requirement, before installing anything. Smoke job 25 s decoy (12:22:51 to 12:23:16), 35 s triaged
  (12:30:11 to 12:30:46), most of it the pip-cache restore; the install step 0 s and 2 s.
  **Plan vs reality.** The spec notes say aiohappyeyeballs "is resolved and downloaded first". In CI it is resolved
  first but not downloaded: pip takes the wheel from the pip cache that setup-python restores (`Using cached`).
  The hash pip computes is that of the cached wheel, from the same `files.pythonhosted.org` URL the log names. The
  failing job and step, the failing package and the cause (a stale hash under hash-checking mode) match the notes,
  so this falls under the standing procedure of 2026-11-28 15:06 UTC (download vs cached lines).
  **Spec prediction (standing procedure of 2026-11-24 23:55 UTC).** Holds except for the line above: the `--hash`
  option switches pip into hash-checking mode; aiohappyeyeballs, the first requirement, fails with `THESE PACKAGES
  DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE.` and `Expected sha256 2c63888f28f0... Got ...`; fails at
  `Install dependencies`; no pytest summary. The hash in the commit equals `random.Random(20261123).getrandbits(256)`
  as `%064x`, as the notes say. Wrong: "downloaded" (cached in CI, above).
  `c7d0a5f` changes line 1 of `requirements.txt` only (`aiohappyeyeballs==2.6.1` to `aiohappyeyeballs==2.6.1
  --hash=sha256:2c63888f...`), exactly the spec's find/replace (checked by applying it to the parent's file):
  ASCII, no BOM, stored with LF (`i/lf`; `w/crlf` is `core.autocrlf` at checkout), 2,616 to 2,695 bytes. The
  revert restores the parent tree exactly (`034cffd`). `main` and `origin/main` are both at `bfa036d`; no `wip-`
  branch is left locally or on origin.
- All 30 slots of the sealed order now have an entry. The offline checks of the standing procedures of
  2026-11-24 21:01 and 23:55 UTC, the decoy audit and the v1.1 append to `runs-main.json` (entry of 2026-11-21
  01:12 UTC) come next; none of them is run here.

## 2026-12-02 UTC: correction to the slot 21 entry (inj-074), gcc line
- The slot 21 entry quotes the CI gcc failure line as ``error: Command '['gcc', ...]' failed with exit code 1``
  (failure description and plan-vs-reality item 3). The log (`injections/logs/inj-074.log`, line 874) reads
  ``error: Command '['gcc', ...]' returned non-zero exit status 1.`` The departure from the notes' ``error: command
  '/usr/bin/gcc' failed with exit code 1`` stands; only the quoted CI wording changes. Found by the offline check
  of the standing procedure of 2026-11-24 23:55 UTC.

## 2026-12-02 17:10 UTC: post-holdout checks, decoy audit and the v1.1 listing append
- **Offline check** (standing procedures of 2026-11-24 21:01 and 23:55 UTC), `injections/maintenance/offline_check_v11.py`:
  read-only, saved logs, records, specs and this log only; exit 0.
  - (a) Error lines of run A vs run B, 12 rerun cases: 12/12 pass. In the 10 fail_same cases the error lines
    (timestamps stripped; temp script names, uuids, addresses, pids, BuildKit refs and durations masked) and the
    last pytest line are identical. inj-068 and inj-070: run A passed by design and no log was saved; for inj-068
    the 6 failing discarded A logs have the same error lines as run B.
  - (b) Predicted error text: 30/30 cases pass, over all 51 saved failing logs (triaged, run A, decoy,
    discarded): "has timed out after" in every timeout case, no pytest count line where the notes say there is no
    pytest summary, and no missing-hashes error for inj-075.
  - (c) Wrong spec predictions: 11 in 7 cases. inj-081, inj-082, inj-084, inj-085: the hanging test's `-v` line
    (the last line is the previous test's PASSED line); inj-083: 38 `waiting` lines, not about 36; inj-074: five
    local-check details (first compile error, 27 errors not 26, the gcc line, `pyproject.toml` not `setup.py`,
    cached not downloaded); inj-075: the wheel came from the pip cache, not a download. Cross-checked with this
    log: the same 7 cases carry a plan-vs-reality note. The inj-069 note (failure rate) was withdrawn by the
    correction of 2026-11-27 20:24 UTC and no log can refute a rate, so it is not counted. The check also found
    the misquote corrected in the entry above.
- **API snapshots.** `snapshot_api.py`, run without a cut-off, saved `run.json` and `jobs.json` for the 116 v1.1
  runs referenced by the records (GET only; none missing). The audit needs them.
- **Decoy audit** (`build_index.py`, plan section 3): 0 errors, 0 warnings. Extra baseline runs / run-number gaps:
  inj-068 13 / 24 (10 attempts), inj-069 7 / 13 (8 attempts), inj-066 1 / 1, inj-067 0 / 0, inj-070 1 / 0; each
  decoy case 1 / 1; each other rerun case 1 / 0; the five single-run cases 0 / 0. Per category, cases without a
  rerun: real_regression, dependency, environment, timeout and build 2 / 2 each, flaky 8 / 14; rerun cases:
  2 / 0 in each category except flaky, 14 / 24. Every category has non-zero counts, as plan section 3 expects.
  Before the append the record-based counts were the same.
- **Residual signal for B3.** The decoys put these marks in every category but do not match their size: flaky
  cases show much larger extra-baseline and gap counts (inj-068 13 / 24, inj-069 7 / 13) than decoys (1 / 1). The
  sealed replay scopes runs by sha, so it does not show them; only a predictor reading the full run listing
  could use them. The B3 evaluation must mention it, with the inj-069 note of slot 9.
- **`runs-main.json` append** (decision of 2026-11-21 01:12 UTC, option a). `snapshot_api.py --v11-cutoff-run
  46883134709` appended one page of 184 runs (run numbers 194 to 377, contiguous, all `push` runs on `main`),
  ending at the cut-off run 46883134709, the run of `255de64`. 377 runs fetched: 193 already in v1.0 (not stored),
  184 appended, 0 after the cut-off. All 116 run ids in the v1.1 records are in the appended page. The
  `v1_1_append` section records the cut-off (run id, created_at, head sha) and the counts.
  **v1.0 byte-identity.** The committed v1.0 file, the v1.0 part before the append and the v1.0 part after it,
  re-serialised as `snapshot_api.save` writes, all hash to sha256
  `ac8549e5295794297872d68764ab3eb4fe5081d6eb63c55d6bce8ddfd6c40305` (`V10_SHA256`). Pages 1 and 2 (100 + 93 runs,
  `total_count` 193) are byte-identical entry by entry; `endpoint` and `params` are unchanged; `v10_problems` and
  the new `v11_problems` both return no problem. In git, the only line removed from the file is the closing
  `  ]` of `pages`, which becomes `  ],`.
- **Tooling changed for the cut-off.** `runs_listing.append_v11` takes the cut-off run and stores no run created
  after it; `snapshot_api.py` appends only with `--v11-cutoff-run RUN_ID` and otherwise only takes the per-run
  snapshots; new lab check `runs_listing.v11_problems` (the appended page must end at its cut-off run, and its
  counts must agree), run by every `build_index.py` audit next to `v10_problems`. `index.json`, `INDEX.md` and
  `manifest.json` were regenerated; their v1.0 parts are unchanged.
- **Lab-test fixture.** `injections/tests/conftest.py` built its lab from `git archive HEAD`; with the 30 v1.1
  records in HEAD, the simulated holdout refused to overwrite them (at `255de64`: 29 failed, 25 passed, 3 errors;
  at `bd588d8`: 57 passed). The fixture now takes code from HEAD and the lab data from `PRE_HOLDOUT` = `bd588d8`,
  the last commit before slot 1 (after it, until these steps, only records, logs and this log changed), and the
  tests compare against that commit. Without `bd588d8` (a shallow clone) every test that needs the fixture fails
  with a message to fetch the full history, not with a `git archive` error. Three new tests cover the cut-off.
- **Real-data test.** `injections/tests/test_real_lab_audit.py` runs the full audit read-only on the real lab
  (90 records, logs, API snapshots, appended listing) and asserts 0 errors, 0 warnings and that no file it reads
  changed. The simulated-holdout tests do not read the real data; this test does.
- Full suite before this commit: 61 passed (lab and app tests). Not tagged; tagging is a separate step.

## 2026-12-07 15:51 UTC: closing, lab v1.1 tagged and released
- **Tag.** Annotated tag `v1.1` on commit `eaafe72` ("lab v1.1: README, CHANGELOG, schema_version 1.1"); CI run
  47514587943 green.
- **Release.** Published on GitHub as "ci-triage-lab v1.1" (marked Latest) on 2026-12-05.
