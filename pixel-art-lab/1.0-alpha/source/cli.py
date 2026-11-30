"""pallab CLI — the `pixel-art-lab` command surface.

Commands:
  list                         write studio_manifest.json (characters/animations/directions)
  frames <char> <anim> <dir> <outdir>   extract per-frame PNGs + durations.json
  render <char> [--main X] [--offhand Y] [--anims a,b]   (re)generate a character
  equip <char> --main-hand X [--offhand Y]               swap equipment and re-render
  export <char> [--format godot|json]                    game-ready export
"""
import os, sys, json, argparse
from pathlib import Path
LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.expanduser("~/Desktop/Pixel Art Lab/Experiment 0.2-0.3")
sys.path.insert(0, LAB)
from pallab import spec as S, sk, compose
import yaml

DIRS = ["s", "se", "e", "ne", "n", "nw", "w", "sw"]


def _char(cid):
    if os.path.isfile(cid): return S.load_spec(cid)
    return S.load_spec(os.path.join(EXP, "Character Definitions", f"{cid}.yaml"))


def cmd_list():
    chars = []
    cdir = os.path.join(EXP, "Character Definitions")
    for f in sorted(os.listdir(cdir)):
        if f.endswith(".yaml"):
            sp = S.load_spec(os.path.join(cdir, f))
            chars.append({"id": sp["id"], "name": sp.get("name"),
                          "anims": sp.get("animations"), "rig": sp.get("rig"),
                          "palette": sp.get("palette")})
    man = {"characters": chars, "directions": DIRS,
           "animations": list(sk.ANIM_LIBRARY.keys())}
    p = os.path.join(EXP, "studio_manifest.json")
    json.dump(man, open(p, "w"), indent=2)
    print(p)
    return man


def cmd_frames(cid, anim, d, outdir):
    cdir = os.path.join(EXP, "Generated Characters", cid)
    atlas_p = os.path.join(cdir, f"{cid}.png"); json_p = os.path.join(cdir, f"{cid}.json")
    if not os.path.exists(atlas_p):
        # try regenerate
        sk.render(_char(cid), S.style_load(), cdir, size=64)
    atlas, frames = compose.load_atlas(atlas_p, json_p)
    seq = compose.frame_images(atlas, frames, anim, d)
    os.makedirs(outdir, exist_ok=True)
    for filename in os.listdir(outdir):
        if __import__("re").fullmatch(r"\d{3}\.png", filename): os.remove(os.path.join(outdir, filename))
    for i, (im, dur) in enumerate(seq):
        im.save(os.path.join(outdir, f"{i:03d}.png"))
    Path(outdir,"durations.json").write_text(json.dumps({"fps": 1000.0 / (seq[0][1] if seq else 100),
               "durations": [d for _, d in seq], "count": len(seq)}))
    print(json.dumps({"count": len(seq), "outdir": outdir}))
    return len(seq)


def cmd_render(cid, main=None, offhand=None, anims=None):
    sp = _char(cid)
    spec_path = cid if os.path.isfile(cid) else os.path.join(EXP,"Character Definitions",f"{cid}.yaml")
    cid = sp["id"]
    if main:
        sp["equipment"]["main_hand"] = main
    if offhand is not None:
        if offhand == "none":
            sp["equipment"].pop("offhand", None)
        else:
            sp["equipment"]["offhand"] = offhand
    if anims:
        sp["animations"] = anims.split(",")
    outdir = os.path.join(EXP, "Generated Characters", cid)
    rc, out, _ = sk.render(sp, S.style_load(), outdir, size=64)
    # persist spec if equipment changed
    if main or offhand is not None:
        yaml.safe_dump(sp, open(spec_path, "w"), sort_keys=False)
    print(json.dumps({"rc": rc, "ok": rc == 0})); return rc


def cmd_export(cid, fmt="godot"):
    cdir = os.path.join(EXP, "Generated Characters", cid)
    out = os.path.join(EXP, "Game Engine Exports", cid)
    os.makedirs(out, exist_ok=True)
    for f in [f"{cid}.png", f"{cid}.json"]:
        s = os.path.join(cdir, f)
        if os.path.exists(s):
            Path(out, f).write_bytes(Path(s).read_bytes())
    if fmt not in {"godot", "json"}:
        raise ValueError(f"unsupported export format: {fmt}")
    if fmt == "godot":
        from .godot_export import export_tres
        export_tres(os.path.join(out, f"{cid}.png"), os.path.join(out, f"{cid}.json"),
                    os.path.join(out, f"{cid}.tres"), atlas_res_path=f"{cid}.png")
    print(json.dumps({"export": out, "format": fmt})); return 0


def main():
    if sys.argv[1:3] == ["generate", "humanoid"]:
        from .humanoid.build import main as humanoid_main
        return humanoid_main(sys.argv[3:])
    if sys.argv[1:3] == ["generate", "geometry"]:
        import subprocess
        entry = Path.home() / "Desktop/Pixel Art Lab/Experiment 0.4.2/Editable Sources/render.py"
        if not entry.is_file():
            print(f"error: geometry renderer unavailable at {entry}", file=sys.stderr)
            return 2
        return subprocess.call([sys.executable, str(entry), *sys.argv[3:]])
    if sys.argv[1:3]==["character","generate"] and len(sys.argv)==4:return cmd_render(sys.argv[3])
    if len(sys.argv)>1 and (sys.argv[1] in {"generate","compose","validate"} or sys.argv[1:3]==["export","environment"]):
        from .environment_cli import main as environment_main
        try:return environment_main(sys.argv[1:])
        except (ValueError,KeyError,FileNotFoundError) as e:
            print(f"error: {e}",file=sys.stderr);return 2
    ap = argparse.ArgumentParser(prog="pixel-art-lab")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    f = sub.add_parser("frames"); f.add_argument("char"); f.add_argument("anim"); f.add_argument("dir"); f.add_argument("outdir")
    r = sub.add_parser("render"); r.add_argument("char"); r.add_argument("--main"); r.add_argument("--offhand"); r.add_argument("--anims")
    e = sub.add_parser("equip"); e.add_argument("char"); e.add_argument("--main-hand", dest="main"); e.add_argument("--offhand")
    x = sub.add_parser("export"); x.add_argument("char"); x.add_argument("--format", default="godot")
    a = ap.parse_args()
    if a.cmd == "list": cmd_list()
    elif a.cmd == "frames": cmd_frames(a.char, a.anim, a.dir, a.outdir)
    elif a.cmd == "render": return cmd_render(a.char, a.main, a.offhand, a.anims)
    elif a.cmd == "equip": return cmd_render(a.char, a.main, a.offhand)
    elif a.cmd == "export": cmd_export(a.char, a.format)


if __name__ == "__main__":
    sys.exit(main() or 0)