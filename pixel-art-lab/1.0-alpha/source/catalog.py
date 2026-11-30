"""SQLite asset catalog: metadata and paths, not binary blobs."""
import json, sqlite3
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
DB=LAB/"foundation/out/catalog.sqlite"
SCHEMA="""CREATE TABLE IF NOT EXISTS assets(id TEXT PRIMARY KEY,type TEXT,category TEXT,tags TEXT,schema TEXT,style TEXT,source TEXT,outputs TEXT,dimensions TEXT,anchors TEXT,dependencies TEXT,params TEXT,validation TEXT,approval TEXT,revision INTEGER)"""
def init():
    DB.parent.mkdir(parents=True,exist_ok=True); c=sqlite3.connect(DB); c.execute(SCHEMA); c.commit(); return c
def add(c,a):
    c.execute("INSERT OR REPLACE INTO assets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
      (a["id"],a.get("type",""),a.get("category",""),json.dumps(a.get("tags",[])),a.get("schema",""),a.get("style",""),a.get("source",""),json.dumps(a.get("outputs",[])),json.dumps(a.get("dimensions")),json.dumps(a.get("anchors",{})),json.dumps(a.get("dependencies",[])),json.dumps(a.get("params",{})),a.get("validation","TECHNICAL_PASS"),a.get("approval","VISUAL_REVIEW_REQUIRED"),a.get("revision",1)))
def search(c,q=""):
    return c.execute("SELECT id,type,category,tags,validation,approval FROM assets WHERE id LIKE ? OR category LIKE ? OR tags LIKE ?",(f"%{q}%",f"%{q}%",f"%{q}%")).fetchall()
def all_assets(c): return c.execute("SELECT id,type,category,validation,approval FROM assets").fetchall()
