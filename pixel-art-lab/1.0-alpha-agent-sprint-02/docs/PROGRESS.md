# Multi-Agent Progress

Generated: 2026-11-30T23:11:09.945999+00:00

## Queue

```json
{
  "done": 2,
  "in_progress": 4,
  "manual": 1,
  "queued": 27
}
```

## Active / checkpointed

```json
[
  {
    "id": "CR-001",
    "title": "Static server lacks editor state, generation queue, project save/load",
    "status": "manual",
    "assigned_to": "antigravity",
    "paths_json": "[\"pallab/studio_server.py\"]"
  },
  {
    "id": "CR-016",
    "title": "9 smoke tests only; no negative fixtures, solved-joint checks, material refs, clipping assertions",
    "status": "in_progress",
    "assigned_to": "aider",
    "paths_json": "[\"foundation/tests\", \"foundation/qa.py\"]"
  },
  {
    "id": "CR-019",
    "title": "Cache module unused; every generation re-renders",
    "status": "in_progress",
    "assigned_to": "opencode",
    "paths_json": "[\"pallab/cache.py\"]"
  },
  {
    "id": "CR-021",
    "title": "No color/intensity/duration/rate API; 49 presets used as-is",
    "status": "in_progress",
    "assigned_to": "antigravity",
    "paths_json": "[\"foundation/effects.py\"]"
  },
  {
    "id": "CR-029",
    "title": "Godot export emits SpriteFrames only; no TileSet/AtlasTexture/collision/anchors",
    "status": "in_progress",
    "assigned_to": "kilo",
    "paths_json": "[\"pallab/godot_export.py\", \"foundation/export.py\"]"
  }
]
```

## Agents

```json
[
  {
    "id": "aider",
    "name": "Aider",
    "status": "available",
    "mode": "auto"
  },
  {
    "id": "antigravity",
    "name": "Google Antigravity",
    "status": "manual",
    "mode": "manual"
  },
  {
    "id": "cline",
    "name": "Cline",
    "status": "unavailable",
    "mode": "manual"
  },
  {
    "id": "copilot",
    "name": "GitHub Copilot Free",
    "status": "auth_required",
    "mode": "manual"
  },
  {
    "id": "goose",
    "name": "Goose",
    "status": "unavailable",
    "mode": "auto"
  },
  {
    "id": "kilo",
    "name": "Kilo Code",
    "status": "manual",
    "mode": "manual"
  },
  {
    "id": "ollama",
    "name": "Ollama Qwen3-VL 8B",
    "status": "available",
    "mode": "auto"
  },
  {
    "id": "opencode",
    "name": "OpenCode",
    "status": "available",
    "mode": "auto"
  },
  {
    "id": "openrouter",
    "name": "OpenRouter",
    "status": "auth_required",
    "mode": "auto"
  },
  {
    "id": "qwen",
    "name": "Qwen Code",
    "status": "auth_required",
    "mode": "auto"
  }
]
```

## Recent results

```json
[
  {
    "task_id": "CR-020",
    "agent_id": "opencode",
    "kind": "implementation",
    "status": "pass",
    "created_at": "2026-11-30T23:08:00.617275+00:00"
  },
  {
    "task_id": "CR-020",
    "agent_id": "opencode",
    "kind": "regression",
    "status": "pass",
    "created_at": "2026-11-30T23:08:00.540340+00:00"
  },
  {
    "task_id": "CR-020",
    "agent_id": "ollama",
    "kind": "review",
    "status": "pass",
    "created_at": "2026-11-30T23:07:54.637049+00:00"
  },
  {
    "task_id": "CR-020",
    "agent_id": "opencode",
    "kind": "regression",
    "status": "fail",
    "created_at": "2026-11-30T23:07:42.467685+00:00"
  },
  {
    "task_id": "CR-020",
    "agent_id": "opencode",
    "kind": "verify",
    "status": "pass",
    "created_at": "2026-11-30T23:07:42.322971+00:00"
  },
  {
    "task_id": "CR-032",
    "agent_id": "kilo",
    "kind": "implementation",
    "status": "pass",
    "created_at": "2026-11-30T22:52:45.677469+00:00"
  },
  {
    "task_id": "CR-032",
    "agent_id": "ollama",
    "kind": "review",
    "status": "pass",
    "created_at": "2026-11-30T22:52:39.598716+00:00"
  },
  {
    "task_id": "CR-032",
    "agent_id": "ollama",
    "kind": "review",
    "status": "pass",
    "created_at": "2026-11-30T22:52:21.292790+00:00"
  },
  {
    "task_id": "CR-032",
    "agent_id": "kilo",
    "kind": "regression",
    "status": "pass",
    "created_at": "2026-11-30T22:52:01.920689+00:00"
  },
  {
    "task_id": "CR-032",
    "agent_id": "kilo",
    "kind": "verify",
    "status": "pass",
    "created_at": "2026-11-30T22:52:01.773193+00:00"
  },
  {
    "task_id": "CR-033",
    "agent_id": "ollama",
    "kind": "verify",
    "status": "pass",
    "created_at": "2026-11-30T22:47:11.903858+00:00"
  }
]
```
