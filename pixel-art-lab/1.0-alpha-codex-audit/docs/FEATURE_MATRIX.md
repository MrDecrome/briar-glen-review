# Feature Matrix — Master Directive vs Alpha

Legend: REAL = functional; PARTIAL = metadata/primitive; MISSING = not implemented.

| Directive area | Requested | Alpha status | Evidence |
|---|---|---|---|
| 0.5.2 body profiles | 12 configurable | PARTIAL | 12 primitive specs, no anatomy params |
| 0.5.2 appearance | hair/beard/ears/scars/tattoos/clothing/armor | MISSING | only hair sphere + apron |
| 0.5.2 slots | 13 slots + incompatibility | MISSING | no slot system in alpha |
| 0.5.2 professions | 18 presets | PARTIAL | 18 names, 1 geometry |
| 0.5.3 locomotion | 15 | PARTIAL | aliases to 2 templates |
| 0.5.3 combat | 21 | PARTIAL | aliases |
| 0.5.3 gathering | 11 | PARTIAL | aliases |
| 0.5.3 crafting | 15 | PARTIAL | aliases |
| 0.5.3 everyday | 20 | PARTIAL | aliases |
| 0.5.3 compatibility | events/contact/root/IK | MISSING | metadata only |
| 0.5.4 objects | 37 + states | REAL | 0.5.4a/b |
| 0.5.4 new categories | 67 | PARTIAL | 1 geometry per category |
| 0.5.4 variants | size/material/wear/contents | PARTIAL | states only for 12 objects |
| 0.5.4 attachment contract | 10 anchors | PARTIAL | fields exist, not enforced |
| 0.5.5 creatures | 55 | PARTIAL | family templates, not species |
| 0.5.5 creature anims | 6 families | PARTIAL | metadata aliases |
| 0.6 styles | 10 | PARTIAL | ramps/resolution only |
| 0.6 style props | 16 controls | MISSING | no dithering/outline/lighting API |
| 0.6 resolutions | 7 | PARTIAL | 64/96 only |
| 0.6.5 biomes | 14 | PARTIAL | 1 tile geometry |
| 0.6.5 terrain | tiles/transitions | REAL | existing 0.4 system |
| 0.6.5 vegetation | 16 | PARTIAL | 1 geometry |
| 0.6.5 architecture | 18 | PARTIAL | 1 geometry; 0.4 has 9 real |
| 0.6.5 interiors | 13 | REAL | existing 0.4 interiors |
| 0.6.6 effects | 49 | REAL | Pixelbolt GIFs |
| 0.6.6 effect controls | color/intensity/duration | MISSING | presets as-is |
| 0.7 technical QA | broad | PARTIAL | smoke tests |
| 0.7 geometry QA | joints/contacts/hinges | PARTIAL | 0.5.4b only |
| 0.7 visual QA | inspect_art | REAL | advisory |
| 0.7 regression | positive/negative | MISSING | no fixtures |
| 0.8 PAL | 12 types | PARTIAL | 5 render |
| 0.8 PAL features | inheritance/defaults/migration | MISSING | no |
| 0.8.1 variation | deterministic | PARTIAL | unused module |
| 0.8.2 scene | compose/lighting | PARTIAL | flat PIL + 0.4 world |
| 0.8.3 map | rules/nav | PARTIAL | 0.4 maps + simple rooms |
| 0.8.4 UI | icons/bars/panels | PARTIAL | 29 sprites, no nine-slice |
| 0.9 studio | full editor | MISSING | static browser |
| 0.9.1 AI | NL->PAL | PARTIAL | single call, untested |
| 0.9.2 export | Godot full | PARTIAL | SpriteFrames only |
| 0.9.3 perf | cache/incremental | MISSING | module unused |
| 0.9.4 catalog | search/deps | PARTIAL | metadata only |
| 1.0 integration | full pack | PARTIAL | 10-asset demo |
