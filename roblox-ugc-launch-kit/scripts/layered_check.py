# SPDX-License-Identifier: GPL-3.0-or-later
"""Pre-upload checker for layered clothing / layered accessories (Blender).

Catches the usual reasons layered items fail import, validation or
moderation, before the user pays an upload fee:

  blender -b --factory-startup --python layered_check.py -- <item.fbx|item.blend> [--type shirt]

Checks (from Roblox's "Layered accessory specifications", 2026-12):
- exactly one render mesh, plus <Mesh>_InnerCage and <Mesh>_OuterCage
- inner and outer cage have the same vertex count and both have UVs
  (cage vertices/UVs must not be deleted: they are matched between cages)
- render mesh <= 4000 triangles; size <= 8 x 8 x 8 studs (clothing types)
- skinned to an armature, <= 4 bone influences per vertex
- transforms applied (rotation 0, scale 1)
- watertight (no boundary edges) and no n-gons (warn)
- textures <= 2048 px
Prints lines starting with "LAYERED" and a final PASS / WARN / FAIL.
It cannot judge fit or cage quality: always test in Studio with the
Accessory Fitting Tool and the Layered Accessory Validation Tool.
"""

import os
import sys

import bmesh
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    print("LAYERED usage: -- <item.fbx|item.blend> [--type shirt]")
    sys.exit(0)
path = os.path.abspath(argv[0])
asset_type = argv[argv.index("--type") + 1] if "--type" in argv else "clothing"
MAX_TRIS, MAX_SIZE, MAX_TEX, MAX_INFL = 4000, 8.0, 2048, 4

if path.lower().endswith(".fbx"):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.fbx(filepath=path)
elif path.lower().endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=path)

results = []  # (level, message)


def report(level, msg):
    results.append((level, msg))
    print(f"LAYERED {level:4} {msg}")


meshes = [o for o in bpy.data.objects if o.type == "MESH"]
cages = {o.name: o for o in meshes if o.name.endswith(("_InnerCage", "_OuterCage"))}
atts = [o for o in meshes if "_Att" in o.name]
render = [o for o in meshes if o.name not in cages and o not in atts]

if len(render) != 1:
    report("FAIL", f"expected 1 render mesh, found {len(render)}: {[o.name for o in render]}")
item = render[0] if render else None

if item:
    inner = cages.get(f"{item.name}_InnerCage")
    outer = cages.get(f"{item.name}_OuterCage")
    for label, cage in (("_InnerCage", inner), ("_OuterCage", outer)):
        if cage is None:
            report("FAIL", f"missing cage '{item.name}{label}' (name must be the mesh name + {label})")
        elif not cage.data.uv_layers:
            report("FAIL", f"{cage.name} has no UVs (cage UVs match cages to each other)")
    if inner and outer:
        ni, no = len(inner.data.vertices), len(outer.data.vertices)
        if ni != no:
            report("FAIL", f"cage vertex counts differ: inner {ni} vs outer {no} (never delete cage verts)")
        else:
            report("OK", f"cages match: {ni} vertices each")

    tris = sum(len(p.vertices) - 2 for p in item.data.polygons)
    report("OK" if tris <= MAX_TRIS else "FAIL", f"triangles {tris}/{MAX_TRIS}")
    d = item.dimensions
    big = max(d.x, d.y, d.z)
    report("OK" if big <= MAX_SIZE else "FAIL",
           f"size {d.x:.2f} x {d.y:.2f} x {d.z:.2f} studs (max {MAX_SIZE} each for clothing)")

    if any(abs(v) > 1e-4 for v in item.rotation_euler) or any(abs(s - 1) > 1e-4 for s in item.scale):
        report("WARN", "rotation/scale not applied on the render mesh (apply transforms before export)")

    arm = item.find_armature() or next((m.object for m in item.modifiers
                                        if m.type == "ARMATURE" and m.object), None)
    if arm is None:
        report("WARN", "no armature found: the item must be skinned to the R15 rig "
                       "(or rely on Roblox's automatic skinning transfer)")
    else:
        groups = {g.index: g.name for g in item.vertex_groups}
        bones = {b.name for b in arm.data.bones}
        unknown = sorted(set(groups.values()) - bones)
        if unknown:
            report("WARN", f"vertex groups without a matching bone: {unknown[:6]}")
        worst = max((sum(1 for g in v.groups if g.weight > 1e-3) for v in item.data.vertices), default=0)
        unweighted = sum(1 for v in item.data.vertices if not any(g.weight > 1e-3 for g in v.groups))
        report("OK" if worst <= MAX_INFL else "FAIL", f"max bone influences per vertex {worst}/{MAX_INFL}")
        if unweighted:
            report("FAIL", f"{unweighted} vertices have no skin weights")
        report("OK", f"armature '{arm.name}' with {len(bones)} bones")

    bm = bmesh.new()
    bm.from_mesh(item.data)
    open_edges = sum(1 for e in bm.edges if e.is_boundary)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    bm.free()
    if open_edges:
        report("WARN", f"{open_edges} open (boundary) edges: Roblox wants watertight geometry")
    if ngons:
        report("WARN", f"{ngons} faces with 5+ sides: use quads/tris")
    if not item.data.uv_layers:
        report("FAIL", "render mesh has no UVs")

for img in bpy.data.images:
    if img.size[0] and max(img.size) > MAX_TEX:
        report("FAIL", f"texture {img.name} is {img.size[0]}x{img.size[1]} (max {MAX_TEX})")

level = "FAIL" if any(r[0] == "FAIL" for r in results) else "WARN" if any(r[0] == "WARN" for r in results) else "PASS"
print(f"LAYERED RESULT {level} ({asset_type}): fix FAILs before uploading; then test in Studio "
      f"(Accessory Fitting Tool + Layered Accessory Validation Tool)")
