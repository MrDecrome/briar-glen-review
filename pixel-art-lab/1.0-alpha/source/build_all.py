"""Build orchestrator for Experiment 0.2-0.3.

Stages (each runnable independently):
  characters   write 10 specs + render via SpriteKiln
  equipment    PXL 20 icons
  effects      Pixelbolt 10 effects
  compose      4 multi-engine demos (character + FX + prop) + events + exports
  benchmarks   A-G contact sheets
Run:  python -m pallab.build_all <stage>
"""
import os, sys, time, json
import yaml

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.expanduser("~/Desktop/Pixel Art Lab/Experiment 0.2-0.3")
sys.path.insert(0, LAB)
from pallab import spec as S, sk, pxl_adapter, pb_adapter, compose

CHARS = [
 dict(id="knight", name="Human Knight", race="human", rig="standard_humanoid", palette="knight",
      skin="#e8b07a", hair=0.25, armor={"helmet":"knight_helmet","chest":"breastplate"},
      clothing={"shirt":"chainmail","cape":None}, equipment={"main_hand":"longsword","offhand":"iron_shield"},
      anims=["idle","walk","run","sword_slash","weapon_thrust","shield_block","damage","death"]),
 dict(id="firemage", name="Fire Mage", race="human", rig="slender", palette="firemage",
      skin="#e8b07a", hair=0.4, armor={}, clothing={"shirt":"robe","cape":"traveling_cloak","hood":None},
      equipment={"main_hand":"mage_staff"}, anims=["idle","walk","spellcast","damage","death"]),
 dict(id="ranger", name="Forest Ranger", race="elf", rig="slender", palette="ranger",
      skin="#d8a878", hair=0.3, armor={}, clothing={"shirt":"tunic","cape":"traveling_cloak","hood":"leather_hood"},
      equipment={"main_hand":"wooden_bow"}, anims=["idle","walk","run","bow_attack","damage","death"]),
 dict(id="rogue", name="Rogue Assassin", race="human", rig="slender", palette="rogue",
      skin="#c99060", hair=0.2, armor={"chest":"leather"}, clothing={"shirt":"leather","hood":"leather_hood","cape":None},
      equipment={"main_hand":"dagger"}, anims=["idle","walk","run","weapon_thrust","sword_slash","damage","death"]),
 dict(id="blacksmith", name="Blacksmith", race="human", rig="standard_humanoid", palette="blacksmith",
      skin="#e0a070", hair=0.15, armor={}, clothing={"shirt":"apron","cape":None},
      equipment={"main_hand":"blacksmith_hammer"}, anims=["idle","walk","work","damage"]),
 dict(id="dwarf", name="Dwarf Warrior", race="dwarf", rig="short_broad", palette="dwarf",
      skin="#e0a070", hair=0.5, armor={"helmet":"knight_helmet","chest":"iron"}, clothing={"cape":None},
      equipment={"main_hand":"battle_axe","offhand":"iron_shield"}, anims=["idle","walk","run","sword_slash","shield_block","damage","death"]),
 dict(id="orc", name="Orc Berserker", race="orc", rig="tall_heavy", palette="orc",
      skin="#6a8a3a", hair=0.1, armor={}, clothing={"shirt":"leather","cape":None},
      equipment={"main_hand":"battle_axe"}, anims=["idle","walk","run","sword_slash","damage","death"]),
 dict(id="skeleton", name="Skeleton Warrior", race="undead", rig="skeletal", palette="skeleton",
      skin="#e6e0c8", hair=0.0, armor={"helmet":None,"chest":None}, clothing={"cape":None},
      equipment={"main_hand":"short_sword","offhand":"wooden_shield"}, anims=["idle","walk","sword_slash","shield_block","damage","death"]),
 dict(id="elf", name="Elven Spellcaster", race="elf", rig="slender", palette="elf",
      skin="#e8c8a0", hair=0.6, armor={}, clothing={"shirt":"robe","cape":"traveling_cloak","hood":None},
      equipment={"main_hand":"mage_staff"}, anims=["idle","walk","spellcast","damage","death"]),
 dict(id="merchant", name="Traveling Merchant", race="human", rig="standard_humanoid", palette="merchant",
      skin="#e0a070", hair=0.2, armor={}, clothing={"shirt":"tunic","cape":"traveling_cloak","backpack":True},
      equipment={"main_hand":"dagger"}, anims=["idle","walk","run","damage"]),
]


def spec_yaml(c):
    return {
        "schema": S.SPEC_SCHEMA, "id": c["id"], "name": c["name"], "race": c["race"],
        "body_type": c["rig"], "height": 1.0, "rig": c["rig"],
        "proportions": {"bulk": 1.0}, "skin": {"base": c["skin"]},
        "hair": {"style": "short", "length": c["hair"]},
        "face": {"eyes": "normal", "facial_hair": "none"},
        "clothing": c["clothing"], "armor": c["armor"], "equipment": c["equipment"],
        "palette": c["palette"], "perspective": "topdown_3q",
        "resolution": {"w": 48, "h": 64}, "directions": 8, "animations": c["anims"],
        "attachment_points": {"main_hand": "wrist_R", "offhand": "wrist_L", "head": "head", "chest": "torso"},
        "lighting": {"dir": [-0.5, -0.6, 1.0], "intensity": 1.0},
        "outline": {"style": "clean", "color": "#1b1630"},
        "shading": {"style": "directional", "bands": 3}, "seed": 1000 + len(c["id"]),
    }


def stage_characters():
    cdir = os.path.join(EXP, "Character Definitions")
    os.makedirs(cdir, exist_ok=True)
    style = S.style_load()
    report = {}
    for c in CHARS:
        sp = spec_yaml(c)
        spath = os.path.join(cdir, f"{c['id']}.yaml")
        yaml.safe_dump(sp, open(spath, "w"), sort_keys=False)
        outdir = os.path.join(EXP, "Generated Characters", c["id"])
        t0 = time.time()
        rc, out, _ = sk.render(sp, style, outdir, size=64)
        dt = time.time() - t0
        ok = rc == 0 and os.path.exists(os.path.join(outdir, f"{c['id']}.png"))
        report[c["id"]] = {"rc": rc, "ok": ok, "sec": round(dt, 1)}
        S.registry_add("character", c["id"], "SpriteKiln",
                       os.path.join("Generated Characters", c["id"], f"{c['id']}.png"),
                       {"rig": c["rig"], "palette": c["palette"], "animations": c["anims"]},
                       status="approved" if ok else "candidate")
        print(f"{c['id']:12} rc={rc} ok={ok} {dt:.1f}s")
    json.dump(report, open(os.path.join(EXP, "Generated Characters", "_render_report.json"), "w"), indent=2)
    return report


STAGES = {"characters": stage_characters}


def stage_equipment():
    outdir = os.path.join(EXP, "Equipment Library", "pxl")
    rc, out, path = pxl_adapter.build(outdir)
    print("equipment rc", rc)
    for name in pxl_adapter.EQUIPMENT:
        S.registry_add("equipment", name, "PXL",
                       os.path.join("Equipment Library", "pxl", "sprites", f"{name}.png"),
                       {"size": "16x16", "directional": "via SpriteKiln kit"},
                       status="approved" if rc == 0 else "candidate")
    return rc


def stage_effects():
    outdir = os.path.join(EXP, "Effects Library")
    r = pb_adapter.build_all(outdir)
    for fx, v in r.items():
        S.registry_add("effect", fx, "Pixelbolt",
                       os.path.join("Effects Library", fx, "recipe.json"),
                       {"source": v["source"], "frames": v["frames"]},
                       status="approved" if v["render_rc"] == 0 else "candidate")
    return r


def stage_compose():
    anvil = os.path.join(LAB, "bench", "E_environment", "exp", "pxl_out", "sprites", "anvil.png")
    demos = [
        ("fire_mage_attack", "firemage", "spellcast", "s", "magic_aura", None),
        ("knight_sword_attack", "knight", "sword_slash", "s", "sword_slash", None),
        ("blacksmith_hammering", "blacksmith", "work", "s", "hammer_sparks", anvil),
        ("orc_heavy_attack", "orc", "sword_slash", "s", "heavy_impact", None),
    ]
    outroot = os.path.join(EXP, "Combined Engine Demonstrations")
    res = {}
    for name, cid, anim, d, fx, prop in demos:
        cdir = os.path.join(EXP, "Generated Characters", cid)
        atlas = os.path.join(cdir, f"{cid}.png")
        cj = os.path.join(cdir, f"{cid}.json")
        fx_out = os.path.join(EXP, "Effects Library", fx, "out")
        if not os.path.exists(atlas):
            res[name] = {"error": f"missing {cid}"}; continue
        r = compose.compose(atlas, cj, anim, d, fx_out=fx_out if os.path.isdir(fx_out) else None,
                            prop_png=prop if prop and os.path.exists(prop) else None,
                            outdir=os.path.join(outroot, name), name=name)
        res[name] = r
        print(name, r.get("frames"), r.get("sheet"))
    return res


STAGES.update({"equipment": stage_equipment, "effects": stage_effects, "compose": stage_compose})

if __name__ == "__main__":
    st = sys.argv[1] if len(sys.argv) > 1 else "characters"
    STAGES[st]()