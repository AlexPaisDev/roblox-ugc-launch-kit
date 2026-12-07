# SPDX-License-Identifier: GPL-3.0-or-later
"""Reusable Blender pipeline for Roblox UGC rigid accessories.

Import it from a generator script that Blender runs headless:

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ugc_pipeline as up

Units: 1 Blender unit = 1 stud. Z is up while building; the FBX export
converts to Roblox's Y-up.

Typical flow (see example_accessory.py):
    up.reset_scene()
    bm, seams, attrs = <build geometry, recording seam vertex pairs>
    low = up.mesh_from_bmesh(bm, "MyItem", seams, attrs)
    up.unwrap_and_pack(low)
    report = up.check_bounds(low, fit="normal", asset_type="hat")
    hi = up.make_detail_copy(low, scale=...)
    src = <procedural source material on low>
    maps = up.bake_maps(low, hi, src, out_dir, "myitem")
    up.apply_baked_material(low, maps, emission_color=(1, 0.05, 0.05))
    up.render_previews(low, out_dir, "myitem")
    up.save_blend(out_dir, "myitem"); up.export_fbx(low, out_dir, "myitem")

Every check prints a line starting with "UGC " so a headless run can be
grepped: `blender -b --factory-startup --python gen.py -- out | grep UGC`.
"""

from __future__ import annotations

import math
import os

import bmesh
import bpy
from mathutils import Vector

# Maximum sizes in studs, from Roblox's "Rigid accessory specifications"
# (checked 2026-12). Stored as Roblox (Width X, Height Y, Depth Z); Blender
# builds use X = width, Z = height, Y = depth with the FRONT at -Y. Some
# types are not centred on their attachment: the comments give the split.
# Re-verify before relying on them (references/rigid-accessories.md says how).
RIGID_BOXES = {
    "normal": {
        "hat": (1.87, 2.5, 1.87),
        "hair": (1.87, 3.12, 2.18),         # 1.25 up / 1.875 down; 0.9375 front / 1.25 behind
        "face": (1.87, 1.25, 1.25),
        "neck": (2.95, 3.68, 2.16),
        "shoulder_neck": (6.90, 3.68, 3.24),  # attached to NeckAttachment (both shoulders)
        "shoulder_collar": (2.95, 3.68, 3.24),
        "shoulder_arm": (2.67, 4.40, 3.09),   # moves with the arm
        "front": (2.95, 3.68, 3.24),
        "back": (9.86, 8.59, 4.87),          # 1.623 front / 3.246 behind
        "waist": (3.94, 4.29, 7.57),         # 1.842 up / 2.457 down
    },
    "slender": {
        "hat": (1.78, 2.5, 1.78),
        "hair": (1.78, 3.12, 2.08),
        "face": (1.78, 1.25, 1.18),
        "neck": (2.59, 3.39, 1.92),
        "shoulder_neck": (6.05, 3.39, 2.88),
        "shoulder_collar": (2.59, 3.39, 2.88),
        "shoulder_arm": (2.37, 3.96, 2.75),
        "front": (2.59, 3.39, 2.88),
        "back": (8.64, 7.91, 4.32),
        "waist": (3.76, 3.29, 6.73),
    },
    "classic": {
        "hat": (3, 4, 3),
        "hair": (3, 5, 3.5),
        "face": (3, 2, 2),
        "neck": (3, 3, 2),
        "shoulder_neck": (7, 3, 3),
        "shoulder_collar": (3, 3, 3),
        "shoulder_arm": (3, 3, 3),
        "front": (3, 3, 3),
        "back": (10, 7, 4.5),
        "waist": (4, 3.5, 7),
    },
}
# Attachment names each type uses (the Accessory Fitting Tool sets them).
ATTACHMENTS = {
    "hat": "HatAttachment", "hair": "HairAttachment",
    "face": "FaceFrontAttachment / FaceCenterAttachment", "neck": "NeckAttachment",
    "shoulder_neck": "NeckAttachment", "shoulder_collar": "Right/LeftCollarAttachment",
    "shoulder_arm": "Right/LeftShoulderAttachment", "front": "BodyFrontAttachment",
    "back": "BodyBackAttachment", "waist": "WaistFront/Center/BackAttachment",
}


def blender_box(asset_type: str, scale: str = "normal") -> tuple:
    """(W, D, H) in Blender axes (X, Y, Z) for an asset type and body scale."""
    w, h, d = RIGID_BOXES[scale][asset_type]
    return (w, d, h)


# Backwards-compatible name used by older generators.
HAT_BOXES = {k: blender_box("hat", k) for k in RIGID_BOXES}
MAX_TRIS = 4000
TEX = 2048
BAKE_SAMPLES = 16
BAKE_MARGIN = 16

scene = bpy.context.scene


# ------------------------------------------------------------------ scene


def reset_scene() -> None:
    """Empty scene, unit-less (1 BU = 1 stud)."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    scene.unit_settings.system = "NONE"
    scene.unit_settings.system_rotation = "DEGREES"


def select_only(*objs, active) -> None:
    for o in scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


# ------------------------------------------------------------------ mesh


def mesh_from_bmesh(bm, name: str, seams=(), point_attrs: dict | None = None,
                    crease_deg: float = 38.0):
    """Turn a bmesh into an object.

    seams: iterable of (BMVert, BMVert) pairs to mark as UV seams. Record them
      while you build: cut every closed shell open into one strip or disc
      (a tube gets one lengthwise cut plus a few crosswise cuts; a pointed
      blade gets one edge line from base to tip plus its base cap).
    point_attrs: {"AttrName": [float per vertex]} readable in materials through
      an Attribute node (e.g. a 0..1 "Glow" mask that drives colour/emission).
    crease_deg: edges sharper than this shade flat (faceted look).
    """
    for a, b in seams:
        e = bm.edges.get((a, b))
        if e is not None:
            e.seam = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle(0) > math.radians(crease_deg):
            e.smooth = False
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for attr_name, values in (point_attrs or {}).items():
        attr = mesh.attributes.new(attr_name, "FLOAT", "POINT")
        attr.data.foreach_set("value", values)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    return obj


def tri_count(obj) -> int:
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def uv_coverage(mesh) -> float:
    """Fraction of the 0..1 UV square covered by faces (texel efficiency)."""
    total = 0.0
    uvs = mesh.uv_layers.active.data
    for poly in mesh.polygons:
        pts = [uvs[i].uv for i in poly.loop_indices]
        total += abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y
                         for i in range(len(pts)))) / 2
    return total


def unwrap_and_pack(obj, tex: int = TEX, bake_margin: int = BAKE_MARGIN) -> float:
    """Angle-based unwrap along the recorded seams, equal texel density,
    concave pack with free rotation. Returns UV coverage (aim for >= 0.45)."""
    select_only(obj, active=obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0.0)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="ANY", scale=True,
                            margin_method="FRACTION", margin=bake_margin / tex * 0.6,
                            shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    cov = uv_coverage(obj.data)
    print(f"UGC uv_coverage={cov:.2f} (target >= 0.45; < 0.25 means too many tiny islands)")
    return cov


def check_bounds(obj, fit: str = "normal", max_tris: int = MAX_TRIS,
                 box: tuple | None = None, asset_type: str = "hat") -> dict:
    """Print and return size / triangle checks for a rigid accessory.

    fit: body scale ("normal", "slender", "classic"); asset_type: a key of
    RIGID_BOXES (hat, hair, face, neck, shoulder_neck, shoulder_collar,
    shoulder_arm, front, back, waist). `box` overrides with (W, D, H) in
    Blender axes. fits_box compares the item's size with the box size; the
    Accessory Fitting Tool still has to place it inside the box (for
    off-centre types like hair/back/waist, mind the split in RIGID_BOXES)."""
    box = box or blender_box(asset_type, fit)
    d = obj.dimensions
    tris = tri_count(obj)
    report = {
        "type": asset_type, "fit": fit, "box": box,
        "W": round(d.x, 3), "D": round(d.y, 3), "H": round(d.z, 3), "tris": tris,
        "fits_box": d.x <= box[0] and d.y <= box[1] and d.z <= box[2],
        "under_tris": tris <= max_tris,
    }
    print(f"UGC bounds type={asset_type} fit={fit} W={d.x:.2f} D={d.y:.2f} H={d.z:.2f} "
          f"box(WxDxH)={box} fits_box={report['fits_box']} tris={tris}/{max_tris} "
          f"under_tris={report['under_tris']} attachment={ATTACHMENTS.get(asset_type, '?')}")
    return report


def clamp_length_to_box(base: Vector, direction: Vector, length: float, box: tuple,
                        pad: float = 0.03, center=(0.0, 0.0, 0.0)) -> float:
    """Longest length <= `length` keeping base + direction*length inside a box
    of size `box` (W, D, H) centred on `center` (use while growing spikes,
    horns, feathers...). For off-centre types pass the box centre, e.g. a Back
    item (1.623 front / 3.246 behind) has its centre at y = +0.81."""
    for axis in range(3):
        comp = direction[axis]
        if abs(comp) < 1e-6:
            continue
        half = box[axis] / 2 - pad
        rel = base[axis] - center[axis]
        length = min(length, (half - rel * math.copysign(1, comp)) / abs(comp))
    return max(length, 0.02)


# ------------------------------------------------------------------ detail + bake


def make_detail_copy(low, scale: float = 1.0, levels: int = 3, ridge_strength: float = 0.03,
                     grain_strength: float = 0.012):
    """High-detail copy (subdivided + displaced) used only as the normal-bake
    source. `scale` is the item's characteristic size (e.g. ring radius)."""
    hi = low.copy()
    hi.data = low.data.copy()
    hi.name = low.name + "_HighDetail"
    scene.collection.objects.link(hi)
    sub = hi.modifiers.new("Subdiv", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = sub.render_levels = levels
    ridges = bpy.data.textures.new("Ridges", "VORONOI")
    ridges.noise_scale = 0.05 * scale
    ridges.distance_metric = "DISTANCE"
    d1 = hi.modifiers.new("Ridges", "DISPLACE")
    d1.texture = ridges
    d1.texture_coords = "LOCAL"
    d1.strength = -ridge_strength * scale
    grain = bpy.data.textures.new("Grain", "CLOUDS")
    grain.noise_scale = 0.018 * scale
    grain.noise_depth = 3
    d2 = hi.modifiers.new("Grain", "DISPLACE")
    d2.texture = grain
    d2.texture_coords = "LOCAL"
    d2.strength = grain_strength * scale
    return hi


def _new_image(name: str, tex: int, data: bool):
    img = bpy.data.images.new(name, tex, tex, alpha=False)
    if data:
        img.colorspace_settings.name = "Non-Color"
    return img


def bake_maps(low, hi, source_material, out_dir: str, prefix: str, tex: int = TEX,
              samples: int = BAKE_SAMPLES, margin: int = BAKE_MARGIN, cage: float = 0.02,
              emissive: bool = True, device: str = "CPU") -> dict:
    """Bake albedo / roughness / (emissive mask) from `source_material` on the
    low mesh, and a tangent-space OpenGL normal map from `hi` onto `low`.
    Saves <prefix>_<map>.png in out_dir and returns {map: image}."""
    os.makedirs(out_dir, exist_ok=True)
    if not low.data.materials:
        low.data.materials.append(source_material)
    nodes = source_material.node_tree.nodes
    target = nodes.new("ShaderNodeTexImage")
    scene.render.engine = "CYCLES"
    scene.cycles.device = device
    scene.cycles.samples = samples
    scene.render.bake.margin = margin
    scene.render.bake.use_clear = True

    def run(img, **kw):
        target.image = img
        nodes.active = target
        bpy.ops.object.bake(**kw)
        img.filepath_raw = os.path.join(out_dir, f"{img.name}.png")
        img.file_format = "PNG"
        img.save()

    maps = {
        "albedo": _new_image(f"{prefix}_albedo", tex, False),
        "roughness": _new_image(f"{prefix}_roughness", tex, True),
        "normal": _new_image(f"{prefix}_normal", tex, True),
    }
    if emissive:
        maps["emissive"] = _new_image(f"{prefix}_emissive", tex, True)
    select_only(low, active=low)
    run(maps["albedo"], type="DIFFUSE", pass_filter={"COLOR"})
    run(maps["roughness"], type="ROUGHNESS")
    if emissive:
        run(maps["emissive"], type="EMIT")
    hi.hide_render = False
    select_only(hi, low, active=low)
    run(maps["normal"], type="NORMAL", normal_space="TANGENT", use_selected_to_active=True,
        cage_extrusion=cage)
    hi.hide_render = True
    hi.hide_set(True)
    print(f"UGC baked {sorted(maps)} at {tex}px -> {out_dir}")
    return maps


def apply_baked_material(low, maps: dict, emission_color=(1.0, 0.05, 0.06),
                         emission_strength: float = 0.6):
    """Replace the source material with one that only uses the baked images
    (what Roblox will actually show)."""
    mat = bpy.data.materials.new(low.name + "Mat")
    mat.use_nodes = True
    N, L = mat.node_tree.nodes, mat.node_tree.links
    b = N["Principled BSDF"]

    def img(key):
        n = N.new("ShaderNodeTexImage")
        n.image = maps[key]
        return n

    L.new(img("albedo").outputs["Color"], b.inputs["Base Color"])
    L.new(img("roughness").outputs["Color"], b.inputs["Roughness"])
    nmap = N.new("ShaderNodeNormalMap")
    L.new(img("normal").outputs["Color"], nmap.inputs["Color"])
    L.new(nmap.outputs["Normal"], b.inputs["Normal"])
    if "emissive" in maps:
        scale = N.new("ShaderNodeMath")
        scale.operation = "MULTIPLY"  # render_promo.py boosts this value for photos
        scale.inputs[1].default_value = emission_strength
        L.new(img("emissive").outputs["Color"], scale.inputs[0])
        L.new(scale.outputs["Value"], b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = (*emission_color, 1)
    low.data.materials.clear()
    low.data.materials.append(mat)
    return mat


# ------------------------------------------------------------------ previews + export


def render_previews(obj, out_dir: str, prefix: str, accent=(1.0, 0.08, 0.06),
                    samples: int = 48) -> None:
    """Perspective / front / side / top previews on black, AgX Punchy."""
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1100, 650
    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    scene.world = world
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    d = obj.dimensions
    span = max(d.x, d.y, 0.2)
    cz = min((obj.matrix_world @ v.co).z for v in obj.data.vertices) + d.z / 2
    made = []

    def light(name, loc, power, color, size):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = power * span * span
        ld.color = color
        ld.size = size * span
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (Vector((0, 0, cz)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lo)
        made.append(lo)

    light("Key", (span * 0.8, -span * 1.3, cz + span * 2), 80, (1, 0.92, 0.88), 1.5)
    light("RimL", (-span * 1.8, span * 1.3, cz + span * 0.6), 30, accent, 1)
    light("RimR", (span * 1.8, span * 1.3, cz + span * 0.4), 30, accent, 1)
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam = bpy.data.objects.new("PreviewCam", cam_data)
    scene.collection.objects.link(cam)
    made.append(cam)
    scene.camera = cam
    aspect = scene.render.resolution_x / scene.render.resolution_y

    def shot(name, loc, ortho=True, fit_height=False):
        cam_data.type = "ORTHO" if ortho else "PERSP"
        cam_data.ortho_scale = span * 1.15 * (aspect if fit_height else 1.0)
        cam_data.lens = 50
        cam.location = loc
        cam.rotation_euler = (Vector((0, 0, cz)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(out_dir, f"{prefix}_preview_{name}.png")
        bpy.ops.render.render(write_still=True)

    s = span * 3
    shot("perspective", (0, -span * 1.55, cz + span * 0.62), ortho=False)
    shot("front", (0, -s, cz))
    shot("side", (s, 0, cz))
    shot("top", (0, 0.001, cz + s), fit_height=True)
    for o in made:
        bpy.data.objects.remove(o, do_unlink=True)
    print(f"UGC previews -> {out_dir}")


def save_blend(out_dir: str, prefix: str) -> str:
    path = os.path.join(out_dir, f"{prefix}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    return path


def export_fbx(obj, out_dir: str, prefix: str) -> str:
    """FBX with embedded textures, Y-up for Roblox Studio's 3D importer."""
    path = os.path.join(out_dir, f"{prefix}.fbx")
    select_only(obj, active=obj)
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        object_types={"MESH"},
        apply_scale_options="FBX_SCALE_UNITS",
        path_mode="COPY",
        embed_textures=True,
        axis_forward="Z",
        axis_up="Y",
    )
    print(f"UGC exported {path}")
    return path
