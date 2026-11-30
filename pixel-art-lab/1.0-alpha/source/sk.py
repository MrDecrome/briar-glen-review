"""SpriteKiln adapter: universal spec -> SpriteKiln YAML -> render.

Uses the upstream humanoid template as a known-valid base and applies:
  * shared-palette ramps (custom palette file)
  * rig variants (bulk / shoulder / head / height scaling of real geometry)
  * equipment & clothing kits (sword/axe/hammer/shield/spear/staff/bow/helmet/hood/hat/cape)
  * the reusable 12-template animation library (procedural channels + keyframes + events)
Unsupported spec properties are reported by spec.validate_spec, never silently dropped.
"""
import os, copy, subprocess, tempfile
import yaml

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(LAB, "venv", "bin", "spritekiln")
TEMPLATE = os.path.join(LAB, "venv", "lib", "python3.11", "site-packages",
                        "spritekiln", "data", "templates", "humanoid.yaml")

# ---- 12 reusable animation templates (SpriteKiln animation blocks) --------
# p = phase 0..2pi over the loop; pos(x)=max(0,x)
ANIM_LIBRARY = {
    "idle": {"frames": 6, "ms": 150, "channels": {
        "bob": "0.025*sin(p)", "squash": "1 + 0.015*sin(p)",
        "head_pitch": "-0.04*sin(p - 0.5)",
        "hand_L": "[0.33, 0.06 + 0.02*sin(p - 0.6), 0.06]",
        "hand_R": "[0.30, 0.10 + 0.02*sin(p - 0.6), 0.16]",
        "coat": "0.15*sin(p - 1.0)"}},
    "walk": {"frames": 8, "ms": 100, "events": {"0": "step_l", "4": "step_r"}, "channels": {
        "lean": 0.12, "bob": "-0.035*cos(2*p) + 0.01", "twist": "0.10*cos(p)",
        "foot_L": "[0.13, 0.10*pos(-sin(p)), 0.02 + 0.24*cos(p)]",
        "foot_R": "[0.13, 0.10*pos(sin(p)), 0.02 - 0.24*cos(p)]",
        "pitch_foot_L": "0.4*pos(-sin(p))", "pitch_foot_R": "0.4*pos(sin(p))",
        "hand_L": "[0.33, 0.08 + 0.04*pos(cos(p)), 0.06 - 0.20*cos(p)]",
        "hand_R": "[0.30, 0.10 + 0.04*pos(-cos(p)), 0.14 + 0.16*cos(p)]",
        "head_yaw": "-0.06*cos(p)", "coat": "0.5*sin(2*p)"}},
    "run": {"frames": 8, "ms": 80, "events": {"0": "step_l", "4": "step_r"}, "channels": {
        "lean": 0.32, "bob": "-0.06*cos(2*p) + 0.02", "twist": "0.16*cos(p)",
        "foot_L": "[0.13, 0.16*pos(-sin(p)), 0.02 + 0.40*cos(p)]",
        "foot_R": "[0.13, 0.16*pos(sin(p)), 0.02 - 0.40*cos(p)]",
        "pitch_foot_L": "0.7*pos(-sin(p))", "pitch_foot_R": "0.7*pos(sin(p))",
        "hand_L": "[0.33, 0.10 + 0.06*pos(cos(p)), 0.06 - 0.34*cos(p)]",
        "hand_R": "[0.30, 0.12 + 0.06*pos(-cos(p)), 0.14 + 0.30*cos(p)]",
        "head_yaw": "-0.10*cos(p)", "coat": "0.8*sin(2*p)"}},
    "jump": {"loop": False, "keys": [
        {"ms": 120, "set": {"bob": -0.05, "squash": 0.9, "lean": 0.1}},
        {"ms": 100, "event": "jump_release", "set": {"root": [0, 0, 0.35], "squash": 1.1, "lean": -0.1,
                                                     "foot_L": [0.13, 0.1, 0.1], "foot_R": [0.13, 0.1, 0.1]}},
        {"ms": 140, "set": {"root": [0, 0, 0.2], "foot_L": [0.13, 0.05, 0.05], "foot_R": [0.13, 0.05, 0.05]}},
        {"ms": 120, "event": "land", "set": {"root": [0, 0, 0], "squash": 0.88, "bob": -0.04}}]},
    "sword_slash": {"loop": False, "keys": [
        {"ms": 80, "set": {"hand_R": [0.30, 0.10, 0.16]}},
        {"ms": 120, "event": "weapon_swing", "set": {"twist": -0.5, "hand_R": [0.42, 0.66, -0.12], "coat": -0.3}},
        {"ms": 60, "event": "weapon_impact", "set": {"root": [0, 0, 0.10], "twist": 0.35, "lean": 0.25,
                                                     "hand_R": [0.05, 0.30, 0.55], "smear_a0": -1.6, "smear_a1": -0.05, "smear_w": 0.09}},
        {"ms": 90, "set": {"root": [0, 0, 0.12], "twist": 0.6, "lean": 0.28, "hand_R": [-0.35, 0.18, 0.40],
                           "smear_a0": -1.2, "smear_a1": 1.15, "smear_w": 0.10}},
        {"ms": 120, "set": {"root": [0, 0, 0.04], "twist": 0.1, "hand_R": [0.28, 0.10, 0.18]}}]},
    "weapon_thrust": {"loop": False, "keys": [
        {"ms": 100, "set": {"hand_R": [0.34, 0.20, 0.30], "lean": -0.05}},
        {"ms": 70, "event": "weapon_swing", "set": {"root": [0, 0, 0.08], "lean": 0.2, "hand_R": [0.0, 0.34, 0.62]}},
        {"ms": 60, "event": "weapon_impact", "set": {"root": [0, 0, 0.12], "lean": 0.3, "hand_R": [-0.2, 0.30, 0.70]}},
        {"ms": 140, "set": {"root": [0, 0, 0.03], "lean": 0.05, "hand_R": [0.30, 0.12, 0.20]}}]},
    "shield_block": {"loop": False, "keys": [
        {"ms": 100, "set": {"hand_L": [0.20, 0.30, 0.30], "lean": -0.05}},
        {"ms": 120, "event": "block_impact", "set": {"hand_L": [0.10, 0.34, 0.42], "lean": -0.12, "squash": 0.96}},
        {"ms": 160, "set": {"hand_L": [0.18, 0.28, 0.30], "lean": 0.0}}]},
    "bow_attack": {"loop": False, "keys": [
        {"ms": 120, "set": {"hand_L": [0.10, 0.34, 0.30], "hand_R": [0.34, 0.30, 0.10], "head_yaw": 0.2}},
        {"ms": 80, "event": "projectile_release", "set": {"hand_R": [0.05, 0.34, 0.28], "lean": 0.05}},
        {"ms": 140, "set": {"hand_L": [0.28, 0.12, 0.10], "hand_R": [0.30, 0.10, 0.16]}}]},
    "spellcast": {"loop": False, "keys": [
        {"ms": 140, "set": {"hand_R": [0.34, 0.40, 0.20], "hand_L": [0.30, 0.30, 0.20], "head_pitch": -0.1}},
        {"ms": 100, "event": "spell_release", "set": {"hand_R": [0.30, 0.62, 0.30], "hand_L": [0.26, 0.50, 0.28], "lean": -0.08}},
        {"ms": 160, "set": {"hand_R": [0.30, 0.12, 0.16], "hand_L": [0.33, 0.06, 0.06]}}]},
    "damage": {"loop": False, "keys": [
        {"ms": 50, "event": "damage", "set": {"lean": -0.30, "twist": 0.20, "head_pitch": -0.20, "squash": 0.95, "bob": -0.02}},
        {"ms": 70, "set": {"lean": -0.42, "twist": 0.28, "head_pitch": -0.28, "squash": 0.92, "root": [0, 0, -0.02], "hand_L": [0.20, 0.20, 0.20], "hand_R": [0.20, 0.24, 0.30]}},
        {"ms": 90, "set": {"lean": -0.20, "twist": 0.12, "head_pitch": -0.10, "squash": 0.97, "root": [0, 0, -0.01]}},
        {"ms": 220, "set": {"lean": -0.05, "twist": 0.03, "head_pitch": 0.0, "squash": 1.0, "root": [0, 0, 0]}}]},
    "death": {"loop": False, "keys": [
        {"ms": 120, "set": {"lean": -0.20, "squash": 0.95, "head_pitch": -0.1}},
        {"ms": 140, "event": "death_stagger", "set": {"lean": -0.45, "twist": 0.15, "squash": 0.92, "root": [0, 0, -0.03], "hand_L": [0.18, 0.18, 0.15], "hand_R": [0.18, 0.22, 0.25]}},
        {"ms": 160, "set": {"lean": -0.70, "roll": 0.4, "squash": 0.9, "root": [0, 0, -0.05]}},
        {"ms": 200, "event": "death_complete", "set": {"root": [0, 0, -0.06], "lean": -1.1, "roll": 1.3, "squash": 0.88}}]},
    "work": {"loop": False, "keys": [
        {"ms": 160, "set": {"hand_R": [0.34, 0.55, 0.10], "lean": -0.1, "twist": -0.2}},
        {"ms": 120, "event": "tool_contact", "set": {"root": [0, 0, 0.06], "lean": 0.25, "hand_R": [0.10, 0.20, 0.45], "squash": 1.02}},
        {"ms": 140, "set": {"hand_R": [0.30, 0.12, 0.16], "lean": 0.05}}]},
}

# universal equipment -> SpriteKiln kit
EQUIP_KIT = {
    "short_sword": "sword", "longsword": "sword", "greatsword": "sword", "dagger": "sword",
    "battle_axe": "axe", "warhammer": "hammer", "pickaxe": "hammer", "blacksmith_hammer": "hammer",
    "spear": "spear", "wooden_bow": "bow", "mage_staff": "staff",
    "wooden_shield": "shield", "iron_shield": "shield",
}
HEAD_KIT = {"knight_helmet": "helmet", "leather_hood": "hood", "mage_hat": "hat"}
BACK_KIT = {"traveling_cloak": "cape", "backpack": "pouch"}


def _ramp(base, steps=6):
    """dark->light hex ramp around a base colour (index0 darkest)."""
    base = base.lstrip("#")
    r, g, b = (int(base[i:i+2], 16) for i in (0, 2, 4))
    out = []
    for i in range(steps):
        t = i / (steps - 1)
        # dark 0.25 -> base -> light 1.35
        f = 0.25 + t * 1.10
        rr = min(255, int(r * f)); gg = min(255, int(g * f)); bb = min(255, int(b * f))
        out.append(f"#{rr:02x}{gg:02x}{bb:02x}")
    return out


def build_palette(spec, style, out_path):
    pal = dict(style["palette"])
    name = spec.get("palette")
    from .spec import CHAR_PALETTES
    if name in CHAR_PALETTES:
        pal.update(CHAR_PALETTES[name])
    sk = spec.get("skin") or {}
    if "base" in sk:
        pal["skin"] = sk["base"]
    ramps = {
        "skin": _ramp(pal["skin"]),
        "cloth": _ramp(pal.get("cloth", "#3a6ea5")),
        "steel": _ramp(pal.get("steel", "#9aa6b5")),
        "bone": _ramp(pal.get("bone", "#e6e0c8")),
        "gold": _ramp(pal.get("gold", "#f2c14e")),
        "leather": _ramp(pal.get("leather", "#8a5a2c")),
        "green": _ramp(pal.get("green", "#4c8a44")),
        "flame": _ramp(pal.get("ember", "#e2585e")),
        "blood": _ramp("#a3182a"),
        "stone": _ramp(pal.get("stone", "#6b6785")),
        "hair": _ramp(pal.get("hair", "#6b4a2a")),
        "wood": _ramp(pal.get("wood", "#a06a34")),
        "eye": ["#3d0707", "#ff5a1f", "#ffb13b", "#fff3a6"],
        "mouth": ["#16070f", "#2a0812", "#4a0e1c"],
        "fx_core": ["#ffffff"],
        "fx_mid": [_ramp(pal.get("fx", "#7ad0ff"))[4]],
        "fx_tail": [_ramp(pal.get("fx", "#7ad0ff"))[2]],
    }
    with open(out_path, "w") as f:
        yaml.safe_dump({"ramps": ramps}, f, sort_keys=False)
    return out_path


def _scale_parts(parts, bulk, height):
    def sc(v):
        return [round(v[0] * (0.5 + 0.5 * bulk), 4), round(v[1] * height, 4), round(v[2] * (0.5 + 0.5 * bulk), 4)]
    for name, part in parts.items():
        for prim in part.get("prims", []):
            for key in ("r",):
                if key in prim and isinstance(prim[key], list):
                    prim[key] = [round(x * bulk, 4) for x in prim[key]]
                elif key in prim and isinstance(prim[key], (int, float)):
                    prim[key] = round(prim[key] * bulk, 4)
            for ck in ("c", "a", "b"):
                if ck in prim and isinstance(prim[ck], list):
                    prim[ck] = sc(prim[ck])


def apply_rig(spec, rig):
    from .spec import RIGS
    p = RIGS.get(rig, RIGS["standard_humanoid"])
    b = spec["bones"]
    if "shoulder_L" in b and isinstance(b["shoulder_L"].get("pos"), list):
        b["shoulder_L"]["pos"][0] = round(b["shoulder_L"]["pos"][0] * p["shoulder_w"], 4)
    if "head" in b and isinstance(b["head"].get("scale"), (int, float)):
        b["head"]["scale"] = round(b["head"]["scale"] * p["head"], 4)
    if "headbase" in b and isinstance(b["headbase"].get("pos"), list):
        b["headbase"]["pos"][1] = round(b["headbase"]["pos"][1] * p["height"], 4)
    _scale_parts(spec["parts"], p["bulk"], p["height"])


def build_spec(spec, style, workdir):
    with open(TEMPLATE) as f:
        s = yaml.safe_load(f)
    s["name"] = spec["id"]
    s["size"] = int(spec["resolution"]["h"])
    s["directions"] = int(spec.get("directions", 8))
    pal_path = os.path.join(workdir, "palette.yaml")
    build_palette(spec, style, pal_path)
    s["palette"] = pal_path
    # materials: recolour cloth/leather to character palette via ramps already in palette
    # equipment + clothing kits
    use = []
    eq = spec.get("equipment", {})
    mh = eq.get("main_hand")
    if mh in EQUIP_KIT:
        use.append({"kit": EQUIP_KIT[mh], "as": "main", "at": "wrist_R"})
    oh = eq.get("offhand")
    if oh in EQUIP_KIT:
        use.append({"kit": EQUIP_KIT[oh], "as": "off", "at": "wrist_L"})
    armor = spec.get("armor", {})
    if armor.get("helmet") in HEAD_KIT:
        use.append({"kit": HEAD_KIT[armor["helmet"]], "as": "headgear", "at": "head"})
    cloth = spec.get("clothing", {})
    if cloth.get("hood") in HEAD_KIT:
        use.append({"kit": HEAD_KIT[cloth["hood"]], "as": "headgear", "at": "head"})
    if cloth.get("cape") in BACK_KIT:
        use.append({"kit": BACK_KIT[cloth["cape"]], "as": "back", "at": "pelvis"})
    if eq.get("back") in BACK_KIT or cloth.get("backpack") in BACK_KIT:
        use.append({"kit": "pouch", "as": "back", "at": "pelvis"})
    # always keep head + hair (replace default sword)
    use.append({"kit": "head", "at": "head", "with": {"width": 1, "jaw": 0.4, "chin": 0.5, "nose": 0, "ears": 0}})
    hair = spec.get("hair", {})
    use.append({"kit": "hair", "at": "head", "with": {
        "fringe": 0.6, "part": 0.3, "locks": 0.8,
        "length": min(2.0, float(hair.get("length", 0.3))),
        "volume": 1.0}})
    s["use"] = use
    # rig
    apply_rig(s, spec.get("rig", "standard_humanoid"))
    # animations (filter to requested, fall back to idle+walk)
    anims = spec.get("animations") or ["idle", "walk"]
    s["animations"] = {a: ANIM_LIBRARY[a] for a in anims if a in ANIM_LIBRARY}
    if not s["animations"]:
        s["animations"] = {"idle": ANIM_LIBRARY["idle"]}
    # brief
    s["brief"] = {"summary": spec.get("name", spec["id"]), "must_keep": [], "simplify": []}
    return s


def write_spec(spec, style, workdir):
    os.makedirs(workdir, exist_ok=True)
    s = build_spec(spec, style, workdir)
    path = os.path.join(workdir, "spec.yaml")
    with open(path, "w") as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    return path


def render(spec, style, outdir, size=None, backend="numpy"):
    workdir = os.path.join(outdir, "_sk")
    spec_path = write_spec(spec, style, workdir)
    cmd = [SK, "render", spec_path, "--out", outdir, "--backend", backend]
    if size:
        cmd += ["--size", str(size)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr, spec_path