# CODEX START HERE — Pixel Art Lab 1.0 Alpha

Status: feature-frozen alpha handoff. Not production-ready. No further artistic corrections attempted.

## 1. What this project is
A local pixel-art generation lab that turns declarative specs into sprites, GIFs, previews, contact sheets, Godot resources and a static review site. It integrates SpriteKiln, PXL, Pixelbolt, Godot headless, Ollama and an advisory vision checker.

## 2. Architecture
```
YAML spec / PAL
  -> pallab.pal.compile_spec
  -> foundation.generators (SpriteKiln / PXL / Pixelbolt)
  -> PNG + GIF + metadata
  -> foundation.export / pallab.godot_export
  -> Godot .tres / static site / catalog
```
Layers:
- `pallab/` — current CLI, PAL compiler, catalog, studio, AI, Godot export, variation/cache.
- `foundation/` — 1.0 generators, styles, animations, effects, scene, QA, tests, demo, package source.
- `repos/pxl`, `repos/SpriteKiln`, `venv` — pinned local engines.
- `foundation/specs/` — 200 alpha specs.
- `foundation/out/` — generated artifacts and review packages.
- `~/Desktop/Pixel Art Lab/` — approved experiments and original APK (read-only references).

## 3. Source locations
| Concern | Path |
|---|---|
| CLI | `pallab/foundation_cli.py` (current), `pallab/cli.py` (legacy) |
| PAL | `pallab/pal.py` |
| Generators | `foundation/generators.py` |
| Humanoids | `pallab/humanoid/` |
| Animation | `foundation/animations.py`, `pallab/sk.py` |
| Effects | `foundation/effects.py` |
| Styles | `foundation/styles.py` |
| Scene/map | `foundation/scene.py`, `foundation/mapgen.py` |
| Environment | `pallab/environment.py`, `pallab/world.py`, `pallab/world_assets.py` |
| Export | `foundation/export.py`, `pallab/godot_export.py` |
| QA | `foundation/qa.py`, `foundation/tests/test_foundation.py` |
| Studio/AI | `pallab/studio_server.py`, `pallab/ai.py` |
| Catalog/cache | `pallab/catalog.py`, `pallab/cache.py` |
| Review publish | `~/Desktop/Pixel Art Lab/publish_review.py` |

## 4. Reproduction commands
```bash
cd ~/pixel-art-lab
source venv/bin/activate
pallab doctor
pallab status
pallab generate demo
pallab generate all
pallab animate
pallab validate
pallab inspect foundation/out/creatures/creature_wolf.png
pallab export knight
pallab studio --port 8765
```
Full rebuild:
```bash
cd ~/pixel-art-lab
source venv/bin/activate
python3 foundation/tests/test_foundation.py
pallab generate all
python3 -m json.tool foundation/out/package/1.0-alpha/validation/url-check.json
```

## 5. Known defects
See `CODEX_REPAIR_QUEUE.md` (CR-001..CR-034) and `CODEX_AUDIT.md`.
Headline blockers:
- 113/136 animation intents alias to idle/walk.
- 18 buildings, 18 professions, 14 terrain and 16 vegetation share one geometry each.
- PAL renders only 5/12 declared types.
- Four conflicting asset schemas.
- Hardcoded paths and duplicated package source.
- Validation is smoke-only.
- Godot export lacks TileSet/collision/anchors.
- Cache/variation unused.
- Studio is static; AI has no repair loop.

## 6. Approved / highest-quality references
| Use | Path |
|---|---|
| Humanoid anatomy/IK/equipment | `~/Desktop/Pixel Art Lab/Experiment 0.5.2a/` |
| Approved wolf | `~/Desktop/Pixel Art Lab/Experiment 0.5.1a/` |
| Objects + states | `~/Desktop/Pixel Art Lab/Universal Object Library 0.5.4a/`, `Universal Object States 0.5.4b/` |
| Environment/architecture/interiors | `~/Desktop/Pixel Art Lab/Experiment 0.4/` |
| Briar Glen backend | `~/Desktop/Pixel Art Lab/Briar Glen - Prototype 0.3 Backend/` |
| Approved game | `~/Desktop/Pixel Art Lab/RPG Prototype 0.2.1/` |
| Original APK (never modify) | `~/Documents/The-Last-Blacksmith-RPG-Phase-3.1.apk` |

## 7. Recommended repair order
1. Unify schemas and remove hardcoded paths.
2. Consolidate CLIs; delete duplicate `Review Package/source`.
3. Replace primitive alpha geometry with family/species-specific anatomy using approved references.
4. Implement real animation library and remove aliases.
5. Complete PAL compiler (inheritance/defaults/deps/targets).
6. Wire cache/variation/catalog into CLI/demo.
7. Add positive/negative QA regression suite.
8. Build Studio editor/queue/persistence.
9. Add AI validation/repair loop.
10. Complete Godot TileSet/Atlas/collision export.
11. Benchmark and finalize integration.

## 8. Ground rules for Codex
- Preserve all approved and experimental assets.
- Do not claim production readiness.
- Do not add unrelated features during repair.
- Keep the original APK untouched.
- Re-run `pallab validate` and URL checks after each repair batch.
