"""Compose overlays, GIFs, comparison sheets, world-scale reference and gallery."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "Generated Assets"
SPECS = ROOT / "specs"
VIS = ROOT / "Visual Review"
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]
PXL = HERE / "pxl-out" / "sprites"
PB = HERE / "pb-out" / "frames"
ANIM = ROOT / "Validation" / "anim-frames.json"


def state_path(oid, sid, dr):
    return OUT / oid / sid / f"{oid}_{sid}_{dr}.png"


def overlay(im: Image.Image, kind: str, at, scale=1):
    p = PXL / f"{kind}.png"
    if not p.exists():
        return im
    ov = Image.open(p).convert("RGBA")
    if scale != 1:
        ov = ov.resize((ov.width * scale, ov.height * scale), Image.NEAREST)
    x = round(at[0] * im.width / 64 - ov.width / 2)
    y = round(at[1] * im.height / 64 - ov.height / 2)
    base = im.convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.alpha_composite(ov, (x, y))
    from PIL import ImageChops
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), base.getchannel("A")))
    base.alpha_composite(layer)
    return base


def ember(im, idx, alpha=255):
    p = PB / f"flicker-{'abcd'[idx % 4]}.png"
    ov = Image.open(p).convert("RGBA")
    if alpha < 255:
        a = ov.getchannel("A").point(lambda v: v * alpha // 255)
        ov.putalpha(a)
    x = round(im.width / 2 - ov.width / 2)
    y = round(im.height * 0.55 - ov.height / 2)
    base = im.convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.alpha_composite(ov, (x, y))
    from PIL import ImageChops
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), base.getchannel("A")))
    base.alpha_composite(layer)
    return base


def save_gif(paths, dst, duration=120):
    frames = [Image.open(p).convert("RGBA") for p in paths]
    frames[0].save(dst, save_all=True, append_images=frames[1:], duration=duration,
                   loop=0, disposal=2, transparency=0)


def sheet(oid, states, path, scale=2):
    cell, pad, lh = 64 * scale, 8, 18
    W = 8 * (cell + pad) + pad
    H = len(states) * (cell + lh + pad) + pad
    im = Image.new("RGBA", (W, H), (24, 24, 28, 255))
    d = ImageDraw.Draw(im)
    for r, (sid, label) in enumerate(states):
        y = pad + r * (cell + lh + pad)
        d.text((pad, y), f"{sid} — {label}", fill=(230, 230, 230, 255))
        for c, dr in enumerate(DIRS):
            x = pad + c * (cell + pad)
            sp = Image.open(state_path(oid, sid, dr)).convert("RGBA")
            sp = sp.resize((sp.width * scale, sp.height * scale), Image.NEAREST)
            im.alpha_composite(sp, (x + (cell - sp.width) // 2, y + lh + (cell - sp.height) // 2))
    im.save(path)


def main():
    sys.path.insert(0, str(HERE))
    import states
    states.write_all()
    (VIS / "previews").mkdir(parents=True, exist_ok=True)
    (VIS / "contact-sheets").mkdir(parents=True, exist_ok=True)
    (VIS / "gifs").mkdir(parents=True, exist_ok=True)
    # Apply PXL/Pixelbolt overlays to state sprites (new files, base renders retained).
    for s in states.STATES:
        oid, sid = s["object_id"], s["state_id"]
        ov = s["delta"].get("overlay")
        if not ov:
            continue
        for dr in DIRS:
            p = state_path(oid, sid, dr)
            im = Image.open(p).convert("RGBA")
            if ov["type"] == "ember":
                im = ember(im, 0)
            else:
                bb = im.getbbox()
                at = [(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2] if bb else ov["at"]
                im = overlay(im, ov["type"], at)
            im.save(p)
    # Enlarged previews.
    for s in states.STATES:
        oid, sid = s["object_id"], s["state_id"]
        for dr in DIRS:
            im = Image.open(state_path(oid, sid, dr)).convert("RGBA")
            im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(
                VIS / "previews" / f"{oid}_{sid}_{dr}_x8.png")
    # GIFs.
    anim = json.loads(ANIM.read_text())
    save_gif(anim["chest_open"], VIS / "gifs" / "chest_opening.gif")
    save_gif(anim["chest_close"], VIS / "gifs" / "chest_closing.gif")
    # Lantern ignition: unlit -> progressively brighter Pixelbolt ember -> lit.
    lit = Image.open(state_path("lantern", "lit", "s")).convert("RGBA")
    unlit = Image.open(state_path("lantern", "unlit", "s")).convert("RGBA")
    ign = [unlit]
    for i, a in enumerate((80, 140, 200, 255)):
        ign.append(ember(unlit if i < 2 else lit, i, a))
    ign += [lit, lit]
    ign[0].save(VIS / "gifs" / "lantern_ignition.gif", save_all=True,
                append_images=ign[1:], duration=140, loop=0, disposal=2, transparency=0)
    # Extinguishing: lit -> dim -> smoke.
    ext = [lit, ember(lit, 2, 120), unlit]
    for i in range(3):
        ext.append(overlay(unlit, "smoke", (32, 30 - i * 2)))
    ext[0].save(VIS / "gifs" / "lantern_extinguishing.gif", save_all=True,
                append_images=ext[1:], duration=160, loop=0, disposal=2, transparency=0)
    save_gif(anim["iron_heat"], VIS / "gifs" / "iron_heating.gif", duration=180)
    # Per-object state sheets.
    by = {}
    for s in states.STATES:
        by.setdefault(s["object_id"], []).append((s["state_id"], s["label"]))
    for oid, sts in by.items():
        sheet(oid, sts, VIS / "contact-sheets" / f"{oid}.png")
    # World-scale comparison with approved humanoid (separate reference, not attached).
    human = Image.open(ROOT.parent / "Experiment 0.5.2a" / "Generated Assets" /
                       "muscular_human_trail" / "muscular_human_trail.png").convert("RGBA")
    hj = json.loads((ROOT.parent / "Experiment 0.5.2a" / "Generated Assets" /
                     "muscular_human_trail" / "muscular_human_trail.json").read_text())
    fr = hj["frames"]["static_s_0"]["frame"]
    human = human.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
    picks = [("chest", "closed"), ("lantern", "lit"), ("mug", "full"), ("bucket", "water_filled"),
             ("fish", "cooked"), ("meat", "cooked"), ("sword", "intact"), ("log", "intact"),
             ("apple", "whole"), ("iron_ore", "ingot"), ("barrel", "closed"), ("sack", "full")]
    W, H = 96 + len(picks) * 72, 128
    world = Image.new("RGBA", (W, H), (24, 24, 28, 255))
    world.alpha_composite(human, (8, H - human.height - 8))
    d = ImageDraw.Draw(world)
    d.text((8, 4), "approved humanoid (reference only)", fill=(180, 180, 180, 255))
    for i, (oid, sid) in enumerate(picks):
        sp = Image.open(state_path(oid, sid, "s")).convert("RGBA")
        x = 96 + i * 72 + (72 - sp.width) // 2
        world.alpha_composite(sp, (x, H - sp.height - 8))
        d.text((96 + i * 72, 4), oid, fill=(180, 180, 180, 255))
    world.save(VIS / "world-scale.png")
    # Gallery.
    cards = []
    for oid, sts in by.items():
        rows = []
        for sid, label in sts:
            imgs = "".join(f'<img src="../Generated Assets/{oid}/{sid}/{oid}_{sid}_{dr}.png" title="{dr}">' for dr in DIRS)
            rows.append(f'<div class="r"><b>{label}</b><div class="row">{imgs}</div></div>')
        cards.append(f'<section><h2>{oid}</h2>{"".join(rows)}</section>')
    (VIS / "index.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>Pixel Art Lab 0.5.4b — Dynamic Object States</title>
<style>body{{background:#181a1f;color:#e8e8e8;font:14px system-ui;margin:24px}}h1{{font-size:22px}}h2{{font-size:16px;margin:18px 0 6px}}section{{border-top:1px solid #333;padding-bottom:8px}}.r{{margin:8px 0}}.row{{display:flex;gap:4px;flex-wrap:wrap}}img{{width:72px;height:72px;object-fit:contain;background:#222;border:1px solid #333;image-rendering:pixelated}}b{{display:block;color:#8bd3c7}}</style>
<h1>Pixel Art Lab 0.5.4b — Dynamic Object States</h1><p>12 objects · 36 states · 288 directional sprites · 4 transition GIFs.</p>
{''.join(cards)}""")
    # Manifest.
    manifest = {"schema": "pixel-art-lab/object-states@1", "experiment": "0.5.4b",
                "base_experiment": "0.5.4a", "objects": len(by), "states": len(states.STATES),
                "directions": DIRS, "sprites": len(states.STATES) * 8,
                "gifs": ["chest_opening", "chest_closing", "lantern_ignition",
                         "lantern_extinguishing", "iron_heating"],
                "items": [{"object_id": oid, "states": [
                    {"state_id": sid, "label": label,
                     "sprites": [f"Generated Assets/{oid}/{sid}/{oid}_{sid}_{d}.png" for d in DIRS]}
                    for sid, label in sts]} for oid, sts in by.items()]}
    (ROOT / "Validation" / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"objects": len(by), "states": len(states.STATES),
                      "sprites": len(states.STATES) * 8, "gifs": len(manifest["gifs"])}, indent=2))


if __name__ == "__main__":
    main()