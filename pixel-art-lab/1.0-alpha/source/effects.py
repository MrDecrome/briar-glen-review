"""Pixelbolt effect library: 30 reusable animated effects."""
import json, subprocess, sys
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
PB=LAB/"repos/Pixelbolt/bin/pixelbolt.js"
OUT=LAB/"foundation/out/effects"
EFFECTS={
 "fire":"campfire","smoke":"cannon-smoke","sparks":"effects","embers":"ember","lightning":"lightning-strike",
 "ice":"ice-crystal","frost":"frost-nova","water_splash":"crate-splash","bubbles":"aquarium","wind":"dust-wave",
 "dust":"dust-wave","earth_fragments":"crate-smash","poison":"magic-swirl","acid":"honey","magical_energy":"hero-magic",
 "sword_trail":"blade-bloom","axe_trail":"effects","arrow_trail":"effects","impact_flash":"coin-sparkle",
 "shield_impact":"coin-sparkle","magical_explosion":"fire-explosion","healing":"healing-circle","buff":"holy-spells",
 "debuff":"ice-spells","projectile_impact":"fireball","ground_shockwave":"dust-wave","rain":"drip",
 "snow":"frost-window","fog":"dry-ice","leaves":"effects","water_ripples":"drip","waterfall":"forest-waterfall",
 "campfire":"campfire-stones","torch_flame":"campfire","lantern_flame":"ember","fireplace":"boiling-pot",
 "chimney_smoke":"chimney-smoke","dust_cloud":"dust-wave","insects":"effects","floating_particles":"hero-magic",
 "forge_sparks":"effects","heated_glow":"ember","quenching_steam":"dry-ice","mining_particles":"crate-smash",
 "wood_chips":"crate-smash","sawdust":"dust-wave","cooking_steam":"boiling-pot","potion_bubbles":"aquarium",
 "grinding_sparks":"effects",
}
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    manifest={}
    for name,preset in EFFECTS.items():
        dst=OUT/f"{name}.gif"
        r=subprocess.run(["node",str(PB),"gif","--preset",preset,"--out",str(dst),"--scale","2"],capture_output=True,text=True)
        if r.returncode!=0:
            print(name,"FAIL",r.stderr[:200],flush=True); continue
        manifest[name]={"preset":preset,"gif":str(dst),"ok":True}
        print(name,"ok",flush=True)
    (OUT/"effects.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(len(manifest))
if __name__=="__main__": main()
