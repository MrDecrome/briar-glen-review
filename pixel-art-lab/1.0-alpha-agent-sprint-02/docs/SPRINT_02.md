# Sprint 02 — Provider Activation and Assignments

Date: 2026-11-30. Additional spend: $0.

| Provider / client | Installation | Authentication | Free model access | Assigned task | Actual evidence |
|---|---|---|---|---|---|
| Google Antigravity | Not installed; no public CLI found | Manual | No supported automation | CR-001, CR-021 | Manual handoff only |
| Kilo Code | `/Applications/Kilo.app` installed | Manual desktop | No CLI | CR-029 | Manual worktree ready |
| OpenCode | Installed v2.4.3 | Local Ollama; no account needed | Yes, local | CR-019 | `opencode run` returned OK; catalog task file modified |
| Cline | Not installed; no VS Code CLI | N/A | N/A | Manual | Extension-only client |
| GitHub Copilot CLI | Installed 1.0.117 | GitHub login present, but org policy denies CLI | No | None | `Access denied by policy settings` |
| OpenRouter | Reachable | No `OPENROUTER_API_KEY` | 10 `:free` models visible | None | Auth required; paid fallback disabled |
| Aider | Installed 0.82.3 | Local Ollama | Yes, local | CR-016 | Created `tests/test_regression_smoke.py`; test passes |
| Goose | Official installer failed (HTTP 618) | N/A | N/A | None | Not installed |
| Qwen Code | Installed 0.29.1 | No auth type selected | No | None | Auth required |
| Ollama Qwen3-VL 8B | Installed | Local | Yes | Visual review | Vision call returned OK |

Quota note: OpenCode and Aider both use the same local Ollama model. They are clients, not independent model allowances. No two large local models are run simultaneously.

## Current assignments
- CR-016 Aider — in progress; one smoke test added and passing.
- CR-019 OpenCode — worktree ready.
- CR-020 OpenCode — done and integrated; `missing_files` scan added.
- CR-021 Antigravity — manual worktree ready.
- CR-029 Kilo — manual worktree ready.
- CR-032 Kilo — done and integrated; export contract and version matrix.
- CR-001 Antigravity — manual.

## Integration
Main worktree checkpoint commit `7719949` preserved all prior work. CR-020 and CR-032 passed verify, independent review and regression, then were merged through `agentctl merge`. Main tests: 9/9 pass.