"""Build previews, six category contact sheets, gallery, manifest."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "Generated Assets"
SPECS = ROOT / "specs"
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]
CATS = ["tool", "weapon", "resource", "food", "household", "container"]
CAT_NAMES = {"tool": "Tools", "weapon": "Weapons", "resource": "Resources", "food": "Food",
             "household": "Household", "container": "Containers"}


def load_objects():
    import yaml
    return {p.stem: yaml.safe_load(p.read_text()) for p in sorted(SPECS.glob("*.yaml")) if p.stem != "palette"}


def sheet(objs, path, scale=2):
    cell, pad, label_h = 64 * scale, 8, 18
    cols = 8
    rows = len(objs)
    W = cols * (cell + pad) + pad
    H = rows * (cell + label_h + pad) + pad
    im = Image.new("RGBA", (W, H), (24, 24, 28, 255))
    d = ImageDraw.Draw(im)
    for r, o in enumerate(objs):
        y = pad + r * (cell + label_h + pad)
        d.text((pad, y), f'{o["id"]}  {o["name"]}', fill=(230, 230, 230, 255))
        for c, dr in enumerate(DIRS):
            x = pad + c * (cell + pad)
            p = OUT / o["id"] / f'{o["id"]}_{dr}.png'
            sp = Image.open(p).convert("RGBA")
            sp = sp.resize((sp.width * scale, sp.height * scale), Image.NEAREST)
            im.alpha_composite(sp, (x + (cell - sp.width) // 2, y + label_h + (cell - sp.height) // 2))
    im.save(path)


def main():
    objs = load_objects()
    prev = ROOT / "Visual Review" / "previews"
    prev.mkdir(parents=True, exist_ok=True)
    for o in objs.values():
        for dr in DIRS:
            p = OUT / o["id"] / f'{o["id"]}_{dr}.png'
            sp = Image.open(p).convert("RGBA")
            sp.resize((sp.width * 8, sp.height * 8), Image.NEAREST).save(prev / f'{o["id"]}_{dr}_x8.png')
    by = defaultdict(list)
    for o in objs.values():
        by[o["category"]].append(o)
    sheets = ROOT / "Visual Review" / "contact-sheets"
    sheets.mkdir(parents=True, exist_ok=True)
    for cat in CATS:
        sheet(by[cat], sheets / f"{cat}.png")
    # gallery
    cards = []
    for o in objs.values():
        imgs = "".join(f'<img src="../Generated Assets/{o["id"]}/{o["id"]}_{dr}.png" title="{dr}">' for dr in DIRS)
        cards.append(f'<section><h2>{o["name"]} <small>{o["id"]} · {o["category"]}</small></h2><div class="row">{imgs}</div></section>')
    html = f"""<!doctype html><meta charset="utf-8"><title>Pixel Art Lab 0.5.4a — Object Library</title>
<style>body{{background:#181a1f;color:#e8e8e8;font:14px system-ui;margin:24px}}h1{{font-size:22px}}h2{{font-size:16px;margin:18px 0 6px}}small{{color:#999}}section{{border-top:1px solid #333;padding-bottom:8px}}.row{{display:flex;gap:6px;flex-wrap:wrap}}img{{width:96px;height:96px;object-fit:contain;background:#222;border:1px solid #333;image-rendering:pixelated}}</style>
<h1>Pixel Art Lab 0.5.4a — Universal Object Library</h1><p>37 objects · 8 directions · 296 transparent sprites · native 64 px, scale 0.04, pitch 38.</p>
{''.join(cards)}"""
    (ROOT / "Visual Review" / "index.html").write_text(html)
    manifest = {"schema": "pixel-art-lab/object-library@1", "experiment": "0.5.4a",
                "objects": len(objs), "directions": DIRS, "sprites": len(objs) * 8,
                "categories": {c: len(by[c]) for c in CATS},
                "items": [{"id": o["id"], "name": o["name"], "category": o["category"],
                           "dimensions": o["dimensions"], "grips": o["grips"],
                           "support_anchors": o["support_anchors"],
                           "containment_anchor": o["containment_anchor"],
                           "sprites": [f'Generated Assets/{o["id"]}/{o["id"]}_{d}.png' for d in DIRS]}
                          for o in objs.values()]}
    (ROOT / "Validation" / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"objects": len(objs), "sprites": len(objs) * 8,
                      "categories": manifest["categories"]}, indent=2))


if __name__ == "__main__":
    main()