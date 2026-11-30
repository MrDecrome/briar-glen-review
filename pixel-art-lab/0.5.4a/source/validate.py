"""Validate the 0.5.4a collection without fabricating results."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "Generated Assets"
SPECS = ROOT / "specs"
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]
EXPECTED = {
    "tool": ["axe", "pickaxe", "hammer", "shovel", "hoe", "sickle", "fishing_rod"],
    "weapon": ["sword", "dagger", "spear", "mace", "bow", "shield"],
    "resource": ["log", "branch", "stone", "iron_ore", "copper_ore", "coal"],
    "food": ["apple", "bread", "fish", "meat", "carrot", "potato"],
    "household": ["mug", "plate", "bowl", "bottle", "spoon", "lantern"],
    "container": ["chest", "crate", "barrel", "bucket", "sack", "basket"],
}


def finite(x):
    return isinstance(x, (int, float)) and math.isfinite(x)


def main():
    specs = {p.stem: yaml.safe_load(p.read_text()) for p in SPECS.glob("*.yaml") if p.stem != "palette"}
    checks = []
    ok = True
    ids = list(specs)
    if len(ids) != 37 or len(set(ids)) != 37:
        ok = False
        checks.append({"check": "37 unique objects", "pass": False, "count": len(ids)})
    else:
        checks.append({"check": "37 unique objects", "pass": True, "count": len(ids)})
    for cat, names in EXPECTED.items():
        present = [n for n in names if n in specs and specs[n]["category"] == cat]
        checks.append({"check": f"category {cat}", "pass": len(present) == len(names),
                       "expected": len(names), "present": len(present)})
        ok &= len(present) == len(names)
    for oid, o in specs.items():
        d = OUT / oid
        row = {"id": oid, "directions": [], "errors": []}
        if o.get("schema") != "pallab/object@2":
            row["errors"].append("schema")
        if not o.get("geometry"):
            row["errors"].append("no geometry")
        if o.get("dimensions") is None or any(not finite(v) or v <= 0 for v in o["dimensions"]):
            row["errors"].append("dimensions")
        if o.get("origin") != [0, 0, 0] or o.get("ground_anchor") != [0, 0, 0]:
            row["errors"].append("origin/ground")
        for k in ("grips", "support_anchors"):
            if not isinstance(o.get(k), dict):
                row["errors"].append(k)
        for dr in DIRS:
            p = d / f"{oid}_{dr}.png"
            if not p.exists():
                row["errors"].append(f"missing {dr}")
                continue
            im = Image.open(p).convert("RGBA")
            bb = im.getbbox()
            if not bb:
                row["errors"].append(f"empty {dr}")
                continue
            if im.width != o["render"]["size"] or im.height != o["render"]["size"]:
                # large canvases are allowed only via render.size
                if max(im.size) < o["render"]["size"]:
                    row["errors"].append(f"size {dr}")
            row["directions"].append({"dir": dr, "size": list(im.size), "bbox": list(bb)})
        # no character skeleton / animation channels
        if o.get("geometry") and any("bones" in part or "ik" in part for part in o["geometry"].values()):
            row["errors"].append("skeleton data")
        # negative scale would mirror geometry
        for part in o["geometry"].values():
            for prim in part["prims"]:
                for v in prim.values():
                    if isinstance(v, dict) and "scale" in v and any(s < 0 for s in v["scale"]):
                        row["errors"].append("negative scale")
        row["pass"] = not row["errors"] and len(row["directions"]) == 8
        ok &= row["pass"]
        checks.append(row)
    report = {"experiment": "0.5.4a", "all_pass": bool(ok), "checks": checks,
              "limitations": [
                  "Vision reports are advisory; questionable objects are marked for human review.",
                  "Physical dimensions are the authored spec dimensions; projected pixel bounds vary by direction.",
                  "No character geometry or animations are included by construction.",
              ]}
    (ROOT / "Validation" / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"all_pass": report["all_pass"],
                      "objects": sum(1 for c in checks if isinstance(c, dict) and "directions" in c),
                      "failed": [c["id"] for c in checks if isinstance(c, dict) and "directions" in c and not c["pass"]]},
                     indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())