"""Merge recent VNIBOR 6M rows into the stored history file data/interbank_6m.json.

Usage:
    python3 scripts/update_interbank.py /tmp/interbank_recent.json

The input is the `data` array from the Step 1 query (last ~60 days only):
    [{"date": "YYYY-MM-DD", "value": float}, ...]
Rows are validated (0 < value < 30) and merged by date (new value wins).
If the input file is missing, empty or invalid, the stored history is kept
unchanged, so the dashboard never loses the 6M series because of one bad run.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HIST = ROOT / "data" / "interbank_6m.json"


def load_history():
    if HIST.exists():
        try:
            return {str(x["date"])[:10]: float(x["value"]) for x in json.loads(HIST.read_text())}
        except Exception:
            pass
    return {}


def main():
    hist = load_history()
    before = len(hist)
    new = []
    if len(sys.argv) > 1:
        try:
            new = json.loads(Path(sys.argv[1]).read_text())
            if isinstance(new, dict):
                new = new.get("data", [])
        except Exception as e:
            print(f"WARNING: could not read {sys.argv[1]} ({e}); keeping stored history")
            new = []
    added = 0
    for x in new or []:
        try:
            d, v = str(x["date"])[:10], float(x["value"])
        except Exception:
            continue
        if 0 < v < 30:
            if d not in hist:
                added += 1
            hist[d] = v
    out = [{"date": d, "value": hist[d]} for d in sorted(hist)]
    HIST.write_text(json.dumps(out, separators=(",", ":")))
    last = out[-1] if out else None
    print(f"interbank_6m.json: {before} -> {len(out)} rows (+{added} new); last = {last}")
    if not new:
        print("WARNING: no recent rows merged -- dashboard will use stored history")


if __name__ == "__main__":
    main()
