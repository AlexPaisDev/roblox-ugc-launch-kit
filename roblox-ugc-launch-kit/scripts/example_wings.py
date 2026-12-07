# SPDX-License-Identifier: GPL-3.0-or-later
"""Example generator: "Ember Wings" - a Back accessory (BodyBackAttachment).

Shows a non-head rigid accessory: geometry built around the attachment at the
origin, mirrored left/right, clamped to the off-centre Back box, with the same
seams -> UV -> bake -> FBX pipeline as example_accessory.py.

Run headless (Blender 4.2+):
  blender -b --factory-startup --python example_wings.py -- <out_dir> [normal|slender|classic] [glow_hex]
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ugc_pipeline as up  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else "out")
FIT = argv[1] if len(argv) > 1 else "normal"
GLOW_HEX = argv[2] if len(argv) > 2 else "ff6a1a"
GLOW = tuple(int(GLOW_HEX[i:i + 2], 16) / 255 for i in (0, 2, 4))
PREFIX = "ember_wings"

# Back box (W, D, H) in Blender axes; not centred in depth: 1.623 front / 3.246
# behind on Normal, so the centre sits behind the attachment (+Y = behind).
BOX = up.blender_box("back", FIT)
DEPTH_SPLIT = {"normal": (1.623, 3.246), "slender": (1.443, 2.886), "classic": (1.5, 3.0)}[FIT]
CENTER = (0.0, (DEPTH_SPLIT[1] - DEPTH_SPLIT[0]) / 2, 0.0)
S = {"normal": 1.0, "slender": 0.9, "classic": 1.0}[FIT]  # overall size factor
rng = random.Random(11)
UP = Vector((0, 0, 1))
BACK = Vector((0, 1, 0))

up.reset_scene()
bm = bmesh.new()
glow: list = []
seams: list = []


def vert(co, g):
    glow.append(max(0.0, min(1.0, g)))
    return bm.verts.new(co)


def feather(base, d, length, width, thick, ember=1.0):
    """Flat 4-sided blade (diamond cross-section): watertight, one seam line + base cap."""
    d = d.normalized()
    length = up.clamp_length_to_box(base, d, length, BOX, pad=0.05, center=CENTER)
    n = BACK  # wing plane faces backwards; blades are flat in it
    side = d.cross(n).normalized()
    nrm = side.cross(d).normalized()
    profile = [(0.0, 0.35), (0.15, 1.0), (0.6, 0.8), (0.88, 0.35)]
    rings = []
    for f, r in profile:
        c = base + d * (length * f) + n * (0.08 * length * f * f)  # slight backward curl
        ring = []
        for j, (a, b) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            co = c + side * (a * width * r) + nrm * (b * thick * r)
            ring.append(vert(co, ember * (f ** 1.5) * (1.0 if j % 2 == 0 else 0.6)))
        rings.append(ring)
    tip = vert(base + d * length + n * 0.08 * length, ember)
    for s_ in range(len(rings) - 1):
        r0, r1 = rings[s_], rings[s_ + 1]
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    for j in range(4):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % 4], tip))
    bm.faces.new(list(reversed(rings[0])))
    seams.extend((rings[s_][0], rings[s_ + 1][0]) for s_ in range(len(rings) - 1))
    seams.append((rings[-1][0], tip))
    seams.extend((rings[0][j], rings[0][(j + 1) % 4]) for j in range(4))


TIERS = [  # (count, length range, width, angle range in degrees above horizontal, ember)
    (6, (2.6, 3.5), 0.24, (-5, 72), 1.0),     # primaries
    (6, (1.6, 2.2), 0.22, (-25, 55), 0.7),    # secondaries
    (5, (0.8, 1.2), 0.2, (-10, 60), 0.35),    # coverts
]
for side_sign in (-1, 1):  # character's right wing is -X (character faces -Y)
    root = Vector((side_sign * 0.35, 0.25, 0.35))
    for t, (count, (lo, hi), width, (a0, a1), ember) in enumerate(TIERS):
        for i in range(count):
            f = i / (count - 1)
            ang = math.radians(a0 + (a1 - a0) * f + rng.uniform(-3, 3))
            out = Vector((side_sign * math.cos(ang), 0.12 + 0.05 * t, math.sin(ang)))
            length = S * rng.uniform(lo, hi) * (1.0 - 0.25 * abs(f - 0.6))
            base = root + Vector((side_sign * 0.12 * t, 0.04 * t, -0.15 * t))
            feather(base, out, length, width * S, 0.045 * S, ember)

low = up.mesh_from_bmesh(bm, "EmberWings", seams, {"Glow": glow}, crease_deg=40)
up.unwrap_and_pack(low)
report = up.check_bounds(low, FIT, asset_type="back")

hi = up.make_detail_copy(low, scale=1.0, ridge_strength=0.015, grain_strength=0.006)
src = bpy.data.materials.new("WingSource")
src.use_nodes = True
N, L = src.node_tree.nodes, src.node_tree.links
b = N["Principled BSDF"]
attr = N.new("ShaderNodeAttribute")
attr.attribute_type = "GEOMETRY"
attr.attribute_name = "Glow"
ramp = N.new("ShaderNodeValToRGB")  # charcoal root -> ember tip
ramp.color_ramp.elements[0].color = (0.02, 0.015, 0.015, 1)
ramp.color_ramp.elements[0].position = 0.25
ramp.color_ramp.elements[1].color = (*GLOW, 1)
ramp.color_ramp.elements[1].position = 0.95
L.new(attr.outputs["Fac"], ramp.inputs["Fac"])
L.new(ramp.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.55
emit = N.new("ShaderNodeMapRange")
L.new(attr.outputs["Fac"], emit.inputs["Value"])
emit.inputs["From Min"].default_value = 0.7
L.new(emit.outputs["Result"], b.inputs["Emission Color"])
b.inputs["Emission Strength"].default_value = 1.0
low.data.materials.append(src)

maps = up.bake_maps(low, hi, src, OUT, PREFIX, cage=0.015)
up.apply_baked_material(low, maps, emission_color=GLOW)
up.render_previews(low, OUT, PREFIX, accent=GLOW)
up.save_blend(OUT, PREFIX)
up.export_fbx(low, OUT, PREFIX)
print("UGC done", report)
