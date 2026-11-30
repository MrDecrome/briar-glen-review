"""Local Pixel Art Lab Studio: static server + asset browser."""
import json, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
ROOT=LAB/"foundation/out"
HTML="""<!doctype html><meta charset=utf-8><title>Pixel Art Lab Studio</title>
<style>body{background:#16181b;color:#eadfc7;font:14px system-ui;margin:0}header{padding:14px;border-bottom:1px solid #333}h1{font-size:18px;margin:0}#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:8px;padding:12px}figure{margin:0;background:#0f1113;border:1px solid #333;border-radius:8px;padding:6px}img{width:96px;height:96px;object-fit:contain;image-rendering:pixelated;background:#222}figcaption{font-size:11px;color:#a8afa3}</style>
<header><h1>Pixel Art Lab Studio — 1.0 Alpha</h1><div id=status>loading…</div></header><div id=grid></div>
<script>fetch('/api/assets').then(r=>r.json()).then(a=>{document.getElementById('status').textContent=a.length+' assets';let g=document.getElementById('grid');a.slice(0,120).forEach(x=>{let f=document.createElement('figure'),i=document.createElement('img'),c=document.createElement('figcaption');i.src='/sprites/'+x.id+'/'+x.id+'_s.png';c.textContent=x.id;g.append(f);f.append(i,c)})})</script>"""
class H(SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a,directory=str(ROOT),**k)
    def do_GET(self):
        if self.path=="/": self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers(); self.wfile.write(HTML.encode()); return
        if self.path=="/api/assets":
            a=[{"id":p.name} for p in (ROOT/"sprites").iterdir() if p.is_dir()]
            b=json.dumps(a).encode(); self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(b); return
        return super().do_GET()
def serve(port=8765):
    s=ThreadingHTTPServer(("127.0.0.1",port),H); print(f"http://127.0.0.1:{port}/"); s.serve_forever()
