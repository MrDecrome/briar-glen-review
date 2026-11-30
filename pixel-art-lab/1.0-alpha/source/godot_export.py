"""Functional Godot 4 SpriteFrames exporter.

Emits a real .tres with an ExtResource atlas + one AtlasTexture subresource per frame and
named directional animations (anim_dir) with correct durations (seconds) and loop flags.
"""
import os, json
from pathlib import Path

LOOP_ANIMS = {"idle", "walk", "run"}


def export_tres(atlas_png, json_path, out_tres, atlas_res_path=None, loop_anims=None):
    loop_anims = LOOP_ANIMS if loop_anims is None else set(loop_anims)
    jd = json.loads(Path(json_path).read_text())["frames"]
    # group by animation (keys are anim_dir_frame)
    groups = {}
    for key, v in jd.items():
        anim_dir, _, idx = key.rpartition("_")
        groups.setdefault(anim_dir, []).append((int(idx), v))
    for k in groups:
        groups[k].sort()
    atlas_res = atlas_res_path or ("res://" + os.path.basename(atlas_png))
    # build subresources
    subs = []
    anims = []
    sid = 0
    for name in sorted(groups):
        frames = []
        for idx, v in groups[name]:
            fr = v["frame"]; dur = v.get("duration", 100) / 1000.0
            sid += 1
            rid = f"AtlasTexture_{sid}"
            subs.append((rid, fr, dur))
            frames.append({"rid": rid, "dur": dur})
        base = name.rsplit("_", 1)[0]
        loop = base in loop_anims
        speed = 1.0  # Godot frame durations are multipliers of 1/speed; store seconds at speed=1.
        anims.append({"name": name, "loop": loop, "speed": speed, "frames": frames})
    load_steps = len(subs) + 2
    L = [f'[gd_resource type="SpriteFrames" load_steps={load_steps} format=3]', ""]
    L.append(f'[ext_resource type="Texture2D" path="{atlas_res}" id="1"]')
    L.append("")
    for rid, fr, dur in subs:
        L.append(f'[sub_resource type="AtlasTexture" id="{rid}"]')
        L.append('atlas = ExtResource("1")')
        L.append(f'region = Rect2({fr["x"]}, {fr["y"]}, {fr["w"]}, {fr["h"]})')
        L.append("")
    L.append("[resource]")
    # Godot writes animations as a literal array of dicts
    parts = []
    for a in anims:
        frs = ", ".join(
            f'{{"duration": {f["dur"]:.3f}, "texture": SubResource("{f["rid"]}")}}' for f in a["frames"])
        parts.append(
            '{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": %s.0\n}'
            % (frs, "true" if a["loop"] else "false", a["name"], int(a["speed"])))
    L.append("animations = [" + ",\n".join(parts) + "]")
    Path(out_tres).write_text("\n".join(L) + "\n")
    return out_tres, len(anims), len(subs)


if __name__ == "__main__":
    import sys
    print(export_tres(sys.argv[1], sys.argv[2], sys.argv[3]))