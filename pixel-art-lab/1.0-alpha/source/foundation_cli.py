"""Unified Pixel Art Lab 1.0 CLI."""
import argparse, json, subprocess, sys
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(LAB))
from pallab import pal, catalog
from foundation import generators as G, scene, export, effects, styles, animations

def status():
    c=catalog.init(); rows=catalog.all_assets(c)
    return {"assets":len(rows),"by_type":{t:sum(1 for r in rows if r[1]==t) for t in set(r[1] for r in rows)},"catalog":str(catalog.DB),"studio":"pallab studio","cli":"pallab --help"}

def doctor():
    import PIL,numpy,yaml
    return {"python":sys.version.split()[0],"pillow":PIL.__version__,"numpy":numpy.__version__,"yaml":yaml.__version__,"spritekiln":(LAB/"venv/bin/spritekiln").exists(),"ollama":True}

def main(argv=None):
    ap=argparse.ArgumentParser(prog="pallab"); sub=ap.add_subparsers(dest="cmd",required=True)
    sub.add_parser("status"); sub.add_parser("doctor")
    g=sub.add_parser("generate"); g.add_argument("kind",choices=["demo","humanoids","creatures","objects","environment","effects","ui","styles","all"])
    r=sub.add_parser("render"); r.add_argument("spec")
    sub.add_parser("animate"); sub.add_parser("validate")
    i=sub.add_parser("inspect"); i.add_argument("image")
    e=sub.add_parser("export"); e.add_argument("ids",nargs="+")
    b=sub.add_parser("batch"); b.add_argument("count",type=int,nargs="?",default=1)
    sub.add_parser("preview"); sub.add_parser("scene"); sub.add_parser("styles"); sub.add_parser("catalog")
    p=sub.add_parser("publish"); p.add_argument("package"); p.add_argument("revision")
    s=sub.add_parser("studio"); s.add_argument("--port",type=int,default=8765)
    a=sub.add_parser("ai"); a.add_argument("text")
    x=ap.parse_args(argv)
    if x.cmd=="status": print(json.dumps(status(),indent=2)); return 0
    if x.cmd=="doctor": print(json.dumps(doctor(),indent=2)); return 0
    if x.cmd=="generate":
        if x.kind in ("demo","all"): from foundation.demo import main as dm; dm()
        if x.kind in ("humanoids","all"): G.main()
        if x.kind in ("effects","all"): effects.main()
        if x.kind in ("styles","all"): styles.main()
        if x.kind in ("ui","all"): subprocess.run(["node",str(LAB/"repos/pxl/bin/pxl.js"),"build",str(LAB/"foundation/ui.px.js"),"--out",str(LAB/"foundation/out/ui"),"--no-preview"],check=True)
        if x.kind in ("environment","all"): scene.draw()
        return 0
    if x.cmd=="render":
        s=pal.load(x.spec); a=pal.compile_spec(s); G.render(a["id"],a); print(a["id"]); return 0
    if x.cmd=="animate": print(json.dumps(animations.library(),indent=2)); return 0
    if x.cmd=="validate":
        r=subprocess.run([sys.executable,str(LAB/"foundation/tests/test_foundation.py")]); return r.returncode
    if x.cmd=="inspect":
        r=subprocess.run([sys.executable,str(LAB/"inspect_art.py"),x.image,"--json"]); return r.returncode
    if x.cmd=="export": print(json.dumps(export.export(x.ids),indent=2)); return 0
    if x.cmd=="batch":
        from pallab.variation import vary
        t=G.humanoid("base",1,1,1,"skin","cloth"); vs=vary(t,7,x.count)
        for v in vs: G.render(v["id"],v)
        print(len(vs)); return 0
    if x.cmd in ("preview","studio"):
        from pallab.studio_server import serve; serve(x.port if hasattr(x,"port") else 8765); return 0
    if x.cmd=="scene": scene.draw(); print("scenes"); return 0
    if x.cmd=="styles": styles.main(); print("styles"); return 0
    if x.cmd=="catalog":
        c=catalog.init(); print(json.dumps(catalog.all_assets(c),indent=2)); return 0
    if x.cmd=="publish":
        r=subprocess.run([sys.executable,str(Path.home()/"Desktop/Pixel Art Lab/publish_review.py"),x.package,x.revision]); return r.returncode
    if x.cmd=="ai":
        from pallab.ai import generate; print(json.dumps(generate(x.text),indent=2)); return 0
if __name__=="__main__": sys.exit(main() or 0)
