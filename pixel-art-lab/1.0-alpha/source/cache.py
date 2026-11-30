"""Spec-hash cache for incremental generation."""
import hashlib, json
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]
CACHE=LAB/"foundation/out/cache"
def key(spec):
    return hashlib.sha1(json.dumps(spec,sort_keys=True).encode()).hexdigest()[:16]
def fresh(spec,outdir):
    k=key(spec); p=Path(outdir)/f".cache-{k}"
    return k,p.exists()
def touch(spec,outdir):
    k=key(spec); p=Path(outdir)/f".cache-{k}"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(k); return k
