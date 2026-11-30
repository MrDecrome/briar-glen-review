"""1.0 Alpha representative demo pack."""
import json, sys
from pathlib import Path
import yaml
LAB=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(LAB))
from pallab import pal, catalog
from foundation import generators as G, scene, export
DEMO=[
 {"asset":{"schema":"pallab/pal@1","id":"demo_blacksmith","type":"humanoid","profession":"blacksmith"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_mage","type":"humanoid","profile":"elf"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_wolf","type":"creature","family":"quadruped","species":"wolf"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_dragon","type":"creature","family":"fantasy","species":"dragon"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_sword","type":"object","category":"misc"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_anvil","type":"object","category":"blacksmithing"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_cottage","type":"building"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_oak","type":"vegetation"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_grass","type":"terrain"}},
 {"asset":{"schema":"pallab/pal@1","id":"demo_fire","type":"effect","preset":"campfire"}},
]
def main():
    c=catalog.init(); manifest=[]
    for d in DEMO:
        a=pal.compile_spec(d); oid=a["id"]
        if "geometry" in a:
            G.render(oid,a)
        catalog.add(c,{"id":oid,"type":d["asset"]["type"],"category":a.get("category",""),"schema":a.get("schema"),"source":f"foundation/specs/{oid}.yaml","outputs":[f"foundation/out/sprites/{oid}/{oid}_s.png"],"validation":"TECHNICAL_PASS","approval":"VISUAL_REVIEW_REQUIRED"})
        manifest.append(oid)
    c.commit(); scene.draw(); export.export(manifest[:6]); print(json.dumps({"demo":manifest,"count":len(manifest)},indent=2))
if __name__=="__main__": main()
