# Version Compatibility Matrix

Status: 1.0 Alpha. Versions are document-level compatibility, not a production support promise.

| Component | Version | Compatible input | Output | Notes |
|---|---|---|---|---|
| PAL | `pallab/pal@1` | alpha specs | generators | No inheritance/defaults/migration yet |
| Humanoid | `pallab/humanoid@1` | 0.5.2a profiles | PNG/GIF | Primitive alpha profiles |
| Object | `pallab/object@2` | 0.5.4a/b | PNG/GIF | Conflicts with `pallab/asset@1` |
| Environment asset | `pallab/environment-asset@1` | 0.4 world kit | PNG | Conflicts with alpha asset schema |
| Map | `pallab/map@1` | 0.4 / alpha mapgen | JSON/PNG | Two generators |
| Tileset | `pallab/tileset@1` | 0.4 terrain | PNG + JSON | 8-bit blob mask |
| Godot | 4.x | `.tres` SpriteFrames | Godot import | No TileSet/collision yet |
| Review gallery | static | package directory | GitHub Pages | Existing publisher |

## Compatibility rules
- An exporter must declare the PAL schema versions it accepts.
- Unknown schema versions fail closed.
- PNG frame order is stable; metadata may be extended additively.
- Breaking changes require a new schema version and a migration note.
- Approved assets remain readable by the current alpha.