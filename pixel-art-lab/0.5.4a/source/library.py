"""Pixel Art Lab 0.5.4a — 37 independent procedural objects.

Local object space, base at y=0, no character or skeleton. One consistent
`pallab/object@2` format. Geometry is authored in the approved SpriteKiln
primitive/material/camera conventions.
"""
from __future__ import annotations

import copy
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
SPEC_DIR = HERE.parent / "specs"

RAMPS = {
    "wood": ["#140c08", "#2f1d13", "#4d3120", "#6d4a2e", "#91683f", "#b88f5c"],
    "wood_dark": ["#0d0907", "#1b120d", "#2a1b12", "#3a2618", "#4a3220", "#5c402a"],
    "steel": ["#1b1e24", "#2c313a", "#3d4650", "#525d68", "#6b7883", "#8a97a0"],
    "steel_dark": ["#101317", "#1a1e24", "#262b33", "#333941", "#404852", "#4d5662"],
    "edge": ["#5a6771", "#77868c", "#98abae", "#c6d2c9", "#e6efe6", "#ffffff"],
    "stone": ["#1a1c27", "#2b2b3a", "#3c3b4d", "#514c62", "#615d79", "#716d8e"],
    "stone_dark": ["#101116", "#1a1b22", "#25262f", "#31333d", "#3e404b", "#4b4d59"],
    "copper": ["#2a1408", "#4a2410", "#6e3518", "#8f4a22", "#b06230", "#d07a42"],
    "gold": ["#3a2a08", "#5c4210", "#7e5c18", "#a07820", "#c2942c", "#e0b440"],
    "coal": ["#08090b", "#111318", "#1a1d23", "#24272e", "#2e323a", "#383d46"],
    "red": ["#2a0808", "#4a0e0e", "#6e1414", "#921c1c", "#b62424", "#d83232"],
    "green": ["#0a1a08", "#122a10", "#1a3a18", "#244c20", "#2e5e28", "#387030"],
    "orange": ["#2a1204", "#4a2008", "#6e300c", "#924010", "#b65414", "#d86818"],
    "bread": ["#2a1a08", "#4a2e10", "#6e4418", "#925c20", "#b67428", "#d88c30"],
    "meat": ["#2a0a0a", "#4a1010", "#6e1616", "#921c1c", "#b62222", "#d82828"],
    "fish": ["#18262d", "#283a42", "#395059", "#4c6872", "#5b7f8c", "#6a95a4"],
    "clay": ["#2a1610", "#4a2618", "#6e3a20", "#924e28", "#b66230", "#d87638"],
    "glass": ["#0a1a1a", "#123030", "#1a4646", "#225c5c", "#2a7272", "#328888"],
    "flame": ["#3a1a00", "#5c2a00", "#7e3a00", "#a04a00", "#c25a00", "#e86a00"],
    "cloth": ["#1a1a1a", "#2a2a2a", "#3a3a3a", "#4a4a4a", "#5a5a5a", "#6a6a6a"],
    "leather": ["#1a0e08", "#2a180e", "#3a2214", "#4a2c1a", "#5a3620", "#6a4026"],
    "white": ["#3a3a3a", "#5a5a5a", "#7a7a7a", "#9a9a9a", "#bababa", "#dadada"],
    "dark": ["#050506", "#0a0a0c", "#0f0f12", "#141418", "#19191e", "#1e1e24"],
    "iron": ["#1a1c20", "#2a2d32", "#3a3d44", "#4a4d56", "#5a5d68", "#6a6d78"],
}

MATS = {
    "wood": {"ramp": "wood", "finish": "matte"},
    "wood_dark": {"ramp": "wood_dark", "finish": "matte"},
    "steel": {"ramp": "steel", "finish": "metal"},
    "steel_dark": {"ramp": "steel_dark", "finish": "metal"},
    "edge": {"ramp": "edge", "finish": "metal"},
    "stone": {"ramp": "stone", "finish": "matte"},
    "stone_dark": {"ramp": "stone_dark", "finish": "matte"},
    "copper": {"ramp": "copper", "finish": "metal"},
    "gold": {"ramp": "gold", "finish": "metal"},
    "coal": {"ramp": "coal", "finish": "matte"},
    "red": {"ramp": "red", "finish": "matte"},
    "green": {"ramp": "green", "finish": "matte"},
    "orange": {"ramp": "orange", "finish": "matte"},
    "bread": {"ramp": "bread", "finish": "matte"},
    "meat": {"ramp": "meat", "finish": "matte"},
    "fish": {"ramp": "fish", "finish": "matte"},
    "clay": {"ramp": "clay", "finish": "matte"},
    "glass": {"ramp": "glass", "finish": "matte"},
    "flame": {"ramp": "flame", "finish": "matte", "emissive": True},
    "cloth": {"ramp": "cloth", "finish": "matte"},
    "leather": {"ramp": "leather", "finish": "matte"},
    "white": {"ramp": "white", "finish": "matte"},
    "dark": {"ramp": "dark", "finish": "matte"},
    "iron": {"ramp": "iron", "finish": "metal"},
}


def box(c, half, mat, **kw):
    return {"material": mat, "prims": [{"box": {"c": c, "half": half, **kw}}]}


def cyl(a, b, r, mat, **kw):
    return {"material": mat, "prims": [{"cylinder": {"a": a, "b": b, "r": r, **kw}}]}


def sph(c, r, mat, **kw):
    return {"material": mat, "prims": [{"sphere": {"c": c, "r": r, **kw}}]}


def ell(c, r, mat, **kw):
    return {"material": mat, "prims": [{"ellipsoid": {"c": c, "r": r, **kw}}]}


def ext(c, depth, poly, mat, rot=None, **kw):
    d = {"c": c, "depth": depth, "profile": {"polygon": poly}, **kw}
    if rot:
        d["rot"] = rot
    return {"material": mat, "prims": [{"extrude": d}]}


def obj(oid, name, cat, parts, dims, grips=None, support=None, contain=None, size=64, cy=0.45):
    return {
        "schema": "pallab/object@2", "id": oid, "name": name, "category": cat,
        "geometry": parts, "materials": copy.deepcopy(MATS),
        "palette": {"ramps": copy.deepcopy(RAMPS)},
        "dimensions": dims, "origin": [0, 0, 0], "ground_anchor": [0, 0, 0],
        "grips": grips or {}, "support_anchors": support or {},
        "containment_anchor": contain, "interactions": [], "sockets": [],
        "occlusion": "depth", "render": {"size": size, "camera_center": [0, cy, 0]},
    }


OBJECTS = {}


def add(o):
    OBJECTS[o["id"]] = o


# TOOLS
add(obj("axe", "Axe", "tool", {
    "haft": cyl([0, 0, 0], [0, 0.92, 0], 0.024, "wood"),
    "head": box([0, 0.86, 0.02], [0.05, 0.08, 0.10], "steel"),
    "edge": ext([0, 0.86, 0.13], 0.05, [[-0.10, 0.10], [0.10, 0.06], [0.10, -0.06], [-0.10, -0.10]], "edge", rot=[0, 1.5708, 0]),
}, [0.35, 1.0, 0.35], grips={"primary": [0, 0.10, 0], "secondary": [0, 0.34, 0]}, size=96, cy=0.55))
add(obj("pickaxe", "Pickaxe", "tool", {
    "haft": cyl([0, 0, 0], [0, 0.95, 0], 0.024, "wood"),
    "head": box([0, 0.90, 0], [0.06, 0.06, 0.28], "steel"),
    "tip_l": ext([-0.26, 0.90, 0], 0.05, [[-0.10, 0.03], [0.10, 0.03], [0.0, -0.10]], "steel", rot=[0, 1.5708, 0]),
    "tip_r": ext([0.26, 0.90, 0], 0.05, [[-0.10, 0.03], [0.10, 0.03], [0.0, -0.10]], "steel", rot=[0, 1.5708, 0]),
}, [0.7, 1.0, 0.3], grips={"primary": [0, 0.10, 0], "secondary": [0, 0.34, 0]}, size=96, cy=0.55))
add(obj("hammer", "Hammer", "tool", {
    "haft": cyl([0, 0, 0], [0, 0.78, 0], 0.024, "wood"),
    "head": box([0, 0.80, 0], [0.14, 0.08, 0.08], "steel"),
    "face": box([0.15, 0.80, 0], [0.03, 0.09, 0.09], "steel_dark"),
}, [0.4, 0.9, 0.25], grips={"primary": [0, 0.10, 0]}, size=64))
add(obj("shovel", "Shovel", "tool", {
    "haft": cyl([0, 0.10, 0], [0, 0.95, 0], 0.022, "wood"),
    "blade": ext([0, 0.08, 0.02], 0.04, [[-0.12, 0.10], [0.12, 0.10], [0.10, -0.10], [-0.10, -0.10]], "steel", rot=[0, 1.5708, 0]),
    "grip": box([0, 0.98, 0], [0.08, 0.02, 0.02], "wood_dark"),
}, [0.3, 1.0, 0.3], grips={"primary": [0, 0.20, 0], "secondary": [0, 0.55, 0]}, size=96, cy=0.55))
add(obj("hoe", "Hoe", "tool", {
    "haft": cyl([0, 0, 0], [0, 0.95, 0], 0.022, "wood"),
    "blade": box([0, 0.06, 0.10], [0.10, 0.04, 0.06], "steel"),
}, [0.3, 1.0, 0.3], grips={"primary": [0, 0.15, 0], "secondary": [0, 0.50, 0]}, size=96, cy=0.55))
add(obj("sickle", "Sickle", "tool", {
    "handle": cyl([0, 0, 0], [0, 0.55, 0], 0.022, "wood"),
    "blade": ext([0, 0.55, 0], 0.04, [[0.0, 0.0], [0.10, 0.18], [0.28, 0.22], [0.34, 0.10], [0.24, 0.02], [0.10, 0.06]], "steel", rot=[0, 1.5708, 0]),
}, [0.4, 0.8, 0.2], grips={"primary": [0, 0.10, 0]}, size=64))
add(obj("fishing_rod", "Fishing Rod", "tool", {
    "rod": cyl([0, 0, 0], [0, 1.20, 0], 0.012, "wood_dark"),
    "reel": sph([0.05, 0.20, 0], 0.05, "steel"),
    "grip": cyl([0, 0.02, 0], [0, 0.18, 0], 0.020, "leather"),
}, [0.2, 1.3, 0.2], grips={"primary": [0, 0.10, 0]}, size=96, cy=0.65))

# WEAPONS
add(obj("sword", "Sword", "weapon", {
    "blade": box([0, 0.55, 0], [0.035, 0.42, 0.012], "steel"),
    "tip": ext([0, 0.97, 0], 0.02, [[-0.035, 0.0], [0.035, 0.0], [0.0, 0.12]], "edge"),
    "guard": box([0, 0.14, 0], [0.14, 0.02, 0.02], "gold"),
    "grip": cyl([0, 0.02, 0], [0, 0.14, 0], 0.018, "leather"),
    "pommel": sph([0, 0.0, 0], 0.025, "gold"),
}, [0.3, 1.1, 0.1], grips={"primary": [0, 0.08, 0]}, size=96, cy=0.55))
add(obj("dagger", "Dagger", "weapon", {
    "blade": box([0, 0.28, 0], [0.030, 0.22, 0.010], "steel"),
    "tip": ext([0, 0.50, 0], 0.02, [[-0.030, 0.0], [0.030, 0.0], [0.0, 0.10]], "edge"),
    "guard": box([0, 0.08, 0], [0.09, 0.015, 0.015], "steel_dark"),
    "grip": cyl([0, 0.0, 0], [0, 0.08, 0], 0.016, "leather"),
}, [0.2, 0.6, 0.08], grips={"primary": [0, 0.04, 0]}, size=64))
add(obj("spear", "Spear", "weapon", {
    "shaft": cyl([0, 0, 0], [0, 1.35, 0], 0.014, "wood"),
    "tip": ext([0, 1.35, 0], 0.03, [[-0.05, 0.0], [0.05, 0.0], [0.0, 0.18]], "steel"),
    "bind": cyl([0, 1.28, 0], [0, 1.35, 0], 0.020, "leather"),
}, [0.15, 1.55, 0.15], grips={"primary": [0, 0.15, 0], "secondary": [0, 0.55, 0]}, size=96, cy=0.75))
add(obj("mace", "Mace", "weapon", {
    "haft": cyl([0, 0, 0], [0, 0.70, 0], 0.020, "wood"),
    "head": sph([0, 0.78, 0], 0.11, "steel_dark"),
    "spike": box([0, 0.90, 0], [0.02, 0.06, 0.02], "steel"),
}, [0.3, 0.95, 0.3], grips={"primary": [0, 0.10, 0]}, size=64))
add(obj("bow", "Bow", "weapon", {
    "limb": ext([0, 0.55, 0], 0.03, [[-0.02, -0.45], [0.10, -0.30], [0.14, 0.0], [0.10, 0.30], [-0.02, 0.45], [0.02, 0.0]], "wood", rot=[0, 1.5708, 0]),
    "string": cyl([0.02, 0.10, 0], [0.02, 1.00, 0], 0.004, "white"),
}, [0.2, 1.1, 0.1], grips={"primary": [0.04, 0.55, 0]}, size=96, cy=0.55))
add(obj("shield", "Shield", "weapon", {
    "body": ext([0, 0.45, 0], 0.06, [[-0.22, 0.30], [0.22, 0.30], [0.26, 0.0], [0.0, -0.32], [-0.26, 0.0]], "wood"),
    "boss": sph([0, 0.45, 0.05], 0.06, "steel"),
    "rim": ext([0, 0.45, 0.0], 0.07, [[-0.24, 0.32], [0.24, 0.32], [0.28, 0.0], [0.0, -0.34], [-0.28, 0.0]], "steel_dark"),
}, [0.55, 0.7, 0.1], grips={"primary": [0, 0.45, -0.04]}, size=64))

# RESOURCES
add(obj("log", "Log", "resource", {
    "body": cyl([-0.30, 0.12, 0], [0.30, 0.12, 0], 0.12, "wood"),
    "end": cyl([0.30, 0.12, 0], [0.32, 0.12, 0], 0.125, "wood_dark"),
}, [0.7, 0.25, 0.25], support={"ground": [0, 0, 0]}, size=64))
add(obj("branch", "Branch", "resource", {
    "body": cyl([-0.25, 0.06, 0], [0.25, 0.14, 0], 0.025, "wood_dark"),
    "twig": cyl([0.05, 0.10, 0], [0.12, 0.22, 0], 0.012, "wood"),
}, [0.6, 0.25, 0.1], size=64))
add(obj("stone", "Stone", "resource", {
    "body": ell([0, 0.10, 0], [0.18, 0.10, 0.14], "stone"),
}, [0.4, 0.2, 0.3], size=64))
add(obj("iron_ore", "Iron Ore", "resource", {
    "body": ell([0, 0.10, 0], [0.18, 0.10, 0.14], "stone_dark"),
    "vein": box([0.02, 0.14, 0.10], [0.06, 0.04, 0.02], "copper"),
}, [0.4, 0.2, 0.3], size=64))
add(obj("copper_ore", "Copper Ore", "resource", {
    "body": ell([0, 0.10, 0], [0.18, 0.10, 0.14], "stone"),
    "vein": box([-0.02, 0.14, 0.10], [0.06, 0.04, 0.02], "copper"),
}, [0.4, 0.2, 0.3], size=64))
add(obj("coal", "Coal", "resource", {
    "body": ell([0, 0.10, 0], [0.16, 0.10, 0.13], "coal"),
}, [0.35, 0.2, 0.3], size=64))

# FOOD
add(obj("apple", "Apple", "food", {
    "body": sph([0, 0.10, 0], 0.10, "red"),
    "stem": cyl([0, 0.18, 0], [0, 0.24, 0], 0.008, "wood_dark"),
    "leaf": box([0.04, 0.22, 0], [0.03, 0.01, 0.02], "green"),
}, [0.22, 0.26, 0.22], size=64))
add(obj("bread", "Bread", "food", {
    "body": ell([0, 0.08, 0], [0.18, 0.08, 0.10], "bread"),
}, [0.4, 0.16, 0.22], size=64))
add(obj("fish", "Fish", "food", {
    "body": ell([0, 0.08, 0], [0.18, 0.06, 0.08], "fish"),
    "tail": ext([-0.15, 0.08, 0], 0.03, [[0.02, 0.0], [-0.10, 0.09], [-0.10, -0.09]], "fish", rot=[0, 1.5708, 0]),
}, [0.4, 0.16, 0.1], size=64))
add(obj("meat", "Meat", "food", {
    "body": ell([0, 0.08, 0], [0.16, 0.07, 0.09], "meat"),
    "bone": cyl([-0.10, 0.08, 0], [0.10, 0.08, 0], 0.012, "white"),
}, [0.35, 0.16, 0.2], size=64))
add(obj("carrot", "Carrot", "food", {
    "body": ext([0, 0.08, 0], 0.04, [[-0.05, 0.10], [0.05, 0.10], [0.0, -0.14]], "orange", rot=[0, 1.5708, 0]),
    "top": box([0, 0.20, 0], [0.04, 0.02, 0.02], "green"),
}, [0.12, 0.3, 0.1], size=64))
add(obj("potato", "Potato", "food", {
    "body": ell([0, 0.08, 0], [0.13, 0.08, 0.10], "bread"),
}, [0.28, 0.16, 0.22], size=64))

# HOUSEHOLD
add(obj("mug", "Mug", "household", {
    "body": cyl([0, 0.0, 0], [0, 0.16, 0], 0.06, "clay"),
    "handle": ext([0.06, 0.10, 0], 0.02, [[0.0, 0.0], [0.08, 0.02], [0.08, 0.10], [0.0, 0.08]], "clay", rot=[0, 1.5708, 0]),
}, [0.18, 0.18, 0.14], grips={"primary": [0.08, 0.10, 0]}, size=64))
add(obj("plate", "Plate", "household", {
    "body": cyl([0, 0.02, 0], [0, 0.04, 0], 0.16, "white"),
    "rim": cyl([0, 0.04, 0], [0, 0.05, 0], 0.17, "steel"),
}, [0.36, 0.06, 0.36], support={"primary": [0, 0.05, 0]}, size=64))
add(obj("bowl", "Bowl", "household", {
    "body": sph([0, 0.06, 0], 0.14, "clay"),
    "rim": cyl([0, 0.12, 0], [0, 0.14, 0], 0.15, "clay"),
}, [0.32, 0.2, 0.32], contain=[0, 0.12, 0], size=64))
add(obj("bottle", "Bottle", "household", {
    "body": cyl([0, 0.0, 0], [0, 0.20, 0], 0.05, "glass"),
    "neck": cyl([0, 0.20, 0], [0, 0.28, 0], 0.02, "glass"),
    "cork": cyl([0, 0.28, 0], [0, 0.30, 0], 0.022, "wood"),
}, [0.12, 0.32, 0.12], size=64))
add(obj("spoon", "Spoon", "household", {
    "handle": box([0, 0.10, 0], [0.022, 0.10, 0.014], "steel"),
    "bowl": ell([0, 0.22, 0], [0.055, 0.025, 0.04], "steel"),
}, [0.1, 0.26, 0.08], grips={"primary": [0, 0.06, 0]}, size=64))
add(obj("lantern", "Lantern", "household", {
    "frame": box([0, 0.12, 0], [0.08, 0.12, 0.08], "steel_dark"),
    "core": box([0, 0.12, 0], [0.05, 0.08, 0.05], "flame"),
    "handle": ext([0, 0.26, 0], 0.02, [[-0.06, 0.0], [0.06, 0.0], [0.0, 0.08]], "steel"),
}, [0.2, 0.36, 0.2], size=64))

# CONTAINERS
add(obj("chest", "Chest", "container", {
    "body": box([0, 0.12, 0], [0.20, 0.12, 0.14], "wood"),
    "lid": box([0, 0.26, 0], [0.21, 0.04, 0.15], "wood_dark"),
    "lock": box([0, 0.18, 0.15], [0.03, 0.04, 0.02], "gold"),
}, [0.44, 0.32, 0.32], contain=[0, 0.24, 0], size=64))
add(obj("crate", "Crate", "container", {
    "body": box([0, 0.14, 0], [0.18, 0.14, 0.18], "wood"),
    "slat": box([0, 0.14, 0.19], [0.18, 0.02, 0.01], "wood_dark"),
}, [0.4, 0.3, 0.4], contain=[0, 0.28, 0], size=64))
add(obj("barrel", "Barrel", "container", {
    "body": cyl([0, 0.0, 0], [0, 0.30, 0], 0.14, "wood"),
    "band": cyl([0, 0.08, 0], [0, 0.10, 0], 0.145, "steel_dark"),
    "band2": cyl([0, 0.22, 0], [0, 0.24, 0], 0.145, "steel_dark"),
}, [0.32, 0.32, 0.32], contain=[0, 0.30, 0], size=64))
add(obj("bucket", "Bucket", "container", {
    "body": cyl([0, 0.0, 0], [0, 0.18, 0], 0.10, "steel"),
    "handle": ext([0, 0.20, 0], 0.01, [[-0.10, 0.0], [0.10, 0.0], [0.0, 0.10]], "steel_dark"),
}, [0.24, 0.3, 0.24], contain=[0, 0.18, 0], size=64))
add(obj("sack", "Sack", "container", {
    "body": ell([0, 0.14, 0], [0.14, 0.14, 0.12], "cloth"),
    "tie": cyl([0, 0.26, 0], [0, 0.30, 0], 0.03, "leather"),
}, [0.3, 0.34, 0.26], contain=[0, 0.30, 0], size=64))
add(obj("basket", "Basket", "container", {
    "body": cyl([0, 0.0, 0], [0, 0.16, 0], 0.14, "wood"),
    "rim": cyl([0, 0.16, 0], [0, 0.18, 0], 0.15, "wood_dark"),
    "handle": ext([0, 0.18, 0], 0.02, [[-0.12, 0.0], [0.12, 0.0], [0.0, 0.14]], "wood"),
}, [0.32, 0.34, 0.32], contain=[0, 0.18, 0], size=64))


def write_all():
    SPEC_DIR.mkdir(exist_ok=True)
    for oid, o in OBJECTS.items():
        (SPEC_DIR / f"{oid}.yaml").write_text(yaml.safe_dump(o, sort_keys=False))
    (SPEC_DIR / "palette.yaml").write_text(yaml.safe_dump({"ramps": RAMPS}, sort_keys=False))
    return len(OBJECTS)


if __name__ == "__main__":
    print(write_all())