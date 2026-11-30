# Codex Repair Queue

Severity: BLOCKER / HIGH / MEDIUM / LOW. Every row is reproducible from the 1.0 Alpha.

| ID | Severity | Area | Problem | Source | Repro |
|---|---|---|---|---|---|
| CR-001 | MEDIUM | Studio | Static server lacks editor state, generation queue, project save/load | pallab/studio_server.py | `pallab studio` |
| CR-002 | MEDIUM | AI | NL adapter has no model availability/schema-repair loop | pallab/ai.py | `pallab ai "make a knight"` |
| CR-003 | HIGH | Art | Foundation creatures/objects/buildings/vegetation/terrain are primitive shared geometry | foundation/generators.py | `pallab generate all` |
| CR-004 | LOW | Publish | 0.5.4b has two preview 404s | Pages | URL check |
| CR-005 | BLOCKER | Schema | Four incompatible asset schemas (`pallab/asset@1`, `object@2`, `environment-asset@1`, `humanoid@1`) | pallab/pal.py, world_assets.py | `pallab render foundation/specs/creature_wolf.yaml` |
| CR-006 | BLOCKER | Geometry | 18 building specs share one geometry hash | foundation/specs/building_*.yaml | geometry hash audit |
| CR-007 | BLOCKER | Geometry | 18 profession specs share one geometry hash | foundation/specs/profession_*.yaml | geometry hash audit |
| CR-008 | BLOCKER | Geometry | 14 terrain, 16 vegetation, 67 object specs collapse to 1-25 geometries | foundation/specs | geometry hash audit |
| CR-009 | BLOCKER | Animation | 113/136 animation intents alias to idle/walk | foundation/animations.py | `pallab animate` |
| CR-010 | HIGH | Animation | No contact targets, root motion, IK constraints, object visibility, or per-action events | pallab/sk.py, foundation/animations.py | `pallab animate` |
| CR-011 | HIGH | PAL | Only 5/12 declared types render geometry; scene/collection/effect/animation metadata only | pallab/pal.py | `pallab render` on scene/collection |
| CR-012 | HIGH | PAL | No inheritance, defaults, version migration, dependency resolution, export targets | pallab/pal.py | `pallab render` |
| CR-013 | HIGH | Paths | Hardcoded `~/Desktop/...` and `~/.local/bin` paths in 10+ modules | pallab/world.py, environment.py, humanoid/*, foundation_cli.py, package.py | grep audit |
| CR-014 | HIGH | Duplication | `foundation/Review Package/source/*` duplicates `pallab/*` and `foundation/*` | foundation/Review Package | diff audit |
| CR-015 | HIGH | CLI | Two CLIs (`pallab/cli.py`, `pallab/foundation_cli.py`) with overlapping commands | pallab/cli.py | `pallab --help` |
| CR-016 | HIGH | Validation | 9 smoke tests only; no negative fixtures, solved-joint checks, material refs, clipping assertions | foundation/tests | `pallab validate` |
| CR-017 | HIGH | QA | No regression suite; vision QA is advisory and not gated | foundation/qa.py | `pallab inspect` |
| CR-018 | MEDIUM | Variation | Seeded variation implemented but unused; no constraints/required/excluded components | pallab/variation.py | `pallab batch 4` |
| CR-019 | MEDIUM | Cache | Cache module unused; every generation re-renders | pallab/cache.py | `pallab generate all` twice |
| CR-020 | MEDIUM | Catalog | SQLite metadata only; no dependencies/regeneration/missing-file scan | pallab/catalog.py | `pallab catalog` |
| CR-021 | MEDIUM | Effects | No color/intensity/duration/rate API; 49 presets used as-is | foundation/effects.py | `pallab generate effects` |
| CR-022 | MEDIUM | Styles | Only ramps/resolution; no dithering/outline/lighting/ambient controls | foundation/styles.py | `pallab styles` |
| CR-023 | MEDIUM | Creatures | All quadrupeds share one body; birds/arthropods/aquatic/reptiles/fantasy are one template/family | foundation/generators.py | `pallab generate creatures` |
| CR-024 | MEDIUM | Humanoids | No hair/beard/ear/scar/tattoo variants; no 13-slot incompatibility rules | pallab/humanoid/* | `pallab generate humanoids` |
| CR-025 | MEDIUM | Objects | Attachment contract (10 anchors) not enforced; new 67 objects have no attachment points | pallab/pal.py | `pallab render foundation/specs/object_*.yaml` |
| CR-026 | MEDIUM | Scene | Flat PIL composites; no depth sort/occlusion/lighting/weather | foundation/scene.py | `pallab scene` |
| CR-027 | MEDIUM | Map | Alpha mapgen has no navigation/collision/POI rules | foundation/mapgen.py | `pallab generate environment` |
| CR-028 | MEDIUM | UI | No nine-slice, style variants, or icon/world-scale separation | foundation/ui.px.js | `pallab generate ui` |
| CR-029 | HIGH | Export | Godot export emits SpriteFrames only; no TileSet/AtlasTexture/collision/anchors | pallab/godot_export.py | `pallab export knight` |
| CR-030 | MEDIUM | Performance | No incremental generation, memory/CPU benchmarks, or cache hit metrics | pallab/bench.py | `pallab batch 100` |
| CR-031 | MEDIUM | Integration | Demo is 10 assets, not a complete medieval pack | foundation/demo.py | `pallab generate demo` |
| CR-032 | LOW | Docs | No engine-neutral export contract or version compatibility matrix | docs | audit |
| CR-033 | LOW | AI | No unsupported-request handling or alternative generation | pallab/ai.py | `pallab ai "spaceship"` |
| CR-034 | LOW | World | Legacy `pallab/world.py` builds maps from hardcoded old experiment | pallab/world.py | `pallab --help` legacy path |

## Sprint status — 2026-11-30
- CR-032 DONE: engine-neutral export contract + version matrix; 9/9 tests, regression pass, independent Ollama review PASS. Controlled merge blocked by dirty main worktree.
- CR-001 MANUAL: handed to Google Antigravity (no automation API).
- CR-002 READY: OpenRouter free model prompt at `agents/prompts/CR-002.txt`; needs `OPENROUTER_API_KEY`.
- CR-005 READY: OpenCode prompt at `agents/prompts/CR-005.txt`; OpenCode not installed.
- CR-023 QUEUED: local Ollama is the only auto provider; do not run large models in parallel.
- Remaining queue: 32 queued, 1 manual, 1 done.

## Sprint 02 — 2026-11-30
- Checkpoint commit `7719949` preserves all pre-sprint work; main was clean before integration.
- CR-032 DONE + INTEGRATED: export contract/version matrix.
- CR-020 DONE + INTEGRATED: catalog missing-file scan.
- CR-016 IN PROGRESS: Aider added a passing PAL smoke test.
- CR-019 ASSIGNED: OpenCode worktree ready.
- CR-021 ASSIGNED: Antigravity manual worktree ready.
- CR-029 ASSIGNED: Kilo manual worktree ready.
- CR-001 MANUAL: Antigravity.
- Installed: OpenCode 2.4.3, Aider 0.82.3, Copilot CLI 1.0.117 (policy-blocked), Qwen Code 0.29.1 (auth required).
- Unavailable: Goose installer failed; Cline has no CLI/VS Code; Antigravity/Kilo manual.
- Provider evidence: `agents/SPRINT_02.md`, `agents/provider_status.json`.

## Sprint 03 — 2026-11-30
- Installed and connected: Antigravity CLI 1.5.20 (auth required), Cline 3.0.76 (local Ollama), Goose 1.61.1 (local Ollama), Qwen Code 0.29.1 (local Ollama), Copilot CLI 1.0.117 (local Ollama BYOK).
- CR-034 DONE + INTEGRATED: legacy world path now env-overridable; Copilot file edit + 9/9 tests.
- CR-033 IN PROGRESS: Qwen edited `pallab/ai.py`; import passes, independent review failed.
- CR-019 IN PROGRESS: Goose added `cache_stats`; placeholder damage repaired; 9/9 tests.
- CR-016 IN PROGRESS: Aider smoke test passes.
- Auth required: OpenRouter, GitHub Models, Groq, Cerebras, NVIDIA, Gemini, Hugging Face.
- Main tests: 9/9 pass. See `agents/SPRINT_03.md`.
