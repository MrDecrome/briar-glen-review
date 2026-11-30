"""Godot and neutral export for selected foundation assets."""
import json, shutil, subprocess, sys
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(LAB))
from pallab.godot_export import export_tres
OUT=LAB/"foundation/out/export"
GODOT=LAB/"tools/Godot.app/Contents/MacOS/Godot"
def export(ids):
    OUT.mkdir(parents=True,exist_ok=True); manifest=[]
    for oid in ids:
        src=LAB/"foundation/out/sprites"/oid
        if not src.exists(): continue
        dst=OUT/oid; dst.mkdir(exist_ok=True)
        for dr in ["se","s","sw","w","nw","n","ne","e"]:
            p=src/f"{oid}_{dr}.png"
            if p.exists(): shutil.copy2(p,dst/p.name)
        # build a simple 8-dir sheet + json for Godot
        from PIL import Image
        ims=[Image.open(src/f"{oid}_{dr}.png").convert("RGBA") for dr in ["se","s","sw","w","nw","n","ne","e"]]
        w=sum(i.width for i in ims); h=max(i.height for i in ims); sheet=Image.new("RGBA",(w,h)); x=0
        for i in ims: sheet.alpha_composite(i,(x,0)); x+=i.width
        sheet.save(dst/f"{oid}.png")
        frames={}; x=0
        for dr,i in zip(["se","s","sw","w","nw","n","ne","e"],ims):
            frames[f"static_{dr}_0"]={"frame":{"x":x,"y":0,"w":i.width,"h":i.height},"rotated":False,"trimmed":False,"spriteSourceSize":{"x":0,"y":0,"w":i.width,"h":i.height},"sourceSize":{"w":i.width,"h":i.height}}; x+=i.width
        (dst/f"{oid}.json").write_text(json.dumps({"frames":frames,"meta":{"size":{"w":w,"h":h},"pivot":{"x":0,"y":h}}},indent=2))
        export_tres(dst/f"{oid}.png",dst/f"{oid}.json",dst/f"{oid}.tres",atlas_res_path=f"{oid}.png")
        manifest.append({"id":oid,"dir":str(dst),"godot":str(dst/f"{oid}.tres")})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest
if __name__=="__main__": print(json.dumps(export(sys.argv[1:]),indent=2))
