"""PAL — Pixel Asset Language. High-level YAML compiled to existing generators.
No new rasterizer. Schema: pallab/pal@1.
"""
from __future__ import annotations
import copy, json, sys
from pathlib import Path
import yaml
LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))
from foundation import generators as G

TYPES = {"humanoid","creature","object","object_state","building","vegetation","terrain","tile","animation","effect","scene","collection"}

def validate(s):
    if not isinstance(s, dict) or "asset" not in s: raise ValueError("PAL requires top-level asset")
    a = s["asset"]
    if a.get("schema") != "pallab/pal@1": raise ValueError("unsupported PAL schema")
    if not a.get("id"): raise ValueError("asset.id required")
    if a.get("type") not in TYPES: raise ValueError("unsupported asset.type")
    return a

def compile_asset(a):
    t = a["type"]; oid = a["id"]
    if t == "humanoid":
        if "profession" in a: return G.profession(oid, G.PROFESSIONS.index(a["profession"]))
        p = a.get("profile", "average_human")
        h,w,d,skin,cloth = G.PROFILES[p]
        return G.humanoid(oid,h,w,d,skin,cloth)
    if t == "creature":
        fam = a.get("family","quadruped"); sp = a.get("species","wolf")
        if fam=="quadruped": return G.quadruped(oid)
        if fam=="bird": return G.bird(oid)
        if fam=="arthropod": return G.arthropod(oid)
        if fam=="aquatic": return G.aquatic(oid)
        if fam=="reptile": return G.reptile(oid)
        return G.fantasy(a.get("species","slime"))
    if t in ("object","object_state"):
        return G.object(oid, a.get("category","misc"), 0)
    if t == "building": return G.building(oid,0)
    if t == "vegetation": return G.vegetation(oid,0)
    if t in ("terrain","tile"): return G.tile(oid,0)
    if t == "effect": return {"schema":"pallab/effect@1","id":oid,"preset":a.get("preset","campfire")}
    if t == "animation": return {"schema":"pallab/animation@1","id":oid,"template":a.get("template","idle")}
    if t == "scene": return {"schema":"pallab/scene@1","id":oid,"placements":a.get("placements",[])}
    if t == "collection": return {"schema":"pallab/collection@1","id":oid,"items":a.get("items",[])}
    raise ValueError("unsupported type "+t)

def compile_spec(s):
    a = validate(s)
    if a["type"] == "collection":
        return {"id":a["id"],"items":[compile_asset(x) for x in a.get("items",[])]}
    return compile_asset(a)

def load(path): return yaml.safe_load(Path(path).read_text())
if __name__ == "__main__":
    print(json.dumps(compile_spec(load(sys.argv[1])), indent=2))
