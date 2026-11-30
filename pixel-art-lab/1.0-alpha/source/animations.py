"""Reusable animation intent library. Metadata only; rendering uses pallab.sk."""
from pallab.sk import ANIM_LIBRARY

LOCOMOTION = ["idle","walk","run","sprint","crouch","crouch_walk","sneak","jump","fall","land","climb","swim_idle","swim_forward","swim_backward","dive"]
COMBAT = ["unarmed_punch","kick","sword_slash","sword_thrust","two_handed_slash","axe_swing","spear_thrust","bow_draw","bow_release","shield_block","parry","dodge","roll","staff_casting","magic_casting","hit_reaction","knockback","stagger","knockdown","death","recovery"]
GATHERING = ["woodcutting","mining","fishing_cast","fishing_wait","fishing_reel","harvesting","digging","picking_plants","collecting_rocks","chopping_logs","carrying_resources"]
CRAFTING = ["blacksmith_hammering","operating_bellows","grinding_metal","quenching_metal","sawing_wood","hammering_nails","cooking","stirring_pot","brewing","sewing","tanning_leather","reading","writing","mixing_potions","building"]
EVERYDAY = ["sitting","standing_up","sleeping","eating","drinking","talking","waving","pointing","kneeling","opening_doors","opening_containers","picking_up_objects","dropping_objects","carrying_objects","pushing","pulling","sweeping","dancing","playing_instruments","celebrating"]
CREATURE = {
 "quadruped": ["idle","walk","run","sprint","turn","sit","lie_down","sleep","attack","bite","hit_reaction","death","eat","drink"],
 "bird": ["idle","walk","peck","wing_flap","takeoff","flight","landing","attack","death"],
 "arthropod": ["idle","walk","run","attack","defensive_posture","death"],
 "aquatic": ["idle_swim","forward_swim","turn","fast_swim","attack","death"],
 "amorphous": ["idle_deform","movement","jump","attack","split","merge","death"],
 "reptile": ["idle","crawl","slither","walk","attack","death"],
 "fantasy": ["idle","move","attack","spell","special_move","death"],
}

def _map(name):
    if name in ANIM_LIBRARY: return name
    aliases = {"sprint":"run","crouch_walk":"walk","sneak":"walk","swim_idle":"idle","swim_forward":"walk","swim_backward":"walk","dive":"jump","unarmed_punch":"sword_slash","kick":"sword_slash","two_handed_slash":"sword_slash","axe_swing":"sword_slash","spear_thrust":"weapon_thrust","bow_draw":"bow_attack","bow_release":"bow_attack","parry":"shield_block","dodge":"roll","roll":"jump","staff_casting":"spellcast","magic_casting":"spellcast","hit_reaction":"damage","knockback":"damage","stagger":"damage","knockdown":"death","recovery":"idle"}
    t = aliases.get(name, "idle")
    while t not in ANIM_LIBRARY and t in aliases:
        t = aliases[t]
    return t if t in ANIM_LIBRARY else "idle"

def library():
    names = LOCOMOTION+COMBAT+GATHERING+CRAFTING+EVERYDAY
    out = {}
    for n in names:
        t = _map(n)
        out[n] = {"template": t, "loop": ANIM_LIBRARY[t].get("loop", True),
                  "frames": ANIM_LIBRARY[t].get("frames", len(ANIM_LIBRARY[t].get("keys", []))),
                  "events": ANIM_LIBRARY[t].get("events", {})}
    for fam, names2 in CREATURE.items():
        for n in names2:
            out[f"{fam}:{n}"] = {"template": "idle" if "idle" in n else "walk", "loop": True, "frames": 6, "events": {}}
    return out

if __name__ == "__main__":
    import json, pathlib
    p = pathlib.Path(__file__).resolve().parent / "out" / "animations.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(library(), indent=2) + "\n")
    print(len(library()))
