"""Summarise the 22-note real-world case study and verify its internal consistency.

Run from the repository root:
    python examples/summarize_case_study.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent / "case_study_22.json"


def main() -> int:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    notes = data["notes"]
    summary = data["summary"]
    stops = Counter(n["stop"] for n in notes)

    print("REAL-WORLD CASE STUDY:", data["case_study"])
    print("Source:", data["source"]["published_repository"])
    print("Positioning:", data["source"]["positioning"])
    print()
    print(f"Corpus: {data['source']['corpus_size']} notes -> shortlist: {len(notes)} notes")
    print(f"G1 cleared: {sum(1 for n in notes if n['G1']['status'] == 'pass')}/{len(notes)}")
    print("Sequential stop distribution:")
    for key in ("PASS", "G2", "G3", "G4"):
        print(f"  {key:<5} {stops[key]:>2}  {[n['id'] for n in notes if n['stop'] == key]}")
    print(f"G4 addendum reviewed: {summary['g4_addendum_reviewed']}; "
          f"out of scope: {summary['g4_addendum_out_of_scope']}; "
          f"re-entered diagnostic chain: {summary['reentered_diagnostic_chain']}")

    assert len(notes) == 22
    assert stops == Counter({"PASS": 3, "G2": 1, "G3": 16, "G4": 2})
    assert summary["g4_addendum_reviewed"] == 16
    assert summary["g4_addendum_out_of_scope"] == 16
    assert all("g4_addendum" in n for n in notes if n["stop"] == "G3")
    print("\nCONSISTENCY CHECK: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
