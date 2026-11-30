"""Pixel Art Lab 0.5.4b — reusable object state definitions.

A state is a delta over an unchanged 0.5.4a pallab/object@2 specification.
No character skeleton is required; the only bones are object-local hinges.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT / "base-specs"
OUT = ROOT / "state-specs"

# Object-local hinge used by the chest lid. Geometry is authored relative to it.
CHEST_HINGE = {"lid_hinge": {"pos": [0, 0.26, -0.14], "rot": [0, 0, 0]}}
CHEST_BODY = {
    "material": "wood",
    "prims": [
        {"box": {"c": [0, 0.02, 0], "half": [0.20, 0.02, 0.14]}},
        {"box": {"c": [0, 0.12, 0.14], "half": [0.20, 0.12, 0.02]}},
        {"box": {"c": [0, 0.12, -0.14], "half": [0.20, 0.12, 0.02]}},
        {"box": {"c": [0.20, 0.12, 0], "half": [0.02, 0.12, 0.14]}},
        {"box": {"c": [-0.20, 0.12, 0], "half": [0.02, 0.12, 0.14]}},
    ],
}
CHEST_INNER = {"material": "dark", "prims": [{"box": {"c": [0, 0.035, 0], "half": [0.18, 0.01, 0.12]}}]}
CHEST_LID = {
    "material": "wood_dark", "space": "lid_hinge",
    "prims": [{"box": {"c": [0, 0.0, 0.14], "half": [0.21, 0.04, 0.15]}}],
}
CHEST_LOCK = {"material": "gold", "prims": [{"box": {"c": [0, 0.18, 0.15], "half": [0.03, 0.04, 0.02]}}]}
GOLD = {"material": "gold", "prims": [
    {"sphere": {"c": [-0.08, 0.06, 0.02], "r": 0.035}},
    {"sphere": {"c": [0.02, 0.06, -0.03], "r": 0.030}},
    {"sphere": {"c": [0.10, 0.06, 0.04], "r": 0.032}},
]}

MUG_BODY = {"material": "clay", "prims": [
    {"cylinder": {"a": [0, 0.0, 0], "b": [0, 0.14, 0], "r": 0.06}},
    {"cylinder": {"a": [0, 0.14, 0], "b": [0, 0.15, 0], "r": 0.062}},
    {"cylinder": {"a": [0, 0.145, 0], "b": [0, 0.146, 0], "r": 0.050}},
]}
MUG_HANDLE = {"material": "clay", "prims": [{"extrude": {
    "c": [0.06, 0.10, 0], "depth": 0.02,
    "profile": {"polygon": [[0.0, 0.0], [0.08, 0.02], [0.08, 0.10], [0.0, 0.08]]},
    "rot": [0, 1.5708, 0]}}]}
BUCKET_BODY = {"material": "steel", "prims": [
    {"cylinder": {"a": [0, 0.0, 0], "b": [0, 0.18, 0], "r": 0.10}},
    {"cylinder": {"a": [0, 0.18, 0], "b": [0, 0.19, 0], "r": 0.102}},
    {"cylinder": {"a": [0, 0.185, 0], "b": [0, 0.186, 0], "r": 0.088}},
]}
BUCKET_HANDLE = {"material": "steel_dark", "prims": [{"extrude": {
    "c": [0, 0.20, 0], "depth": 0.01,
    "profile": {"polygon": [[-0.10, 0.0], [0.10, 0.0], [0.0, 0.10]]}}}]}

BARREL_STAVES = {"material": "wood", "prims": [
    {"box": {"c": [0.12, 0.15, 0], "half": [0.02, 0.15, 0.12]}},
    {"box": {"c": [-0.12, 0.15, 0], "half": [0.02, 0.15, 0.12]}},
    {"box": {"c": [0, 0.15, 0.12], "half": [0.12, 0.15, 0.02]}},
    {"box": {"c": [0, 0.15, -0.12], "half": [0.12, 0.15, 0.02]}},
    {"box": {"c": [0, 0.01, 0], "half": [0.12, 0.01, 0.12]}},
]}
BARREL_INNER = {"material": "dark", "prims": [{"box": {"c": [0, 0.02, 0], "half": [0.10, 0.01, 0.10]}}]}


def st(object_id, state_id, label, **delta):
    d = {"schema": "pallab/object-state@1", "object_id": object_id, "state_id": state_id,
         "label": label, "delta": delta}
    return d


STATES = [
    # CHEST — geometric hinge articulation, actual interior and contents.
    st("chest", "closed", "Closed", bones=CHEST_HINGE,
       part_overrides={"body": CHEST_BODY, "inner": CHEST_INNER, "lid": CHEST_LID, "lock": CHEST_LOCK},
       remove_parts=["contents"]),
    st("chest", "opening", "Opening", bones={**CHEST_HINGE, "lid_hinge": {"pos": [0, 0.26, -0.14], "rot": [-38, 0, 0]}},
       part_overrides={"body": CHEST_BODY, "inner": CHEST_INNER, "lid": CHEST_LID, "lock": CHEST_LOCK},
       remove_parts=["contents"]),
    st("chest", "open", "Open", bones={**CHEST_HINGE, "lid_hinge": {"pos": [0, 0.26, -0.14], "rot": [-78, 0, 0]}},
       part_overrides={"body": CHEST_BODY, "inner": CHEST_INNER, "lid": CHEST_LID, "lock": CHEST_LOCK},
       add_parts={"contents": GOLD}, contents=["gold_coins"]),
    st("chest", "closing", "Closing", bones={**CHEST_HINGE, "lid_hinge": {"pos": [0, 0.26, -0.14], "rot": [-38, 0, 0]}},
       part_overrides={"body": CHEST_BODY, "inner": CHEST_INNER, "lid": CHEST_LID, "lock": CHEST_LOCK},
       remove_parts=["contents"]),

    # LANTERN — material/emissive state; Pixelbolt ember overlay added in post.
    st("lantern", "unlit", "Unlit", material_overrides={"core": {"ramp": "glass", "finish": "matte", "emissive": False}}),
    st("lantern", "lit", "Lit", material_overrides={"core": {"ramp": "flame", "finish": "matte", "emissive": True}},
       overlay={"type": "ember", "at": [32, 34]}),
    st("lantern", "extinguishing", "Extinguishing",
       material_overrides={"core": {"ramp": "coal", "finish": "matte", "emissive": False}},
       overlay={"type": "smoke", "at": [32, 30]}),

    # MUG — actual liquid cylinder inside a hollow cup.
    st("mug", "empty", "Empty", part_overrides={"body": MUG_BODY, "handle": MUG_HANDLE}, remove_parts=["liquid"]),
    st("mug", "half_full", "Half Full", part_overrides={"body": MUG_BODY, "handle": MUG_HANDLE},
       add_parts={"liquid": {"material": "water", "prims": [{"cylinder": {"a": [0, 0.0, 0], "b": [0, 0.08, 0], "r": 0.048}}]}},
       contents=["water"]),
    st("mug", "full", "Full", part_overrides={"body": MUG_BODY, "handle": MUG_HANDLE},
       add_parts={"liquid": {"material": "water", "prims": [{"cylinder": {"a": [0, 0.0, 0], "b": [0, 0.145, 0], "r": 0.048}}]}},
       contents=["water"]),

    # BUCKET — actual water geometry.
    st("bucket", "empty", "Empty", part_overrides={"body": BUCKET_BODY, "handle": BUCKET_HANDLE}, remove_parts=["water"]),
    st("bucket", "water_filled", "Water Filled", part_overrides={"body": BUCKET_BODY, "handle": BUCKET_HANDLE},
       add_parts={"water": {"material": "water", "prims": [{"cylinder": {"a": [0, 0.0, 0], "b": [0, 0.17, 0], "r": 0.086}}]}},
       contents=["water"]),

    # FISH / MEAT — material + PXL grill detail.
    st("fish", "raw", "Raw"),
    st("fish", "cooked", "Cooked", material_overrides={"body": {"ramp": "bread", "finish": "matte"},
                                                       "tail": {"ramp": "bread", "finish": "matte"}},
       overlay={"type": "grill", "at": [32, 36]}),
    st("fish", "burnt", "Burnt", material_overrides={"body": {"ramp": "coal", "finish": "matte"},
                                                     "tail": {"ramp": "coal", "finish": "matte"}},
       overlay={"type": "grill", "at": [32, 36]}),
    st("meat", "raw", "Raw"),
    st("meat", "cooked", "Cooked", material_overrides={"body": {"ramp": "bread", "finish": "matte"}},
       overlay={"type": "grill", "at": [32, 36]}),
    st("meat", "burnt", "Burnt", material_overrides={"body": {"ramp": "coal", "finish": "matte"}},
       overlay={"type": "grill", "at": [32, 36]}),

    # SWORD — material/geometry damage, no RGB filter.
    st("sword", "intact", "Intact"),
    st("sword", "damaged", "Damaged", material_overrides={"blade": {"ramp": "steel_dark", "finish": "metal"}},
       overlay={"type": "crack", "at": [32, 30]}),
    st("sword", "broken", "Broken", remove_parts=["tip"],
       add_parts={"broken_edge": {"material": "steel_dark", "prims": [{"box": {
           "c": [0, 0.97, 0], "half": [0.035, 0.03, 0.012]}}]}},
       overlay={"type": "crack", "at": [32, 34]}),

    # LOG — split geometry and firewood.
    st("log", "intact", "Intact"),
    st("log", "split", "Split", remove_parts=["body", "end"],
       add_parts={"half_a": {"material": "wood", "prims": [{"cylinder": {"a": [-0.30, 0.12, 0], "b": [-0.02, 0.14, 0.03], "r": 0.11}}]},
                  "half_b": {"material": "wood_dark", "prims": [{"cylinder": {"a": [0.02, 0.12, 0], "b": [0.30, 0.10, -0.03], "r": 0.10}}]}},
       overlay={"type": "crack", "at": [32, 34]}),
    st("log", "firewood", "Firewood", remove_parts=["body", "end"],
       add_parts={"stick_a": {"material": "wood", "prims": [{"cylinder": {"a": [-0.25, 0.05, 0.05], "b": [0.22, 0.08, 0.02], "r": 0.035}}]},
                  "stick_b": {"material": "wood_dark", "prims": [{"cylinder": {"a": [-0.20, 0.05, -0.05], "b": [0.25, 0.06, 0.04], "r": 0.030}}]},
                  "stick_c": {"material": "wood", "prims": [{"cylinder": {"a": [-0.15, 0.10, 0], "b": [0.18, 0.12, 0], "r": 0.028}}]}}),

    # APPLE — bitten crater and core.
    st("apple", "whole", "Whole"),
    st("apple", "bitten", "Bitten", material_overrides={"body": {"ramp": "red", "finish": "matte"}},
       add_parts={"bite": {"material": "bread", "prims": [{"sphere": {"c": [0.07, 0.13, 0.06], "r": 0.045}}]}}),
    st("apple", "core", "Core", remove_parts=["body", "leaf"],
       add_parts={"core": {"material": "bread", "prims": [{"ellipsoid": {"c": [0, 0.08, 0], "r": [0.055, 0.10, 0.055]}}]},
                  "stem": {"material": "wood_dark", "prims": [{"cylinder": {"a": [0, 0.14, 0], "b": [0, 0.20, 0], "r": 0.008}}]}}),

    # IRON ORE — material/geometry processing.
    st("iron_ore", "raw_ore", "Raw Ore"),
    st("iron_ore", "heated_ore", "Heated Ore",
       material_overrides={"body": {"ramp": "orange", "finish": "matte", "emissive": True},
                           "vein": {"ramp": "gold", "finish": "metal", "emissive": True}}),
    st("iron_ore", "ingot", "Ingot", remove_parts=["body", "vein"],
       add_parts={"ingot": {"material": "iron", "prims": [{"box": {"c": [0, 0.06, 0], "half": [0.14, 0.05, 0.07]}}]}}),

    # BARREL — hollow open barrel and broken staves.
    st("barrel", "closed", "Closed"),
    st("barrel", "open", "Open", remove_parts=["body", "band", "band2"],
       part_overrides={"staves": BARREL_STAVES, "inner": BARREL_INNER},
       add_parts={"staves": BARREL_STAVES, "inner": BARREL_INNER}, contents=["interior"]),
    st("barrel", "broken", "Broken", remove_parts=["body", "band", "band2"],
       add_parts={"staves": BARREL_STAVES, "inner": BARREL_INNER,
                  "broken_stave": {"material": "wood_dark", "prims": [{"box": {"c": [0.12, 0.05, 0.10], "half": [0.02, 0.05, 0.06], "rot": [0.4, 0, 0.3]}}]}},
       overlay={"type": "crack", "at": [32, 34]}),

    # SACK — fill level via contents and body scale.
    st("sack", "empty", "Empty"),
    st("sack", "partially_filled", "Partially Filled",
       add_parts={"grain": {"material": "bread", "prims": [{"sphere": {"c": [0, 0.10, 0], "r": 0.06}}]}},
       contents=["grain"]),
    st("sack", "full", "Full", material_overrides={"body": {"ramp": "cloth", "finish": "matte"}},
       add_parts={"grain": {"material": "bread", "prims": [
           {"sphere": {"c": [-0.05, 0.12, 0.02], "r": 0.07}},
           {"sphere": {"c": [0.05, 0.12, -0.02], "r": 0.07}}]}},
       contents=["grain"]),
]

# Additional material used by liquid.
MATERIALS = {
    "water": {"ramp": "water", "finish": "matte"},
}
RAMPS = {
    "water": ["#0a1a2a", "#123048", "#1a4666", "#225c84", "#2a72a2", "#328ac0"],
}


def base_spec(object_id: str) -> dict:
    return yaml.safe_load((BASE / f"{object_id}.yaml").read_text())


def effective(object_id: str, state: dict) -> dict:
    spec = copy.deepcopy(base_spec(object_id))
    d = state["delta"]
    for name in d.get("remove_parts", []):
        spec["geometry"].pop(name, None)
    spec["geometry"].update(copy.deepcopy(d.get("add_parts", {})))
    for name, part in d.get("part_overrides", {}).items():
        spec["geometry"][name] = copy.deepcopy(part)
    for name, mat in d.get("material_overrides", {}).items():
        key = f"state_{name}"
        spec.setdefault("materials", {})[key] = copy.deepcopy(mat)
        if name in spec["geometry"]:
            spec["geometry"][name]["material"] = key
    spec.setdefault("materials", {}).update(copy.deepcopy(MATERIALS))
    spec["palette"]["ramps"].update(copy.deepcopy(RAMPS))
    if d.get("bones"):
        spec.setdefault("bones", {}).update(copy.deepcopy(d["bones"]))
    spec["state"] = {"object_id": object_id, "state_id": state["state_id"],
                     "label": state["label"], "contents": d.get("contents", []),
                     "overlay": d.get("overlay")}
    return spec


def write_all():
    OUT.mkdir(exist_ok=True)
    (ROOT / "specs").mkdir(exist_ok=True)
    for s in STATES:
        oid, sid = s["object_id"], s["state_id"]
        (OUT / f"{oid}__{sid}.yaml").write_text(yaml.safe_dump(s, sort_keys=False))
        (ROOT / "specs" / f"{oid}__{sid}.yaml").write_text(yaml.safe_dump(effective(oid, s), sort_keys=False))
    (ROOT / "specs" / "states.yaml").write_text(yaml.safe_dump(STATES, sort_keys=False))
    return len(STATES)


if __name__ == "__main__":
    print(write_all())