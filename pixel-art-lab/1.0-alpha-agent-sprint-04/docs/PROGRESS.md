# Multi-Agent Progress

Generated: 2026-11-30T23:47:57.999683+00:00

## Queue

```json
{
  "done": 4,
  "in_progress": 4,
  "manual": 1,
  "queued": 25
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
    "assigned_to": "goose",
    "paths_json": "[\"pallab/cache.py\"]"
  },
  {
    "id": "CR-029",
    "title": "Godot export emits SpriteFrames only; no TileSet/AtlasTexture/collision/anchors",
    "status": "in_progress",
    "assigned_to": "kilo",
    "paths_json": "[\"pallab/godot_export.py\", \"foundation/export.py\"]"
  },
  {
    "id": "CR-033",
    "title": "No unsupported-request handling or alternative generation",
    "status": "in_progress",
    "assigned_to": "qwen",
    "paths_json": "[\"pallab/ai.py\"]"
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
    "status": "available",
    "mode": "manual"
  },
  {
    "id": "cerebras",
    "name": "Cerebras",
    "status": "auth_required",
    "mode": "manual"
  },
  {
    "id": "cline",
    "name": "Cline",
    "status": "available",
    "mode": "manual"
  },
  {
    "id": "copilot",
    "name": "GitHub Copilot Free",
    "status": "available",
    "mode": "manual"
  },
  {
    "id": "gemini",
    "name": "Google Gemini API",
    "status": "auth_required",
    "mode": "manual"
  },
  {
    "id": "githubmodels",
    "name": "GitHub Models",
    "status": "auth_required",
    "mode": "manual"
  },
  {
    "id": "goose",
    "name": "Goose",
    "status": "available",
    "mode": "auto"
  },
  {
    "id": "groq",
    "name": "Groq",
    "status": "auth_required",
    "mode": "manual"
  },
  {
    "id": "huggingface",
    "name": "Hugging Face Inference",
    "status": "auth_required",
    "mode": "manual"
  },
  {
    "id": "kilo",
    "name": "Kilo Code",
    "status": "manual",
    "mode": "manual"
  },
  {
    "id": "nvidia",
    "name": "NVIDIA Developer API",
    "status": "auth_required",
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
    "status": "available",
    "mode": "auto"
  }
]
```

## Recent results

```json
[
  {
    "task_id": "CR-021",
    "agent_id": "antigravity",
    "kind": "implementation",
    "status": "pass",
    "created_at": "2026-11-30T23:47:56.436180+00:00"
  },
  {
    "task_id": "CR-021",
    "agent_id": "ollama",
    "kind": "review",
    "status": "pass",
    "created_at": "2026-11-30T23:47:49.911656+00:00"
  },
  {
    "task_id": "CR-021",
    "agent_id": "antigravity",
    "kind": "regression",
    "status": "pass",
    "created_at": "2026-11-30T23:47:39.158121+00:00"
  },
  {
    "task_id": "CR-021",
    "agent_id": "antigravity",
    "kind": "verify",
    "status": "pass",
    "created_at": "2026-11-30T23:47:39.019204+00:00"
  },
  {
    "task_id": "CR-034",
    "agent_id": "copilot",
    "kind": "implementation",
    "status": "pass",
    "created_at": "2026-11-30T23:40:51.068044+00:00"
  },
  {
    "task_id": "CR-034",
    "agent_id": "ollama",
    "kind": "review",
    "status": "pass",
    "created_at": "2026-11-30T23:40:50.967667+00:00"
  },
  {
    "task_id": "CR-033",
    "agent_id": "qwen",
    "kind": "regression",
    "status": "pass",
    "created_at": "2026-11-30T23:40:31.442482+00:00"
  },
  {
    "task_id": "CR-033",
    "agent_id": "ollama",
    "kind": "review",
    "status": "fail",
    "created_at": "2026-11-30T23:40:31.265894+00:00"
  },
  {
    "task_id": "CR-033",
    "agent_id": "qwen",
    "kind": "implementation",
    "status": "pass",
    "created_at": "2026-11-30T23:40:11.629662+00:00"
  },
  {
    "task_id": "CR-033",
    "agent_id": "qwen",
    "kind": "regression",
    "status": "pass",
    "created_at": "2026-11-30T23:40:11.551224+00:00"
  },
  {
    "task_id": "CR-033",
    "agent_id": "ollama",
    "kind": "review",
    "status": "fail",
    "created_at": "2026-11-30T23:40:11.317160+00:00"
  },
  {
    "task_id": "CR-019",
    "agent_id": "goose",
    "kind": "verify",
    "status": "pass",
    "created_at": "2026-11-30T23:39:53.872772+00:00"
  },
  {
    "task_id": "CR-034",
    "agent_id": "copilot",
    "kind": "regression",
    "status": "pass",
    "created_at": "2026-11-30T23:36:43.934332+00:00"
  },
  {
    "task_id": "CR-034",
    "agent_id": "copilot",
    "kind": "verify",
    "status": "pass",
    "created_at": "2026-11-30T23:36:43.783604+00:00"
  },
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
  }
]
```
