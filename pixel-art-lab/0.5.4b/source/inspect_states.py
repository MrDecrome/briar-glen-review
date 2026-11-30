"""Advisory Qwen3-VL inspection of one representative state per object."""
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
PICK = {"chest": "open", "lantern": "lit", "mug": "full", "bucket": "water_filled",
        "fish": "cooked", "meat": "cooked", "sword": "broken", "log": "split",
        "apple": "bitten", "iron_ore": "ingot", "barrel": "open", "sack": "full"}


def main():
    VIS.mkdir(parents=True, exist_ok=True)
    for oid, sid in PICK.items():
        img = OUT / oid / sid / f"{oid}_{sid}_s.png"
        dst = VIS / f"{oid}.json"
        r = subprocess.run([str(PY), str(TOOL), str(img), "--scale", "8", "--max-size", "768", "--json"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            (VIS / f"{oid}.err").write_text(r.stderr)
            print(f"{oid} FAIL", flush=True)
            continue
        data = json.loads(r.stdout)
        dst.write_text(json.dumps(data, indent=2) + "\n")
        flags = {k: data.get(k) for k in ("floating_or_disconnected_geometry", "duplicate_objects",
                                          "clipping", "incorrect_orientation", "incorrect_equipment_placement")}
        print(f"{oid} {json.dumps(flags)}", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()