# Architecture
- `pallab/` existing package: SpriteKiln/PXL/Pixelbolt adapters, humanoid, environment, world, Godot export.
- `foundation/` 1.0 generators: humanoids, creatures, objects, buildings, vegetation, terrain, effects, UI, styles, scenes, demo.
- `pallab/pal.py`: high-level PAL YAML -> existing generators. No new rasterizer.
- `pallab/catalog.py`: SQLite metadata/path catalog.
- `pallab/cache.py`: spec-hash cache.
- `pallab/studio_server.py`: local HTTP studio.
- `pallab/ai.py`: optional Ollama adapter.
- `pallab/cli.py`: unified CLI.
Coordinate system: Y-up, 8 directions, pitch 38, scale 0.04, supersample 2.
