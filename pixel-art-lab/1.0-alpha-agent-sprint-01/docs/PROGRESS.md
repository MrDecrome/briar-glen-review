# Multi-Agent Progress

Generated: 2026-11-30T22:52:45.972624+00:00

## Queue

```json
{
  "done": 1,
  "manual": 1,
  "queued": 32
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
  }
]
```

## Agents

```json
[
  {
    "id": "aider",
    "name": "Aider",
    "status": "unavailable",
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
    "status": "unavailable",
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
    "status": "unavailable",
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
    "status": "unavailable",
    "mode": "auto"
  }
]
```

## Recent results

```json
[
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
