"""Configurable style profiles. Geometry is unchanged; ramps/camera/resolution change."""
import copy, json, subprocess, sys
from pathlib import Path
import yaml
from PIL import Image
LAB = Path(__file__).resolve().parents[1]
OUT = LAB / "foundation" / "out"
SK = LAB / "venv" / "bin" / "spritekiln"
DIRS = ["se","s","sw","w","nw","n","ne","e"]
BASE = yaml.safe_load((LAB/"foundation/specs/average_human.yaml").read_text())
PROFILES = {
 "classic_16bit": {"palette_size":16,"saturation":1.0,"contrast":1.0,"outline":1,"resolution":64,"pitch":38},
 "gba": {"palette_size":16,"saturation":1.05,"contrast":1.05,"outline":1,"resolution":64,"pitch":38},
 "dark_fantasy": {"palette_size":12,"saturation":0.8,"contrast":1.15,"outline":1,"resolution":64,"pitch":38},
 "bright_fantasy": {"palette_size":20,"saturation":1.2,"contrast":0.95,"outline":1,"resolution":64,"pitch":38},
 "cozy_farm": {"palette_size":16,"saturation":0.95,"contrast":0.9,"outline":1,"resolution":64,"pitch":38},
 "muted_realism": {"palette_size":24,"saturation":0.7,"contrast":1.0,"outline":0,"resolution":64,"pitch":38},
 "cartoon": {"palette_size":12,"saturation":1.3,"contrast":1.1,"outline":2,"resolution":64,"pitch":38},
 "dungeon": {"palette_size":8,"saturation":0.85,"contrast":1.2,"outline":1,"resolution":64,"pitch":38},
 "iso_detail": {"palette_size":32,"saturation":1.0,"contrast":1.0,"outline":1,"resolution":96,"pitch":38},
 "retro_limited": {"palette_size":8,"saturation":0.9,"contrast":1.1,"outline":1,"resolution":64,"pitch":38},
}
TINTS = {"classic_16bit":None,"gba":None,"dark_fantasy":"#5a6470","bright_fantasy":"#ffe0a0","cozy_farm":"#d8c090","muted_realism":"#8a8a8a","cartoon":None,"dungeon":"#4a4a5a","iso_detail":None,"retro_limited":"#7a6a5a"}

def render(name, p):
    s = copy.deepcopy(BASE)
    s["id"] = f"style_{name}"
    s["render"]["size"] = p["resolution"]
    if TINTS[name]:
        for k, ramp in s["palette"]["ramps"].items():
            s["palette"]["ramps"][k] = [TINTS[name] if i == 0 else c for i, c in enumerate(ramp)]
    d = OUT/"styles"/name; d.mkdir(parents=True, exist_ok=True)
    sp = {"spritekiln":1,"name":s["id"],"kind":"character","size":p["resolution"],"directions":DIRS,
          "camera":{"pitch":p["pitch"],"scale":0.04,"center":s["render"]["camera_center"],"supersample":2,"coverage":2},
          "shadow":None,"animations":{"static":{"frames":1,"ms":100,"channels":{}}},
          "parts":s["geometry"],"materials":s["materials"],"ramps":s["palette"]["ramps"]}
    (d/"spec.yaml").write_text(yaml.safe_dump(sp, sort_keys=False))
    subprocess.run([str(SK),"render",str(d/"spec.yaml"),"--out",str(d/"out"),"--backend","numpy","--dirs",",".join(DIRS),"--jobs","4","--force"],check=True,capture_output=True)
    return d/"out"/f'{s["id"]}.png'

def main():
    (OUT/"styles").mkdir(parents=True, exist_ok=True)
    files=[]
    for n,p in PROFILES.items():
        files.append((n, render(n,p)))
    # comparison sheet
    ims=[Image.open(f).convert("RGBA") for _,f in files]
    w=sum(i.width for i in ims); h=max(i.height for i in ims)
    sheet=Image.new("RGBA",(w,h),(24,24,28,255)); x=0
    for i in ims: sheet.alpha_composite(i,(x,0)); x+=i.width
    sheet.save(OUT/"style-comparison.png")
    (OUT/"styles.json").write_text(json.dumps(PROFILES,indent=2)+"\n")
    print(len(files))
if __name__=="__main__": main()
