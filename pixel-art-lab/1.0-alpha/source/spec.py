"""Universal character specification, style profile, asset registry, validation.

The spec separates VISUAL IDENTITY from ANIMATION BEHAVIOUR: appearance is editable
without rewriting the animation library. Adapters translate this into native engine
formats and REPORT unsupported properties instead of silently ignoring them.
"""
import json, os, copy, hashlib
import yaml

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC_SCHEMA = "pallab/character@1"
STYLE_SCHEMA = "pallab/style@1"

# ---- shared authoritative palette (fantasy RPG) ---------------------------
BASE_PALETTE = {
    "outline": "#1b1630", "shadow": "#2a2140", "slate": "#3f3a5a",
    "stone": "#6b6785", "stone_lt": "#9a97b0", "white": "#fff6e0",
    "skin": "#e8b07a", "skin_dk": "#b97a4e", "skin_lt": "#f4d0a0",
    "leather": "#8a5a2c", "leather_dk": "#5c3a1a", "wood": "#a06a34",
    "wood_lt": "#c98f4e", "iron": "#7a8290", "iron_lt": "#c2c9d4",
    "steel": "#9aa6b5", "gold": "#f2c14e", "ember": "#e2585e",
    "ember_lt": "#ffd27a", "cloth": "#3a6ea5", "cloth_dk": "#274a70",
    "green": "#4c8a44", "green_lt": "#8ccf63", "purple": "#6a2c91",
    "purple_lt": "#b06ad6", "bone": "#e6e0c8", "fx": "#7ad0ff",
}

# character-specific palette ramps (name -> {role: hex})
CHAR_PALETTES = {
    "knight":   {"cloth": "#3a6ea5", "cloth_dk": "#274a70", "steel": "#aab4c2", "gold": "#f2c14e"},
    "firemage": {"cloth": "#a8322a", "cloth_dk": "#6d1f1a", "ember": "#ff7a2a", "ember_lt": "#ffd27a", "fx": "#ffb03a"},
    "ranger":   {"cloth": "#3f6b34", "cloth_dk": "#2a4a24", "green": "#4c8a44", "leather": "#7a5230"},
    "rogue":    {"cloth": "#2c2c3a", "cloth_dk": "#1b1b26", "steel": "#8a94a3", "purple": "#5a2c7a"},
    "blacksmith":{"cloth": "#6b4a2a", "leather": "#8a5a2c", "ember": "#e2585e", "iron": "#6a707c"},
    "dwarf":    {"cloth": "#7a3b2a", "cloth_dk": "#4e2418", "gold": "#f2c14e", "steel": "#9aa6b5"},
    "orc":      {"skin": "#6a8a3a", "skin_dk": "#4a6626", "cloth": "#5a3a2a", "iron": "#6a707c"},
    "skeleton": {"bone": "#e6e0c8", "bone_dk": "#b8b098", "cloth": "#3a3a4a", "steel": "#8a94a3"},
    "elf":      {"cloth": "#2a6a5a", "cloth_dk": "#1a4a3e", "green": "#4c8a44", "gold": "#e8d070"},
    "merchant": {"cloth": "#8a6a3a", "cloth_dk": "#5c4422", "gold": "#f2c14e", "wood": "#a06a34"},
}

# ---- style profile (editable, versioned) ----------------------------------
DEFAULT_STYLE = {
    "schema": STYLE_SCHEMA, "id": "fantasy-gba-01", "version": 1,
    "perspective": "topdown_3q", "native_sizes": [[32, 48], [48, 64]],
    "pixel_density": "uniform", "outline": {"style": "clean", "color": "#1b1630", "width": 1},
    "shading": {"style": "directional", "bands": 3, "light": [-0.5, -0.6, 1.0]},
    "palette": BASE_PALETTE, "rendering": {"filter": "nearest", "antialias": False},
    "silhouette": "readable", "notes": "GBA-inspired, raw pixels, strong directional shading.",
}


def load_spec(path):
    with open(path) as f:
        s = yaml.safe_load(f)
    return normalize_spec(s)


def normalize_spec(s):
    s = copy.deepcopy(s)
    s.setdefault("schema", SPEC_SCHEMA)
    s.setdefault("directions", 8)
    s.setdefault("perspective", "topdown_3q")
    s.setdefault("rig", "standard_humanoid")
    s.setdefault("seed", 0)
    s.setdefault("proportions", {})
    s.setdefault("equipment", {})
    s.setdefault("attachment_points", {})
    s.setdefault("animations", ["idle", "walk", "run", "attack"])
    s.setdefault("resolution", {"w": 48, "h": 64})
    return s


def validate_spec(s):
    """Return (errors, warnings). Reports unsupported properties, never silent."""
    errors, warns = [], []
    if s.get("schema") != SPEC_SCHEMA:
        warns.append(f"schema {s.get('schema')} != {SPEC_SCHEMA}")
    for k in ("id", "name"):
        if not s.get(k):
            errors.append(f"missing required field: {k}")
    if s.get("rig") not in RIGS:
        warns.append(f"unknown rig '{s.get('rig')}' (supported: {list(RIGS)})")
    for k in s:
        if k not in KNOWN_SPEC_KEYS:
            warns.append(f"unknown spec property '{k}' (ignored by adapters unless mapped)")
    return errors, warns


KNOWN_SPEC_KEYS = {
    "schema", "id", "name", "race", "body_type", "height", "proportions", "skin",
    "hair", "face", "clothing", "armor", "equipment", "palette", "perspective",
    "resolution", "directions", "rig", "animations", "attachment_points", "lighting",
    "outline", "shading", "seed", "notes",
}

# ---- rig variants (joint scale profiles) ----------------------------------
# Each profile scales bone offsets/radii from the standard humanoid template.
RIGS = {
    "standard_humanoid": {"head": 1.00, "shoulder_w": 1.00, "torso_len": 1.00, "leg_len": 1.00, "bulk": 1.00, "height": 1.00},
    "short_broad":       {"head": 1.15, "shoulder_w": 1.25, "torso_len": 0.85, "leg_len": 0.70, "bulk": 1.30, "height": 0.80},  # dwarf
    "tall_heavy":        {"head": 1.05, "shoulder_w": 1.35, "torso_len": 1.15, "leg_len": 1.10, "bulk": 1.45, "height": 1.20},  # orc
    "slender":           {"head": 0.95, "shoulder_w": 0.85, "torso_len": 1.05, "leg_len": 1.10, "bulk": 0.80, "height": 1.05},  # elf/rogue
    "skeletal":          {"head": 1.00, "shoulder_w": 0.95, "torso_len": 1.00, "leg_len": 1.00, "bulk": 0.55, "height": 1.00},  # skeleton
}

# ---- asset registry -------------------------------------------------------
REGISTRY_PATH = os.path.join(LAB, "registry.json")


def registry_load():
    if os.path.exists(REGISTRY_PATH):
        with open(REGISTRY_PATH) as f:
            return json.load(f)
    return {"schema": "pallab/registry@1", "assets": {}}


def registry_add(kind, id_, source_engine, editable_source, compat, license_="MIT", params=None, status="candidate"):
    r = registry_load()
    key = f"{kind}:{id_}"
    r["assets"][key] = {
        "id": id_, "kind": kind, "version": 1, "source_engine": source_engine,
        "editable_source": editable_source, "compatibility": compat,
        "license": license_, "params": params or {}, "status": status,
        "sha1": _sha1(editable_source) if editable_source and os.path.exists(editable_source) else None,
    }
    with open(REGISTRY_PATH, "w") as f:
        json.dump(r, f, indent=2)
    return key


def _sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def style_load(path=None):
    if path and os.path.exists(path):
        with open(path) as f:
            return yaml.safe_load(f)
    return copy.deepcopy(DEFAULT_STYLE)


def palette_for(spec, style):
    pal = dict(style["palette"])
    name = spec.get("palette")
    if name in CHAR_PALETTES:
        pal.update(CHAR_PALETTES[name])
    # character skin override
    sk = spec.get("skin") or {}
    if "base" in sk:
        pal["skin"] = sk["base"]
    return pal