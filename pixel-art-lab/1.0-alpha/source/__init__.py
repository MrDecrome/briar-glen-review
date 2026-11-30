"""pallab — Pixel Art Lab universal character pipeline (Experiment 0.2-0.3).

Independent engines stay separate; this package is the lightweight glue:
  spec -> (spritekiln | pxl | pixelbolt) adapters -> compose -> validate -> export.

Modules:
  spec      universal character spec, style profile, asset registry, validation
  sk        SpriteKiln adapter (spec -> YAML, rig variants, kits, animations)
  pxl       PXL adapter (equipment / props)
  pb        Pixelbolt adapter (effects)
  compose   multi-engine composition + animation events + export
"""
__version__ = "0.2.0"