# Pixel Art Lab 1.0 Alpha — Codex Audit

Date: 2026-11-30. Feature expansion frozen. No artistic corrections attempted.

## 1. Executive result
The 1.0 Alpha is a broad functional scaffold, not a production asset platform. It proves the pipeline end-to-end (PAL -> SpriteKiln/PXL/Pixelbolt -> PNG/GIF -> Godot), but most breadth is primitive geometry and metadata aliases. Codex should consolidate and replace, not polish the alpha primitives.

## 2. Measured reuse / placeholder metrics
- 200 foundation specs, 1600 sprites, but only 25 unique geometry hashes across all 200.
- Buildings: 18 specs, 1 unique geometry.
- Professions: 18 specs, 1 unique geometry.
- Terrain: 14 specs, 1 unique geometry.
- Vegetation: 16 specs, 1 unique geometry.
- Objects: 67 specs, 25 unique geometries; blacksmithing 13 specs / 1 geometry; furniture 11 / 1; alchemy 9 / 1; farming 9 / 1; misc 12 / 1.
- Animation: 136 intents, 11 templates; 61 fall back to idle, 52 to walk (113/136 aliases).
- PAL: 12 declared types; 5 render real geometry (humanoid, creature, object, building, vegetation/terrain); object_state is not compiled distinctly; scene/collection/effect/animation are metadata only.
- Tests: 9 file-count/smoke tests; no negative fixtures, no solved-joint checks, no material-reference validation, no clipping assertions for foundation.
- Cache/variation: implemented but unused by CLI/demo.
- Studio: static asset browser, no editor state, no generation queue, no project save/load.
- AI: single Ollama call, no schema repair loop, no unsupported-request handling, untested in alpha.

## 3. Subsystem audit
| Subsystem | Real implementation | Placeholder / gap |
|---|---|---|
| Humanoids 0.5.2 | Existing modular humanoid/IK/equipment system | Alpha 12 profiles are primitive; no hair/beard/ear/scar/tattoo variants; no slot incompatibility rules |
| Professions | Preset metadata + apron/belt | All 18 share one geometry; no profession-specific tools/poses |
| Activities 0.5.3 | 12 real SpriteKiln templates | 124 intents alias to idle/walk; no root motion, contact targets, object visibility, IK constraints |
| Objects 0.5.4a/b | 37 objects + 36 states, real geometry/state deltas | New 67 alpha objects are category primitives; attachment contract not enforced |
| Creatures 0.5.5 | 55 species names | All quadrupeds share one body; birds/arthropods/aquatic/reptiles/fantasy are one template per family; no species anatomy |
| Styles 0.6 | 10 profiles changing ramps/resolution | Tint is crude; no dithering/outline/lighting/ambient controls |
| Environment 0.6.5 | Existing PXL world/terrain/building/interior/map system | Alpha buildings/vegetation/terrain are placeholders; existing 0.4 system is the high-quality reference |
| Effects 0.6.6 | 49 Pixelbolt GIFs | No per-effect color/intensity/duration/rate API; presets used as-is |
| QA 0.7 | Technical smoke tests + advisory vision | No geometry/solved-joint/negative/regression suite |
| PAL 0.8 | YAML -> generators | No inheritance, defaults, version migration, dependency resolution, export targets |
| Variation 0.8.1 | Seeded jitter | Unused; no constraints/required/excluded components |
| Scene 0.8.2 | 10 PIL composites + existing world | No depth sort/occlusion/lighting/weather; alpha scenes are flat |
| Map 0.8.3 | Existing world maps + simple room generator | No navigation/collision/POI rules in alpha mapgen |
| UI 0.8.4 | 29 PXL sprites | No nine-slice, no style variants, no icon/world-scale separation |
| Studio 0.9 | Static server | No editor, queue, project persistence, history |
| AI 0.9.1 | Ollama adapter | No validation/repair loop, no alternatives |
| Export 0.9.2 | Godot .tres + headless check | No TileSet/AtlasTexture/collision/anchors; other engines undocumented |
| Performance 0.9.3 | Cache module | Cache unused; no incremental generation, memory benchmarks |
| Catalog 0.9.4 | SQLite metadata | No dependencies/regeneration/missing-file scan/favorites |
| Integration 1.0 | Demo + CLI | Demo is 10 assets; not a complete medieval pack |

## 4. Conflicting / duplicated code
- Schemas: `pallab/asset@1` (alpha), `pallab/object@2` (0.5.4a), `pallab/environment-asset@1` (0.4), `pallab/humanoid@1`, `pallab/map@1`.
- Two CLIs: `pallab/cli.py` (legacy character/environment) and `pallab/foundation_cli.py` (1.0).
- `foundation/Review Package/source/*` duplicates `pallab/*` and `foundation/*`.
- Alpha object geometry duplicates 0.5.4a object geometry.
- `foundation/generators.py` mixes humanoid/creature/object/building/vegetation/terrain in one file.
- Hardcoded paths: `pallab/world.py`, `environment.py`, `humanoid/*`, `foundation_cli.py`, `package.py`, `terrain.py`, legacy `cli.py`.

## 5. Highest-quality references Codex must reuse
- Humanoids: `~/Desktop/Pixel Art Lab/Experiment 0.5.2a/` (modular anatomy, IK, equipment, review sheets).
- Wolf: `~/Desktop/Pixel Art Lab/Experiment 0.5.1a/` (approved static wolf v2).
- Objects/states: `~/Desktop/Pixel Art Lab/Universal Object Library 0.5.4a/` and `Universal Object States 0.5.4b/`.
- Environment/architecture: `~/Desktop/Pixel Art Lab/Experiment 0.4/` (PXL world kit, tileset, buildings, interiors, maps).
- Briar Glen: `~/Desktop/Pixel Art Lab/Briar Glen - Prototype 0.3 Backend/` and approved `RPG Prototype 0.2.1`.
- Original APK: `~/Documents/The-Last-Blacksmith-RPG-Phase-3.1.apk` (never modify).

## 6. Recommended repair order
1. Schema unification + path/config cleanup.
2. Consolidate CLIs and remove duplicate package source.
3. Replace alpha creature/building/profession geometry with family-specific anatomy using 0.5.2a/0.4 references.
4. Implement real animation library (no idle/walk aliases) with events/contact/root/IK.
5. Complete PAL compiler (inheritance/defaults/deps/export targets).
6. Wire cache/variation/catalog into CLI and demo.
7. Build QA regression suite with positive/negative fixtures.
8. Studio editor + queue + project persistence.
9. AI validation/repair loop.
10. Godot TileSet/Atlas/collision export and engine-neutral docs.
11. Final integration and performance benchmarks.
