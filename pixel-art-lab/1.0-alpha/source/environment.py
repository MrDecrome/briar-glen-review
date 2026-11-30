"""Versioned world contract. Artwork profiles are independent of seeded map layouts.
No engine installation or prior-experiment mutation occurs in this module.
"""
from pathlib import Path
import json, re, yaml

LAB = Path(__file__).resolve().parents[1]
ROOT = Path.home() / 'Desktop/Pixel Art Lab/Experiment 0.4'
SCHEMA = 'pallab/environment@1'
STYLE = ROOT / 'Style Profiles/fantasy-gba-environment.yaml'
MATERIALS = ('grass','dirt','stone','sand','gravel','mud','moss','snow','wood','dungeon','cobblestone','shallow_water','deep_water')
NEIGHBORS = [(0,-1,1),(1,0,2),(0,1,4),(-1,0,8),(1,-1,16),(1,1,32),(-1,1,64),(-1,-1,128)]

def blob_mask(mask):
    for diagonal,a,b in [(16,1,2),(32,2,4),(64,4,8),(128,8,1)]:
        if mask & a == 0 or mask & b == 0: mask &= ~diagonal
    return mask
BLOB_MASKS = sorted(set(blob_mask(i) for i in range(256)))

def dump(path, data):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2)+'\n')
    return path

def load(path):
    return yaml.safe_load(Path(path).read_text())

def validate_spec(s):
    if not isinstance(s,dict): raise ValueError('environment must be a mapping')
    known={'schema','id','biome','map_size','tile_size','seed','art','terrain_layers','buildings','vegetation','objects','water','effects','collision','navigation','entries','exits','anchors','character','interior'}
    extra=set(s)-known
    if extra: raise ValueError('unsupported environment properties: '+', '.join(sorted(extra)))
    for field in ['schema','id','biome','map_size','tile_size','seed','art']:
        if field not in s: raise ValueError('missing '+field)
    if s['schema']!=SCHEMA: raise ValueError('unsupported schema version')
    if not isinstance(s['id'],str) or not re.fullmatch('[a-z][a-z0-9_]{0,63}',s['id']): raise ValueError('invalid environment identifier')
    if s['biome'] not in ['village','forest','dungeon','tavern','cave']: raise ValueError('unsupported biome')
    if s['tile_size'] not in [16,32]: raise ValueError('tile_size must be 16 or 32')
    if not isinstance(s['map_size'],list) or len(s['map_size'])!=2 or any(type(v)!=int or not 16<=v<=128 for v in s['map_size']): raise ValueError('map_size must be two integers from 16 through 128')
    if type(s['seed'])!=int: raise ValueError('seed must be an integer')
    if not isinstance(s['art'],dict) or set(s['art'])-{'profile','palette'}: raise ValueError('unsupported art property')
    for field in ['terrain_layers','buildings','vegetation','objects','water','effects','entries','exits','anchors']:
        if field in s and not isinstance(s[field],list): raise ValueError(field+' must be a list')
    if s.get('interior') not in [None,'medieval_house','tavern','blacksmith_workshop','merchant_shop','castle_room','dungeon_chamber']:raise ValueError('unsupported interior template')
    if s.get('navigation'):
        if not isinstance(s['navigation'],dict) or set(s['navigation'])-{'mode','require_all_walkable'}:raise ValueError('unsupported navigation property')
        if s['navigation'].get('mode','grid4')!='grid4':raise ValueError('unsupported navigation mode')
    return s

def style_for(s=None):
    style=load((s or {}).get('art',{}).get('profile',STYLE))
    if style.get('schema')!='pallab/environment-style@1': raise ValueError('unsupported style schema')
    if s and s['art'].get('palette'): style['palette']=load(s['art']['palette'])
    return style

def mask_at(grid,x,y,material):
    h=len(grid); w=len(grid[0]); bits=0
    for dx,dy,b in NEIGHBORS:
        if 0<=x+dx<w and 0<=y+dy<h and grid[y+dy][x+dx]==material: bits|=b
    return blob_mask(bits)
