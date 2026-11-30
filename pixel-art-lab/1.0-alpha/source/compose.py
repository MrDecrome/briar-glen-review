"""Multi-engine composition + animation events + game export.

Composites SpriteKiln character frames with Pixelbolt FX frames (frame-aligned to events)
and optional PXL props, producing ONE coordinated animation that genuinely combines engines.
"""
import os, json, math
from PIL import Image

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK_ANIMS = __import__("pallab.sk", fromlist=["ANIM_LIBRARY"]).ANIM_LIBRARY


def load_atlas(atlas_png, json_path):
    atlas = Image.open(atlas_png).convert("RGBA")
    with open(json_path) as source:
        jd = json.load(source)
    return atlas, jd["frames"]


def frame_images(atlas, frames, anim, direction):
    """Return [(image, duration_ms)] for an animation+direction (s,se,e,ne,n,nw,w,sw)."""
    out = []
    i = 0
    while True:
        key = f"{anim}_{direction}_{i}"
        if key not in frames:
            break
        fr = frames[key]["frame"]
        img = atlas.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
        out.append((img, frames[key].get("duration", 100)))
        i += 1
    return out


def event_frame_map(anim, durations):
    """Map frame index -> event name, from the animation template + frame durations."""
    block = SK_ANIMS.get(anim, {})
    ev = {}
    if "events" in block:  # channel anim: {frame: name}
        for k, v in block["events"].items():
            ev[int(k)] = v
    if "keys" in block:
        elapsed = 0
        starts = []
        t = 0
        for duration in durations:
            starts.append(t)
            t += duration
        for key in block["keys"]:
            if "event" in key and starts:
                idx = min(range(len(starts)), key=lambda i: abs(starts[i] - elapsed))
                ev[idx] = key["event"]
            elapsed += key["ms"]
    return ev


def _load_fx_frames(fx_out):
    fdir = os.path.join(fx_out, "frames")
    if not os.path.isdir(fdir):
        return []
    files = sorted([f for f in os.listdir(fdir) if f.endswith(".png")],
                   key=lambda s: int(s.rsplit("-", 1)[-1].split(".")[0]) if "-" in s else 0)
    return [Image.open(os.path.join(fdir, f)).convert("RGBA") for f in files]


def compose(char_atlas, char_json, anim, direction, fx_out=None, prop_png=None,
            prop_pos=None, outdir=".", name="composed"):
    atlas, frames = load_atlas(char_atlas, char_json)
    seq = frame_images(atlas, frames, anim, direction)
    if not seq:
        raise ValueError(f"no frames for {anim}/{direction}")
    W = max(im.width for im, _ in seq)
    H = max(im.height for im, _ in seq)
    fx = _load_fx_frames(fx_out) if fx_out else []
    prop = Image.open(prop_png).convert("RGBA") if prop_png else None
    ev = event_frame_map(anim, [d for _, d in seq])
    fx_start = min(ev.keys()) if ev else None
    composed = []
    for i, (im, dur) in enumerate(seq):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if prop is not None:
            pp = prop_pos or ((W - prop.width) // 2, H - prop.height)
            canvas.alpha_composite(prop, pp)
        canvas.alpha_composite(im, ((W - im.width) // 2, H - im.height))
        if fx and fx_start is not None and i >= fx_start:
            fxim = fx[(i - fx_start) % len(fx)]  # loop FX across the action window
            canvas.alpha_composite(fxim, ((W - fxim.width) // 2, H - fxim.height))
        composed.append((canvas, dur))
    # write composed sheet (row) + events.json
    os.makedirs(outdir, exist_ok=True)
    sheet = Image.new("RGBA", (W * len(composed), H), (0, 0, 0, 0))
    for i, (im, _) in enumerate(composed):
        sheet.alpha_composite(im, (i * W, 0))
    sheet_path = os.path.join(outdir, f"{name}.png")
    sheet.save(sheet_path)
    events = [{"frame": k, "event": v, "ms": sum(d for _, d in seq[:k])} for k, v in sorted(ev.items())]
    ev_path = os.path.join(outdir, f"{name}.events.json")
    json.dump({"animation": anim, "direction": direction, "frame_count": len(seq),
               "frame_ms": [d for _, d in seq], "events": events,
               "engines": {"character": "SpriteKiln", "fx": "Pixelbolt" if fx else None,
                           "prop": "PXL" if prop is not None else None}},
              open(ev_path, "w"), indent=2)
    tres_path = _write_tres(outdir, name, W, H, [d for _, d in seq])
    return {"sheet": sheet_path, "events": ev_path, "tres": tres_path, "frames": len(seq)}


def _write_tres(outdir, name, w, h, durations, loop=False):
    """Write real atlas textures; composed actions default to one-shot playback."""
    from pathlib import Path
    from .godot_export import export_tres
    metadata = {"frames": {
        f"{name}_s_{i}": {"frame": {"x": i*w, "y": 0, "w": w, "h": h}, "duration": duration}
        for i, duration in enumerate(durations)}}
    jp = Path(outdir) / f"{name}.json"
    jp.write_text(json.dumps(metadata, indent=2))
    p = str(Path(outdir) / f"{name}.tres")
    export_tres(str(Path(outdir) / f"{name}.png"), jp, p,
                atlas_res_path=f"{name}.png", loop_anims={name} if loop else set())
    return p
