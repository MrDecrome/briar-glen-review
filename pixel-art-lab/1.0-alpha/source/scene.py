"""Scene composition from independent assets. No gameplay."""
from pathlib import Path
from PIL import Image, ImageDraw
LAB=Path(__file__).resolve().parents[1]
OUT=LAB/"foundation/out/scenes"
SP=LAB/"foundation/out/sprites"
SCENES={
 "village_street":[("building_cottage",40,70),("building_tavern",150,60),("profession_villager",110,120),("barrel",90,140),("veg_oak",250,100)],
 "blacksmith_workshop":[("building_blacksmith",60,60),("anvil",120,130),("profession_blacksmith",160,110),("forge",200,120),("metal_ingots",230,145)],
 "tavern_interior":[("table",80,110),("chair",120,120),("profession_innkeeper",160,100),("mug",100,100),("lantern",200,80)],
 "forest_clearing":[("veg_oak",40,80),("veg_pine",120,70),("veg_bush",200,120),("wolf",160,130),("mushrooms",230,140)],
 "farm":[("building_farmhouse",50,60),("veg_crops",150,110),("profession_farmer",120,120),("hay_bale",200,130),("bucket",230,145)],
 "mining_area":[("building_mine_entrance",50,70),("profession_miner",120,110),("ore",160,130),("barrel",200,140),("lantern",230,100)],
 "fishing_area":[("profession_fisherman",80,110),("bucket",120,130),("fish",160,140),("veg_reeds",200,100),("water",240,120)],
 "dungeon_room":[("chest",80,120),("profession_rogue",140,110),("torch",180,90),("barrel",220,130),("pillar",260,100)],
 "castle_courtyard":[("building_castle",40,50),("profession_guard",120,110),("profession_knight",160,110),("banner",200,90),("statue",240,120)],
 "market_square":[("building_market",40,60),("profession_merchant",110,110),("table",150,120),("coins",180,140),("profession_noble",220,110)],
}
def draw():
    OUT.mkdir(parents=True,exist_ok=True)
    for name,items in SCENES.items():
        im=Image.new("RGBA",(320,180),(20,24,34,255)); d=ImageDraw.Draw(im)
        for y in range(0,110,4): d.line((0,y,320,y),fill=(30+y//3,40+y//4,60+y//5,255))
        d.rectangle((0,110,320,180),fill=(40,60,34,255))
        queue=[]
        for oid,x,y in items:
            p=SP/oid
            if not p.exists(): p=SP/"average_human"
            f=p/f"{p.name}_s.png"
            if not f.exists(): continue
            sp=Image.open(f).convert("RGBA"); queue.append((y,sp,(x,y)))
        for y,sp,pos in sorted(queue,key=lambda t:t[0]): im.alpha_composite(sp,pos)
        im.save(OUT/f"{name}.png")
    print(len(SCENES))
if __name__=="__main__": draw()
