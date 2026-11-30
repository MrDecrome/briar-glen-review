"""PXL material production and canonical blob47 overlays.
Base tiles share a low-contrast periodic boundary; variations never alter edge pixels.
Transitions are transparent foreground overlays, reusable above any underlying material.
"""
from pathlib import Path
import hashlib, json, math, subprocess, time
from PIL import Image, ImageDraw
from .environment import ROOT, LAB, MATERIALS, BLOB_MASKS, dump, style_for

NODE = str(Path.home()/'.local/bin/node')
PXL = LAB/'repos/pxl/bin/pxl.js'

def material_source(style, size, seed):
    palette={f'{m}{i}':c for m,colors in style['palette'].items() for i,c in enumerate(colors)}
    lines=['pal('+json.dumps(palette)+')',f'const size={size}; const seed={seed};', '''
function hash(x,y,s) { let n=(Math.imul(x+113,374761393)^Math.imul(y+19,668265263)^Math.imul(s+1,1274126177))>>>0; n=Math.imul(n^(n>>>13),1274126177)>>>0; return (n^(n>>>16))>>>0; }
''']
    for m in MATERIALS:
        for v in range(4):
            name=f'{m}_{v}'
            body=f'c.rect(0,0,size,size,"{m}1");'
            if m=='wood':
                body+=f'const V={v};'+'''for(let y=0;y<size;y++){ if(y%8===7)c.hline(0,y,size,"wood0"); }
for(let y=0;y<size;y+=8){let seam=(3+((y/8)%2)*Math.floor(size/2)+V*3)%size; c.vline(seam,y,7,"wood0");c.hline(seam+2,y+1,4,"wood2");}'''
            elif m in ['cobblestone','dungeon']:
                body+=f'''for(let y=0;y<size;y+=8)for(let x=-16;x<size;x+=16){{let ox=x+((y/8)%2)*8;c.rect(ox+1,y+1,14,6,hash(ox,y,{v}+seed)%5===0?"{m}1":"{m}2");c.hline(ox+2,y+1,11,"{m}3");}}'''
            elif m in ['shallow_water','deep_water']:
                body+=f'''for(let y=3;y<size-2;y+=7)for(let x=3+{v}%3;x<size-3;x+=13){{c.hline(x+(y%3),y,5,"{m}2");c.hline(x+2,y+1,3,"{m}0");}}'''
            else:
                body+=f'''for(let i=0;i<Math.floor(size*size*{style['texture_density']}/3);i++){{
let x=2+hash(i,{v},{seed+len(m)})%(size-6),y=2+hash(i,71+{v},{seed+len(m)})%(size-5);
c.hline(x,y,2,"{m}2"); if(i%3===0)c.px(x+1,y-1,"{m}2"); if(i%4===0)c.px(x+2,y+1,"{m}0"); }}'''
            # Exact common seam edges, with deliberate plank/stone bonds retained internally.
            if m not in ['wood','cobblestone','dungeon']: body+=f'c.hline(0,0,size,"{m}1");c.hline(0,size-1,size,"{m}1");c.vline(0,0,size,"{m}1");c.vline(size-1,0,size,"{m}1");'
            lines.append(f'sprite("{name}",{{w:size,h:size}},(c)=>{{{body}}})')
    lines.append('sprite("wall_solid",{w:size,h:size},(c)=>{c.rect(0,0,size,size,"dungeon0");})')
    lines.append('sprite("wall_front",{w:size,h:size},(c)=>{c.rect(0,0,size,size,"dungeon0");c.rect(0,2,size,size-2,"stone1");c.hline(0,2,size,"stone3");c.hline(0,12,size,"stone0");})')
    source = '\n'.join(lines)+'\n'
    keys = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for i, name in enumerate(palette):
        source = source.replace(json.dumps(name), json.dumps(keys[i]))
    return source

def transition_alpha(size,mask):
    """Blob-47 topology with 3px recessed shoreline/path edges and rounded corners."""
    r=max(2,size//8)
    a=Image.new('L',(size,size),255); p=a.load()
    for y in range(size):
        for x in range(size):
            if (not mask&1 and y<r) or (not mask&2 and x>=size-r) or (not mask&4 and y>=size-r) or (not mask&8 and x<r): p[x,y]=0
    # Inner corners cut into a fully connected pair when the diagonal is absent.
    for bit,c1,c2,cx,cy in [(16,1,2,size-1,0),(32,2,4,size-1,size-1),(64,4,8,0,size-1),(128,8,1,0,0)]:
        if mask&c1 and mask&c2 and not mask&bit:
            for dy in range(r):
                for dx in range(r):
                    if dx*dx+dy*dy<r*r:
                        p[cx-dx if cx else dx,cy-dy if cy else dy]=0
    return a

def build_tileset(size=32,seed=410,style=None,force=False):
    style=style or style_for(); out=ROOT/'Terrain Library'/str(size)
    source=material_source(style,size,seed)
    digest=hashlib.sha256((source+Path(__file__).read_text()).encode()).hexdigest()
    marker=out/'build.json'
    if not force and marker.exists() and json.loads(marker.read_text()).get('sha256')==digest:
        return json.loads(marker.read_text())|{'cache_hit':True}
    out.mkdir(parents=True,exist_ok=True)
    src=out/'materials.px.js';src.write_text(source)
    t=time.perf_counter()
    run=subprocess.run([NODE,str(PXL),'build',str(src),'--out',str(out),'--scale','2'],capture_output=True,text=True)
    (out/'pxl.log').write_text(run.stdout+run.stderr)
    if run.returncode: raise RuntimeError('PXL terrain build failed: '+run.stderr[-1000:])
    tiles=ROOT/'Tileset Library'/str(size);tiles.mkdir(parents=True,exist_ok=True)
    tile_index={}; atlas=Image.new('RGBA',(size*16,size*math.ceil((len(MATERIALS)*51)/16)))
    n=0
    for m in MATERIALS:
        for v in range(4):
            im=Image.open(out/'sprites'/f'{m}_{v}.png').convert('RGBA')
            key=f'{m}:base:{v}';xy=[n%16,n//16];n+=1
            atlas.paste(im,(xy[0]*size,xy[1]*size));tile_index[key]=xy
        base=Image.open(out/'sprites'/f'{m}_0.png').convert('RGBA')
        for mask in BLOB_MASKS:
            im=base.copy();im.putalpha(transition_alpha(size,mask))
            xy=[n%16,n//16];n+=1
            atlas.paste(im,(xy[0]*size,xy[1]*size));tile_index[f'{m}:blob:{mask}']=xy
        # Test surfaces at native scale; avoid resampling.
        for count in [3,7]:
            repeat=Image.new('RGBA',(size*count,size*count))
            for y in range(count):
                for x in range(count):
                    v=(x*7+y*13+seed)%4
                    repeat.paste(Image.open(out/'sprites'/f'{m}_{v}.png'),(x*size,y*size))
            repeat.save(tiles/f'{m}_{count}x{count}.png')
    for kind in ['solid','front']:
        xy=[n%16,n//16];n+=1
        atlas.paste(Image.open(out/'sprites'/f'wall_{kind}.png').convert('RGBA'),(xy[0]*size,xy[1]*size))
        tile_index[f'wall:{kind}:0']=xy
    atlas.save(tiles/'atlas.png')
    dump(tiles/'tileset.json',{'schema':'pallab/tileset@1','tile_size':size,'atlas':'atlas.png','columns':16,'tiles':tile_index,'blob_order':BLOB_MASKS,'bits':{'N':1,'E':2,'S':4,'W':8,'NE':16,'SE':32,'SW':64,'NW':128},'source':str(src),'seed':seed,'palette':style['id'],'license':'CC0-1.0 (original generated artwork)','overlay':True})
    report={'sha256':digest,'seconds':time.perf_counter()-t,'tile_size':size,'tiles':n,'cache_hit':False,'atlas':str(tiles/'atlas.png')}
    dump(marker,report)
    return report

def check_seams(size):
    import numpy as np
    errors=[]
    for m in MATERIALS:
        ims=[np.array(Image.open(ROOT/'Terrain Library'/str(size)/'sprites'/f'{m}_{v}.png').convert('RGBA')) for v in range(4)]
        for i,a in enumerate(ims):
            for j,b in enumerate(ims):
                if m in ['wood','cobblestone','dungeon']:
                    aa=a[:,:,:3].astype(float); bb=b[:,:,:3].astype(float)
                    internal=max(float(abs(aa[:,1:]-aa[:,:-1]).mean(axis=(0,2)).max()),float(abs(aa[1:]-aa[:-1]).mean(axis=(1,2)).max()),1)
                    boundary=max(float(abs(aa[:,-1]-bb[:,0]).mean()),float(abs(aa[-1]-bb[0]).mean()))
                    if boundary>internal*1.1: errors.append(f'{m}:{i}->{j}: seam energy {boundary/internal:.2f}')
                elif not np.array_equal(a[:,-1],b[:,0]) or not np.array_equal(a[-1],b[0]):errors.append(f'{m}:{i}->{j}')
    return {'ok':not errors,'errors':errors,'comparisons':len(MATERIALS)*16*2}

if __name__=='__main__':
    for size in [16,32]: print(build_tileset(size)); print(check_seams(size))
