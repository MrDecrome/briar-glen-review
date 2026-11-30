# Technology audit

The original 0.2–0.3 architecture separates the universal character spec,
SpriteKiln rendering, PXL icon/surface authoring, effects composition and
Godot export. Its humanoid template already has game-facing camera
calibration, anatomy volumes, mirrored arms and legs, two-link IK, and
world-space depth compositing. The original adapter adjusted a few widths
and head offsets. Its legacy scale helper does not map all primitive
payloads or retarget IK reach. The new compiler uses the existing
SpriteKiln template conventions and fits nested primitive fields and
goals together.

| Inspected source | Finding and choice |
| --- | --- |
| 0.2–0.3 rig and character definitions, ARCHITECTURE.md, pallab adapters | Keep legacy formats and CLI behavior. Add dedicated versioned humanoid inputs |
| SpriteKiln rig.py, anim.py, spec.py, kits.py, export.py and upstream kits | Reuse the native two-link solver, mirrored frames, depth, palette and event pipeline |
| PXL README, reference and Pixel Art Lab PXL adapter | Reuse hand-authored raster detail and icon workflows where useful. Shared fit must happen in 3D before PXL |
| Briar Glen warden YAML and palette | Use a copy as the calibrated reference host. Keep original game assets read-only |
| Briar Glen 0.2.1 combat generator | It adds native keyframes to the same host and extracts impacts from the SpriteKiln JSON. Test impact preservation without deploying combat |
| Godot exporter and previous character resources | Reuse SpriteFrames exporter, timing units and directional names. Verify both native canvas sizes in Godot |
| KILO_CONTEXT.md and Pixel Art Lab skill copies | Link exact CLI, contract, tests and source ownership |

The benchmark atlas is rendered by SpriteKiln and reviewed at one source
pixel to one displayed pixel. The review uses the approved road warden PNG
from the frozen prototype next to each profile.
