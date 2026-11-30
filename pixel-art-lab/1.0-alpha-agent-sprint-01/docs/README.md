# Pixel Art Lab Multi-Agent Development System

Lightweight cooperative coding team for `~/pixel-art-lab`. Setup code lives in `agents/`; production code is not imported or modified by the coordinator.

## Agents and actual availability

| Agent | Role | Automation | Actual status |
|---|---|---|---|
| Google Antigravity | Lead engineering, visual debugging | Manual | No supported public CLI/API found on this machine. Use `handoff`. |
| Kilo Code | Bulk implementation | Manual | Desktop app at `/Applications/Kilo.app`; no `kilo` CLI on PATH. Open a session per worktree. |
| OpenCode | Independent coding/debugging | Auto if installed | Not installed. Install with `npm i -g opencode-ai`; configure local Ollama. |
| OpenRouter | Additional free model | Auto | Public models endpoint reachable; 10 `:free` models listed. No `OPENROUTER_API_KEY` set, so chat is unavailable until auth. |
| Ollama Qwen3-VL 8B | Local visual inspection | Auto | Endpoint `127.0.0.1:11434` reachable; `qwen3-vl:8b-instruct` installed; vision test returned `OK`. |

Free-tier rules enforced:
- OpenRouter only accepts model IDs ending in `:free`.
- Before a call, the coordinator checks `GET /api/v1/key` free daily remaining; exhausted means switch provider.
- Free limits: 20 requests/minute; 50/day with under 10 credits purchased, 1000/day at 10+ credits.
- Ollama is local and has no API charge.
- No paid OpenRouter model can be selected by the script.

## Install

```bash
cd ~/pixel-art-lab
source venv/bin/activate
python3 -m pip install --upgrade pip
# OpenCode (optional, free CLI)
npm i -g opencode-ai
# Ollama is already installed and running on this machine.
```

## Authentication

```bash
# OpenRouter: create a free account key, set a key-level credit cap of 0.
export OPENROUTER_API_KEY="sk-or-..."
# Optional: verify free daily remaining
curl -s https://openrouter.ai/api/v1/key -H "Authorization: Bearer $OPENROUTER_API_KEY"

# OpenCode: local Ollama only
opencode auth login
# Select the local Ollama provider/model when prompted.

# Antigravity and Kilo: no supported automation; use manual handoff.
```

## Launch

```bash
~/pixel-art-lab/agents/launch.sh
```

Single command initializes the SQLite queue, refreshes actual provider status, prints counts/agents and the next queued task.

## Queue and worktrees

```bash
cd ~/pixel-art-lab
python3 agents/agentctl.py status
python3 agents/agentctl.py list --status queued
python3 agents/agentctl.py next
python3 agents/agentctl.py claim CR-033 --agent opencode
python3 agents/agentctl.py handoff CR-001 --agent antigravity --note "Review static studio"
python3 agents/agentctl.py verify CR-033 --agent opencode
python3 agents/agentctl.py complete CR-033 --agent opencode --summary "..." --tests '{"returncode":0}'
python3 agents/agentctl.py fail CR-033 --agent opencode --error "..."
python3 agents/agentctl.py release CR-033 --agent opencode
python3 agents/agentctl.py merge CR-033 --yes
```

- Queue: `agents/queue.db` (WAL, SQLite).
- Tasks are seeded from `CODEX_REPAIR_QUEUE.md` (`CR-001`..`CR-034`).
- Claim uses `BEGIN IMMEDIATE` and rejects any path overlap with an active task.
- Worktrees: `~/pixel-art-lab-worktrees/<TASK>` on branch `codex/<TASK>`.
- Worktree creation copies the current working tree (the alpha is uncommitted), then symlinks `venv`, `repos` and `foundation/out` for validation.
- Merge requires a passing `verify` result and a clean main worktree.

## Provider commands

```bash
# Local coding/visual model
python3 agents/agentctl.py invoke CR-033 --agent ollama
python3 agents/agentctl.py inspect foundation/out/ui/sprites/bar_xp.png

# Free OpenRouter model (requires key)
python3 agents/agentctl.py invoke CR-033 --agent openrouter

# Manual agents
python3 agents/agentctl.py handoff CR-001 --agent antigravity --note "Lead review"
python3 agents/agentctl.py handoff CR-003 --agent kilo --note "Bulk implementation"
```

## Persistence and evidence

Every claim, handoff, completion, failure, verification and merge is stored in `agents/queue.db` (`tasks`, `results`, `events`). Provider connectivity evidence is written to `agents/provider_status.json` and `agents/PROVIDER_STATUS.md`.

## Extended provider inventory (actual test)

| Client / provider | Kind | Installed | Automation | Quota note |
|---|---|---|---|---|
| Google Antigravity | Agent | App/CLI not found | Manual | No public automation API |
| Kilo Code | Agent | `/Applications/Kilo.app` | Manual | Desktop app; no CLI |
| OpenCode | Client | No | Auto if installed | Local model only |
| Cline | Client | No | Manual | VS Code extension; model quota is provider's |
| GitHub Copilot Free | Client/account | No `gh copilot` | Manual | Separate GitHub account quota |
| OpenRouter | Model provider | Reachable | Auto with key | 10 `:free` models; 20 rpm, 50/day under 10 credits |
| Aider | Client | No | Auto if installed | Use local Ollama |
| Goose | Client | No | Auto if installed | Use local Ollama |
| Qwen Code | Client | No | Auto if installed | Use local Ollama |
| Ollama Qwen3-VL 8B | Local model | Yes | Auto | No API charge; one large local model at a time |

Clients are not separate model allowances. Cline, Aider, Goose, Qwen Code and OpenCode must point at Ollama or another explicitly free provider. Paid fallbacks and credit purchases are not configured.

## Review / regression / integration

```bash
python3 agents/agentctl.py verify CR-032 --agent kilo
python3 agents/agentctl.py regress CR-032 --agent kilo
python3 agents/agentctl.py review CR-032 --agent ollama
python3 agents/agentctl.py checkpoint CR-023 --agent ollama --note "local model busy"
python3 agents/agentctl.py merge CR-032 --yes
```

Merge is refused unless implementation verify, independent review by a different agent, regression checks and a clean main worktree all pass. `checkpoint` retains the worktree and releases the task for another agent.

## Current sprint

- Done: CR-032 (docs; 9/9 tests, regression, independent review).
- Manual: CR-001 -> Antigravity.
- Ready prompts: `agents/prompts/CR-002.txt`, `CR-005.txt`, `CR-023.txt`.
- Progress: `agents/PROGRESS.md`.

## Guardrails

- No production code is modified during setup.
- Approved and experimental assets are never deleted.
- No paid API model is allowed.
- No graphical application is added.
- No model training is performed.
- Agents must pass technical validation before merge.