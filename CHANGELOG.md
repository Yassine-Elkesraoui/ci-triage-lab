# Changelog

## v1.1 (2026-12-02): the holdout, inj-061 to inj-090

`schema_version` 1.1. No v1.0 record, log, spec or API snapshot was changed.

**Added**
- 30 cases, inj-061 to inj-090, 5 per category, from fault families checked against the v1.0 mechanisms
  (`injections/holdout_plan.md`, section 1). Each was run to the plan fixed on 2026-11-20 before the first
  case ran, between 2026-11-23 and 2026-12-02, and each run is recorded in `injections/holdout_log.md`.
- Per case: record `injections/inj-NNN.json`, now with a `holdout` section (mode, family, attempts,
  same-commit run, extra runs); the failing logs, including run A, decoy and discarded attempts (56 files);
  `run.json` and `jobs.json` for all 116 referenced runs.
- 12 same-commit reruns (2 per category), 10 decoy discards (2 per non-flaky category), and discarded attempts
  in the flaky cases. All are listed in `holdout.extra_runs` and as unlabelled extras in `index.json`.
- `injections/api/runs-main.json`: the 184 runs on `main` from the holdout (run numbers 194 to 377) appended as
  a third page, with a `v1_1_append` section. The listing stops at run 46883134709, the run of `255de64`.
- `index.json`: `holdout_audit` (extra baseline runs and run-number gaps per case and category). `index.json`
  and `INDEX.md` show the family and the rerun marker for v1.1 cases.
- Tooling: `holdout_runner.py` (the v1.1 modes), `runs_listing.py` (the v1.0 part of the listing and the
  append), `maintenance/offline_check_v11.py` (post-holdout check of the logs), and `injections/tests/` (lab
  tooling tests, including a read-only audit of the real data).
- `flaky_measurements_v1.1.md`: local failure rates of four of the v1.1 flaky specs.

**Changed**
- `build_index.py` expects inj-001 to inj-090. Its audit adds the v1.1 checks and checks in every run that the
  v1.0 part of `runs-main.json` is byte-identical to v1.0 (sha256 `ac8549e5…`).
- `run_injection.py` runs ids above 060 through `holdout_runner.py` and refuses `--runs` for them.
- `snapshot_api.py` snapshots every v1.1 run, and appends to `runs-main.json` only with `--v11-cutoff-run`.
- README: v1.1 section, layout, record schema, evaluation notes and limitations.

**Known issues**
- 11 details in the notes of 7 v1.1 specs did not hold in CI; the holdout log lists them. No label is affected.
- Discarded attempts leave larger marks in two flaky cases than the decoys do in other categories, visible in
  the full run listing (README, v1.1 holdout).
- In real_regression, 3 of the 5 v1.1 cases share one family, against the plan's limit of 2 (plan section 1).
- On 2026-12-02 the per-commit run lookup (`runs_for_sha`: workflow runs filtered by `head_sha`) did not return
  the run for `8d0382f` for about 30 minutes, while fetching the run by id worked. On 2026-12-05 the lookup
  code of `255de64` and the current code (identical) both find it. Cause not established; most likely a GitHub
  API indexing delay (unconfirmed).

## v1.0 (2026-10-23)

First release: 60 labelled CI failures, inj-001 to inj-060, 10 in each of six categories, with job logs, API
snapshots and the run listing of `main`.
