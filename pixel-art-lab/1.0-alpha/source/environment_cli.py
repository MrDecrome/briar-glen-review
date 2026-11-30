"""Public environment commands, sharing the existing pixel-art-lab launcher."""
import argparse,json,sys
from pathlib import Path
from .environment import ROOT,load,dump,validate_spec
from .terrain import build_tileset,check_seams
from .world_assets import build_assets,VEGETATION,BUILDINGS,OBJECTS
from .world import generate,validate_map

def main(argv=None):
    ap=argparse.ArgumentParser(prog='pixel-art-lab');sub=ap.add_subparsers(dest='command',required=True)
    gen=sub.add_parser('generate');gen.add_argument('kind',choices=['terrain','tileset','building','vegetation','object','environment']);gen.add_argument('spec');gen.add_argument('--hide',default='')
    compose=sub.add_parser('compose');compose.add_argument('kind',choices=['scene']);compose.add_argument('spec');compose.add_argument('--hide',default='')
    val=sub.add_parser('validate');val.add_argument('kind',choices=['environment']);val.add_argument('id')
    exp=sub.add_parser('export');exp.add_argument('kind',choices=['environment']);exp.add_argument('id');exp.add_argument('--format',choices=['godot','json'],default='godot')
    args=ap.parse_args(argv)
    if args.command in ['generate','compose']:
        s=load(args.spec)
        if args.kind in ['environment','scene']:
            result=generate(s,args.hide.split(',') if args.hide else ())
        elif args.kind in ['terrain','tileset']:
            if set(s)-{'schema','id','tile_size','seed','material'}:raise ValueError('unsupported terrain/tileset properties')
            if s.get('schema')!=f'pallab/{args.kind}@1':raise ValueError('unsupported schema')
            if args.kind=='terrain' and s.get('material') not in __import__('pallab.environment',fromlist=['MATERIALS']).MATERIALS:raise ValueError('unknown material')
            result=build_tileset(s.get('tile_size',32),s.get('seed',410));result['seams']=check_seams(s.get('tile_size',32))
        else:
            if set(s)-{'schema','id','template','variant','seed','width','height'}:raise ValueError('unsupported asset properties; edit PXL construction components for other geometry')
            if s.get('schema')!=f'pallab/{args.kind}@1':raise ValueError('unsupported schema')
            if args.kind!='building' and ('width' in s or 'height' in s):raise ValueError('width/height supported only for building construction')
            name=s['template']
            if args.kind=='vegetation':name+=f"_{s.get('variant',0)}"
            if args.kind=='building' and ('width' in s or 'height' in s):
                from .world_assets import BUILDINGS
                if s['template'] not in BUILDINGS:raise ValueError('unknown building template')
                from .environment import validate_spec
                validate_spec({'schema':'pallab/environment@1','id':s['id'],'biome':'village','map_size':[32,24],'tile_size':32,'seed':410,'art':{}})
                name=s['id'];catalog=build_assets(s.get('seed',410),custom={name:s|{'kind':'building'}})['assets']
            else:catalog=build_assets(s.get('seed',410))['assets']
            if name not in catalog:raise ValueError('unknown asset template '+name)
            result=catalog[name]
        print(json.dumps(result,indent=2));return 0
    if args.command=='validate':
        path=Path(args.id)
        m=load(path if path.is_file() else ROOT/'Generated Environments'/args.id/'map.json')
        result=validate_map(m);print(json.dumps(result,indent=2));return 0 if result['ok'] else 1
    if args.command=='export':
        if args.format=='json':print(ROOT/'Generated Environments'/args.id/'map.json')
        else:
            from .world_export import export_world
            print(export_world([args.id]))
        return 0

if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,KeyError,FileNotFoundError) as e:print(f'error: {e}',file=sys.stderr);sys.exit(2)
