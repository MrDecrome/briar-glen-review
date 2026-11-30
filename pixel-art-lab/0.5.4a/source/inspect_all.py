"""Run Qwen3-VL advisory inspection for every object's south sprite."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "Generated Assets"
VIS = ROOT / "Visual Review" / "vision"
PY = Path(sys.executable)
TOOL = Path.home() / "pixel-art-lab/inspect_art.py"


def main():
    VIS.mkdir(parents=True, exist_ok=True)
    ids = sorted(p.parent.name for p in OUT.glob("*/*_s.png"))
    for i, oid in enumerate(ids, 1):
        img = OUT / oid / f"{oid}_s.png"
        dst = VIS / f"{oid}.json"
        if dst.exists() and dst.stat().st_size > 10:
            continue
        r = subprocess.run([str(PY), str(TOOL), str(img), "--scale", "8", "--max-size", "768", "--json"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            (VIS / f"{oid}.err").write_text(r.stderr)
            print(f"{i}/{len(ids)} {oid} FAIL", flush=True)
            continue
        try:
            data = json.loads(r.stdout)
        except json.JSONDecodeError:
            (VIS / f"{oid}.err").write_text(r.stdout + r.stderr)
            print(f"{i}/{len(ids)} {oid} BADJSON", flush=True)
            continue
        dst.write_text(json.dumps(data, indent=2) + "\n")
        flags = {k: data.get(k) for k in ("floating_or_disconnected_geometry", "duplicate_objects",
                                          "clipping", "incorrect_orientation", "incorrect_equipment_placement")}
        print(f"{i}/{len(ids)} {oid} " + json.dumps(flags), flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()