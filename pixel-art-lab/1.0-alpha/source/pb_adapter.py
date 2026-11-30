"""Pixelbolt adapter: procedural effect library (10 effects) -> frames + GIF.

Uses Pixelbolt's shipped fluid/fx sources (examples/) compiled to recipes and rendered.
Effects are transparent, palette-tinted via the shared palette where the source allows.
"""
import os, subprocess, json

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PB = os.path.join(LAB, "repos", "Pixelbolt", "bin", "pixelbolt.js")
EX = os.path.join(LAB, "repos", "Pixelbolt", "examples")

# effect id -> (source example, size, frames)
EFFECTS = {
    "fireball":        ("fireball.fx.json", 32, 8),
    "fire_explosion":  ("fire-explosion.fx.json", 40, 8),
    "sword_slash":     ("slash-hit.fx.json", 32, 6),
    "heavy_impact":    ("explosion.fluid.json", 40, 8),
    "dust_burst":      ("dust-wave.fluid.json", 32, 8),
    "hammer_sparks":   ("coin-sparkle.fx.json", 24, 6),
    "magic_aura":      ("magic-swirl.fluid.json", 32, 8),
    "healing":         ("healing-circle.fx.json", 32, 8),
    "smoke":           ("smoke-puff.fluid.json", 32, 8),
    "water_splash":    ("splash.fluid.json", 32, 8),
}


def _run(args):
    r = subprocess.run(["node", PB] + args, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def build_all(outdir):
    os.makedirs(outdir, exist_ok=True)
    results = {}
    for fx, (src, size, frames) in EFFECTS.items():
        d = os.path.join(outdir, fx)
        os.makedirs(d, exist_ok=True)
        recipe = os.path.join(d, "recipe.json")
        rc1, o1 = _run(["compile", os.path.join(EX, src), "--out", recipe,
                        "--size", f"{size}x{size}", "--frames", str(frames)])
        rc2, o2 = _run(["render", recipe, "--out", os.path.join(d, "out"), "--gif", "--look"])
        results[fx] = {"source": src, "compile_rc": rc1, "render_rc": rc2,
                       "frames": frames, "size": size,
                       "out": os.path.join(d, "out")}
    with open(os.path.join(outdir, "effects_index.json"), "w") as f:
        json.dump(results, f, indent=2)
    return results


if __name__ == "__main__":
    import sys
    r = build_all(sys.argv[1] if len(sys.argv) > 1 else "out")
    for k, v in r.items():
        print(k, v["compile_rc"], v["render_rc"])