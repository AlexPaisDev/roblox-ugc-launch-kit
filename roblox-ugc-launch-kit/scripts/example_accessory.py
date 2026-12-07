# SPDX-License-Identifier: GPL-3.0-or-later
"""Example generator: "Shard Halo" - a floating ring with glowing crystal shards.

A template to copy when building a new procedural accessory. It shows the
whole pipeline: geometry with recorded UV seams, a per-vertex glow mask,
bounds clamping, bakes, previews and FBX export.

Run headless (Blender 4.2+):
  blender -b --factory-startup --python example_accessory.py -- <out_dir> [normal|slender|classic] [glow_hex]
e.g.
  blender -b --factory-startup --python example_accessory.py -- out normal 7a2cff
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
GLOW_HEX = argv[2] if len(argv) > 2 else "35d6ff"
GLOW = tuple(int(GLOW_HEX[i:i + 2], 16) / 255 for i in (0, 2, 4))
PREFIX = "shard_halo"

# ---------------------------------------------------------------- params
BOX = up.blender_box("hat", FIT)
R = {"normal": 0.48, "slender": 0.46, "classic": 0.75}[FIT]  # ring radius
TUBE_R = 0.05 * R
SEGS, SIDES = 48, 8
N_SHARDS = 11
SEED = 7
rng = random.Random(SEED)
UP = Vector((0, 0, 1))

up.reset_scene()
bm = bmesh.new()
glow: list = []  # per-vertex 0..1 glow mask
seams: list = []


def vert(co, g):
    glow.append(max(0.0, min(1.0, g)))
    return bm.verts.new(co)


def ring_point(a):
    return Vector((R * math.sin(a), -R * math.cos(a), 0.0))


# ---------------------------------------------------------------- ring (tube)
rings = []
for i in range(SEGS):
    a = math.tau * i / SEGS
    p = ring_point(a)
    out = Vector((p.x, p.y, 0)).normalized()
    wob = 1 + 0.15 * math.sin(a * 5)
    rings.append([vert(p + (out * math.cos(b) + UP * math.sin(b)) * TUBE_R * wob,
                       0.15 * max(0.0, math.sin(b)))
                  for b in (math.tau * j / SIDES for j in range(SIDES))])
for i in range(SEGS):
    r0, r1 = rings[i], rings[(i + 1) % SEGS]
    for j in range(SIDES):
        k = (j + 1) % SIDES
        bm.faces.new((r0[j], r1[j], r1[k], r0[k]))
    seams.append((r0[0], r1[0]))  # lengthwise cut: the tube unrolls
    if i % (SEGS // 4) == 0:  # crosswise cuts: 4 strips pack better than 1 long one
        seams.extend((r0[j], r0[(j + 1) % SIDES]) for j in range(SIDES))


# ---------------------------------------------------------------- shards
def shard(base, d, length, radius, sides=6):
    """Bipyramid crystal. Seam = one edge line bottom tip -> equator -> top tip."""
    d = d.normalized()
    length = up.clamp_length_to_box(base, d, length, BOX, pad=0.04)
    side = d.cross(UP if abs(d.dot(UP)) < 0.95 else Vector((1, 0, 0))).normalized()
    side2 = d.cross(side)
    bottom = vert(base - d * length * 0.12, 0.0)
    centre = base + d * length * 0.22
    eq = [vert(centre + (side * math.cos(b) + side2 * math.sin(b)) * radius, 0.35)
          for b in (math.tau * j / sides + rng.uniform(-0.1, 0.1) for j in range(sides))]
    top = vert(base + d * length, 1.0)
    for j in range(sides):
        k = (j + 1) % sides
        bm.faces.new((eq[k], eq[j], bottom))
        bm.faces.new((eq[j], eq[k], top))
    seams.extend([(bottom, eq[0]), (eq[0], top)])


for i in range(N_SHARDS):
    a = math.tau * i / N_SHARDS + rng.uniform(-0.08, 0.08)
    p = ring_point(a)
    out = Vector((p.x, p.y, 0)).normalized()
    tilt = math.radians(rng.uniform(15, 55) if i % 2 == 0 else rng.uniform(50, 75))
    d = UP * math.cos(tilt) + out * math.sin(tilt)
    length = R * (rng.uniform(0.9, 1.3) if i % 2 == 0 else rng.uniform(0.45, 0.7))
    shard(p, d, length, TUBE_R * rng.uniform(1.4, 2.0))

low = up.mesh_from_bmesh(bm, "ShardHalo", seams, {"Glow": glow}, crease_deg=35)
up.unwrap_and_pack(low)
report = up.check_bounds(low, FIT, asset_type="hat")

# ---------------------------------------------------------------- source material
hi = up.make_detail_copy(low, scale=R, ridge_strength=0.02, grain_strength=0.008)
src = bpy.data.materials.new("ShardSource")
src.use_nodes = True
N, L = src.node_tree.nodes, src.node_tree.links
b = N["Principled BSDF"]
attr = N.new("ShaderNodeAttribute")
attr.attribute_type = "GEOMETRY"
attr.attribute_name = "Glow"
noise = N.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 12 / R
noise.inputs["Detail"].default_value = 8
coord = N.new("ShaderNodeTexCoord")
L.new(coord.outputs["Object"], noise.inputs["Vector"])
stone = N.new("ShaderNodeValToRGB")
stone.color_ramp.elements[0].color = (0.01, 0.01, 0.014, 1)
stone.color_ramp.elements[1].color = (0.12, 0.12, 0.15, 1)
L.new(noise.outputs["Fac"], stone.inputs["Fac"])
mix = N.new("ShaderNodeMix")
mix.data_type = "RGBA"


def sock(sockets, identifier):  # Mix node sockets share names; pick by identifier
    return next(s for s in sockets if s.identifier == identifier)


L.new(attr.outputs["Fac"], sock(mix.inputs, "Factor_Float"))
L.new(stone.outputs["Color"], sock(mix.inputs, "A_Color"))
sock(mix.inputs, "B_Color").default_value = (*GLOW, 1)
L.new(sock(mix.outputs, "Result_Color"), b.inputs["Base Color"])
rough = N.new("ShaderNodeMapRange")
L.new(attr.outputs["Fac"], rough.inputs["Value"])
rough.inputs["To Min"].default_value = 0.7
rough.inputs["To Max"].default_value = 0.2
L.new(rough.outputs["Result"], b.inputs["Roughness"])
emit = N.new("ShaderNodeMapRange")
L.new(attr.outputs["Fac"], emit.inputs["Value"])
emit.inputs["From Min"].default_value = 0.6
L.new(emit.outputs["Result"], b.inputs["Emission Color"])
b.inputs["Emission Strength"].default_value = 1.0
low.data.materials.append(src)

maps = up.bake_maps(low, hi, src, OUT, PREFIX)
up.apply_baked_material(low, maps, emission_color=GLOW)
up.render_previews(low, OUT, PREFIX, accent=GLOW)
up.save_blend(OUT, PREFIX)
up.export_fbx(low, OUT, PREFIX)
print("UGC done", report)
