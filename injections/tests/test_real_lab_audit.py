"""The real lab, as it is on disk, passes the full audit: all 90 records, their logs, API snapshots and the
appended run listing. Read-only: the records are loaded as ``build_index.main`` loads them, but only ``audit``
runs, so ``index.json``, ``INDEX.md`` and ``manifest.json`` are not regenerated, and the test checks that no
file it reads was changed.

Unlike the other lab tests, which simulate the holdout on the lab as it was before it, this one checks the
recorded holdout itself. It fails until the v1.1 records, their API snapshots and the appended
``api/runs-main.json`` are present together.
"""

from __future__ import annotations

import hashlib

import build_index
import runs_listing
from build_index import V11_IDS, load_json


def fingerprint() -> dict[str, str]:
    paths = [build_index.INDEX_JSON_PATH, build_index.INDEX_MD_PATH, build_index.MANIFEST_PATH,
             build_index.RUNS_MAIN_PATH, *sorted(build_index.INJECTIONS_DIR.glob("inj-*.json"))]
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}


def test_real_lab_passes_the_audit() -> None:
    before = fingerprint()
    categories = list(load_json(build_index.MANIFEST_PATH)["categories"])
    records = {path.stem: load_json(path) for path in sorted(build_index.INJECTIONS_DIR.glob("inj-*.json"))}
    specs = {path.stem: load_json(path) for path in sorted(build_index.SPECS_DIR.glob("inj-*.json"))}
    rank = {category: index for index, category in enumerate(categories)}
    entries = sorted((build_index.build_entry(records[case], specs.get(case)) for case in sorted(records)),
                     key=lambda e: (e["id"] in V11_IDS, rank.get(e["category"], len(rank)), e["id"]))

    assert sorted(records) == build_index.EXPECTED_IDS, "expected the 60 v1.0 and 30 v1.1 records"
    listing = load_json(build_index.RUNS_MAIN_PATH)
    assert runs_listing.is_appended(listing), "the v1.1 runs are not appended to api/runs-main.json"
    errors, warnings = build_index.audit(records, specs, entries, categories)
    assert errors == [], "\n".join(errors)
    assert warnings == [], "\n".join(warnings)
    assert fingerprint() == before, "the audit changed a file it should only read"
