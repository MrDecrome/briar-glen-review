"""PXL adapter: precise 16x16 equipment/icon art (shared palette).

Directional in-character equipment is handled by SpriteKiln kits (see sk.py); these PXL
sprites are the icons / flat props / decorative elements. Each item is an editable .px.js.
"""
import os, subprocess

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PXL = os.path.join(LAB, "repos", "pxl", "bin", "pxl.js")

EQUIPMENT = [
    "short_sword", "longsword", "greatsword", "dagger", "battle_axe", "warhammer",
    "spear", "wooden_bow", "mage_staff", "pickaxe", "blacksmith_hammer",
    "wooden_shield", "iron_shield", "knight_helmet", "leather_hood", "mage_hat",
    "iron_breastplate", "leather_armor", "traveling_cloak", "backpack",
]

_PAL = """pal({ k:"#1b1630", i:"#7a8290", I:"#c2c9d4", w:"#fff6e0", g:"#f2c14e",
  l:"#8a5a2c", L:"#5c3a1a", b:"#a06a34", B:"#5c3a1a", e:"#e2585e", c:"#3a6ea5",
  C:"#274a70", n:"#6b6785", N:"#9a97b0", s:"#e8b07a", p:"#6a2c91", G:"#4c8a44" })"""

# each item: (w,h, body) using PXL ops on ctx c
_ITEMS = {
 "short_sword": (16,16, 'c.rect(7,2,2,8,"I");c.rect(7,2,1,8,"i");c.rect(4,10,8,1,"g");c.rect(7,11,2,3,"l");c.rect(7,14,2,1,"g")'),
 "longsword": (16,16, 'c.rect(7,1,2,9,"I");c.rect(7,1,1,9,"i");c.rect(3,10,10,1,"g");c.rect(7,11,2,4,"l");c.rect(7,15,2,1,"g")'),
 "greatsword": (16,16, 'c.rect(6,1,4,10,"I");c.rect(6,1,1,10,"i");c.rect(2,11,12,1,"g");c.rect(7,12,2,3,"l");c.rect(6,15,4,1,"g")'),
 "dagger": (16,16, 'c.rect(7,4,2,6,"I");c.rect(7,4,1,6,"i");c.rect(5,10,6,1,"g");c.rect(7,11,2,3,"l")'),
 "battle_axe": (16,16, 'c.rect(7,2,1,12,"b");c.rect(8,3,4,2,"I");c.rect(9,2,3,4,"i");c.rect(8,5,4,2,"I");c.rect(7,13,2,2,"L")'),
 "warhammer": (16,16, 'c.rect(7,3,2,11,"b");c.rect(3,2,10,4,"I");c.rect(3,2,10,1,"i");c.rect(3,5,10,1,"i");c.rect(7,14,2,1,"L")'),
 "spear": (16,16, 'c.rect(7,4,1,11,"b");c.poly([8,0,11,5,8,7,5,5],"I");c.rect(7,13,2,2,"L")'),
 "wooden_bow": (16,16, 'c.rect(4,2,1,12,"b");c.rect(5,2,1,1,"b");c.rect(5,13,1,1,"b");c.rect(5,5,6,1,"B");c.rect(5,10,6,1,"B");c.rect(10,6,1,4,"B")'),
 "mage_staff": (16,16, 'c.rect(7,4,2,11,"b");c.ellipse(6,0,4,5,"p");c.rect(7,1,2,2,"I");c.rect(7,14,2,1,"L")'),
 "pickaxe": (16,16, 'c.rect(7,3,2,11,"b");c.rect(3,2,10,2,"I");c.rect(2,3,2,1,"i");c.rect(12,3,2,1,"i");c.rect(7,14,2,1,"L")'),
 "blacksmith_hammer": (16,16, 'c.rect(7,3,2,11,"b");c.rect(3,2,10,4,"i");c.rect(3,2,10,1,"I");c.rect(3,5,10,1,"I");c.rect(7,14,2,1,"L")'),
 "wooden_shield": (16,16, 'c.poly([8,1,14,3,14,10,8,15,2,10,2,3],"b");c.poly([8,3,12,4,12,9,8,13,4,9,4,4],"B");c.rect(7,4,2,6,"b")'),
 "iron_shield": (16,16, 'c.poly([8,1,14,3,14,10,8,15,2,10,2,3],"I");c.poly([8,3,12,4,12,9,8,13,4,9,4,4],"i");c.rect(7,4,2,6,"I")'),
 "knight_helmet": (16,16, 'c.ellipse(4,2,8,9,"I");c.rect(4,6,8,2,"k");c.rect(5,8,2,4,"i");c.rect(9,8,2,4,"i");c.rect(7,2,2,4,"e")'),
 "leather_hood": (16,16, 'c.poly([8,1,13,5,12,13,4,13,3,5],"l");c.poly([8,4,11,6,10,11,6,11,5,6],"L");c.rect(7,6,2,4,"s")'),
 "mage_hat": (16,16, 'c.poly([8,0,11,10,5,10],"p");c.rect(2,10,12,2,"p");c.rect(2,11,12,1,"k");c.rect(8,2,1,1,"g")'),
 "iron_breastplate": (16,16, 'c.poly([8,2,14,5,12,14,4,14,2,5],"I");c.poly([8,4,12,6,10,12,6,12,4,6],"i");c.rect(7,5,2,6,"I")'),
 "leather_armor": (16,16, 'c.poly([8,2,14,5,12,14,4,14,2,5],"l");c.rect(4,6,8,1,"L");c.rect(4,9,8,1,"L");c.rect(7,3,2,10,"L")'),
 "traveling_cloak": (16,16, 'c.poly([8,1,13,4,14,15,2,15,3,4],"G");c.poly([8,3,11,6,12,13,4,13,5,6],"c");c.rect(7,2,2,2,"g")'),
 "backpack": (16,16, 'c.rect(3,4,10,10,"b");c.rect(3,4,10,2,"B");c.rect(5,7,6,1,"L");c.rect(5,9,6,1,"L");c.rect(7,2,2,2,"L")'),
}


def build(outdir):
    os.makedirs(outdir, exist_ok=True)
    lines = [_PAL, "function oval(c,x,y,w,h,color){c.ellipse(x+w/2,y+h/2,w/2,h/2,color);}"]
    for name in EQUIPMENT:
        w, h, body = _ITEMS[name]
        body = body.replace('c.ellipse(', 'oval(c,')
        lines.append(f'sprite("{name}", {{ w: {w}, h: {h}, outline: "k" }}, (c) => {{ {body} }})')
    lines.append("")
    lines.append('sheet("equipment", [' + ",".join(f'"{n}"' for n in EQUIPMENT) + '], { pad: 1 })')
    src = "\n".join(lines)
    path = os.path.join(outdir, "equipment.px.js")
    with open(path, "w") as f:
        f.write(src)
    r = subprocess.run(["node", PXL, "build", path, "--out", outdir, "--scale", "8"],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr, path


if __name__ == "__main__":
    import sys
    rc, out, path = build(sys.argv[1] if len(sys.argv) > 1 else "out")
    print(rc); print(out[-500:])