"""Benchmarks A-G: labeled contact sheets (technical + quantitative, no vision claims)."""
import os, sys, json, hashlib
from PIL import Image, ImageDraw, ImageFont
LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.expanduser("~/Desktop/Pixel Art Lab/Experiment 0.2-0.3")
sys.path.insert(0, LAB)
from pallab import compose

OUT = os.path.join(EXP, "Contact Sheets")
os.makedirs(OUT, exist_ok=True)


def _font(s=13):
    for p in ("/System/Library/Fonts/Supplemental/Arial.ttf",):
        if os.path.exists(p):
            return ImageFont.truetype(p, s)
    return ImageFont.load_default()


def montage(items, out, scale=2, cols=5, bg="#2b2b33"):
    imgs = []
    for path, label in items:
        im = Image.open(path).convert("RGBA")
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        imgs.append((im, label))
    cols = cols or len(imgs)
    rows = (len(imgs) + cols - 1) // cols
    cw = max(i.width for i, _ in imgs) + 12
    ch = max(i.height for i, _ in imgs) + 22
    sheet = Image.new("RGBA", (cw * cols, ch * rows), bg)
    d = ImageDraw.Draw(sheet); f = _font()
    for idx, (im, label) in enumerate(imgs):
        r, c = divmod(idx, cols)
        x, y = c * cw + 6, r * ch + 6
        for yy in range(y, y + im.height, 8):
            for xx in range(x, x + im.width, 8):
                d.rectangle([xx, yy, xx + 7, yy + 7], fill="#3a3a44" if (xx // 8 + yy // 8) % 2 == 0 else "#2f2f38")
        sheet.alpha_composite(im, (x, y))
        d.text((c * cw + 4, r * ch + ch - 18), label, fill="#e8e8f0", font=f)
    sheet.convert("RGB").save(out)
    return out


def first_frame(atlas_png, json_path, key):
    atlas = Image.open(atlas_png).convert("RGBA")
    jd = json.load(open(json_path))["frames"]
    fr = jd[key]["frame"]
    return atlas.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))


def char_path(cid):
    d = os.path.join(EXP, "Generated Characters", cid)
    return os.path.join(d, f"{cid}.png"), os.path.join(d, f"{cid}.json")


def run():
    res = {}
    # A: knight vs 0.1 blacksmith
    a_knight = os.path.join(EXP, "Generated Characters", "knight", "preview", "contact_idle.png")
    a_old = os.path.join(LAB, "bench", "A_character", "exp", "sk_review", "review.png")
    res["A"] = montage([(a_old, "0.1 SpriteKiln blacksmith"), (a_knight, "0.2 knight (spec-driven)")],
                       os.path.join(OUT, "A_single_vs_01.png"), scale=2, cols=2)
    # B: 10 silhouettes (idle_s_0)
    items = []
    for cid in ["knight","firemage","ranger","rogue","blacksmith","dwarf","orc","skeleton","elf","merchant"]:
        ap, jp = char_path(cid)
        p = os.path.join("/tmp", f"sil_{cid}.png")
        first_frame(ap, jp, "idle_s_0").save(p)
        items.append((p, cid))
    res["B"] = montage(items, os.path.join(OUT, "B_ten_silhouettes.png"), scale=3, cols=5)
    # C: walk across body types (first 4 frames each)
    items = []
    for cid in ["knight","dwarf","orc","skeleton"]:
        ap, jp = char_path(cid)
        atlas = Image.open(ap).convert("RGBA"); jd = json.load(open(jp))["frames"]
        for i in range(4):
            k = f"walk_s_{i}"
            if k in jd:
                fr = jd[k]["frame"]
                p = f"/tmp/w_{cid}_{i}.png"
                atlas.crop((fr["x"],fr["y"],fr["x"]+fr["w"],fr["y"]+fr["h"])).save(p)
                items.append((p, f"{cid} w{i}"))
    res["C"] = montage(items, os.path.join(OUT, "C_walk_bodytypes.png"), scale=2, cols=4)
    # D: equipment swap (knight sword vs axe), directional
    ks = os.path.join(EXP, "Generated Characters", "knight", "preview", "contact_idle.png")
    ka = os.path.join(LAB, "work", "exp02", "knight_axe", "preview", "contact_idle.png")
    res["D"] = montage([(ks,"knight + longsword/shield"),(ka,"knight + battle_axe (swap)")],
                       os.path.join(OUT, "D_equipment_swap.png"), scale=2, cols=2)
    # E: synchronized effects (composed demos)
    items = []
    for demo in ["fire_mage_attack","knight_sword_attack","blacksmith_hammering","orc_heavy_attack"]:
        p = os.path.join(EXP,"Combined Engine Demonstrations",demo,f"{demo}.png")
        if os.path.exists(p): items.append((p, demo))
    res["E"] = montage(items, os.path.join(OUT, "E_sync_effects.png"), scale=2, cols=2)
    # F: reproducibility (re-render knight to temp, compare atlas sha)
    import subprocess
    tmp = "/tmp/repro_knight"
    from pallab import sk, spec as S
    sp = S.load_spec(os.path.join(EXP,"Character Definitions","knight.yaml"))
    sk.render(sp, S.style_load(), tmp, size=64)
    h1 = hashlib.sha1(open(os.path.join(EXP,"Generated Characters","knight","knight.png"),"rb").read()).hexdigest()
    h2 = hashlib.sha1(open(os.path.join(tmp,"knight.png"),"rb").read()).hexdigest()
    res["F"] = {"deterministic": h1 == h2, "sha1": h1[:12]}
    # G: studio (app) — verified by launch in build; here note export presence
    res["G"] = {"studio_app": os.path.exists(os.path.join(EXP,"Pixel Art Lab.app")),
                "exports": os.path.isdir(os.path.join(EXP,"Game Engine Exports"))}
    json.dump(res, open(os.path.join(OUT,"_bench_index.json"),"w"), indent=2, default=str)
    print(json.dumps(res, indent=2, default=str))
    return res


if __name__ == "__main__":
    run()