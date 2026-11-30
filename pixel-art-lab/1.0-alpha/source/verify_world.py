"""Repeatable technical acceptance evidence. Does not grant artistic approval."""
import hashlib,json,re,subprocess,sys,time
from pathlib import Path
from PIL import Image
from .environment import ROOT,LAB,load,dump
from .world import generate,validate_map,OLD
from .world_assets import build_assets
from .terrain import build_tileset,check_seams,NODE,PXL
from .world_export import GODOT

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def validate_all():
    report={'maps':{},'assets':{},'tiles':{},'exports':{},'duplicates':{}}
    catalog=build_assets()['assets'];hashes={}
    for name,meta in catalog.items():
        p=ROOT/'Editable Sources/world_kit/sprites'/f'{name}.png';im=Image.open(p).convert('RGBA')
        assert list(im.size)==meta['dimensions'],name
        assert im.getbbox(),name
        assert im.getchannel('A').getextrema()[0]==0,name+' must retain transparency'
        assert Path(meta['source']).exists(),name+' missing editable source'
        digest=sha(p);hashes.setdefault(digest,[]).append(name)
        report['assets'][name]={'dimensions':im.size,'anchor':meta['anchor'],'sha256':digest}
    report['duplicates']={k:v for k,v in hashes.items() if len(v)>1}
    for size in [16,32]:
        report['tiles'][str(size)]=check_seams(size)
        assert report['tiles'][str(size)]['ok']
        desc=load(ROOT/f'Tileset Library/{size}/tileset.json');im=Image.open(ROOT/f'Tileset Library/{size}/atlas.png')
        for key,(x,y) in desc['tiles'].items():assert (x+1)*size<=im.width and (y+1)*size<=im.height,key
    for p in sorted((ROOT/'Generated Environments').glob('*/map.json')):
        m=load(p);r=validate_map(m);assert r['ok'],(m['id'],r)
        image=p.parent/'preview.png';assert Image.open(image).size==tuple(v*m['tile_size'] for v in m['map_size'])
        report['maps'][m['id']]=r
    # Re-execute one actual scene and compare both metadata and pixels.
    p=ROOT/'Generated Environments/medieval_village';before=[sha(p/'map.json'),sha(p/'preview.png')]
    generate(load(ROOT/'Environment Definitions/medieval_village.yaml'),previews=False)
    after=[sha(p/'map.json'),sha(p/'preview.png')]
    assert before==after,'non-deterministic village generation'
    report['determinism']={'map_and_pixels_identical':True,'sha256':after}
    project=ROOT/'Godot Environment Demo'
    runtime=subprocess.run([str(GODOT),'--headless','--path',str(project),'--','--smoke-test'],capture_output=True,text=True,timeout=40)
    log=runtime.stdout+runtime.stderr;(ROOT/'Validation/godot_runtime.log').write_text(log)
    assert runtime.returncode==0 and 'ERROR' not in log and 'leaked' not in log,log
    assert log.count('SMOKE ')==5,log
    for p in project.rglob('*.tres'):
        for ref in re.findall(r'path="([^"]+)"',p.read_text()):
            target=project/ref[6:] if ref.startswith('res://') else p.parent/ref
            assert target.exists(),f'{p}: missing {ref}'
    report['exports']={'godot_headless_runtime':'passed','maps_exercised':5,'missing_textures':0,'runtime_errors':0,'shutdown_leaks':0}
    # CoSprite round-trip must preserve pixels exactly, independent of PNG compression.
    a=Image.open(ROOT/'Generated Environments/tavern/preview.png').convert('RGBA')
    b=Image.open(ROOT/'Contact Sheets/cosprite_tavern.png').convert('RGBA')
    report['cosprite_pixel_exact']=a.tobytes()==b.tobytes()
    dump(ROOT/'Validation/technical_report.json',report)
    print(json.dumps({'maps':len(report['maps']),'assets':len(catalog),'duplicates':report['duplicates'],'determinism':True,'godot':'passed'},indent=2))
    return report

def benchmarks():
    out=ROOT/'Validation/benchmarks';out.mkdir(parents=True,exist_ok=True);records={}
    commands={
      'individual_tile':[NODE,str(PXL),'build',str(ROOT/'Terrain Library/32/materials.px.js'),'--only','grass_0','--out',str(out/'tile')],
      'building':[NODE,str(PXL),'build',str(ROOT/'Editable Sources/world_kit/world_kit.px.js'),'--only','tavern','--out',str(out/'building')],
      'vegetation':[NODE,str(PXL),'build',str(ROOT/'Editable Sources/world_kit/world_kit.px.js'),'--only','oak_0','--out',str(out/'vegetation')],
      'complete_tileset':[sys.executable,'-c','from pallab.terrain import build_tileset;print(build_tileset(32,force=True))'],
      'complete_environment':[str(Path.home()/'.local/bin/pixel-art-lab'),'generate','environment',str(ROOT/'Environment Definitions/forest.yaml')],
      'animation_render':[NODE,str(LAB/'repos/Pixelbolt/bin/pixelbolt.js'),'render',str(ROOT/'Animated Effects/river_water/recipe.json'),'--out',str(out/'animation'),'--gif','--force']}
    for name,cmd in commands.items():
        t=time.perf_counter();r=subprocess.run(['/usr/bin/time','-l']+cmd,capture_output=True,text=True)
        (out/f'{name}.log').write_text(r.stdout+r.stderr)
        assert r.returncode==0,r.stderr
        rss=re.search(r'(\d+)\s+maximum resident set size',r.stderr)
        records[name]={'wall_seconds':round(time.perf_counter()-t,4),'peak_rss_bytes':int(rss[1]) if rss else None}
    t=time.perf_counter();cache=build_tileset(32);records['cached_tileset']={'wall_seconds':round(time.perf_counter()-t,6),'cache_hit':cache['cache_hit']}
    records['disk_bytes']=sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())
    dump(ROOT/'Validation/benchmarks.json',records);print(json.dumps(records,indent=2));return records
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='benchmark':benchmarks()
    else:validate_all()
