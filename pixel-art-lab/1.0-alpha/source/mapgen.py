"""Modular map layout foundation: grid + rooms/corridors + metadata."""
import json, random
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
OUT=LAB/"foundation/out/maps"
def generate(seed=1,w=32,h=24,biome="village"):
    r=random.Random(seed); grid=[[ "grass" if biome in ("village","forest") else "stone" for _ in range(w)] for _ in range(h)]
    rooms=[]
    for i in range(4):
        rw=r.randint(4,8); rh=r.randint(3,6); x=r.randint(2,w-rw-2); y=r.randint(2,h-rh-2)
        rooms.append((x,y,rw,rh))
        for yy in range(y,y+rh):
            for xx in range(x,x+rw): grid[yy][xx]="floor"
    for i in range(len(rooms)-1):
        x1,y1,_,_=rooms[i]; x2,y2,_,_=rooms[i+1]
        for x in range(min(x1,x2),max(x1,x2)+1): grid[y1][x]="corridor"
        for y in range(min(y1,y2),max(y1,y2)+1): grid[y][x2]="corridor"
    return {"schema":"pallab/map@1","id":f"map_{biome}_{seed}","seed":seed,"biome":biome,"map_size":[w,h],"grid":grid,"rooms":rooms,"entries":[[1,1]],"exits":[[w-2,h-2]],"collision":[[c in ("stone","water") for c in row] for row in grid]}
def main():
    OUT.mkdir(parents=True,exist_ok=True); m=generate(); (OUT/"village_1.json").write_text(json.dumps(m,indent=2)+"\n"); print(m["id"])
if __name__=="__main__": main()
