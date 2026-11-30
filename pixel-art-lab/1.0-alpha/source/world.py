"""Seeded composition and navigation. Assets and layout stay independently editable.
All blocking geometry is rasterized into the same navigation grid used by validation.
"""
import hashlib, json, math, random, time
from collections import deque
from pathlib import Path
from PIL import Image, ImageDraw
from .environment import ROOT, MATERIALS, dump, load, validate_spec, style_for, mask_at
from .terrain import build_tileset
from .world_assets import build_assets
OLD=Path.home()/'Desktop/Pixel Art Lab/Experiment 0.2-0.3'
CHARACTERS={'village':'knight','forest':'ranger','dungeon':'rogue','tavern':'merchant','cave':'blacksmith'}

def _river_col(x,w,mid):
    return w*2//3 + round(math.sin((x-mid)*math.pi/10))

def _place_vegetation(rng,place,assets,grid,blocked,w,h,t,mid,river):
    def water_dist(x,y):
        rc=_river_col(y,w,mid)
        return abs(x-rc)
    def blocked_cell(tx,ty):
        return not (0<=tx<w and 0<=ty<h) or blocked[ty][tx]
    placed_boxes=[]
    def footprint_ok(asset,px,py):
        meta=assets[asset];foot=meta['collision']
        if not foot:return True
        fx,fy,fw,fh=foot
        box=(px+fx,py+fy,fw,fh)
        for (bx,by,bw,bh) in placed_boxes:
            if not (box[0]+box[2]<=bx or bx+bw<=box[0] or box[1]+box[3]<=by or by+bh<=box[1]):
                return False
        for yy in range(max(0,int((py+fy)//t)),min(h,math.ceil((py+fy+fh)/t))):
            for xx in range(max(0,int((px+fx)//t)),min(w,math.ceil((px+fx+fw)/t))):
                if blocked_cell(xx,yy):return False
        return True
    centers=[]
    for ci in range(14):
        for attempt in range(50):
            cx=rng.randrange(3,w-3); cy=rng.randrange(2,h-2)
            if abs(cy-mid)<=4:continue
            if water_dist(cx,cy)<=2:continue
            centers.append((cx,cy)); break
    for (cx,cy) in centers:
        wd=water_dist(cx,cy)
        if wd<=3: species=rng.choice(['birch_0','bush_1','fern_0','mushrooms_1'])
        elif wd>=8: species=rng.choice(['pine_1','oak_1','stump_1'])
        else: species=rng.choice(['oak_1','bush_1','fern_0'])
        size=rng.randint(3,7)
        for _ in range(size):
            ang=rng.random()*math.tau
            rad=rng.uniform(0.4,2.2)
            x=cx+math.cos(ang)*rad
            y=cy+math.sin(ang)*rad
            tx=int(round(x)); ty=int(round(y))
            if not (1<=tx<w-1 and 1<=ty<h-1):continue
            if abs(ty-mid)<=3:continue
            if water_dist(tx,ty)<=1:continue
            if blocked_cell(tx,ty):continue
            if grid[ty][tx] in ('shallow_water',):continue
            px=x*t; py=y*t
            if not footprint_ok(species,px,py):continue
            place(species,x,y)
            meta=assets[species];foot=meta['collision']
            if foot:
                fx,fy,fw,fh=foot;placed_boxes.append((px+fx,py+fy,fw,fh))
    for _ in range(6):
        x=rng.randrange(3,w-3); y=rng.randrange(3,h-3)
        if abs(y-mid)<=4 or water_dist(x,y)<=2:continue
        if blocked_cell(x,y):continue
        if not footprint_ok('fallen_branch_0',x*t,y*t):continue
        place('fallen_branch_0',x,y)


def create_layout(s,assets):
    validate_spec(s);rng=random.Random(s['seed']);w,h=s['map_size'];t=s['tile_size'];bio=s['biome'];mid=h//2
    base={'village':'grass','forest':'grass','dungeon':'dungeon','tavern':'wood','cave':'stone'}[bio]
    grid=[[base]*w for _ in range(h)]; blocked=[[False]*w for _ in range(h)];placements=[];effects=[]
    def rect(x,y,ww,hh,mat,solid=False):
        for yy in range(max(0,y),min(h,y+hh)):
            for xx in range(max(0,x),min(w,x+ww)):grid[yy][xx]=mat;blocked[yy][xx]=solid
    def place(asset,x,y,**extra):
        placements.append({'asset':asset,'position':[round(x*t),round(y*t)],**extra})
    if bio=='village':rect(0,mid-1,w,3,'dirt')
    if bio=='village':
        rect(w//2-3,mid-2,7,5,'cobblestone')
        for asset,x in [('small_house',5),('tavern',w//2),('blacksmith_workshop',w-6)]:
            place(asset,x,mid-3);rect(x-1,mid-3,2,3,'dirt')
            if asset!='small_house':effects.append({'asset':'chimney_smoke','position':[(x+2)*t,(mid-7)*t]})
        place('well',w//2,mid+4);place('bench',w//2-4,mid+4);place('signpost',3,mid-2)
        for x in [3,9,w-5]:place('oak_1',x,h-3)
        for x,y in [(3,mid+4),(w-4,mid+3),(10,mid-3)]:place('barrel',x,y)
        effects.append({'asset':'pond_ripples','position':[w//2*t,(mid+3)*t]})
    if bio=='forest':
        river=w*2//3
        for x in range(w):
            cy=mid+round(math.sin((x-river)*math.pi/16)*2);rect(x,cy-1,1,3,'dirt')
        for y in range(h):
            cx=river+round(math.sin((y-mid)*math.pi/10));rect(cx-1,y,3,1,'shallow_water',True)
        # Bridge and opposite banks share the same route elevation.
        rect(river-1,mid-1,3,3,'wood',False);place('bridge',river+.5,mid+1)
        # Clustered, collision-aware vegetation (0.4.5a). Geometry-first assets prioritized.
        _place_vegetation(rng,place,assets,grid,blocked,w,h,t,mid,river)
        for y in range(2,h,3):effects.append({'asset':'river_water','position':[river*t,y*t]})
        effects.append({'asset':'floating_leaves','position':[8*t,5*t]})
    if bio in ['dungeon','cave']:
        rect(0,0,w,h,'stone',True)
        if bio=='dungeon':
            for x in [2,w//2-4,w-10]:rect(x,3,8,h-6,'dungeon',False)
            rect(1,mid-1,w-2,3,'dungeon',False)
            for x in [5,w//2,w-6]:
                place('pillar',x,6);place('chest',x+2,h-4);place('torch',x-1,5)
                effects.append({'asset':'torch_flame','position':[(x-1)*t,5*t-25]})
        else:
            for x in range(1,w-1):
                cy=mid+round(math.sin(x*.45)*2)
                rect(x,cy-2,1,5,'gravel',False)
            rect(1,mid-1,w-2,3,'gravel',False)
            for x in [5,w//2,w-6]:
                place('wood_support',x,mid-2);place('ore',x+2,mid+4);place('lantern',x+1,mid-2)
            place('mine_cart',w//2+1,mid+3);place('anvil',w-8,mid+3)
            effects.append({'asset':'dust','position':[w//2*t,mid*t-30]})
    if bio=='tavern' and s.get('interior','tavern')=='tavern':
        place('counter',w-5,5);place('bookshelf',w-4,3);place('fireplace',w//2,3)
        effects.append({'asset':'fireplace_flame','position':[w//2*t,3*t-14]})
        for x in [5,10,w-6]:
            for y in [6,h-4]:
                place('rug',x,y+.5);place('table',x,y);place('chair',x-1.5,y);place('chair',x+1.5,y)
        place('barrel',w-3,5);place('bottle_rack',w-6,4);place('candle',5,5.4)
    if bio=='tavern' and s.get('interior','tavern')!='tavern':
        room=s['interior']
        fixtures={
          'medieval_house':[('bed',4,5),('cabinet',w-4,4),('table',w//2,5),('chair',w//2+2,5),('chest',4,h-4),('fireplace',w//2,3)],
          'blacksmith_workshop':[('furnace',w//2,3),('anvil',w//2,6),('weapon_rack',4,4),('barrel',w-4,5),('counter',w-5,h-4),('crate',4,h-4)],
          'merchant_shop':[('counter',w//2,5),('shelf',4,3),('bookshelf',w-4,3),('bottle_rack',4,6),('crate',w-4,h-4),('sack',w-6,h-4)],
          'castle_room':[('banner',4,3),('banner',w-4,3),('table',w//2,5),('chair',w//2-2,5),('chair',w//2+2,5),('statue',4,h-4),('chest',w-4,h-4)],
          'dungeon_chamber':[('pillar',4,4),('pillar',w-4,4),('chest',w//2,4),('torch',3,3),('torch',w-3,3),('crate',w-4,h-4)]}
        if room in ['blacksmith_workshop','castle_room','dungeon_chamber']:
            for row in grid:
                for x in range(w):row[x]='dungeon' if room=='dungeon_chamber' else 'cobblestone'
        for asset,x,y in fixtures[room]:place(asset,x,y)
        if room=='blacksmith_workshop':effects.append({'asset':'furnace_flame','position':[w//2*t,3*t-12]})
        # Boundaries and manual overrides. Custom terrain layers do not overwrite artwork definitions.
    for field in ['terrain_layers','water']:
        for layer in s.get(field,[]):
            if set(layer)-{'material','rect','solid'}:raise ValueError('unsupported '+field+' property')
            mat=layer['material']
            if mat not in MATERIALS:raise ValueError('unknown material '+mat)
            area=layer['rect']
            if len(area)!=4 or any(type(v)!=int for v in area):raise ValueError('rect requires four integers')
            rect(*area,mat,layer.get('solid',field=='water'))
    for field in ['objects','buildings','vegetation']:
        for item in s.get(field,[]):
            if set(item)-{'asset','at'}:raise ValueError('unsupported placement property')
            if len(item['at'])!=2:raise ValueError('placement at requires two tile coordinates')
            place(item['asset'],*item['at'])
    for item in s.get('effects',[]):
        if set(item)-{'asset','at'}:raise ValueError('unsupported effect property')
        effects.append({'asset':item['asset'],'position':[round(v*t) for v in item['at']]})
    if s.get('collision'):
        if set(s['collision'])-{'rects'}:raise ValueError('unsupported collision property')
        for x,y,ww,hh in s['collision'].get('rects',[]):
            for yy in range(y,y+hh):
                for xx in range(x,x+ww):
                    if not 0<=xx<w or not 0<=yy<h:raise ValueError('collision outside map')
                    blocked[yy][xx]=True
    entry_y=mid+round(math.sin((2-w*2//3)*math.pi/16)*2) if bio=='forest' else mid
    exit_y=mid+round(math.sin((w-3-w*2//3)*math.pi/16)*2) if bio=='forest' else mid
    entries=s.get('entries') or [[2,entry_y]];exits=s.get('exits') or [[w-3,exit_y]]
    for x,y in entries+exits:
        if not 1<=x<w-1 or not 1<=y<h-1:raise ValueError('endpoint outside interior')
    # Reserve doorway approaches and the main route; reject manually authored conflicts later.
    occupied=[]
    for obj in placements:
        if obj['asset'] not in assets:raise ValueError('unknown asset '+obj['asset'])
        meta=assets[obj['asset']];foot=meta['collision'];px,py=obj['position']
        if not 0<=px<w*t or not 0<=py<h*t:raise ValueError('object anchor outside map')
        if foot:
            fx,fy,fw,fh=foot;box=(px+fx,py+fy,fw,fh)
            # Thin foot collision deliberately stays away from the reserved route.
            for yy in range(max(0,int((py+fy)//t)),min(h,math.ceil((py+fy+fh)/t))):
                for xx in range(max(0,int((px+fx)//t)),min(w,math.ceil((px+fx+fw)/t))):blocked[yy][xx]=True
            occupied.append(box)
    for x in range(w):blocked[0][x]=blocked[h-1][x]=True
    for y in range(h):blocked[y][0]=blocked[y][w-1]=True
    # Building approach is the cell immediately south of its doorway, on the public paths.
    approaches=[[int(o['position'][0]//t),int(o['position'][1]//t)+1] for o in placements if assets[o['asset']]['kind']=='building']
    return {'schema':'pallab/map@1','id':s['id'],'biome':bio,'seed':s['seed'],'tile_size':t,'map_size':[w,h],'terrain':grid,'blocked':blocked,'placements':placements,'effects':effects,'entries':entries,'exits':exits,'approaches':approaches,'anchors':s.get('anchors',[]),'character':s.get('character',CHARACTERS[bio]),'source_spec':s}

def validate_map(m):
    w,h=m['map_size'];b=m['blocked'];errors=[]
    start=tuple(m['entries'][0]);visited={start};q=deque([start])
    if b[start[1]][start[0]]:errors.append('entry blocked')
    while q:
        x,y=q.popleft()
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            p=(x+dx,y+dy)
            if 0<=p[0]<w and 0<=p[1]<h and not b[p[1]][p[0]] and p not in visited:visited.add(p);q.append(p)
    for pt in m['entries']+m['exits']+m['approaches']:
        if tuple(pt) not in visited:errors.append('unreachable endpoint '+str(pt))
    if m.get('source_spec',{}).get('navigation',{}).get('require_all_walkable') and len(visited)!=sum(not c for row in b for c in row):errors.append('disconnected walkable region')
    return {'ok':not errors,'errors':errors,'reachable_cells':len(visited),'walkable_cells':sum(not c for row in b for c in row)}

def draw_map(m,assets,hidden=(),frame=0,actor=True):
    t=m['tile_size'];w,h=m['map_size'];grid=m['terrain'];out=Image.new('RGBA',(w*t,h*t))
    ti=load(ROOT/f'Tileset Library/{t}/tileset.json');atlas=Image.open(ROOT/f'Tileset Library/{t}/atlas.png').convert('RGBA')
    def tile(key):
        x,y=ti['tiles'][key];return atlas.crop((x*t,y*t,(x+1)*t,(y+1)*t))
    for y in range(h):
        for x in range(w):
            mat=grid[y][x];v=(x*73856093^y*19349663^m['seed'])%4
            if 'terrain' not in hidden:out.paste(tile(f'{mat}:base:{v}'),(x*t,y*t))
            # A transparent blob overlay feathers path/shoreline into the base material.
            if mat in ['dirt','shallow_water','wood'] and m['biome'] in ['village','forest'] and 'transitions' not in hidden:
                under='grass' if mat!='wood' else 'shallow_water'
                out.paste(tile(f'{under}:base:{v}'),(x*t,y*t))
                im=tile(f'{mat}:blob:{mask_at(grid,x,y,mat)}');out.alpha_composite(im,(x*t,y*t))
            if m['blocked'][y][x] and m['biome'] in ['cave','dungeon'] and grid[y][x]=='stone' and 'walls' not in hidden:
                d=ImageDraw.Draw(out);d.rectangle((x*t,y*t,x*t+t-1,y*t+t-1),fill='#34313f')
                if y+1<h and not m['blocked'][y+1][x]:
                    d.rectangle((x*t,y*t+2,x*t+t-1,y*t+t-1),fill='#5a5668');d.line((x*t,y*t+2,x*t+t-1,y*t+2),fill='#898599');d.line((x*t,y*t+12,x*t+t-1,y*t+12),fill='#444152')
    if m['biome']=='tavern' and 'walls' not in hidden:
        d=ImageDraw.Draw(out)
        d.rectangle((0,0,w*t-1,t-1),fill='#4e352c')
        for yy in range(3,t,8):d.line((0,yy,w*t-1,yy),fill='#97683e')
        d.rectangle((0,0,t-1,h*t-1),fill='#4e352c');d.rectangle(((w-1)*t,0,w*t-1,h*t-1),fill='#4e352c')
        for pt in m['entries']+m['exits']:
            xx=0 if pt[0]<w/2 else (w-1)*t;d.rectangle((xx,(pt[1]-1)*t,xx+t-1,(pt[1]+1)*t),fill='#714c33')
    queue=[]
    for obj in m['placements']:
        meta=assets[obj['asset']]
        if meta['kind'] in hidden or 'objects' in hidden and meta['kind']=='object':continue
        im=Image.open(ROOT/'Editable Sources/world_kit/sprites'/f"{obj['asset']}.png").convert('RGBA');px,py=obj['position'];ax,ay=meta['anchor']
        priority=-1 if meta['layer']=='ground_decorations' else py
        queue.append((priority,im,(px-ax,py-ay)))
    if actor and 'character' not in hidden:
        cid=m['character'];jd=load(OLD/f'Generated Characters/{cid}/{cid}.json');key=f'walk_e_{frame%8}'
        if key not in jd['frames']:key='idle_s_0'
        fr=jd['frames'][key]['frame'];at=Image.open(OLD/f'Generated Characters/{cid}/{cid}.png').convert('RGBA');im=at.crop((fr['x'],fr['y'],fr['x']+fr['w'],fr['y']+fr['h']))
        px=(m['map_size'][0]//2-4)*t+frame*3;py=(m['map_size'][1]//2)*t+16
        queue.append((py,im,(px-32,py-54)))
    for _,im,pos in sorted(queue,key=lambda x:x[0]):out.alpha_composite(im,pos)
    if 'effects' not in hidden:
        for fx in m['effects']:
            fxdir=ROOT/'Animated Effects'/fx['asset'];recipepath=fxdir/'recipe.json'
            recipe=load(recipepath) if recipepath.exists() else {}
            files=[fxdir/'out/frames'/f"{f['name']}.png" for f in recipe.get('frames',[])]
            if not files:continue
            durations=[f.get('duration',100) for f in recipe['frames']];elapsed=frame*100%sum(durations);index=0
            while elapsed>=durations[index] and index<len(durations)-1:elapsed-=durations[index];index+=1
            im=Image.open(files[index]).convert('RGBA');px,py=fx['position'];meta=load(fxdir/'metadata.json');ax,ay=meta['anchor'];out.alpha_composite(im,(px-ax,py-ay))
    return out

def generate(s,hidden=(),previews=True):
    validate_spec(s);t0=time.perf_counter();build_tileset(s['tile_size'],style=style_for(s));catalog=build_assets()['assets'];m=create_layout(s,catalog)
    report=validate_map(m)
    if not report['ok']:raise ValueError('map validation failed: '+str(report['errors']))
    out=ROOT/'Generated Environments'/s['id'];out.mkdir(parents=True,exist_ok=True)
    dump(out/'map.json',m);dump(out/'validation.json',report)
    draw_map(m,catalog,hidden).save(out/'preview.png')
    if previews:
        frames=[draw_map(m,catalog,hidden,frame=i).convert('RGB') for i in range(8)]
        frame_dir=out/'preview_frames';frame_dir.mkdir(exist_ok=True)
        for i,im in enumerate(frames):im.save(frame_dir/f'{i:03d}.png')
        frames[0].save(ROOT/'Animation Previews'/f"{s['id']}.gif",save_all=True,append_images=frames[1:],duration=100)
    report.update({'seconds':time.perf_counter()-t0,'output':str(out),'map_sha256':hashlib.sha256((out/'map.json').read_bytes()).hexdigest()})
    dump(out/'generation.json',report);return report

def demos():
    result={}
    for bio in CHARACTERS:
        s={'schema':'pallab/environment@1','id':{'village':'medieval_village','cave':'mining_cave'}.get(bio,bio),'biome':bio,'map_size':[32,24] if bio!='tavern' else [24,18],'tile_size':32,'seed':410,'art':{'profile':str(ROOT/'Style Profiles/fantasy-gba-environment.yaml')}}
        (ROOT/'Environment Definitions'/f"{s['id']}.yaml").write_text(__import__('yaml').safe_dump(s,sort_keys=False))
        result[s['id']]=generate(s)
    dump(ROOT/'Validation/maps.json',result);print(json.dumps(result,indent=2))

if __name__=='__main__':demos()
