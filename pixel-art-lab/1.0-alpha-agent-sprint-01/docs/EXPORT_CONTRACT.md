# Engine-Neutral Export Contract

Status: 1.0 Alpha handoff. This contract describes what the current exporter actually emits; it does not claim production readiness.

## 1. Canonical asset identity
- `id`: stable snake_case string.
- `schema`: PAL schema identifier (currently fragmented; see `CODEX_REPAIR_QUEUE.md` CR-005).
- `category`: humanoid, creature, object, building, vegetation, terrain, effect, scene, collection.
- `source`: generator and spec path.

## 2. Required files per asset
| Kind | Required | Optional |
|---|---|---|
| Sprite | `id_s.png` (south), `id.png` (preview) | GIF, metadata JSON |
| Directional | `id_<heading>.png` for each heading | contact sheet |
| Object state | `id_<state>.png` | state metadata |
| Effect | `id.gif` | frame PNGs |
| Scene | `id.png` | placement JSON |

## 3. Frame metadata
```json
{
  "id": "knight",
  "frame_width": 64,
  "frame_height": 64,
  "frames": 6,
  "fps": 8,
  "loop": true,
  "anchors": {"feet": [32, 60], "hand": [48, 32]}
}
```
Current alpha exporters do not emit all fields. Missing fields must be treated as unknown, not as zero.

## 4. Godot target
Current `pallab.godot_export` emits `SpriteFrames` `.tres` only. It does not emit:
- `TileSet` / `AtlasTexture`
- collision shapes
- anchors or attachment points
- animation events or root motion

A complete Godot integration must add those resources without changing the PNG contract.

## 5. Engine-neutral rules
- PNG is the interchange format; engine resources are derived.
- No engine-specific data may be required to reconstruct an asset.
- Missing metadata is allowed during alpha but must be reported.
- Asset identity and frame order are stable across exporters.
- Approved artwork is never overwritten by an export.

## 6. Validation
- `pallab validate` checks file counts and smoke imports.
- `pallab export <ids>` must run without modifying source PNGs.
- A future exporter must add round-trip checks for frame count, dimensions and anchors.