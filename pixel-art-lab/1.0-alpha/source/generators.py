"""Pixel Art Lab 1.0 foundation generators.

Breadth-first procedural geometry using the existing SpriteKiln renderer.
No new rasterizer. All specs are editable YAML.
"""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

LAB = Path(__file__).resolve().parents[1]
OUT = LAB / "foundation" / "out"
SK = LAB / "venv" / "bin" / "spritekiln"
DIRS = ["se", "s", "sw", "w", "nw", "n", "ne", "e"]

RAMPS = {
    "skin": ["#2a1610", "#4a2a1c", "#6e4228", "#925c36", "#b67a48", "#d89a60"],
    "skin_dark": ["#1a1e18", "#2a3024", "#3a4430", "#4a563c", "#5a684a", "#6a7a58"],
    "hair": ["#1a1208", "#2a1c0e", "#3a2814", "#4a341c", "#5a4024", "#6a4c2c"],
    "cloth": ["#1a1a24", "#2a2a38", "#3a3a4c", "#4a4a60", "#5a5a74", "#6a6a88"],
    "leather": ["#1a0e08", "#2a180e", "#3a2214", "#4a2c1a", "#5a3620", "#6a4026"],
    "steel": ["#1b1e24", "#2c313a", "#3d4650", "#525d68", "#6b7883", "#8a97a0"],
    "gold": ["#3a2a08", "#5c4210", "#7e5c18", "#a07820", "#c2942c", "#e0b440"],
    "wood": ["#140c08", "#2f1d13", "#4d3120", "#6d4a2e", "#91683f", "#b88f5c"],
    "leaf": ["#0a1a08", "#122a10", "#1a3a18", "#244c20", "#2e5e28", "#387030"],
    "fur": ["#1a120c", "#2a1e14", "#3a2a1c", "#4a3624", "#5a422c", "#6a4e34"],
    "red": ["#2a0808", "#4a0e0e", "#6e1414", "#921c1c", "#b62424", "#d83232"],
    "blue": ["#0a1a2a", "#123048", "#1a4666", "#225c84", "#2a72a2", "#328ac0"],
    "green": ["#0a1a08", "#122a10", "#1a3a18", "#244c20", "#2e5e28", "#387030"],
    "stone": ["#1a1c27", "#2b2b3a", "#3c3b4d", "#514c62", "#615d79", "#716d8e"],
    "coal": ["#08090b", "#111318", "#1a1d23", "#24272e", "#2e323a", "#383d46"],
    "flame": ["#3a1a00", "#5c2a00", "#7e3a00", "#a04a00", "#c25a00", "#e86a00"],
    "water": ["#0a1a2a", "#123048", "#1a4666", "#225c84", "#2a72a2", "#328ac0"],
    "bread": ["#2a1a08", "#4a2e10", "#6e4418", "#925c20", "#b67428", "#d88c30"],
    "white": ["#3a3a3a", "#5a5a5a", "#7a7a7a", "#9a9a9a", "#bababa", "#dadada"],
    "glass": ["#0a1a1a", "#123030", "#1a4646", "#225c5c", "#2a7272", "#328888"],
}
MATS = {k: {"ramp": k, "finish": "matte"} for k in RAMPS}
MATS["steel"]["finish"] = "metal"
MATS["gold"]["finish"] = "metal"


def mat(name):
    return name


def box(c, half, m, **kw):
    return {"material": m, "prims": [{"box": {"c": c, "half": half, **kw}}]}


def sph(c, r, m, **kw):
    return {"material": m, "prims": [{"sphere": {"c": c, "r": r, **kw}}]}


def ell(c, r, m, **kw):
    return {"material": m, "prims": [{"ellipsoid": {"c": c, "r": r, **kw}}]}


def cyl(a, b, r, m, **kw):
    return {"material": m, "prims": [{"cylinder": {"a": a, "b": b, "r": r, **kw}}]}


def spec(oid, parts, size=64, cy=0.6):
    return {"schema": "pallab/asset@1", "id": oid, "category": "foundation",
            "geometry": parts, "materials": copy.deepcopy(MATS),
            "palette": {"ramps": copy.deepcopy(RAMPS)},
            "dimensions": [size / 100, size / 100, size / 100],
            "origin": [0, 0, 0], "ground_anchor": [0, 0, 0],
            "grips": {}, "support_anchors": {}, "containment_anchor": None,
            "render": {"size": size, "camera_center": [0, cy, 0]}}


def render(oid: str, s: dict, outroot: Path = OUT) -> dict:
    d = outroot / "sprites" / oid
    d.mkdir(parents=True, exist_ok=True)
    sp = {"spritekiln": 1, "name": oid, "kind": "character", "size": s["render"]["size"],
          "directions": DIRS,
          "camera": {"pitch": 38, "scale": 0.04, "center": s["render"]["camera_center"],
                     "supersample": 2, "coverage": 2},
          "shadow": None,
          "animations": {"static": {"frames": 1, "ms": 100, "channels": {}}},
          "parts": s["geometry"], "materials": s["materials"], "ramps": s["palette"]["ramps"]}
    if (d / "out").exists():
        shutil.rmtree(d / "out")
    (d / "spec.yaml").write_text(yaml.safe_dump(sp, sort_keys=False))
    r = subprocess.run([str(SK), "render", str(d / "spec.yaml"), "--out", str(d / "out"),
                        "--backend", "numpy", "--dirs", ",".join(DIRS), "--jobs", "4", "--force"],
                       check=True, capture_output=True, text=True)
    (d / "render.log").write_text(r.stdout + r.stderr)
    qa = json.loads((d / "out" / "qa.json").read_text())
    if qa["errors"]:
        raise ValueError(f"{oid}: {qa['errors']}")
    atlas = json.loads((d / "out" / f"{oid}.json").read_text())
    from PIL import Image
    im = Image.open(d / "out" / f"{oid}.png").convert("RGBA")
    rows = []
    for dr in DIRS:
        fr = atlas["frames"][f"static_{dr}_0"]["frame"]
        crop = im.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))
        crop.save(d / f"{oid}_{dr}.png")
        rows.append({"dir": dr, "bbox": list(crop.getbbox()), "size": list(crop.size)})
    return {"id": oid, "qa_errors": len(qa["errors"]), "directions": rows}


# ---------------- humanoid profiles ----------------
PROFILES = {
    "average_human": (1.0, 1.0, 1.0, "skin", "cloth"),
    "tall_slender": (1.12, 0.86, 1.08, "skin", "cloth"),
    "short_stocky": (0.88, 1.18, 0.92, "skin", "leather"),
    "muscular": (1.04, 1.28, 1.0, "skin", "cloth"),
    "heavy": (1.0, 1.34, 1.02, "skin", "cloth"),
    "dwarf": (0.78, 1.22, 0.82, "skin", "leather"),
    "elf": (1.08, 0.82, 1.04, "skin", "green"),
    "orc": (1.06, 1.30, 1.0, "skin_dark", "leather"),
    "goblin": (0.72, 0.78, 0.78, "skin_dark", "leather"),
    "halfling": (0.74, 0.92, 0.78, "skin", "cloth"),
    "skeleton": (1.0, 0.92, 1.0, "white", "cloth"),
    "undead": (1.0, 0.96, 1.0, "skin_dark", "cloth"),
}


def humanoid(oid, height, width, depth, skin, cloth):
    s = 1.0
    hip = 0.55 * height
    shoulder = 1.05 * height
    head = 1.42 * height
    parts = {
        "head": sph([0, head, 0], 0.16 * width, skin),
        "torso": box([0, shoulder - 0.22, 0], [0.20 * width, 0.28 * height, 0.12 * depth], cloth),
        "arm_l": cyl([-0.24 * width, shoulder - 0.05, 0], [-0.30 * width, hip + 0.05, 0.02], 0.045 * width, skin),
        "arm_r": cyl([0.24 * width, shoulder - 0.05, 0], [0.30 * width, hip + 0.05, 0.02], 0.045 * width, skin),
        "leg_l": cyl([-0.08 * width, hip, 0], [-0.09 * width, 0.08, 0], 0.055 * width, cloth),
        "leg_r": cyl([0.08 * width, hip, 0], [0.09 * width, 0.08, 0], 0.055 * width, cloth),
        "foot_l": box([-0.09 * width, 0.04, 0.04], [0.06, 0.04, 0.10], "leather"),
        "foot_r": box([0.09 * width, 0.04, 0.04], [0.06, 0.04, 0.10], "leather"),
        "hair": sph([0, head + 0.06, -0.02], 0.165 * width, "hair"),
    }
    return spec(oid, parts, 64, 0.8)


PROFESSIONS = ["blacksmith", "farmer", "miner", "fisherman", "carpenter", "hunter",
               "merchant", "guard", "knight", "archer", "mage", "rogue", "priest",
               "alchemist", "villager", "innkeeper", "noble", "bandit"]


def profession(oid, idx):
    s = humanoid(oid, 1.0, 1.0, 1.0, "skin", "cloth")
    s["geometry"]["apron"] = box([0, 0.72, 0.13], [0.16, 0.24, 0.02], "leather")
    s["geometry"]["belt"] = box([0, 0.62, 0], [0.21, 0.03, 0.13], "leather")
    s["category"] = "profession"
    s["profession"] = PROFESSIONS[idx]
    return s


# ---------------- creatures ----------------
QUADRUPEDS = ["wolf", "dog", "fox", "bear", "horse", "cow", "deer", "sheep", "goat",
              "pig", "boar", "cat", "tiger", "lion", "rabbit", "rat"]
BIRDS = ["chicken", "duck", "goose", "crow", "eagle", "owl", "pigeon", "turkey"]
ARTHROPODS = ["spider", "scorpion", "beetle", "ant", "centipede", "mantis"]
AQUATIC = ["small_fish", "large_fish", "salmon", "trout", "eel", "shark", "crab", "octopus"]
REPTILES = ["snake", "lizard", "crocodile", "turtle", "frog"]
FANTASY = ["slime", "dragon", "wyvern", "giant_spider", "giant_scorpion", "griffin",
           "golem", "treant", "elemental", "mimic", "ghost", "floating_magical"]


def quadruped(oid, bulk=1.0):
    parts = {
        "body": ell([0, 0.55, 0], [0.42 * bulk, 0.22 * bulk, 0.20 * bulk], "fur"),
        "head": sph([0.42 * bulk, 0.68, 0], 0.16 * bulk, "fur"),
        "snout": box([0.55 * bulk, 0.62, 0], [0.10, 0.06, 0.06], "fur"),
        "ear_l": box([0.40 * bulk, 0.82, 0.06], [0.03, 0.06, 0.02], "fur"),
        "ear_r": box([0.40 * bulk, 0.82, -0.06], [0.03, 0.06, 0.02], "fur"),
        "leg_fl": cyl([0.22 * bulk, 0.45, 0.10], [0.22 * bulk, 0.05, 0.10], 0.035, "fur"),
        "leg_fr": cyl([0.22 * bulk, 0.45, -0.10], [0.22 * bulk, 0.05, -0.10], 0.035, "fur"),
        "leg_bl": cyl([-0.22 * bulk, 0.45, 0.10], [-0.22 * bulk, 0.05, 0.10], 0.035, "fur"),
        "leg_br": cyl([-0.22 * bulk, 0.45, -0.10], [-0.22 * bulk, 0.05, -0.10], 0.035, "fur"),
        "tail": cyl([-0.40 * bulk, 0.58, 0], [-0.58 * bulk, 0.72, 0], 0.03, "fur"),
    }
    return spec(oid, parts, 64, 0.55)


def bird(oid):
    parts = {
        "body": ell([0, 0.42, 0], [0.20, 0.18, 0.14], "cloth"),
        "head": sph([0.16, 0.62, 0], 0.10, "cloth"),
        "beak": box([0.27, 0.60, 0], [0.06, 0.02, 0.02], "gold"),
        "wing_l": box([-0.02, 0.44, 0.14], [0.12, 0.06, 0.02], "cloth"),
        "wing_r": box([-0.02, 0.44, -0.14], [0.12, 0.06, 0.02], "cloth"),
        "leg_l": cyl([0.02, 0.26, 0.05], [0.02, 0.04, 0.05], 0.012, "gold"),
        "leg_r": cyl([0.02, 0.26, -0.05], [0.02, 0.04, -0.05], 0.012, "gold"),
    }
    return spec(oid, parts, 64, 0.5)


def arthropod(oid, legs=8):
    parts = {"body_a": sph([-0.12, 0.30, 0], 0.12, "coal"),
             "body_b": sph([0.02, 0.30, 0], 0.10, "coal"),
             "head": sph([0.16, 0.30, 0], 0.08, "coal")}
    for i in range(legs):
        z = -0.12 + (i % 4) * 0.08
        x = -0.08 + (i // 4) * 0.16
        parts[f"leg_{i}"] = cyl([x, 0.26, z], [x + 0.10, 0.02, z * 1.6], 0.010, "coal")
    return spec(oid, parts, 64, 0.35)


def aquatic(oid, bulk=1.0):
    parts = {"body": ell([0, 0.30, 0], [0.35 * bulk, 0.14 * bulk, 0.10 * bulk], "blue"),
             "tail": ell([-0.38 * bulk, 0.30, 0], [0.12, 0.10, 0.03], "blue"),
             "fin": box([0, 0.44, 0], [0.08, 0.06, 0.01], "blue")}
    return spec(oid, parts, 64, 0.35)


def reptile(oid):
    parts = {"body": ell([0, 0.30, 0], [0.36, 0.14, 0.14], "green"),
             "head": sph([0.38, 0.34, 0], 0.12, "green"),
             "tail": cyl([-0.34, 0.30, 0], [-0.58, 0.22, 0], 0.04, "green"),
             "leg_fl": cyl([0.18, 0.22, 0.10], [0.18, 0.02, 0.10], 0.025, "green"),
             "leg_fr": cyl([0.18, 0.22, -0.10], [0.18, 0.02, -0.10], 0.025, "green"),
             "leg_bl": cyl([-0.18, 0.22, 0.10], [-0.18, 0.02, 0.10], 0.025, "green"),
             "leg_br": cyl([-0.18, 0.22, -0.10], [-0.18, 0.02, -0.10], 0.025, "green")}
    return spec(oid, parts, 64, 0.35)


def fantasy(oid):
    if oid in ("slime", "ghost", "elemental", "floating_magical"):
        parts = {"body": ell([0, 0.28, 0], [0.30, 0.24, 0.26], "blue"),
                 "core": sph([0, 0.28, 0.02], 0.10, "flame")}
        return spec(oid, parts, 64, 0.35)
    if oid in ("golem", "treant"):
        parts = {"body": box([0, 0.45, 0], [0.24, 0.30, 0.16], "stone"),
                 "head": box([0, 0.82, 0], [0.14, 0.12, 0.12], "stone"),
                 "arm_l": box([-0.30, 0.45, 0], [0.06, 0.22, 0.06], "stone"),
                 "arm_r": box([0.30, 0.45, 0], [0.06, 0.22, 0.06], "stone"),
                 "leg_l": box([-0.10, 0.10, 0], [0.06, 0.12, 0.06], "stone"),
                 "leg_r": box([0.10, 0.10, 0], [0.06, 0.12, 0.06], "stone")}
        return spec(oid, parts, 64, 0.55)
    if oid in ("mimic",):
        parts = {"body": box([0, 0.25, 0], [0.26, 0.18, 0.20], "wood"),
                 "lid": box([0, 0.46, 0], [0.27, 0.04, 0.21], "wood"),
                 "teeth": box([0, 0.34, 0.18], [0.20, 0.02, 0.02], "white")}
        return spec(oid, parts, 64, 0.4)
    # dragon / wyvern / griffin / giant spider / giant scorpion
    parts = quadruped(oid, 1.25)["geometry"]
    parts["wing_l"] = box([-0.05, 0.72, 0.22], [0.20, 0.10, 0.02], "leather")
    parts["wing_r"] = box([-0.05, 0.72, -0.22], [0.20, 0.10, 0.02], "leather")
    return spec(oid, parts, 96, 0.7)


# ---------------- objects ----------------
OBJECTS = {
    "blacksmithing": ["anvil", "forge", "crucible", "tongs", "bellows", "grinding_wheel",
                      "quenching_trough", "mold", "metal_ingots", "unfinished_blade",
                      "finished_blade", "nails", "metal_scraps"],
    "carpentry": ["saw", "chisel", "mallet", "wooden_planks", "beams", "workbench", "wooden_joints"],
    "alchemy": ["potion_bottle", "flask", "mortar_pestle", "cauldron", "herbs", "mushrooms",
                "crystals", "scrolls", "magical_ingredients"],
    "farming": ["seeds", "wheat", "corn", "cabbage", "tomato", "pumpkin", "watering_can",
                "hay_bale", "farming_basket"],
    "fishing": ["hooks", "fishing_line", "net", "bait", "fish_species", "fishing_traps"],
    "furniture": ["table", "chair", "bench", "bed", "shelves", "cabinet", "desk", "stool",
                  "bookshelf", "counter", "wardrobe"],
    "misc": ["book", "map", "coins", "keys", "rope", "chains", "torch", "candle",
             "musical_instrument", "bag", "jewelry", "pottery"],
}


def object(oid, cat, idx):
    if cat == "furniture":
        parts = {"top": box([0, 0.40, 0], [0.24, 0.03, 0.18], "wood"),
                 "leg_l": box([-0.18, 0.20, 0.12], [0.03, 0.20, 0.03], "wood"),
                 "leg_r": box([0.18, 0.20, 0.12], [0.03, 0.20, 0.03], "wood"),
                 "leg_bl": box([-0.18, 0.20, -0.12], [0.03, 0.20, 0.03], "wood"),
                 "leg_br": box([0.18, 0.20, -0.12], [0.03, 0.20, 0.03], "wood")}
    elif cat == "alchemy":
        parts = {"body": sph([0, 0.18, 0], 0.12, "glass"),
                 "neck": cyl([0, 0.28, 0], [0, 0.36, 0], 0.03, "glass"),
                 "liquid": cyl([0, 0.06, 0], [0, 0.18, 0], 0.09, "flame")}
    elif cat == "farming":
        parts = {"body": ell([0, 0.16, 0], [0.16, 0.14, 0.12], "green"),
                 "stem": cyl([0, 0.28, 0], [0, 0.34, 0], 0.01, "green")}
    elif cat == "fishing":
        parts = {"body": ell([0, 0.14, 0], [0.18, 0.06, 0.08], "blue"),
                 "tail": ell([-0.20, 0.14, 0], [0.08, 0.06, 0.02], "blue")}
    elif cat == "blacksmithing":
        parts = {"body": box([0, 0.18, 0], [0.20, 0.12, 0.14], "steel"),
                 "top": box([0, 0.32, 0], [0.16, 0.03, 0.10], "steel")}
    elif cat == "carpentry":
        parts = {"body": box([0, 0.10, 0], [0.20, 0.04, 0.06], "wood"),
                 "handle": box([0.18, 0.12, 0], [0.06, 0.02, 0.02], "leather")}
    else:
        parts = {"body": box([0, 0.14, 0], [0.14, 0.12, 0.10], "cloth"),
                 "detail": box([0, 0.26, 0], [0.10, 0.02, 0.08], "gold")}
    s = spec(oid, parts, 64, 0.35)
    s["category"] = cat
    return s


# ---------------- buildings / vegetation / terrain ----------------
BUILDINGS = ["cottage", "blacksmith", "tavern", "inn", "farmhouse", "barn", "stable",
             "market", "store", "church", "library", "guild_hall", "warehouse", "castle",
             "watchtower", "mine_entrance", "mill", "fishing_hut"]
VEGETATION = ["oak", "birch", "pine", "spruce", "willow", "palm", "dead_tree", "stump",
              "bush", "grass_cluster", "flowers", "ferns", "mushrooms", "crops", "vines", "reeds"]
BIOMES = ["grasslands", "temperate_forest", "pine_forest", "swamp", "desert", "snow",
          "mountains", "caves", "coastline", "tropical_forest", "volcanic", "farmland",
          "magical_forest", "corrupted_wasteland"]


def building(oid, idx):
    parts = {"body": box([0, 0.45, 0], [0.45, 0.35, 0.35], "wood"),
             "roof": box([0, 0.88, 0], [0.50, 0.10, 0.40], "red"),
             "door": box([0, 0.20, 0.36], [0.10, 0.18, 0.02], "leather"),
             "window": box([0.25, 0.55, 0.36], [0.08, 0.08, 0.02], "gold")}
    s = spec(oid, parts, 96, 0.6)
    s["category"] = "building"
    return s


def vegetation(oid, idx):
    parts = {"trunk": cyl([0, 0, 0], [0, 0.55, 0], 0.06, "wood"),
             "canopy": ell([0, 0.75, 0], [0.30, 0.24, 0.26], "leaf")}
    s = spec(oid, parts, 96, 0.55)
    s["category"] = "vegetation"
    return s


def tile(oid, idx):
    parts = {"ground": box([0, 0.02, 0], [0.5, 0.02, 0.5], "leaf")}
    s = spec(oid, parts, 64, 0.1)
    s["category"] = "terrain"
    return s


def all_specs():
    out = {}
    for i, (name, (h, w, d, skin, cloth)) in enumerate(PROFILES.items()):
        out[name] = humanoid(name, h, w, d, skin, cloth)
    for i, p in enumerate(PROFESSIONS):
        out[f"profession_{p}"] = profession(f"profession_{p}", i)
    for i, n in enumerate(QUADRUPEDS):
        out[n] = quadruped(n, 1.0 + (i % 3) * 0.08)
    for n in BIRDS:
        out[n] = bird(n)
    for n in ARTHROPODS:
        out[n] = arthropod(n, 8 if n != "centipede" else 12)
    for n in AQUATIC:
        out[n] = aquatic(n, 1.2 if n in ("large_fish", "shark") else 1.0)
    for n in REPTILES:
        out[n] = reptile(n)
    for n in FANTASY:
        out[n] = fantasy(n)
    for cat, names in OBJECTS.items():
        for i, n in enumerate(names):
            out[n] = object(n, cat, i)
    for i, n in enumerate(BUILDINGS):
        out[f"building_{n}"] = building(f"building_{n}", i)
    for i, n in enumerate(VEGETATION):
        out[f"veg_{n}"] = vegetation(f"veg_{n}", i)
    for i, n in enumerate(BIOMES):
        out[f"tile_{n}"] = tile(f"tile_{n}", i)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    specs = all_specs()
    (LAB / "foundation" / "specs").mkdir(exist_ok=True)
    report = []
    for oid, s in specs.items():
        (LAB / "foundation" / "specs" / f"{oid}.yaml").write_text(yaml.safe_dump(s, sort_keys=False))
        report.append(render(oid, s))
    (LAB / "foundation" / "out" / "render-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"specs": len(specs), "sprites": len(specs) * 8,
                      "all_rendered": all(r["qa_errors"] == 0 for r in report)}, indent=2))


if __name__ == "__main__":
    main()