"""Deterministic seeded variation over templates."""
import copy, hashlib, random

def vary(template, seed, count, constraints=None):
    constraints = constraints or {}
    out=[]
    for i in range(count):
        r=random.Random(f"{seed}:{i}")
        s=copy.deepcopy(template)
        s["id"]=f'{template.get("id","asset")}_v{i}'
        s["seed"]=seed+i
        if "geometry" in s:
            for p in s["geometry"].values():
                for prim in p.get("prims",[]):
                    for v in prim.values():
                        if isinstance(v,dict) and "half" in v:
                            v["half"]=[max(0.01,x*r.uniform(0.9,1.1)) for x in v["half"]]
        if "palette" in s and constraints.get("palette_shift",True):
            for k in s["palette"]["ramps"]:
                s["palette"]["ramps"][k]=[c if j<2 else c for j,c in enumerate(s["palette"]["ramps"][k])]
        out.append(s)
    return out
