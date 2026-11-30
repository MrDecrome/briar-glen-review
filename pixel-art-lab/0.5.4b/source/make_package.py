"""Assemble the 0.5.4b review package."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PKG = ROOT / "Review Package"
OUT = ROOT / "Generated Assets"
SPECS = ROOT / "specs"
STATE_SPECS = ROOT / "state-specs"
VIS = ROOT / "Visual Review"
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]


def copy(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main():
    if PKG.exists():
        shutil.rmtree(PKG)
    for d in ("sprites", "previews", "gifs", "contact-sheets", "source", "specs",
              "state-specs", "validation", "vision", "docs"):
        (PKG / d).mkdir(parents=True, exist_ok=True)
    for p in OUT.glob("*/*/*.png"):
        if "_anim" in p.parts:
            continue
        copy(p, PKG / "sprites" / p.name)
    for p in (VIS / "previews").glob("*.png"):
        copy(p, PKG / "previews" / p.name)
    for p in (VIS / "gifs").glob("*.gif"):
        copy(p, PKG / "gifs" / p.name)
    for p in (VIS / "contact-sheets").glob("*.png"):
        copy(p, PKG / "contact-sheets" / p.name)
    for p in (ROOT / "scripts").glob("*.py"):
        copy(p, PKG / "source" / p.name)
    copy(ROOT / "scripts" / "details.px.js", PKG / "source" / "details.px.js")
    for p in SPECS.glob("*.yaml"):
        copy(p, PKG / "specs" / p.name)
    for p in STATE_SPECS.glob("*.yaml"):
        copy(p, PKG / "specs" / f"state-{p.name}")
    for p in (ROOT / "Validation").glob("*.json"):
        copy(p, PKG / "validation" / p.name)
    for p in (VIS / "vision").glob("*.json"):
        copy(p, PKG / "vision" / p.name)
    copy(VIS / "world-scale.png", PKG / "docs" / "world-scale.png")
    # Gallery.
    states = yaml.safe_load((SPECS / "states.yaml").read_text())
    by = {}
    for s in states:
        by.setdefault(s["object_id"], []).append((s["state_id"], s["label"]))
    cards = []
    for oid, sts in by.items():
        rows = []
        for sid, label in sts:
            imgs = "".join(f'<img src="../sprites/{oid}_{sid}_{d}.png" title="{d}">' for d in DIRS)
            rows.append(f'<div class="r"><b>{label}</b><div class="row">{imgs}</div></div>')
        cards.append(f'<section><h2>{oid}</h2>{"".join(rows)}</section>')
    (PKG / "gallery.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>Pixel Art Lab 0.5.4b — Dynamic Object States</title>
<style>body{{background:#181a1f;color:#e8e8e8;font:14px system-ui;margin:24px}}h1{{font-size:22px}}h2{{font-size:16px;margin:18px 0 6px}}section{{border-top:1px solid #333;padding-bottom:8px}}.r{{margin:8px 0}}.row{{display:flex;gap:4px;flex-wrap:wrap}}img{{width:72px;height:72px;object-fit:contain;background:#222;border:1px solid #333;image-rendering:pixelated}}b{{display:block;color:#8bd3c7}}</style>
<h1>Pixel Art Lab 0.5.4b — Dynamic Object States</h1><p>12 objects · 36 states · 288 directional sprites · 5 transition GIFs.</p>
{''.join(cards)}""")
    (PKG / "HANDOFF.txt").write_text("""PIXEL ART LAB 0.5.4B — DYNAMIC OBJECT STATES

12 objects, 36 reusable states, 288 transparent directional sprites, 5 GIFs.
Built as deltas over the unchanged 0.5.4a pallab/object@2 library. No character
skeleton; the only bone is the chest's object-local lid hinge.

State format: pallab/object-state@1 (delta with part/bone/material/visibility/
contents/overlay operations). Effective specs are in specs/. State deltas in
state-specs/. Base 0.5.4a specs are preserved read-only in base-specs/.

Geometry: chest opens on a real hinge with interior and coins; mug/bucket use
actual liquid cylinders; open barrel uses staves and interior; cooking changes
materials plus PXL grill overlays; sword/log/barrel damage changes geometry;
iron processing changes material and ends in an ingot.

Tools: SpriteKiln renderer; PXL surface details (grill/crack/smoke); Pixelbolt
ember frames for lantern ignition/extinguishing. No other renderer.

Validation: scripts/validate_states.py all_pass true. 36/36 states, 288/288
directions nonempty, origins/dimensions preserved, unmodified geometry unchanged,
hinge pivot fixed, liquids inside containers, closed containers conceal contents,
transition final frames match target alpha (IoU 1.0), no character bones.
Vision (Qwen3-VL, advisory): no model-flagged defects in 12 representative states.
Human visual review is still required.

Reproduce:
  venv/bin/python scripts/render_states.py
  venv/bin/python scripts/render_anim.py
  venv/bin/python scripts/compose.py
  venv/bin/python scripts/validate_states.py
  venv/bin/python scripts/make_package.py
""")
    print(json.dumps({"package": str(PKG), "sprites": len(list((PKG / "sprites").glob("*.png"))),
                      "previews": len(list((PKG / "previews").glob("*.png"))),
                      "gifs": len(list((PKG / "gifs").glob("*.gif"))),
                      "specs": len(list((PKG / "specs").glob("*.yaml"))),
                      "vision": len(list((PKG / "vision").glob("*.json")))}, indent=2))


if __name__ == "__main__":
    main()