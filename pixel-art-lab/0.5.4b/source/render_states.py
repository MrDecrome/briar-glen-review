"""Render every 0.5.4b object state in eight directions with SpriteKiln."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SPECS = ROOT / "specs"
OUT = ROOT / "Generated Assets"
SK = Path(sys.executable).with_name("spritekiln")
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]


def render(oid: str, sid: str, o: dict) -> dict:
    spec = {
        "spritekiln": 1, "name": f"{oid}_{sid}", "kind": "character",
        "size": o["render"]["size"], "directions": DIRS,
        "camera": {"pitch": 38, "scale": 0.04, "center": o["render"]["camera_center"],
                   "supersample": 2, "coverage": 2},
        "shadow": None,
        "animations": {"static": {"frames": 1, "ms": 100, "channels": {}}},
        "parts": o["geometry"], "materials": o["materials"],
        "ramps": o["palette"]["ramps"],
    }
    if o.get("bones"):
        spec["bones"] = o["bones"]
    d = OUT / oid / sid
    d.mkdir(parents=True, exist_ok=True)
    if (d / "out").exists():
        shutil.rmtree(d / "out")
    (d / "spec.yaml").write_text(yaml.safe_dump(spec, sort_keys=False))
    cmd = [str(SK), "render", str(d / "spec.yaml"), "--out", str(d / "out"), "--backend", "numpy",
           "--dirs", ",".join(DIRS), "--jobs", "4", "--force"]
    r = subprocess.run(cmd, check=True, capture_output=True, text=True)
    (d / "render.log").write_text(r.stdout + r.stderr)
    qa = json.loads((d / "out" / "qa.json").read_text())
    if qa["errors"]:
        raise ValueError(f"{oid}/{sid}: {qa['errors']}")
    atlas = json.loads((d / "out" / f"{oid}_{sid}.json").read_text())
    im = Image.open(d / "out" / f"{oid}_{sid}.png").convert("RGBA")
    rows = []
    for dr in DIRS:
        fr = atlas["frames"][f"static_{dr}_0"]["frame"]
        crop = im.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
        p = d / f"{oid}_{sid}_{dr}.png"
        crop.save(p)
        rows.append({"direction": dr, "file": p.name, "size": list(crop.size),
                     "bbox": list(crop.getbbox()), "nonempty": bool(crop.getbbox())})
    return {"object_id": oid, "state_id": sid, "size": spec["size"],
            "qa_errors": len(qa["errors"]), "directions": rows}


def main() -> int:
    sys.path.insert(0, str(HERE))
    import states
    n = states.write_all()
    report = {"states": n, "directions": DIRS, "results": []}
    for s in states.STATES:
        oid, sid = s["object_id"], s["state_id"]
        o = yaml.safe_load((SPECS / f"{oid}__{sid}.yaml").read_text())
        report["results"].append(render(oid, sid, o))
    report["all_rendered"] = all(r["qa_errors"] == 0 and all(d["nonempty"] for d in r["directions"])
                                 for r in report["results"])
    report["sprite_count"] = sum(len(r["directions"]) for r in report["results"])
    (ROOT / "Validation").mkdir(exist_ok=True)
    (ROOT / "Validation" / "render-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"states": n, "sprites": report["sprite_count"],
                      "all_rendered": report["all_rendered"]}, indent=2))
    return 0 if report["all_rendered"] and n == 36 else 1


if __name__ == "__main__":
    sys.exit(main())