"""Validate 0.5.4b states with measured alpha/geometry checks."""
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageChops, ImageSequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "Generated Assets"
SPECS = ROOT / "specs"
BASE = ROOT / "base-specs"
VIS = ROOT / "Visual Review"
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]
REQUIRED = {
    "chest": ["closed", "opening", "open", "closing"],
    "lantern": ["unlit", "lit", "extinguishing"],
    "mug": ["empty", "half_full", "full"],
    "bucket": ["empty", "water_filled"],
    "fish": ["raw", "cooked", "burnt"],
    "meat": ["raw", "cooked", "burnt"],
    "sword": ["intact", "damaged", "broken"],
    "log": ["intact", "split", "firewood"],
    "apple": ["whole", "bitten", "core"],
    "iron_ore": ["raw_ore", "heated_ore", "ingot"],
    "barrel": ["closed", "open", "broken"],
    "sack": ["empty", "partially_filled", "full"],
}


def components(mask: np.ndarray):
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    sizes = []
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                q = deque([(y, x)])
                seen[y, x] = True
                n = 0
                while q:
                    cy, cx = q.popleft()
                    n += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
                sizes.append(n)
    return sorted(sizes, reverse=True)


def gif_last(path):
    im = Image.open(path)
    frames = [f.convert("RGBA") for f in ImageSequence.Iterator(im)]
    return frames[-1], len(frames)


def main():
    sys.path.insert(0, str(HERE))
    import states
    states.write_all()
    checks = []
    ok = True
    ids = [f'{s["object_id"]}/{s["state_id"]}' for s in states.STATES]
    checks.append({"check": "unique state identifiers", "pass": len(ids) == len(set(ids)),
                   "count": len(ids), "unique": len(set(ids))})
    ok &= len(ids) == len(set(ids))
    for oid, want in REQUIRED.items():
        have = [s["state_id"] for s in states.STATES if s["object_id"] == oid]
        p = all(w in have for w in want)
        checks.append({"check": f"required states {oid}", "pass": p,
                       "missing": [w for w in want if w not in have]})
        ok &= p
    for s in states.STATES:
        oid, sid = s["object_id"], s["state_id"]
        o = yaml.safe_load((SPECS / f"{oid}__{sid}.yaml").read_text())
        b = yaml.safe_load((BASE / f"{oid}.yaml").read_text())
        row = {"id": f"{oid}/{sid}", "directions": [], "errors": []}
        if o["origin"] != b["origin"] or o["ground_anchor"] != b["ground_anchor"]:
            row["errors"].append("origin/ground changed")
        if o["dimensions"] != b["dimensions"]:
            row["errors"].append("dimensions changed")
        delta = s["delta"]
        changed = set(delta.get("part_overrides", {})) | set(delta.get("add_parts", {})) | set(delta.get("remove_parts", []))
        for name, part in b["geometry"].items():
            if name not in changed:
                op = o["geometry"].get(name, {})
                if op.get("prims") != part.get("prims") or op.get("space") != part.get("space"):
                    row["errors"].append(f"unmodified geometry changed: {name}")
        for dr in DIRS:
            p = OUT / oid / sid / f"{oid}_{sid}_{dr}.png"
            if not p.exists():
                row["errors"].append(f"missing {dr}")
                continue
            im = Image.open(p).convert("RGBA")
            bb = im.getbbox()
            if not bb:
                row["errors"].append(f"empty {dr}")
                continue
            if bb[0] <= 0 or bb[1] <= 0 or bb[2] >= im.width or bb[3] >= im.height:
                row["errors"].append(f"clipping {dr}")
            mask = np.array(im.getchannel("A")) > 8
            comps = components(mask)
            if len(comps) > 1 and sum(comps) and comps[0] < 0.90 * sum(comps):
                row["errors"].append(f"disconnected {dr}: {len(comps)} components")
            row["directions"].append({"dir": dr, "size": list(im.size), "bbox": list(bb),
                                      "components": len(comps), "largest": comps[0] if comps else 0})
        # Closed containers must conceal contents.
        if (oid, sid) in (("chest", "closed"), ("barrel", "closed"), ("sack", "empty")):
            if delta.get("contents") or delta.get("add_parts"):
                row["errors"].append("closed state exposes contents")
        # Liquid must stay inside the authored container.
        if (oid, sid) in (("mug", "half_full"), ("mug", "full"), ("bucket", "water_filled")):
            liq = o["geometry"].get("liquid") or o["geometry"].get("water")
            if not liq:
                row["errors"].append("liquid geometry missing")
            else:
                top = max((pr.get("cylinder", {}).get("b", [0, 0, 0])[1] for pr in liq["prims"]), default=0)
                limit = 0.15 if oid == "mug" else 0.19
                if top > limit + 1e-6:
                    row["errors"].append(f"liquid above rim: {top} > {limit}")
        # Chest hinge pivot and sweep.
        if oid == "chest":
            bone = o.get("bones", {}).get("lid_hinge")
            if not bone or bone["pos"] != [0, 0.26, -0.14]:
                row["errors"].append("chest hinge pivot moved")
            if sid in ("opening", "closing") and bone["rot"][0] != -38:
                row["errors"].append("mid hinge angle wrong")
            if sid == "open" and bone["rot"][0] != -78:
                row["errors"].append("open hinge angle wrong")
        # No character skeleton.
        if any(k in o.get("bones", {}) for k in ("hand_L", "hand_R", "torso_rot", "root")):
            row["errors"].append("character bone present")
        row["pass"] = not row["errors"] and len(row["directions"]) == 8
        ok &= row["pass"]
        checks.append(row)
    # Animated transitions reach final states.
    anim = json.loads((ROOT / "Validation" / "anim-frames.json").read_text())
    for gif, key, target in (("chest_opening", "chest_open", ("chest", "open")),
                             ("chest_closing", "chest_close", ("chest", "closed")),
                             ("iron_heating", "iron_heat", ("iron_ore", "ingot"))):
        last = Image.open(anim[key][-1]).convert("RGBA")
        ref = Image.open(anim[f"{key}_target"][-1]).convert("RGBA")
        n = len(anim[key])
        la = np.array(last.getchannel("A")) > 8
        ra = np.array(ref.getchannel("A")) > 8
        inter = int((la & ra).sum())
        union = int((la | ra).sum())
        iou = inter / union if union else 0.0
        same = iou >= 0.98
        checks.append({"check": f"transition final {gif}", "pass": same, "frames": n,
                       "alpha_iou": round(iou, 4),
                       "target": f"{target[0]}/{target[1]}"})
        ok &= same
    report = {"experiment": "0.5.4b", "all_pass": bool(ok), "checks": checks,
              "limitations": [
                  "Vision is advisory; unresolved artistic defects are listed for human review.",
                  "Authored dimensions are constant; projected alpha bounds vary by direction.",
                  "GIF final-frame equality is checked against the rendered target state, not a hand-authored image.",
              ]}
    (ROOT / "Validation" / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    failed = [c["id"] for c in checks if isinstance(c, dict) and "directions" in c and not c["pass"]]
    print(json.dumps({"all_pass": report["all_pass"], "states": len(states.STATES),
                      "failed": failed}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())