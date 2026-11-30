# Kilo implementation guide

Experiment 0.5.2a provides a native SpriteKiln humanoid compiler. It derives
structural anatomy from the calibrated Briar Glen road warden host and uses one
resolver for all six body profiles and two outfits. The stable road warden and
the Briar Glen prototype remain review references.

## Commands

From the Pixel Art Lab root, use the existing venv and launcher.

```sh
cd "$HOME/pixel-art-lab"
R="$HOME/Desktop/Pixel Art Lab/Experiment 0.5.2a"
./venv/bin/python -m pallab.humanoid.build --out "$R"
./venv/bin/python -m pallab.humanoid.review --out "$R"
./venv/bin/python -m pallab.humanoid.validate --out "$R"
./venv/bin/python -m pallab.humanoid.godot_check --out "$R"
./venv/bin/python -m unittest discover -s tests -v
```

Generate one existing case or an independent custom profile.

```sh
"$HOME/.local/bin/pixel-art-lab" generate humanoid --profile dwarf --outfit guard --out "$R"
"$HOME/.local/bin/pixel-art-lab" generate humanoid --input "$R/Examples/elf_scout.yaml" --out /tmp/elf-scout
```

Add `--spec-only` to resolve a model and run the fit without baking PNGs.
`--jobs` controls the SpriteKiln worker count. Use a new output directory for
custom profiles. The benchmark review and validators expect exactly the
twelve stock profile/outfit directories.

## Reusable APIs

| API | Responsibility |
| --- | --- |
| `pallab.humanoid.rig.Anatomy.parse(mapping)` | Reject unknown fields, invalid enums and invalid multipliers |
| `pallab.humanoid.rig.fitting(spec, anatomy, species)` | Apply geometry dimensions, joint lengths and sockets to the host |
| `pallab.humanoid.components.resolve(catalog, names, species)` | Enforce required slots, exclusion rules and exclusive grips before fitting |
| `pallab.humanoid.components.apply(...)` | Use 3D kit mounts and local geometry recipes before rasterization |
| `pallab.humanoid.build.compile_model(name, profile, outfit, output)` | Write a structured input, SpriteKiln spec, palette and fitting audit |
| `pallab.humanoid.build.compile_clips(target, original, anatomy)` | Sample and fit supported native curves into SpriteKiln keys |
| `pallab.humanoid.rig.measure_pose(spec, env)` | Measure elbow and knee bends, lengths, ground clearance and grip errors |
| `spritekiln.rig.Ctx`, `spritekiln.anim.frames_of` | Resolve skeletal frames and clip samples |
| `pallab.godot_export.export_tres` | Generate a Godot SpriteFrames library from atlas JSON |

## Rig and coordinate conventions

+Y is up, +Z is authored forward, +X is the anatomical left. Ground is Y=0.
The camera uses 38° pitch and 0.04 world units per pixel, 2×2 sampling with
two-hit coverage. Direction names are SpriteKiln's S, SE, E, NE, N, NW, W, SW.
Keep facing names and world-space mirroring separate. SpriteKiln creates
`_R` frames from `_L` where the right frame is absent, including IK chains.

```text
root → torso_rot → pelvis → spine → chest → neck_joint → headbase → head
                     │                ├── back
                     │                └── shoulder → elbow → wrist → hand / grip
                     └── hip → knee → ankle → sole / foot_mount
```

Two-link IK provides elbow, wrist, knee and ankle positions. The sole frame is
anchored at the solved ankle and follows foot yaw and pitch. Alias frames
`upper_arm_*`, `forearm_*`, `hand_*`, `thigh_*`, `lower_leg_*` and
`foot_mount_*` expose landmark origins. Fitted arm and leg volumes use the
solved endpoints, so the alias rotation by itself is not a replacement for
a new segment alignment rule.

| Socket | Mount and usage |
| --- | --- |
| `ground` | Root origin. The JSON pivot is its projected cell coordinate |
| `plant_L`, `plant_R` | Boot sole marker. Validate true sole bottom from fitted geometry |
| `grip_L`, `grip_R` | Solved wrists. A held kit receives one exclusive grip |
| `back` | Rear chest mount for fitted packs |
| `head`, `chest`, `hip` | Hat, chest accent and belt reference points |
| `short_sword_hit`, `short_sword_tip`, `round_shield_block`, `smith_hammer_hit` | Kit-provided projected attachments when equipped |

The third coordinate in SpriteKiln's exported socket records is signed
depth in projected pixels. It is not a height. Per-frame offsets are
relative to the root anchor. Use the exact pivot from the atlas JSON for
placement. Use transparent 64 px cells or the 72 px padded cells for
taller fits. Both use the same native pixel density.

## Anatomy and components

| Anatomy key | Standard range or options |
| --- | --- |
| `height` | 0.80–1.14 |
| `body_width` | 0.84–1.25 |
| `shoulders` | 0.88–1.25 |
| `torso` | 0.91–1.09 |
| `arms` | 0.90–1.10 |
| `legs` | 0.80–1.09 |
| `muscularity` | 0.84–1.32 |
| `mass` | 0.84–1.27 |
| `head_shape` | balanced, long, square |
| `ears` | hidden, round, pointed |
| `skin` | light, warm, brown, deep |

Species values are human, dwarf and elf. Numeric values are unitless
multipliers. Height combines with limb and torso ratios. A combo inside
the individual ranges still needs fit, atlas and visual validation. The
compiler also rejects shoulder spacing that exceeds the supported upper-arm
and torso overlap.

A `pallab/humanoid@1` document has `id`, `species`, `anatomy`,
`components` and optional material overrides. The catalog schema is
`pallab/humanoid-components@1`. Each entry names `slot`, `fitting`, `mount`,
`occlusion` and exactly one of `kit` or `recipe`. Kits use validated SpriteKiln
parameters. `incompatible` is a component-ID list. Optional `species`
restricts a component to named profiles. A head, top, bottom and boots are
required. Other slots are exclusive except accessories. Weapon/tool share one
grip. The cloak and backpack are currently mutually exclusive.

Material colors are RGB hex bases under `colors` with six-band generated
ramps. `component_materials` maps individual equipped kit IDs to
`{kitMaterial: hostMaterial}`. See the elf-scout example for a hammer
remapping. Visibility normally follows the depth buffer.
`covers_head_details` suppresses hair, facial hair, outer ears and face
details under a closed helmet. Use the open circlet to retain visible ears.

Catalog slots cover heads, hairstyles, facial hair, tops, bottoms, gloves,
boots, helmets, armor, cloaks, backpacks, weapons, shields, tools and
accessories. Geometry fitting profiles in the shared rig tune the garment
radii and handle roots. PXL remains available for intentional surface detail
or separate icons. It is unnecessary for fitting anatomy and does not replace
the kit depth pass.

## Shared animation and export

Idle, walk and run are the original `pallab.sk.ANIM_LIBRARY` curves as used by
the road warden. The compiler samples `frames_of` and writes explicit native
`keys`. Each key retains `ms`, the source `event` array and the fitted `set`
channels. The compiler checks that the input is direction-independent
before sharing one baked timeline over eight yaws. Native equipment gaze or
profile decisions can still read renderer direction.

Foot targets are scaled by leg length. The solver lowers the pelvis as
needed for both feet while keeping authored plant Y fixed. Arm targets are
mapped relative to shoulder spacing and clamped inside elbow reach. Solid
boot profiles are tested against the actual plane. Measured joint bend is
0° at full extension. The validation envelope is 14–169° for knees and
29–164° for elbows on this clip set. Idle, walk and run are in-place. A
foot can slide against world geometry if the actor speed does not match the
gait stride. Evaluate gameplay pace when installing a new body fit.

The fixture preserves `weapon_swing` and `weapon_impact` timing from the
existing thrust keyframes. Only the static, idle, walk and run clips are
baked in this benchmark. Each export contains a PNG atlas, JSON frames and
directional socket/event tracks, SpriteFrames `.tres`, eight-direction GIFs
and contact sheets. On import, keep the atlas PNG beside the resource and use
nearest filtering with the JSON pivot.

## Required checks and write scope

Run the unit suite for input rejection, fit, timing and event checks. Run
the atlas validator for each cell, every directional socket timeline, render
QA, full keyframe reach and sole contact. Run the Godot test for resource
loading, duration, texture region and live playback. Inspect a native sheet
in front, side, rear and diagonals beside the road warden. Inspect actual
motion frames, then compare a fresh independent export before delivering.

Kilo can extend `pallab/humanoid/`, add tests in `tests/test_humanoid.py`,
and edit Experiment 0.5.2a example specs, review notes and deliverables.
Update `pallab/cli.py` only for the humanoid command dispatch. Keep the
humanoid skill section and KILO_CONTEXT.md current. Preserve the pinned
host and palette unless a separately approved rendering revision requires
changes. Preserve SpriteKiln and PXL engines, prior experiment outputs,
Briar Glen 0.2.1 and other prototype copies, The Last Blacksmith RPG and
the studio application.
