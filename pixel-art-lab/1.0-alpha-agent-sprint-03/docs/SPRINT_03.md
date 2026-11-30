# Sprint 03 — Provider Completion Matrix

Date: 2026-11-30. Additional spend: $0. No credentials exposed.

| Provider / client | Install | Auth | Free access | Coding test | Assigned / status |
|---|---|---|---|---|---|
| Google Antigravity (`agy`) | Installed 1.5.20 | Interactive Google OAuth required | Consumer free plan; automation allowed only for own scripts | Not run | CR-001, CR-021 manual |
| Kilo Code | App installed | Manual desktop | No CLI | Not run | CR-029 manual |
| OpenCode | Installed 2.4.3 | Local Ollama | Yes | `run` OK; catalog file edited, bug fixed, integrated | CR-019 checkpointed, CR-020 done |
| Cline | Installed 3.0.76 | Local Ollama via OpenAI-compatible | Yes | Connected; 180s timeout, no edit | CR-019 checkpointed |
| GitHub Copilot CLI | Installed 1.0.117 | Local Ollama BYOK; GitHub policy bypassed | Yes | File edited; import + 9/9 tests pass; integrated | CR-034 done |
| OpenRouter | Reachable | `OPENROUTER_API_KEY` required | 10 `:free` models; 20 rpm, 50/day under 10 credits | Not run | None |
| Aider | Installed 0.82.3 | Local Ollama | Yes | Created passing PAL smoke test | CR-016 in progress |
| Goose | Installed 1.61.1 from official GitHub release | Local Ollama | Yes | File edited; repaired placeholder; 9/9 tests | CR-019 in progress |
| Qwen Code | Installed 0.29.1 | Local Ollama | Yes | File edited; import pass; independent review failed | CR-033 in progress |
| Ollama Qwen3-VL | Installed | Local | Yes | Vision + coding backend | Visual review |
| GitHub Models | `gh models` extension installed | GitHub account enablement required | Free quota, not yet usable | CLI returned parse error | None |
| Groq | Not configured | `GROQ_API_KEY` required | Free key tier | Not run | None |
| Cerebras | Not configured | `CEREBRAS_API_KEY` required | Free key tier | Not run | None |
| NVIDIA Developer API | Not configured | `NVIDIA_API_KEY` required | Free key tier | Not run | None |
| Google Gemini API | Not configured | `GEMINI_API_KEY` required | Free key tier | Not run | None |
| Hugging Face Inference | Not configured | `HF_TOKEN` required | Free monthly credits | Not run | None |

Quota note: OpenCode, Cline, Copilot, Aider, Goose and Qwen Code all point at the same local Ollama model. They are independent clients, not independent inference capacity. Only one large local model is used at a time.

## Exact manual auth
- Antigravity: run `agy`, open the printed Google URL, sign in. For headless CI use `GEMINI_API_KEY` plus `{"modelProvider":"gemini"}` in `~/.gemini/antigravity-cli/settings.json`.
- OpenRouter: create a key at https://openrouter.ai/settings/keys, set a 0 credit cap, then `export OPENROUTER_API_KEY=...`.
- GitHub Models: run `gh auth login`, then `gh models run openai/gpt-4o-mini "Reply OK"`; enable GitHub Models for the account if it errors.
- Groq: `export GROQ_API_KEY=...`; Cerebras: `export CEREBRAS_API_KEY=...`; NVIDIA: `export NVIDIA_API_KEY=...`; Gemini: `export GEMINI_API_KEY=...`; Hugging Face: `export HF_TOKEN=...`.

## Queue state
Done: CR-020, CR-032, CR-034. In progress: CR-016, CR-019, CR-021, CR-029, CR-033. Manual: CR-001. Queued: 25. Main tests remain 9/9.