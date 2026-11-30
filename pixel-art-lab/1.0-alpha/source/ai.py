"""Optional local natural-language -> PAL adapter (Ollama). Deterministic pipeline remains usable."""
import json, os, urllib.request, yaml
from . import pal
HOST=os.environ.get("OLLAMA_HOST","http://127.0.0.1:11434")
MODEL=os.environ.get("PAL_AI_MODEL","qwen3-vl:8b-instruct")
PROMPT=("Translate the user's asset request into ONE PAL YAML document. Output only YAML, no markdown. "
        "Schema: asset: {schema: pallab/pal@1, id: snake_case, type: humanoid|creature|object|building|vegetation|terrain|effect|scene, ...}. "
        "Use only supported types and fields. Request: ")
def generate(text):
    body=json.dumps({"model":MODEL,"messages":[{"role":"user","content":PROMPT+text}],"stream":False,"options":{"temperature":0.1}}).encode()
    req=urllib.request.Request(HOST+"/api/chat",data=body,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=300) as r: raw=json.loads(r.read())["message"]["content"]
    raw=raw.strip().removeprefix("```yaml").removeprefix("```").removesuffix("```")
    s=yaml.safe_load(raw); pal.validate(s); return s
