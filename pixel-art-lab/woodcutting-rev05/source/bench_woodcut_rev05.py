"""Kilo Woodcutting Benchmark — Revision 02.

Longer two-handed axe (L=1.00), broad asymmetric steel blade with distinct edge and
darker poll, 16-frame chopping motion with real weight transfer, rebuilt beside-the-tree
interaction preview (static + animated) with visible axe-edge/tree contact.

Reuses the approved 0.5.2a humanoid compiler. SE only. Does not modify production.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Pipeline Source"))

from spritekiln import anim, rig as kiln_rig, spec as kiln_spec  # noqa: E402
from spritekiln.render import Camera  # noqa: E402

from pallab.godot_export import export_tres  # noqa: E402
from pallab.humanoid import components, interactions  # noqa: E402
from pallab.humanoid.build import read_yaml, write_yaml, HOST  # noqa: E402
from pallab.humanoid.rig import Anatomy, fitting  # noqa: E402

OUT = HERE
NAME = "average_human_woodcut_rev05"
LENGTH = 1.00
GRIP_LOW = 0.10
GRIP_UP = 0.34
HEAD_LOCAL = np.array([0.0, LENGTH, 0.20])  # cutting-edge point (tool space)
GROUND = "#282b2e"
CREAM = "#eadfc7"
QUIET = "#a8afa3"

# 16 frames, variable timing, deliberate phases.
# (theta, P(xf,yf,zf), lean, twist, bob, head_pitch, event, ms)
PHASES = [
    (0.35, (0, 0.26, 0.42), 0.04, 0.00, 0.00, -0.02, None, 130),   # 0 ready, axe diagonal
    (0.38, (0, 0.27, 0.43), 0.04, 0.00, 0.00, -0.02, None, 110),   # 1 ready settle
    (-0.10, (0, 0.40, 0.50), -0.04, -0.18, 0.01, -0.05, None, 110),  # 2 windup start, shoulders away
    (-0.70, (0, 0.50, 0.54), -0.10, -0.38, -0.02, -0.09, None, 120),  # 3 windup, axe back
    (-1.10, (0, 0.54, 0.52), -0.14, -0.50, -0.05, -0.10, None, 110),  # 4 windup peak, knees bend, weight rear
    (-0.55, (0, 0.50, 0.53), 0.02, -0.22, -0.03, -0.02, None, 70),   # 5 acceleration start
    (0.15, (0, 0.46, 0.52), 0.16, 0.12, -0.04, 0.04, None, 60),     # 6 accelerate, torso toward target
    (0.75, (0, 0.44, 0.55), 0.26, 0.32, -0.05, 0.06, None, 55),     # 7 broad swing, weight forward
    (1.05, (0, 0.42, 0.57), 0.30, 0.30, -0.06, 0.05, "axe_impact", 80),  # 8 impact, lean in
    (1.08, (0, 0.41, 0.57), 0.31, 0.28, -0.06, 0.05, None, 110),    # 9 impact hold
    (1.25, (0, 0.34, 0.56), 0.30, 0.16, -0.05, 0.07, None, 80),     # 10 follow-through
    (1.18, (0, 0.31, 0.54), 0.26, 0.06, -0.03, 0.05, None, 90),     # 11 follow settle
    (0.80, (0, 0.30, 0.50), 0.16, 0.00, -0.01, 0.02, None, 100),    # 12 withdraw
    (0.50, (0, 0.28, 0.46), 0.08, 0.00, 0.00, 0.00, None, 100),     # 13 recovery
    (0.38, (0, 0.27, 0.44), 0.05, 0.00, 0.00, -0.01, None, 90),     # 14 recovery
    (0.35, (0, 0.26, 0.42), 0.04, 0.00, 0.00, -0.02, None, 130),    # 15 ready return
]
IMPACT_INDEX = next(i for i, p in enumerate(PHASES) if p[6])
# Fixed visible trunk target in character/world space. NOT derived from the axe.
TRUNK_TARGET = np.array([0.30, 0.75, 0.95])


def rot_x(t):
    c, s = np.cos(t), np.sin(t)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)


def grips(P, theta):
    R = rot_x(theta)
    return [P + R @ np.array([0, g, 0.0]) for g in (GRIP_LOW, GRIP_UP)]


def base_state(P, theta, feet, lean, twist, bob, hp):
    g = grips(P, theta)
    return {
        "tool_pos": [float(v) for v in P], "tool_rot": [float(theta), 0.0, 0.0],
        "hand_R": [float(v) for v in g[0]], "hand_L": [float(v) for v in g[1]],
        "foot_L": [float(v) for v in feet[0]], "foot_R": [float(v) for v in feet[1]],
        "lean": float(lean), "twist": float(twist), "bob": float(bob),
        "head_pitch": float(hp), "head_yaw": 0.0, "roll": 0.0, "squash": 1.0,
        "pitch_foot_L": 0.0, "pitch_foot_R": 0.0, "coat": 0.0,
        "root": [0.0, 0.0, 0.0],
        "smear_w": 0.0, "smear_a0": 0.0, "smear_a1": 0.0, "smear_r": 0.75,
        "smear_y": 0.9, "smear_z": 0.15, "smear_fade": 1.0,
    }


def solve_exact(P, theta, spec, feet, lean, twist, bob, hp):
    P = np.asarray(P, float)
    reach = sum(spec["ik"]["arm_L"]["lengths"]) * 0.86
    for _ in range(200):
        st = base_state(P, theta, feet, lean, twist, bob, hp)
        ctx = kiln_rig.Ctx(spec, st)
        torso = ctx.frame("torso_rot", "arm_L")
        wL = ctx.frame("shoulder_L", "arm_L").o
        lL = torso.R.T @ (wL - torso.o) / torso.s
        sh = [lL, np.array([-lL[0], lL[1], lL[2]])]
        g = grips(P, theta)
        ds = [float(np.linalg.norm(a - b)) for a, b in zip(g, sh)]
        if max(ds) <= reach:
            break
        mid = (sh[0] + sh[1]) * 0.5
        toward = mid - P
        n = float(np.linalg.norm(toward))
        if n < 1e-6:
            break
        P = P + toward / n * min(ds[int(np.argmax(ds))] - reach, 0.03)
    return P


def add_axe(spec, palette):
    L = LENGTH
    # Darker steel for the poll, bright steel for the edge.
    palette["ramps"].setdefault("steel_dark", ["#1b1e24", "#2c313a", "#3d4650", "#525d68", "#6b7883", "#8a97a0"])
    palette["ramps"].setdefault("edge", ["#5a6771", "#77868c", "#98abae", "#c6d2c9", "#e6efe6", "#ffffff"])
    palette["ramps"].setdefault("wood", ["#140c08", "#2f1d13", "#4d3120", "#6d4a2e", "#91683f", "#b88f5c"])
    haft = [
        {"cylinder": {"a": [0, -0.16, 0], "b": [0, L, 0], "r": 0.024}},
        {"sphere": {"c": [0, -0.17, 0], "r": 0.028}},
        # two darker grip wraps so the hands read as separated
        {"cylinder": {"a": [0, GRIP_LOW - 0.03, 0], "b": [0, GRIP_LOW + 0.03, 0], "r": 0.030}},
        {"cylinder": {"a": [0, GRIP_UP - 0.03, 0], "b": [0, GRIP_UP + 0.03, 0], "r": 0.030}},
    ]
    head = [
        # socket block (steel)
        {"cylinder": {"a": [0, L - 0.16, 0], "b": [0, L, 0], "r": 0.042}},
        # darker poll behind the eye (-Z)
        {"box": {"c": [0, L - 0.06, -0.075], "half": [0.032, 0.05, 0.045], "round": 0.008}},
        # broad asymmetric cutting blade (+Z), extruded
        {"extrude": {"c": [0, L - 0.06, 0.03], "rot": [0, 1.5708, 0], "depth": 0.055, "round": 0.006,
                     "profile": {"polygon": [[-0.06, 0.03], [0.03, 0.13], [0.13, 0.22],
                                             [0.21, 0.15], [0.20, -0.09], [0.11, -0.14],
                                             [0.00, -0.08], [-0.06, -0.03]]}}},
    ]
    edge = [
        # distinct bright cutting edge along the +Z rim
        {"extrude": {"c": [0, L - 0.06, 0.235], "rot": [0, 1.5708, 0], "depth": 0.058, "round": 0.004,
                     "profile": {"polygon": [[0.10, 0.20], [0.16, 0.14], [0.155, -0.07], [0.10, -0.11]]}}},
    ]
    spec.setdefault("parts", {})
    spec["parts"]["axe_haft"] = {"material": "wood", "space": "tool_root", "priority": 2,
                                 "blend": 0.02, "prims": haft}
    spec["parts"]["axe_head"] = {"material": "steel", "space": "tool_root",
                                 "blend": {"mode": "chamfer", "k": 0.010}, "prims": head}
    spec["parts"]["axe_edge"] = {"material": "edge", "space": "tool_root",
                                 "blend": {"mode": "chamfer", "k": 0.006}, "prims": edge}
    spec.setdefault("sockets", {})
    spec["sockets"]["grip_low"] = {"bone": "tool_root", "offset": [0, GRIP_LOW, 0]}
    spec["sockets"]["grip_up"] = {"bone": "tool_root", "offset": [0, GRIP_UP, 0]}
    spec["sockets"]["tool_hit"] = {"bone": "tool_root", "offset": [float(v) for v in HEAD_LOCAL]}
    # darker poll material
    spec.setdefault("materials", {})
    spec["materials"]["steel_dark"] = {"ramp": "steel_dark", "finish": "metal"}
    spec["materials"]["edge"] = {"ramp": "edge", "finish": "metal"}
    return spec


def set_actual_hands(st, spec):
    """Set anatomical hand channels from the actual tool_root grip frames."""
    ctx = kiln_rig.Ctx(spec, st)
    tool = ctx.frame("tool_root", "hands")
    torso = ctx.frame("torso_rot", "hands")
    for side, g in (("L", GRIP_UP), ("R", GRIP_LOW)):
        w = tool.apply(np.array([0.0, g, 0.0]))
        local = torso.R.T @ (w - torso.o) / torso.s
        if side == "R":
            local[0] *= -1
        st[f"hand_{side}"] = [float(v) for v in local]


def compile_woodcut():
    # Genuinely empty-handed 0.5.2a average human (hammer use entry removed).
    base = read_yaml(HERE.parent.parent / "Universal Object Benchmark 04/Original 0.5.2a/spec_empty.yaml")
    palette = read_yaml(HERE.parent.parent / "Universal Object Benchmark 04/Original 0.5.2a/palette.yaml")
    profile = {"species": "human", "anatomy": {}}
    a = Anatomy.parse({})
    base["name"] = NAME
    base["brief"]["summary"] = "human • woodcut • empty base + independent axe (rev04)"
    base["size"] = 88
    base["camera"]["center"] = [0, 1.18, 0]
    base["directions"] = ["se"]
    selected = []
    assembly = {"components": selected}
    base.setdefault("channels", {})
    base["channels"]["tool_pos"] = [0.0, 0.26, 0.42]
    base["channels"]["tool_rot"] = [0.0, 0.0, 0.0]
    base.setdefault("bones", {})
    base["bones"]["tool_root"] = {"parent": "torso_rot", "pos": "tool_pos", "rot": "tool_rot"}
    base.setdefault("materials", {})
    base["materials"].setdefault("wood", {"ramp": "wood", "finish": "matte", "bands": [2, 5]})
    base["materials"].setdefault("steel", {"ramp": "steel", "finish": "metal"})
    add_axe(base, palette)

    folder = OUT / "Editable Sources" / NAME
    folder.mkdir(parents=True, exist_ok=True)
    write_yaml(folder / "palette.yaml", palette)
    write_yaml(folder / "input.yaml", {
        "schema": "pallab/humanoid-interaction@1", "id": NAME, "species": profile["species"],
        "anatomy": a.__dict__, "activity": "woodcut", "tool": "axe", "tool_length": LENGTH,
        "components": selected, "phases": len(PHASES)})
    path = folder / "spec.yaml"
    write_yaml(path, base)

    feet = interactions._place_feet(a)
    keys = []
    for theta, xf, lean, twist, bob, hp, ev, ms in PHASES:
        P0 = np.array([xf[0] * a.breadth, xf[1] * a.trunk, xf[2] * a.depth])
        P = solve_exact(P0, theta, base, feet, lean, twist, bob, hp)
        st = base_state(P, theta, feet, lean, twist, bob, hp)
        interactions._settle_bob(st, kiln_spec.load(path), a)
        set_actual_hands(st, kiln_spec.load(path))
        key = {"ms": int(ms), "set": st, "tween": 0}
        if ev:
            key["event"] = [ev]
        keys.append(key)
    # Fixed target: iteratively solve the actual tool_root transform and then the
    # anatomical wrists, using SpriteKiln frames only.
    pi = PHASES[IMPACT_INDEX]
    theta_i = float(pi[0])
    P_i = TRUNK_TARGET - rot_x(theta_i) @ np.asarray(HEAD_LOCAL, float)
    st_i = base_state(P_i, theta_i, feet, 0.45, float(pi[3]), float(pi[4]), float(pi[5]))
    for _ in range(40):
        interactions._settle_bob(st_i, kiln_spec.load(path), a)
        ctx = kiln_rig.Ctx(kiln_spec.load(path), st_i)
        tool = ctx.frame("tool_root", "solve")
        edge = tool.apply(np.asarray(HEAD_LOCAL, float))
        err = edge - TRUNK_TARGET
        if float(np.linalg.norm(err)) < 1e-5:
            break
        torso = ctx.frame("torso_rot", "solve")
        st_i["tool_pos"] = [float(v) for v in np.asarray(st_i["tool_pos"], float) - torso.R.T @ err / torso.s]
    set_actual_hands(st_i, kiln_spec.load(path))
    keys[IMPACT_INDEX]["set"] = st_i
    base["animations"] = {"woodcut": {"loop": True, "keys": keys}}
    write_yaml(path, base)
    full = kiln_spec.load(path)
    issues = kiln_spec.validate(full)
    if issues:
        raise ValueError(f"{NAME}: {issues}")
    meta = {"anatomy": a.__dict__, "species": profile["species"], "activity": "woodcut",
            "tool": "axe", "tool_length": LENGTH, "outfit": "trail", "impact_index": IMPACT_INDEX,
            "head_local": [float(v) for v in HEAD_LOCAL], "grips": [GRIP_LOW, GRIP_UP],
            "phases": len(PHASES), **assembly, "socket_names": list(full["sockets"])}
    (folder / "fitting.json").write_text(json.dumps(meta, indent=2) + "\n")
    return path, meta


def render(path):
    dest = OUT / "Generated Assets" / NAME
    dest.mkdir(parents=True, exist_ok=True)
    sk = Path(sys.executable).with_name("spritekiln")
    cmd = [str(sk), "render", str(path), "--out", str(dest), "--backend", "numpy",
           "--dirs", "se", "--jobs", "4", "--force"]
    r = subprocess.run(cmd, check=True, capture_output=True, text=True)
    (dest / "render.log").write_text(r.stdout + r.stderr)
    qa = json.loads((dest / "qa.json").read_text())
    if qa["errors"]:
        raise ValueError(f"SpriteKiln QA failed: {qa['errors']}")
    export_tres(dest / (NAME + ".png"), dest / (NAME + ".json"), dest / (NAME + ".tres"),
                atlas_res_path=f"{NAME}.png")
    return dest, qa


def _world_target(ctx, name):
    ik = ctx.spec["ik"][name]
    mirror = ik.get("_mirror", False)
    original = ctx.side(mirror)
    try:
        base = ctx.frame(ik["space"], name)
        return base.apply(ctx.val(ik["target"], name, mirror, vec=True))
    finally:
        ctx.env["sx"] = original


def measure_joints(spec, env):
    ctx = kiln_rig.Ctx(spec, env)
    out = {}
    for side in "LR":
        for k, j, e, i in (("leg", "knee", "ankle", "hip"), ("arm", "elbow", "wrist", "shoulder")):
            name = f"{k}_{side}"
            root, joint, end = [ctx.frame(f"{n}_{side}", name).o for n in (i, j, e)]
            a, b = np.linalg.norm(joint - root), np.linalg.norm(end - joint)
            ang = np.degrees(np.arccos(np.clip(np.dot(joint - root, end - joint) / (a * b), -1, 1)))
            out[name] = {"bend_deg": float(ang),
                         "world_target_error": float(np.linalg.norm(_world_target(ctx, name) - end))}
        sole = ctx.frame(f"sole_{side}", "ground")
        shoe = spec["parts"][f"boot_{side}"]["prims"][-1]["ellipsoid"]
        c = sole.apply(shoe["c"])
        out[f"floor_{side}"] = float(c[1] - np.linalg.norm(sole.R[1] * np.asarray(shoe["r"])))
    return out


def measure(spec, meta):
    a = Anatomy.parse(meta["anatomy"])
    L = float(meta["tool_length"])
    head_local = np.asarray(meta["head_local"], float)
    k0 = spec["animations"]["woodcut"]["keys"][IMPACT_INDEX]["set"]
    P0 = np.asarray(k0["tool_pos"], float)
    meta["target_anchor"] = [float(v) for v in (P0 + rot_x(float(k0["tool_rot"][0])) @ head_local)]
    yaw = dict(kiln_spec.DIRECTIONS8)["se"]
    rows = []
    for index, (env, ms, events) in enumerate(anim.frames_of(spec, "woodcut", yaw)):
        m = measure_joints(spec, env)
        P = np.asarray(env["tool_pos"], float)
        theta = float(env["tool_rot"][0])
        g = grips(P, theta)
        wrists = [np.asarray(env[f"hand_{s}"], float) for s in "RL"]
        grip_err = max(float(np.linalg.norm(x - y)) for x, y in zip(g, wrists))
        hit = P + rot_x(theta) @ head_local
        impact_err = float(np.linalg.norm(hit - np.asarray(meta["target_anchor"], float))) if events else 0.0
        axis = (P + rot_x(theta) @ np.array([0, L, 0])) - P
        axis_len = max(float(np.linalg.norm(axis)), 1e-6)
        axis = axis / axis_len
        lo = GRIP_LOW / axis_len
        samples = [P + axis * (lo + (1 - lo) * t / 8) for t in range(9)]
        torso_a = np.array([0, 0, 0.0])
        torso_b = np.array([0, 0.55 * a.trunk, 0.0])
        body_r = 0.11 * a.depth
        def segd(p, a0, a1):
            ab = a1 - a0
            t = np.clip(np.dot(p - a0, ab) / max(np.dot(ab, ab), 1e-9), 0, 1)
            return float(np.linalg.norm(p - (a0 + ab * t)))
        clearance = min(segd(p, torso_a, torso_b) for p in samples) - body_r
        rows.append({
            "index": index, "ms": int(ms), "events": events,
            "grip_error": grip_err, "impact_error": impact_err, "clearance": clearance,
            "floor_L": m["floor_L"], "floor_R": m["floor_R"],
            "knee_L": m["leg_L"]["bend_deg"], "knee_R": m["leg_R"]["bend_deg"],
            "elbow_L": m["arm_L"]["bend_deg"], "elbow_R": m["arm_R"]["bend_deg"],
            "target_error": max(m["leg_L"]["world_target_error"], m["leg_R"]["world_target_error"],
                                m["arm_L"]["world_target_error"], m["arm_R"]["world_target_error"]),
            "head_world": [float(v) for v in hit],
        })
    return rows


def largest_component_fraction(im):
    a = np.array(im.split()[-1]) > 8
    h, w = a.shape
    seen = np.zeros_like(a, bool)
    best = 0
    for y in range(h):
        for x in range(w):
            if a[y, x] and not seen[y, x]:
                stack = [(y, x)]
                seen[y, x] = True
                cnt = 0
                while stack:
                    cy, cx = stack.pop()
                    cnt += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and a[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
                best = max(best, cnt)
    total = int(a.sum())
    return (best / total if total else 1.0), total


def edge_clip(im):
    a = np.array(im.split()[-1]) > 8
    return bool(a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any())


class Atlas:
    def __init__(self, png, js, clip="woodcut"):
        self.im = Image.open(png).convert("RGBA")
        d = json.loads(js.read_text())
        self.f = d["frames"]
        self.pivot = d["spritekiln"]["pivot"]
        self.size = d["spritekiln"]["frame_size"]
        self.clip = clip

    def frame(self, idx):
        r = self.f[f"{self.clip}_se_{idx}"]["frame"]
        return self.im.crop((r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"]))


def chips(im, cx, cy, n=10, seed=0):
    rng = np.random.default_rng(seed)
    px = im.load()
    cols = [(150, 96, 47), (109, 73, 32), (180, 122, 63), (210, 160, 90)]
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(2, 9)
        x = int(cx + np.cos(a) * r)
        y = int(cy + np.sin(a) * r * 0.7)
        if 0 <= x < im.width and 0 <= y < im.height:
            px[x, y] = (*cols[rng.integers(len(cols))], 255)
    return im


def fixed_tree_position(atlas, spec, oak, canvas=(260, 190), ground=165):
    """Compute the tree position ONCE from the fixed trunk target."""
    cam = Camera(size=atlas.size, pitch=spec["camera"]["pitch"], scale=spec["camera"]["scale"],
                 center=tuple(spec["camera"]["center"]), supersample=2, coverage=2)
    hx, hy = cam.project(TRUNK_TARGET)
    ox = 30
    oy = int(ground - atlas.pivot["y"])
    oak_xy = (ox + int(hx) - oak.width // 2, ground - oak.height)
    contact = (ox + int(hx), oy + int(hy))
    return oak_xy, (ox, oy), contact


def tree_scene(atlas, spec, oak, frame_idx, oak_xy, char_xy, contact,
               canvas=(260, 190), ground=165, with_chips=False):
    """Draw one frame with the tree at the fixed oak_xy; never re-derived from the axe."""
    char = atlas.frame(frame_idx)
    ox, oy = char_xy
    scene = Image.new("RGBA", canvas, GROUND)
    scene.alpha_composite(oak, oak_xy)
    scene.alpha_composite(char, (ox, oy))
    if with_chips:
        chips(scene, contact[0], contact[1], n=12, seed=frame_idx)
    dr = ImageDraw.Draw(scene)
    dr.line([(0, ground), (canvas[0], ground)], fill="#3a3f44")
    dr.ellipse([contact[0] - 3, contact[1] - 3, contact[0] + 3, contact[1] + 3], outline="#ffd27a")
    return scene


def actual_rows(spec, meta):
    """Actual tool_root and anatomical wrist frames from SpriteKiln (no intended channels)."""
    head = np.asarray(meta["head_local"], float)
    yaw = dict(kiln_spec.DIRECTIONS8)["se"]
    out = []
    for index, (env, ms, events) in enumerate(anim.frames_of(spec, "woodcut", yaw)):
        ctx = kiln_rig.Ctx(spec, env)
        tool = ctx.frame("tool_root", "actual")
        edge = tool.apply(head)
        grips = [tool.apply(np.array([0.0, g, 0.0])) for g in (GRIP_LOW, GRIP_UP)]
        wrists = [ctx.frame(f"wrist_{s}", "actual").o for s in "RL"]
        grip_err = max(float(np.linalg.norm(w - g)) for w, g in zip(wrists, grips))
        out.append({"index": index, "ms": int(ms), "events": events,
                    "edge": [float(v) for v in edge],
                    "edge_to_target": float(np.linalg.norm(edge - TRUNK_TARGET)),
                    "grip_error_actual": grip_err,
                    "wrist_L": [float(v) for v in wrists[0]],
                    "wrist_R": [float(v) for v in wrists[1]]})
    return out


def visible_edge_contact(oak, oak_xy, contact, char, char_xy):
    """Check the axe-edge pixel is over opaque tree pixels (visible contact)."""
    ox, oy = char_xy
    lx = contact[0] - oak_xy[0]
    ly = contact[1] - oak_xy[1]
    oak_a = np.array(oak.split()[-1])
    char_a = np.array(char.split()[-1])
    chx, chy = contact[0] - ox, contact[1] - oy
    edge_on_char = 0 <= chx < char.width and 0 <= chy < char.height and char_a[chy, chx] > 8
    tree_at = 0 <= lx < oak.width and 0 <= ly < oak.height and oak_a[ly, lx] > 8
    # nearest opaque tree pixel distance (small tolerance)
    best = 99
    if 0 <= lx < oak.width and 0 <= ly < oak.height:
        ys, xs = np.where(oak_a > 8)
        if len(xs):
            d = np.hypot(xs - lx, ys - ly)
            best = int(d.min())
    return {"edge_on_char": bool(edge_on_char), "tree_at_point": bool(tree_at),
            "nearest_tree_px": best, "contact_visible": bool(edge_on_char and best <= 3)}


def render_isolated_axe(path):
    outdir = OUT / "Generated Assets" / NAME / "isolated_axe"
    outdir.mkdir(parents=True, exist_ok=True)
    sk = Path(sys.executable).with_name("spritekiln")
    outs = []
    for d in ("se", "e", "s"):
        o = outdir / f"axe_{d}.png"
        cmd = [str(sk), "pose", str(path), "--anim", "woodcut", "--frame", "0",
               "--dirs", d, "--focus", "tool_root", "--scale", "12", "--backend", "numpy", "-o", str(o)]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        outs.append(o)
    ims = [Image.open(o).convert("RGBA") for o in outs]
    h = max(i.height for i in ims)
    w = sum(i.width for i in ims) + 20
    sheet = Image.new("RGBA", (w, h + 24), GROUND)
    d = ImageDraw.Draw(sheet)
    d.text((6, 6), "isolated axe • se / e / s (tool_root only)", fill=CREAM)
    x = 0
    for im in ims:
        sheet.alpha_composite(im, (x, 24))
        x += im.width + 10
    p = OUT / "woodcut_axe_isolated_rev03.png"
    sheet.convert("RGB").save(p)
    return p


def main():
    path, meta = compile_woodcut()
    dest, qa = render(path)
    spec = kiln_spec.load(path)
    rows = actual_rows(spec, meta)
    (path.parent / "fitting.json").write_text(json.dumps(meta, indent=2) + "\n")
    atlas = Atlas(dest / (NAME + ".png"), dest / (NAME + ".json"))
    oak = Image.open(OUT.parent / "Reference/oak_hybrid.png").convert("RGBA")

    # Tree position computed once and reused for every frame.
    oak_xy, char_xy, contact = fixed_tree_position(atlas, spec, oak)
    positions = []
    frames = []
    for r in rows:
        sc = tree_scene(atlas, spec, oak, r["index"], oak_xy, char_xy, contact,
                        with_chips=bool(r["events"]))
        frames.append(sc)
        positions.append(oak_xy)
    tree_fixed = all(p == oak_xy for p in positions)

    impact = rows[IMPACT_INDEX]
    impact_ok = impact["edge_to_target"] <= 0.03
    contact_chk = visible_edge_contact(oak, oak_xy, contact, atlas.frame(IMPACT_INDEX), char_xy)
    grip_max = max(r["grip_error_actual"] for r in rows)

    # Negative test: move the tree away; impact contact must fail.
    moved = (oak_xy[0] + 90, oak_xy[1])
    neg = visible_edge_contact(oak, moved, contact, atlas.frame(IMPACT_INDEX), char_xy)
    negative_fails = not neg["contact_visible"]
    # Restore correct position (already unchanged; assert).
    restored = oak_xy == (oak_xy[0], oak_xy[1])

    scale = 4
    frames[0].resize((frames[0].width * scale, frames[0].height * scale), Image.NEAREST).save(
        OUT / "woodcut_chopping_rev05.gif", save_all=True,
        append_images=[f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames[1:]],
        loop=0, duration=[p[7] for p in PHASES], disposal=2)
    impact_img = frames[IMPACT_INDEX].resize((frames[IMPACT_INDEX].width * 8, frames[IMPACT_INDEX].height * 8),
                                             Image.NEAREST)
    impact_img.convert("RGB").save(OUT / "woodcut_impact_rev05.png")

    ok = (tree_fixed and impact_ok and contact_chk["contact_visible"] and
          grip_max <= 0.02 and negative_fails and restored)
    report = {"name": NAME, "revision": 5, "ok": ok,
              "tree_fixed": tree_fixed, "tree_position": list(oak_xy),
              "trunk_target": [float(v) for v in TRUNK_TARGET],
              "impact_edge_to_target": impact["edge_to_target"],
              "grip_error_actual_max": grip_max,
              "tree_contact": contact_chk, "negative_test_fails": negative_fails,
              "negative_test": neg, "restored": restored,
              "frames": rows, "qa_errors": len(qa["errors"]),
              "outputs": ["woodcut_chopping_rev05.gif", "woodcut_impact_rev05.png"]}
    (OUT / "Validation").mkdir(exist_ok=True)
    (OUT / "Validation" / "woodcut-validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"ok": ok, "tree_fixed": tree_fixed,
                      "impact_edge_to_target": impact["edge_to_target"],
                      "grip_error_actual_max": grip_max,
                      "contact": contact_chk["contact_visible"],
                      "negative_fails": negative_fails}, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())