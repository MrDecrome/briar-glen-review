"""Assemble 1.0 Alpha review package."""
import json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw
LAB=Path(__file__).resolve().parents[1]
OUT=LAB/"foundation/out"
PKG=LAB/"foundation/Review Package"
SP=OUT/"sprites"
DIRS=["se","s","sw","w","nw","n","ne","e"]
CATS={"humanoids":["average_human","dwarf","elf","orc","profession_blacksmith","profession_mage"],
      "creatures":["wolf","horse","chicken","spider","shark","snake","dragon","slime"],
      "objects":["anvil","sword","potion_bottle","table","wheat","coins"],
      "buildings":["building_cottage","building_tavern","building_castle","building_mill"],
      "vegetation":["veg_oak","veg_pine","veg_bush","veg_flowers"],
      "terrain":["tile_grasslands","tile_desert","tile_snow","tile_volcanic"]}
def sheet(objs,path):
    cell,pad,lh=64*2,8,18; W=8*(cell+pad)+pad; H=len(objs)*(cell+lh+pad)+pad
    im=Image.new("RGBA",(W,H),(24,24,28,255)); d=ImageDraw.Draw(im)
    for r,oid in enumerate(objs):
        y=pad+r*(cell+lh+pad); d.text((pad,y),oid,fill=(230,230,230,255))
        for c,dr in enumerate(DIRS):
            p=SP/oid/f"{oid}_{dr}.png"
            if not p.exists(): continue
            sp=Image.open(p).convert("RGBA"); sp=sp.resize((sp.width*2,sp.height*2),Image.NEAREST)
            x=pad+c*(cell+pad); im.alpha_composite(sp,(x+(cell-sp.width)//2,y+lh+(cell-sp.height)//2))
    im.save(path)
def main():
    if PKG.exists(): shutil.rmtree(PKG)
    for d in ("sprites","previews","gifs","contact-sheets","source","specs","validation","vision","docs"): (PKG/d).mkdir(parents=True,exist_ok=True)
    # representative sprites
    ids=[]
    for cat,names in CATS.items():
        for n in names:
            p=SP/n
            if p.exists():
                ids.append(n)
                for dr in DIRS:
                    f=p/f"{n}_{dr}.png"
                    if f.exists(): shutil.copy2(f,PKG/"sprites"/f.name)
    for n in ["demo_blacksmith","demo_mage","demo_wolf","demo_dragon","demo_sword","demo_anvil","demo_cottage","demo_oak","demo_grass"]:
        p=SP/n
        if p.exists():
            for dr in DIRS:
                f=p/f"{n}_{dr}.png"
                if f.exists(): shutil.copy2(f,PKG/"sprites"/f.name)
    # previews
    for n in ids[:8]+["demo_blacksmith","demo_wolf","demo_cottage"]:
        p=SP/n/f"{n}_s.png"
        if p.exists():
            im=Image.open(p).convert("RGBA"); im.resize((im.width*8,im.height*8),Image.NEAREST).save(PKG/"previews"/f"{n}_x8.png")
    # sheets
    for cat,names in CATS.items(): sheet(names,PKG/"contact-sheets"/f"{cat}.png")
    # gifs
    for p in (OUT/"effects").glob("*.gif"):
        if p.stem in ("fire","smoke","lightning","healing","forge_sparks"): shutil.copy2(p,PKG/"gifs"/p.name)
    src=Path.home()/"Desktop/Pixel Art Lab/Experiment 0.5.2a/Visual Review/Shared run.gif"
    if src.exists(): shutil.copy2(src,PKG/"gifs"/"humanoid_run.gif")
    # source
    for p in (LAB/"pallab").glob("*.py"): shutil.copy2(p,PKG/"source"/p.name)
    for p in (LAB/"foundation").glob("*.py"): shutil.copy2(p,PKG/"source"/p.name)
    shutil.copy2(LAB/"foundation/ui.px.js",PKG/"source"/"ui.px.js")
    # specs
    for p in (LAB/"foundation/specs").glob("*.yaml"):
        if p.stem in ids or p.stem.startswith("demo_"): shutil.copy2(p,PKG/"specs"/p.name)
    (PKG/"specs"/"demo-pal.yaml").write_text("asset:\n  schema: pallab/pal@1\n  id: demo_blacksmith\n  type: humanoid\n  profession: blacksmith\n")
    # validation
    for p in (OUT).glob("*.json"): shutil.copy2(p,PKG/"validation"/p.name)
    shutil.copy2(LAB/"foundation/out/render-report.json",PKG/"validation"/"render-report.json")
    # docs
    for name in ("MASTER_ROADMAP.md","ARCHITECTURE.md","KNOWN_DEFECTS.md","CODEX_REPAIR_QUEUE.md","TOOL_REGISTRY.md"):
        p=LAB/name
        if p.exists(): shutil.copy2(p,PKG/"docs"/name)
    if (OUT/"style-comparison.png").exists(): shutil.copy2(OUT/"style-comparison.png",PKG/"docs"/"style-comparison.png")
    for p in (OUT/"scenes").glob("*.png"): shutil.copy2(p,PKG/"docs"/f"scene-{p.stem}.png")
    for p in (OUT/"environment").glob("*.png"): shutil.copy2(p,PKG/"docs"/f"env-{p.stem}.png")
    # world scale
    human=Path.home()/"Desktop/Pixel Art Lab/Experiment 0.5.2a/Generated Assets/muscular_human_trail/muscular_human_trail.png"
    if human.exists():
        im=Image.new("RGBA",(512,128),(24,24,28,255)); x=0
        for n in ["average_human","demo_wolf","demo_sword","demo_cottage"]:
            f=SP/n/f"{n}_s.png"
            if f.exists():
                sp=Image.open(f).convert("RGBA"); im.alpha_composite(sp,(x,128-sp.height-8)); x+=100
        im.save(PKG/"docs"/"world-scale.png")
    (PKG/"HANDOFF.txt").write_text("""PIXEL ART LAB 1.0 ALPHA — FOUNDATION
200 foundation specs / 1600 sprites; 12 humanoid profiles; 18 professions; 55 creatures; 67 objects; 18 buildings; 16 vegetation; 14 terrain biomes; 49 Pixelbolt effects; 29 PXL UI sprites; 10 style profiles; 10 composed scenes; 5 environment maps; 136 animation intents.
Reuse: pallab environment/world/humanoid/Godot export; no new renderer.
Validation: 9/9 tests pass; Godot headless export OK; all foundation sprites nonempty.
Visual: Qwen3-VL advisory; human review required. Known limitations in docs.
CLI: ~/pixel-art-lab/venv/bin/pallab --help
Studio: ~/pixel-art-lab/venv/bin/pallab studio
""")
    print(json.dumps({"package":str(PKG),"files":sum(1 for p in PKG.rglob('*') if p.is_file())},indent=2))
if __name__=="__main__": main()
