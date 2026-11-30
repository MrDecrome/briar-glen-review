"""Render transition frames used by the 0.5.4b GIFs (SpriteKiln only)."""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "Generated Assets" / "_anim"
SK = Path(sys.executable).with_name("spritekiln")


def frame(name: str, spec: dict, dr: str = "se") -> Path:
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    if (d / "out").exists():
        shutil.rmtree(d / "out")
    (d / "spec.yaml").write_text(yaml.safe_dump(spec, sort_keys=False))
    cmd = [str(SK), "render", str(d / "spec.yaml"), "--out", str(d / "out"), "--backend", "numpy",
           "--dirs", dr, "--jobs", "1", "--force"]
    r = subprocess.run(cmd, check=True, capture_output=True, text=True)
    (d / "render.log").write_text(r.stdout + r.stderr)
    qa = json.loads((d / "out" / "qa.json").read_text())
    if qa["errors"]:
        raise ValueError(f"{name}: {qa['errors']}")
    atlas = json.loads((d / "out" / f"{name}.json").read_text())
    im = Image.open(d / "out" / f"{name}.png").convert("RGBA")
    fr = atlas["frames"][f"static_{dr}_0"]["frame"]
    crop = im.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
    p = d / f"{name}_{dr}.png"
    crop.save(p)
    return p


def base(oid: str, sid: str) -> dict:
    return yaml.safe_load((ROOT / "specs" / f"{oid}__{sid}.yaml").read_text())


def to_spec(o: dict, name: str) -> dict:
    return {"spritekiln": 1, "name": name, "kind": "character", "size": o["render"]["size"],
            "directions": ["se"],
            "camera": {"pitch": 38, "scale": 0.04, "center": o["render"]["camera_center"],
                       "supersample": 2, "coverage": 2},
            "shadow": None,
            "animations": {"static": {"frames": 1, "ms": 100, "channels": {}}},
            "parts": o["geometry"], "materials": o["materials"],
            "ramps": o["palette"]["ramps"], **({"bones": o["bones"]} if o.get("bones") else {})}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    # Chest hinge sweep.
    for tag, angles in (("open", [0, -20, -38, -58, -78]), ("close", [-78, -58, -38, -20, 0])):
        paths = []
        for i, a in enumerate(angles):
            final = (tag == "open" and i == len(angles) - 1)
            o = base("chest", "open" if final else "closed")
            o["bones"]["lid_hinge"]["rot"] = [a, 0, 0]
            paths.append(str(frame(f"chest_{tag}_{i}", to_spec(o, f"chest_{tag}_{i}"))))
        manifest[f"chest_{tag}"] = paths
    # Iron heating sweep: material interpolation by state, not RGB filters.
    iron = [("raw", "raw_ore"), ("warm", "heated_ore"), ("hot", "heated_ore"), ("ingot", "ingot")]
    paths = []
    for i, (tag, sid) in enumerate(iron):
        o = base("iron_ore", sid)
        if tag == "warm":
            o["materials"]["state_body"] = {"ramp": "orange", "finish": "matte", "emissive": False}
            o["materials"]["state_vein"] = {"ramp": "copper", "finish": "metal", "emissive": False}
        paths.append(str(frame(f"iron_{tag}", to_spec(o, f"iron_{tag}"))))
    manifest["iron_heat"] = paths
    # Reference frames rendered with the same single-direction path.
    for key, oid, sid in (("chest_open", "chest", "open"), ("chest_close", "chest", "closed"),
                          ("iron_heat", "iron_ore", "ingot")):
        o = base(oid, sid)
        manifest[f"{key}_target"] = [str(frame(f"{key}_target", to_spec(o, f"{key}_target")))]
    (ROOT / "Validation" / "anim-frames.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: len(v) for k, v in manifest.items()}, indent=2))


if __name__ == "__main__":
    main()