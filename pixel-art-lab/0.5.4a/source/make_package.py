"""Assemble the isolated 0.5.4a review package for publish_review.py."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PKG = ROOT / "Review Package"
OUT = ROOT / "Generated Assets"
SPECS = ROOT / "specs"
VIS = ROOT / "Visual Review"
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]


def copy(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main():
    if PKG.exists():
        shutil.rmtree(PKG)
    for d in ("sprites", "previews", "contact-sheets", "source", "specs", "validation", "vision", "docs"):
        (PKG / d).mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*/*_*.png"):
        if p.name.endswith("_x8.png"):
            continue
        copy(p, PKG / "sprites" / p.name)
    for p in (VIS / "previews").glob("*.png"):
        copy(p, PKG / "previews" / p.name)
    for p in (VIS / "contact-sheets").glob("*.png"):
        copy(p, PKG / "contact-sheets" / p.name)
    for p in (ROOT / "scripts").glob("*.py"):
        copy(p, PKG / "source" / p.name)
    for p in SPECS.glob("*.yaml"):
        copy(p, PKG / "specs" / p.name)
    for p in (ROOT / "Validation").glob("*"):
        if p.is_file():
            copy(p, PKG / "validation" / p.name)
    for p in (VIS / "vision").glob("*.json"):
        copy(p, PKG / "vision" / p.name)
    # gallery with package-relative paths
    import yaml
    objs = [yaml.safe_load(p.read_text()) for p in sorted(SPECS.glob("*.yaml")) if p.stem != "palette"]
    cards = []
    for o in objs:
        imgs = "".join(f'<img src="../sprites/{o["id"]}_{d}.png" title="{d}">' for d in DIRS)
        cards.append(f'<section><h2>{o["name"]} <small>{o["id"]} · {o["category"]}</small></h2><div class="row">{imgs}</div></section>')
    (PKG / "gallery.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>Pixel Art Lab 0.5.4a — Object Library</title>
<style>body{{background:#181a1f;color:#e8e8e8;font:14px system-ui;margin:24px}}h1{{font-size:22px}}h2{{font-size:16px;margin:18px 0 6px}}small{{color:#999}}section{{border-top:1px solid #333;padding-bottom:8px}}.row{{display:flex;gap:6px;flex-wrap:wrap}}img{{width:96px;height:96px;object-fit:contain;background:#222;border:1px solid #333;image-rendering:pixelated}}</style>
<h1>Pixel Art Lab 0.5.4a — Universal Object Library</h1><p>37 objects · 8 directions · 296 transparent sprites · native 64 px, scale 0.04, pitch 38.</p>
{''.join(cards)}""")
    hand = """PIXEL ART LAB 0.5.4A — UNIVERSAL OBJECT LIBRARY

37 independent procedural objects, 8 directions each (296 transparent PNGs).
Built with the existing SpriteKiln renderer, approved camera (pitch 38, scale 0.04),
palette ramps and lighting. No character, skeleton, animation or external image model.

Categories: 7 tools, 6 weapons, 6 resources, 6 food, 6 household, 6 containers.
Each object has an editable pallab/object@2 spec, local origin, ground anchor,
dimensions, bounding volume, grips/support/containment anchors and category metadata.

Validation: 37/37 objects, 296/296 directions nonempty, no skeleton data,
no negative scales, anchors present, dimensions authored consistently.
Vision (Qwen3-VL, advisory): no model-flagged defects after one fish-tail correction.
Human visual review is still required before production use.

Do not attach these objects to approved humanoid bones. This collection is isolated
from production assets. Re-render: venv/bin/python scripts/render.py
Rebuild package: venv/bin/python scripts/package.py && venv/bin/python scripts/make_package.py
"""
    (PKG / "HANDOFF.txt").write_text(hand)
    print(json.dumps({"package": str(PKG), "sprites": len(list((PKG / "sprites").glob("*.png"))),
                      "previews": len(list((PKG / "previews").glob("*.png"))),
                      "specs": len(list((PKG / "specs").glob("*.yaml"))),
                      "vision": len(list((PKG / "vision").glob("*.json")))}, indent=2))


if __name__ == "__main__":
    main()