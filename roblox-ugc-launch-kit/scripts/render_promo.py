# SPDX-License-Identifier: GPL-3.0-or-later
"""Promo, catalog and background renders for Roblox UGC, worn by a blocky (classic) Roblox-style avatar.

Scene (dark themes): black blocky avatars with glowing slanted eyes, a textured
giant moon, volumetric fog, wet reflective ground, coloured back/rim light.
The item is the hero; everything else is a silhouette. The "studio" theme is a
bright neutral catalog look instead (grey avatar, soft light, no fog or moon).

Run headless (Blender 4.2+; Cycles, uses an NVIDIA GPU via OptiX/CUDA if found):

  # rigid accessory from a .blend (what ugc_pipeline.py saves) or an FBX
  blender -b item.blend --python render_promo.py -- --object MyItem --type hat --out promo
  blender -b --factory-startup --python render_promo.py -- --fbx wings.fbx --type back --out promo
  # classic clothing (no 3D item): textures go on the avatar
  blender -b --factory-startup --python render_promo.py -- --type classic \
      --shirt shirt.png --pants pants.png [--tshirt tshirt.png] --theme studio --out promo
  # layered clothing or any item not made for the blocky body: shown on its own
  blender -b --factory-startup --python render_promo.py -- --fbx jacket.fbx --type layered --out promo
  # avatar background image (2560x1440), finish with `finish.py background`
  blender -b --factory-startup --python render_promo.py -- --type background --theme void --out promo

Options (all after "--"):
  --type hat|hair|face|neck|shoulder|front|back|waist|layered|classic|background   (default hat)
  --theme blood|void|frost|gold|studio   colour mood (default blood)
  --shots LIST      comma list from: hero closeup army pfp pfp_item product front back background
                    (default depends on --type, see DEFAULT_SHOTS)
  --preview         half resolution, fewer samples (fast look-dev)
  --anchor attach|bbox   attach = the item's origin is its attachment point (true for items
                    built with ugc_pipeline.py) and goes on the matching point of the avatar;
                    bbox = place by bounding box (any FBX). Default: bbox for hat, attach otherwise
  --attachment NAME override the attachment (e.g. WaistBackAttachment for a tail)
  --side right|left shoulder items: which shoulder (default right)
  --mode float|sit  hats placed by bbox: float = hovering above the head (default), sit = resting on it
  --gap 0.40        float gap above the head top, studs
  --sink 0.10       how far a "sit" item sinks into the head
  --offset X,Y,Z    extra nudge in studs (avatar faces -Y, its right is -X, Z up)
  --yaw DEG         turn the avatar (default 160 for back items so the back faces the camera)
  --scale 1.6       item scale on the blocky body: ProportionsNormal accessories show ~1.6x on
                    classic bodies; use 1.0 for items built with fit "classic"
  --shirt/--pants/--tshirt PNG   classic clothing worn by the avatar (works with any --type)
  --glow 6.0        emission boost for the photo
  --bg-army         background shot: include the crowd of silhouettes
  --samples 256     final samples

Outputs <out>/<shot>.png: 1080x1920 for hero/closeup/army/product, 2048x2048 for
pfp/pfp_item/front/back, 2560x1440 for background. Finish them with finish.py.
"""

import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

TYPES = ("hat", "hair", "face", "neck", "shoulder", "front", "back", "waist", "layered", "classic", "background")
DEFAULT_SHOTS = {
    "layered": "product,pfp_item",
    "classic": "front,back,hero,pfp",
    "background": "background",
}
ap = argparse.ArgumentParser()
ap.add_argument("--object", default=None)
ap.add_argument("--fbx", default=None)
ap.add_argument("--out", default="promo")
ap.add_argument("--type", default="hat", choices=TYPES)
ap.add_argument("--theme", default="blood")
ap.add_argument("--shots", default=None)
ap.add_argument("--preview", action="store_true")
ap.add_argument("--anchor", default=None, choices=("attach", "bbox"))
ap.add_argument("--attachment", default=None)
ap.add_argument("--side", default="right", choices=("right", "left"))
ap.add_argument("--mode", default="float", choices=("float", "sit"))
ap.add_argument("--gap", type=float, default=0.40)
ap.add_argument("--sink", type=float, default=0.10)
ap.add_argument("--offset", default="0,0,0")
ap.add_argument("--yaw", type=float, default=None)
ap.add_argument("--scale", type=float, default=1.6)
ap.add_argument("--shirt", default=None)
ap.add_argument("--pants", default=None)
ap.add_argument("--tshirt", default=None)
ap.add_argument("--glow", type=float, default=6.0)
ap.add_argument("--bg-army", action="store_true")
ap.add_argument("--samples", type=int, default=256)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
TYPE = args.type
ANCHOR = args.anchor or ("bbox" if TYPE == "hat" else "attach")
YAW = args.yaw if args.yaw is not None else (160.0 if TYPE == "back" else 0.0)
OFFSET = Vector(tuple(float(v) for v in args.offset.split(",")))
SHOTS = (args.shots or DEFAULT_SHOTS.get(TYPE, "hero,closeup,army,pfp,pfp_item")).split(",")

# Eye strength is per theme: the "Standard" view clips each channel at 1, so a
# colour with two strong channels turns white unless its strength stays low.
THEMES = {
    #        moon dark             moon bright         light / rim         eyes (colour, strength)      fog tint
    "blood": ((0.16, 0.006, 0.004), (1.0, 0.06, 0.02), (1.0, 0.05, 0.03), ((1.0, 0.02, 0.01), 14.0), (1.0, 0.35, 0.33)),
    "void":  ((0.05, 0.0, 0.12), (0.45, 0.08, 0.9), (0.55, 0.12, 1.0), ((0.6, 0.05, 1.0), 4.0), (0.6, 0.45, 1.0)),
    "frost": ((0.0, 0.05, 0.12), (0.25, 0.7, 1.0), (0.2, 0.65, 1.0), ((0.05, 0.7, 1.0), 3.0), (0.55, 0.8, 1.0)),
    "gold":  ((0.15, 0.06, 0.0), (1.0, 0.55, 0.08), (1.0, 0.5, 0.1), ((1.0, 0.4, 0.02), 2.0), (1.0, 0.75, 0.5)),
    "studio": ((0.3, 0.3, 0.3), (0.9, 0.9, 0.9), (1.0, 1.0, 1.0), ((0.01, 0.01, 0.012), 0.0), (1.0, 1.0, 1.0)),
}
STUDIO = args.theme == "studio"
MOON_DARK, MOON_BRIGHT, RIM, (EYE_COL, EYE_STRENGTH), FOG_TINT = THEMES[args.theme]
OUT = os.path.abspath(args.out)
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ the item
item = None
if args.fbx:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(args.fbx), axis_forward="Z", axis_up="Y")
    # layered FBX files also hold cages and attachment helpers: keep only the render mesh(es)
    meshes = [o for o in scene.objects if o.type == "MESH"
              and not o.name.endswith(("_InnerCage", "_OuterCage")) and "_Att" not in o.name]
    for o in scene.objects:
        o.select_set(o in meshes)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    item = bpy.context.view_layer.objects.active
    item.parent = None
    for m in list(item.modifiers):
        item.modifiers.remove(m)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
elif args.object:
    item = bpy.data.objects[args.object]
elif TYPE not in ("classic", "background"):  # the biggest visible mesh in the file
    cands = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
    item = max(cands, key=lambda o: len(o.data.polygons))
for o in list(bpy.data.objects):
    if o is not item:
        bpy.data.objects.remove(o, do_unlink=True)
if item:
    item.hide_render = False
    item.hide_set(False)
    # boost baked emission so glowing details read in the photo
    for slot in item.material_slots:
        m = slot.material
        if not (m and m.use_nodes):
            continue
        boosted = False
        for n in m.node_tree.nodes:
            if n.type == "MATH" and n.operation == "MULTIPLY":
                n.inputs[1].default_value = args.glow
                boosted = True
        if not boosted:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value > 0:
                    n.inputs["Emission Strength"].default_value *= args.glow


# ------------------------------------------------------------------ materials
def principled(name, color, rough=0.5, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


BODY_COL = (0.42, 0.42, 0.44) if STUDIO else (0.012, 0.010, 0.011)
BODY = principled("Body", BODY_COL, 0.5 if STUDIO else 0.42)
EYE = principled("Eye", EYE_COL, 0.5, EYE_COL, EYE_STRENGTH)
GROUND = principled("Ground", (0.72, 0.72, 0.75) if STUDIO else (0.006, 0.004, 0.004), 0.9 if STUDIO else 0.18)

# ------------------------------------------------------------------ classic clothing
# Template regions (x, y, w, h) in the 585x559 Shirt/Pants template. The
# character's RIGHT limb is the block on the LEFT of the image.
TW, TH = 585, 559
TORSO_R = {"U": (231, 8, 128, 64), "R": (165, 74, 64, 128), "F": (231, 74, 128, 128),
           "L": (361, 74, 64, 128), "B": (427, 74, 128, 128), "D": (231, 204, 128, 64)}
LIMB_R = {"U": (217, 289, 64, 64), "L": (19, 355, 64, 128), "B": (85, 355, 64, 128),
          "R": (151, 355, 64, 128), "F": (217, 355, 64, 128), "D": (217, 485, 64, 64)}
LIMB_L = {"U": (308, 289, 64, 64), "F": (308, 355, 64, 128), "L": (374, 355, 64, 128),
          "B": (440, 355, 64, 128), "R": (506, 355, 64, 128), "D": (308, 485, 64, 64)}


def to_srgb(c):
    return 1.055 * c ** (1 / 2.4) - 0.055 if c > 0.0031308 else 12.92 * c


def clothing_materials():
    """Composite Shirt / Pants / T-shirt over the body colour like Roblox does
    (pants first, shirt over them on the torso, T-shirt on the torso front)."""
    if not (args.shirt or args.pants or args.tshirt):
        return None
    import numpy as np

    def layer(path, size=(TW, TH)):
        img = bpy.data.images.load(os.path.abspath(path), check_existing=False)
        if tuple(img.size) != size:
            img.scale(*size)
        w, h = img.size
        px = np.empty(w * h * 4, np.float32)
        img.pixels.foreach_get(px)
        return px.reshape(h, w, 4)

    def over(dst, src):
        a = src[..., 3:4]
        out = dst.copy()
        out[..., :3] = src[..., :3] * a + dst[..., :3] * (1 - a)
        return out

    base = np.ones((TH, TW, 4), np.float32)
    base[..., :3] = [to_srgb(c) for c in BODY_COL]
    shirt = layer(args.shirt) if args.shirt else None
    pants = layer(args.pants) if args.pants else None
    tee = None
    if args.tshirt:  # T-shirt image covers the torso front (region F)
        tee = np.zeros((TH, TW, 4), np.float32)
        x, y, w, h = TORSO_R["F"]
        tee[TH - y - h:TH - y, x:x + w] = layer(args.tshirt, (w, h))

    def make(name, layers):
        px = base
        for lay in layers:
            if lay is not None:
                px = over(px, lay)
        img = bpy.data.images.new(name, TW, TH, alpha=False)
        img.pixels.foreach_set(px.ravel())
        img.pack()
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        b = nt.nodes["Principled BSDF"]
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.7
        return m

    return {"torso": make("ClothTorso", [pants, shirt, tee]),
            "arms": make("ClothArms", [shirt]),
            "legs": make("ClothLegs", [pants])}


def template_uvs(o, regions):
    """Map each face of a (bevelled) box to its template region. Bevel faces use
    their dominant side with clamped coordinates, so edges take the border pixels."""
    me = o.data
    uv = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    lo = Vector(tuple(min(v.co[i] for v in me.vertices) for i in range(3)))
    hi = Vector(tuple(max(v.co[i] for v in me.vertices) for i in range(3)))
    dim = hi - lo
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        key = {(0, -1): "R", (0, 1): "L", (1, -1): "F", (1, 1): "B", (2, 1): "U", (2, -1): "D"}[
            (ax, 1 if n[ax] > 0 else -1)]
        x0, y0, w, h = regions[key]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            sx, sy, sz = ((co[i] - lo[i]) / dim[i] for i in range(3))
            s, t = {"F": (sx, sz), "B": (1 - sx, sz), "R": (1 - sy, sz), "L": (sy, sz),
                    "U": (sx, sy), "D": (sx, 1 - sy)}[key]
            s, t = min(max(s, 0.01), 0.99), min(max(t, 0.01), 0.99)
            uv.data[li].uv = ((x0 + s * w) / TW, 1 - (y0 + (1 - t) * h) / TH)


# ------------------------------------------------------------------ blocky avatars
def box(name, size, loc, mat, bevel=0.05, parent=None, rot=(0, 0, 0), regions=None):
    # Build at the origin and bake scale/rotation into the mesh BEFORE moving
    # it, so the object's origin sits at its own centre. (Rotating a part whose
    # mesh is offset from its origin swings it around the avatar's feet.)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.rotation_euler = rot
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mod = o.modifiers.new("Bevel", "BEVEL")
    mod.width = bevel
    mod.segments = 3
    if regions:  # classic clothing: bake the bevel, then lay out template UVs
        bpy.ops.object.modifier_apply(modifier="Bevel")
        template_uvs(o, regions)
    o.location = loc
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
    return o


HEAD_Z, HEAD_H = 4.62, 1.2
HEAD_TOP = HEAD_Z + HEAD_H / 2
PARTS: dict = {}


def avatar(name, loc, yaw_deg=0.0, clothes=None):
    """Classic blocky body: 1x2x1 legs/arms, 2x2x1 torso, rounded-cylinder head.
    Faces -Y, so the character's RIGHT side is -X."""
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    c = clothes or {}
    p = {
        "RightLeg": box("RightLeg", (1, 1, 2), (-0.5, 0, 1), c.get("legs", BODY), parent=root,
                        regions=LIMB_R if clothes else None),
        "LeftLeg": box("LeftLeg", (1, 1, 2), (0.5, 0, 1), c.get("legs", BODY), parent=root,
                       regions=LIMB_L if clothes else None),
        "Torso": box("Torso", (2, 1, 2), (0, 0, 3), c.get("torso", BODY), parent=root,
                     regions=TORSO_R if clothes else None),
        "RightArm": box("RightArm", (1, 1, 2), (-1.5, 0, 3), c.get("arms", BODY), parent=root,
                        regions=LIMB_R if clothes else None),
        "LeftArm": box("LeftArm", (1, 1, 2), (1.5, 0, 3), c.get("arms", BODY), parent=root,
                       regions=LIMB_L if clothes else None),
    }
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.62, depth=HEAD_H, location=(0, 0, HEAD_Z))
    head = bpy.context.active_object
    head.name = "Head"
    bv = head.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.24
    bv.segments = 8
    bv.limit_method = "ANGLE"
    head.data.materials.append(BODY)
    bpy.ops.object.shade_smooth()
    head.parent = root
    p["Head"] = head
    for side in (-1, 1):  # slanted eyes, no other face details
        box("Eye", (0.2, 0.08, 0.075), (side * 0.22, -0.625, HEAD_Z + 0.1), EYE, bevel=0.02,
            parent=root, rot=(0, math.radians(-side * 16), 0))
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(yaw_deg))
    PARTS[root.name] = p
    return root


def set_hidden(root, hidden):
    for c in [root, *root.children_recursive]:
        if c is not item:
            c.hide_render = hidden


king = avatar("King", (0, 0, 0), clothes=clothing_materials())
K = PARTS[king.name]

# ------------------------------------------------------------------ place the item
# Attachment points on the blocky body (avatar faces -Y; its right is -X).
ATTACH_POINTS = {
    "HatAttachment": (0, 0, HEAD_TOP), "HairAttachment": (0, 0, HEAD_TOP),
    "FaceFrontAttachment": (0, -0.62, HEAD_Z), "FaceCenterAttachment": (0, 0, HEAD_Z),
    "NeckAttachment": (0, 0, 4.0),
    "RightShoulderAttachment": (-1.5, 0, 4.0), "LeftShoulderAttachment": (1.5, 0, 4.0),
    "RightCollarAttachment": (-1.0, 0, 4.0), "LeftCollarAttachment": (1.0, 0, 4.0),
    "BodyFrontAttachment": (0, -0.5, 3.0), "BodyBackAttachment": (0, 0.5, 3.0),
    "WaistFrontAttachment": (0, -0.5, 2.0), "WaistCenterAttachment": (0, 0, 2.0),
    "WaistBackAttachment": (0, 0.5, 2.0),
}
DEFAULT_ATTACH = {"hat": "HatAttachment", "hair": "HairAttachment", "face": "FaceFrontAttachment",
                  "neck": "NeckAttachment", "shoulder": f"{args.side.title()}ShoulderAttachment",
                  "front": "BodyFrontAttachment", "back": "BodyBackAttachment",
                  "waist": "WaistCenterAttachment"}


def bbox_target(lo, hi):
    """Item location that puts its bounding box where this type is worn."""
    c = (lo + hi) / 2
    if TYPE in ("hat", "hair"):
        bottom = HEAD_TOP + args.gap if args.mode == "float" else HEAD_TOP - args.sink
        return Vector((-c.x, -c.y, bottom - lo.z))
    if TYPE == "face":  # back of the item against the face
        return Vector((-c.x, -0.62 - hi.y, HEAD_Z - c.z))
    if TYPE == "neck":
        return Vector((-c.x, -c.y, 4.0 - c.z))
    if TYPE == "shoulder":
        return Vector(((-1.5 if args.side == "right" else 1.5) - c.x, -c.y, 4.0 - lo.z))
    if TYPE == "front":
        return Vector((-c.x, -0.5 - hi.y, 3.0 - c.z))
    if TYPE == "back":
        return Vector((-c.x, 0.5 - lo.y, 3.3 - c.z))
    if TYPE == "waist":
        return Vector((-c.x, -c.y, 2.0 - c.z))
    return Vector((-c.x, -c.y, 3.0 - c.z))  # layered / anything shown on its own


if item:
    item.rotation_euler = (0, 0, item.rotation_euler.z)
    item.scale = (args.scale,) * 3
    item.location = (0, 0, 0)
    bpy.context.view_layer.update()
    ws = [item.matrix_world @ v.co for v in item.data.vertices]
    lo = Vector(tuple(min(v[i] for v in ws) for i in range(3)))
    hi_ = Vector(tuple(max(v[i] for v in ws) for i in range(3)))
    att = args.attachment or DEFAULT_ATTACH.get(TYPE)
    if ANCHOR == "attach" and att in ATTACH_POINTS:
        item.location = Vector(ATTACH_POINTS[att]) + OFFSET
    else:
        item.location = bbox_target(lo, hi_) + OFFSET
    item.parent = king  # turns with the avatar
    print(f"PROMO item={item.name} type={TYPE} anchor={ANCHOR} attachment={att} at {tuple(item.location)}")
king.rotation_euler = (0, 0, math.radians(YAW))
bpy.context.view_layer.update()


def bbox_of(objs, exact=False):
    pts = []
    for o in objs:
        if o is None or o.type != "MESH":
            continue
        mw = o.matrix_world
        pts += [mw @ v.co for v in o.data.vertices] if exact else [mw @ Vector(c) for c in o.bound_box]
    return (Vector(tuple(min(p[i] for p in pts) for i in range(3))),
            Vector(tuple(max(p[i] for p in pts) for i in range(3))))


def union(*boxes):
    return (Vector(tuple(min(b[0][i] for b in boxes) for i in range(3))),
            Vector(tuple(max(b[1][i] for b in boxes) for i in range(3))))


def body_bbox():
    return bbox_of([o for k, o in K.items()])


def focus_bbox():
    """What the shot is about: the item, or the clothing when there is no item."""
    if item:
        return bbox_of([item], exact=True)
    objs = [K["Torso"]]
    if args.shirt or args.tshirt or not args.pants:
        objs += [K["RightArm"], K["LeftArm"]]
    if args.pants:
        objs += [K["RightLeg"], K["LeftLeg"]]
    return bbox_of(objs)


if TYPE != "background":
    lo, hi_ = focus_bbox()
    ITEM_W = max(hi_.x - lo.x, hi_.y - lo.y)
    ITEM_H = hi_.z - lo.z
    ITEM_C = (lo.z + hi_.z) / 2
    ITEM_TOP = hi_.z
    ITEM_CENTER = (lo + hi_) / 2
    print(f"PROMO focus W={ITEM_W:.2f} H={ITEM_H:.2f} centre_z={ITEM_C:.2f}")
else:
    ITEM_W = ITEM_H = 1.0
    ITEM_C, ITEM_TOP, ITEM_CENTER = 3.0, 3.5, Vector((0, 0, 3.0))

shadows = [avatar("ShadowL", (-3.0, 5.0, 0), 14), avatar("ShadowR", (3.0, 5.0, 0), -14)]
army = [avatar(f"Army{i}", (x, y, 0), -math.degrees(math.atan2(x, y + 8)) * 0.8)
        for i, (x, y) in enumerate([(-4.6, 8.5), (4.4, 9.5), (-2.4, 12), (2.2, 13), (-5.6, 14.5),
                                    (5.8, 15.5), (-3.2, 18), (3.4, 19), (0.2, 21), (-6.4, 22),
                                    (6.6, 23.5), (-2.6, 26), (2.8, 27), (0, 30)])]

# ------------------------------------------------------------------ set
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -7.5, 0))
ground = bpy.context.active_object
ground.scale = (120, 105, 1)  # far edge at y = 45 (the horizon), reaches well behind the camera
ground.data.materials.append(GROUND)

bpy.ops.mesh.primitive_circle_add(vertices=128, radius=1, fill_type="NGON")
moon = bpy.context.active_object
mm = bpy.data.materials.new("Moon")
mm.use_nodes = True
nt = mm.node_tree
nt.nodes.clear()
outp = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
tc = nt.nodes.new("ShaderNodeTexCoord")
noise = nt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 2.2
noise.inputs["Detail"].default_value = 10
noise.inputs["Roughness"].default_value = 0.62
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.35
ramp.color_ramp.elements[0].color = (*MOON_DARK, 1)
ramp.color_ramp.elements[1].position = 0.7
ramp.color_ramp.elements[1].color = (*MOON_BRIGHT, 1)
length = nt.nodes.new("ShaderNodeVectorMath")
length.operation = "LENGTH"
limb = nt.nodes.new("ShaderNodeMapRange")  # darker toward the rim of the disc
limb.inputs["From Min"].default_value = 0.55
limb.inputs["From Max"].default_value = 1.0
limb.inputs["To Min"].default_value = 1.0
limb.inputs["To Max"].default_value = 0.45
mul = nt.nodes.new("ShaderNodeMath")
mul.operation = "MULTIPLY"
mul.inputs[1].default_value = 3.2
L = nt.links
L.new(tc.outputs["Object"], noise.inputs["Vector"])
L.new(noise.outputs["Fac"], ramp.inputs["Fac"])
L.new(ramp.outputs["Color"], em.inputs["Color"])
L.new(tc.outputs["Object"], length.inputs[0])
L.new(length.outputs["Value"], limb.inputs["Value"])
L.new(limb.outputs["Result"], mul.inputs[0])
L.new(mul.outputs["Value"], em.inputs["Strength"])
L.new(em.outputs["Emission"], outp.inputs["Surface"])
moon.data.materials.append(mm)
moon.visible_shadow = False
moon.hide_render = STUDIO

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 12, 12))
fog = bpy.context.active_object
fog.scale = (80, 70, 24)
fm = bpy.data.materials.new("Fog")
fm.use_nodes = True
fnt = fm.node_tree
fnt.nodes.remove(fnt.nodes["Principled BSDF"])
vol = fnt.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Color"].default_value = (*FOG_TINT, 1)
vol.inputs["Density"].default_value = 0.004
vol.inputs["Anisotropy"].default_value = 0.55
fnt.links.new(vol.outputs["Volume"], fnt.nodes["Material Output"].inputs["Volume"])
fog.data.materials.append(fm)
fog.hide_render = STUDIO

world = bpy.data.worlds.new("Sky")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (
    (0.72, 0.72, 0.75, 1) if STUDIO else (0.0006, 0.0002, 0.0003, 1))
scene.world = world


def light(name, kind, loc, aim, power, color, size=1.0, spot_deg=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = power
    ld.color = color
    if kind == "AREA":
        ld.size = size
    if kind == "SPOT":
        ld.spot_size = math.radians(spot_deg or 45)
        ld.spot_blend = 0.6
        ld.shadow_soft_size = size
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)
    return o


IC = ITEM_CENTER
if STUDIO:  # soft three-point catalog light
    AVATAR_LIGHTS = [
        light("Key", "AREA", (-6, -9, 10), (0, 0, 3), 1300, (1.0, 0.97, 0.93), 7),
        light("Fill", "AREA", (8, -7, 4), (0, 0, 3), 450, (0.92, 0.95, 1.0), 8),
        light("Rim", "AREA", (2, 8, 9), (0, 0, 4), 900, (1.0, 1.0, 1.0), 5)]
else:
    light("BackSpot", "SPOT", (0, 22, 7), (0, 0, 4.5), 9000, RIM, 2.0, 22)
    AVATAR_LIGHTS = [  # turned off for the background shot (they'd reflect in the empty floor)
        light("RimL", "AREA", (-4, 3.5, 6), (0, 0, 4), 500, RIM, 2.0),
        light("RimR", "AREA", (4, 3.5, 6), (0, 0, 4), 500, RIM, 2.0),
        light("ItemKey", "AREA", (IC.x + 0.6, IC.y - 1.6, IC.z + 2.4), tuple(IC), 55, (1.0, 0.85, 0.8), 1.2),
        light("ColdFill", "AREA", (-3, -8, 3), (0, 0, 3), 40, (0.35, 0.45, 1.0), 6)]

# ------------------------------------------------------------------ render
scene.render.engine = "CYCLES"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
        except TypeError:
            continue
        if any(d.type == dev_type for d in prefs.devices):
            for d in prefs.devices:
                d.use = True
            scene.cycles.device = "GPU"
            print("PROMO GPU", dev_type)
            break
except Exception as exc:  # noqa: BLE001 - CPU works everywhere, just slower
    print("PROMO CPU fallback:", exc)

scene.cycles.samples = 48 if args.preview else args.samples
scene.cycles.use_denoising = True
scene.cycles.volume_step_rate = 2.0 if args.preview else 1.0
scene.render.resolution_percentage = 50 if args.preview else 100
scene.view_settings.view_transform = "Standard"  # keeps saturated colours saturated
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

cam_data = bpy.data.cameras.new("Cam")
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 24
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
MOON_Y = 75.0
TALL, SQUARE, WIDE = (1080, 1920), (2048, 2048), (2560, 1440)


def place_moon(eye, through, radius):
    """Put the moon disc far behind, on the line from the camera through `through`."""
    d = through - eye
    c = eye + d * ((MOON_Y - eye.y) / d.y)
    moon.location = c
    moon.scale = (radius,) * 3
    moon.rotation_euler = (eye - c).to_track_quat("Z", "Y").to_euler()


def half_tan(lens, frac=1.0):
    return 12 * frac / lens  # tan(half FOV) for a 24 mm sensor height


def moon_r(eye, lens, frac):
    """Moon radius as a fraction of the frame's half height at the moon's distance."""
    return frac * half_tan(lens) * (MOON_Y - eye[1])


def fit_dist(box_, lens, aspect, mw=1.1, mh=1.1):
    """Camera distance from the box centre so the box fills the frame (x wide, z tall)."""
    lo_, hi2 = box_
    tv = half_tan(lens)
    return max((hi2.x - lo_.x) / 2 * mw / (tv * aspect), (hi2.z - lo_.z) / 2 * mh / tv) + (hi2.y - lo_.y) / 2


def shoot(name, eye, aim, lens, moon_through, moon_radius, army_on=False, shadows_on=True,
          king_on=True, ground_on=True, res=TALL, focus=None, fstop=4.0):
    eye, aim = Vector(eye), Vector(aim)
    scene.render.resolution_x, scene.render.resolution_y = res
    ground.hide_render = not ground_on
    set_hidden(king, not king_on)
    for a in army:
        set_hidden(a, not army_on or STUDIO)
    for a in shadows:
        set_hidden(a, not shadows_on or STUDIO)
    cam.location = eye
    cam.rotation_euler = (aim - eye).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = lens
    cam_data.dof.use_dof = focus is not None
    if focus is not None:
        cam_data.dof.focus_distance = (Vector(focus) - eye).length
        cam_data.dof.aperture_fstop = fstop
    place_moon(eye, Vector(moon_through), moon_radius)
    scene.render.filepath = os.path.join(OUT, f"{name}{'_preview' if args.preview else ''}.png")
    bpy.ops.render.render(write_still=True)
    print("PROMO wrote", scene.render.filepath)


HEAD_ITEM = item is not None and TYPE in ("hat", "hair")  # keeps the tuned v1 head framing
LOW_ITEM = max(ITEM_C, HEAD_Z)

if "hero" in SHOTS:  # full body, shadow figures, moon behind the item
    if HEAD_ITEM:
        shoot("hero", (0, -16, 2.4), (0, 0, 4.4), 35, (0, 0, ITEM_C + 0.9), 15)
    else:  # whole avatar + item; very wide items may run off the sides
        box_ = union(body_bbox(), focus_bbox())
        c = (box_[0] + box_[1]) / 2
        d = max(16.0, fit_dist(box_, 35, 9 / 16, mw=0.8, mh=1.15))
        aim_z = max(4.4, c.z)
        eye = (c.x, c.y - d, aim_z - 2.0 * d / 16)
        shoot("hero", eye, (c.x, c.y, aim_z), 35, (IC.x, IC.y, LOW_ITEM + 0.9), moon_r(eye, 35, 0.48))
if "closeup" in SHOTS:
    if HEAD_ITEM:  # head + item, distance chosen so the item's width fits 9:16
        d = max(ITEM_W * 1.1 / 2 / half_tan(35, 9 / 16), 6.0)
        k = d / 8.0
        shoot("closeup", (0.35, -d, ITEM_C + 1.0 * k), (0, 0, ITEM_C - 0.85 * k), 35,
              (0, 0, ITEM_C + 0.75), 9, shadows_on=False, ground_on=False,
              focus=(0, -0.9, ITEM_C), fstop=4.0)
    else:
        box_ = focus_bbox()
        c = (box_[0] + box_[1]) / 2
        if box_[1].x - box_[0].x > 1.6 * (box_[1].z - box_[0].z):  # wide (wings): show one half
            box_ = (box_[0], Vector((c.x, box_[1].y, box_[1].z)))
            c = (box_[0] + box_[1]) / 2
        d = max(fit_dist(box_, 35, 9 / 16, 1.25, 1.3), 6.0)
        eye = (c.x + 0.35, c.y - d, c.z + 0.6 * d / 8)
        low = c.z - d * half_tan(35) < 0.6  # frame reaches the feet: keep the floor
        shoot("closeup", eye, c, 35, (c.x, c.y, c.z + 0.5), moon_r(eye, 35, 0.32),
              shadows_on=False, ground_on=low, focus=(c.x, box_[0].y, c.z), fstop=4.0)
if "army" in SHOTS:  # low angle, king off-centre, crowd of glowing eyes in the fog
    s = max(1.0, ITEM_W / 4.0) if item else 1.0  # back off for big items (wings)
    eye = (1.4 + 2.2 * s, 6 - 15.5 * s, 0.9)
    shoot("army", eye, (1.4, 6, 4.4), 24, (0, 0, LOW_ITEM + 1.4), 20 * (MOON_Y - eye[1]) / 84.5,  # same apparent size
          army_on=True, shadows_on=False)
if "pfp" in SHOTS:  # square, subject centred in the moon disc (circle-crop safe)
    if HEAD_ITEM:
        mid = (HEAD_Z + ITEM_C) / 2
        d = max((ITEM_TOP - 3.9) * 1.45 / 2 / half_tan(50), ITEM_W * 1.35 / 2 / half_tan(50), 7.0)
        shoot("pfp", (0, -d, mid + 1.5 * d / 8.2), (0, 0, mid), 50, (0, 0, mid + 0.2), 15.5,
              shadows_on=False, ground_on=False, res=SQUARE, focus=(0, -0.9, ITEM_C), fstop=5.6)
    else:
        box_ = union(focus_bbox(), bbox_of([K["Head"]]))
        c = (box_[0] + box_[1]) / 2
        d = max(fit_dist(box_, 50, 1.0, 1.35, 1.45), 7.0)
        eye = (c.x, c.y - d, c.z + 1.5 * d / 8.2)
        low = c.z - d * half_tan(50) < 0.6
        shoot("pfp", eye, c, 50, (c.x, c.y, c.z + 0.2), moon_r(eye, 50, 0.78), shadows_on=False,
              ground_on=low, res=SQUARE, focus=(c.x, box_[0].y, c.z), fstop=5.6)
if "pfp_item" in SHOTS and item:  # square, the item alone, logo style
    d = max(ITEM_W * 1.2 / 2 / half_tan(50), ITEM_H * 1.8 / 2 / half_tan(50), 4.0)
    eye = (IC.x, IC.y - d, ITEM_C + 1.8 * d / 6.4)
    shoot("pfp_item", eye, (IC.x, IC.y, ITEM_C), 50, (IC.x, IC.y, ITEM_C), moon_r(eye, 50, 0.62),
          shadows_on=False, ground_on=False, king_on=False, res=SQUARE)
if "product" in SHOTS and item:  # 9:16, the item alone (layered clothing, bundles)
    box_ = focus_bbox()
    d = max(fit_dist(box_, 50, 9 / 16, 1.3, 1.3), 4.0)
    eye = (IC.x, IC.y - d, ITEM_C + 0.25 * d)
    shoot("product", eye, IC, 50, (IC.x, IC.y, ITEM_C + 0.3), moon_r(eye, 50, 0.55),
          shadows_on=False, ground_on=False, king_on=False)
for view, turn in (("front", 0.0), ("back", 180.0)):  # square catalog views of the whole avatar
    if view in SHOTS:
        king.rotation_euler = (0, 0, math.radians(turn))
        bpy.context.view_layer.update()
        box_ = union(body_bbox(), focus_bbox())
        c = (box_[0] + box_[1]) / 2
        d = max(fit_dist(box_, 50, 1.0, 1.2, 1.15), 8.0)
        eye = (c.x, c.y - d, c.z + 0.12 * d)
        shoot(view, eye, c, 50, (c.x, c.y, c.z + 0.6), moon_r(eye, 50, 0.7), shadows_on=False, res=SQUARE)
        king.rotation_euler = (0, 0, math.radians(YAW))
        bpy.context.view_layer.update()
if "background" in SHOTS:
    # Avatar background, 2560x1440: no avatar or item. Horizon ~58% down, moon in the
    # upper centre (the safe area). Roblox fades the edges and stands the avatar at the
    # lower centre, so nothing important goes near the edges or on the floor there.
    ground.scale = (220, 130, 1)
    ground.location = (0, 5, 0)  # far edge at y = 70, just in front of the moon
    GROUND.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.4  # soft reflection
    if not STUDIO:  # glow low in the sky so the skyline reads as a silhouette
        wn = world.node_tree
        tcw, sep = wn.nodes.new("ShaderNodeTexCoord"), wn.nodes.new("ShaderNodeSeparateXYZ")
        mr, mix = wn.nodes.new("ShaderNodeMapRange"), wn.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mr.inputs["From Max"].default_value = 0.3
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        ins = {i.identifier: i for i in mix.inputs}
        ins["A_Color"].default_value = (0.0006, 0.0002, 0.0003, 1)
        ins["B_Color"].default_value = (*(c * 0.07 for c in MOON_BRIGHT), 1)
        wn.links.new(tcw.outputs["Generated"], sep.inputs[0])
        wn.links.new(sep.outputs["Z"], mr.inputs["Value"])
        wn.links.new(mr.outputs["Result"], ins["Factor_Float"])
        wn.links.new({o.identifier: o for o in mix.outputs}["Result_Color"],
                     wn.nodes["Background"].inputs["Color"])
    fog.scale = (220, 110, 40)
    fog.location = (0, 30, 20)
    eye = Vector((0, -14, 2.6))
    horizon = -math.atan(eye.z / (70 - eye.y))
    lens = 24
    pitch = horizon + math.atan(0.16 * half_tan(lens))  # horizon at 58% from the top
    aim = eye + Vector((0, 1, math.tan(pitch)))
    moon_dir = pitch + math.atan(0.2 * half_tan(lens))  # moon centre at 40% from the top
    through = eye + Vector((0, 1, math.tan(moon_dir)))
    item_was = item.hide_render if item else None
    if item:
        item.hide_render = True
    for lt in AVATAR_LIGHTS:
        lt.hide_render = True
    # far skyline of blocky ruins on the horizon (tall things belong above the horizon
    # line); kept low in the middle so the moon stays clear behind the avatar's head
    import random
    rnd = random.Random(7)
    x = -120.0
    while x < 120.0:
        w = rnd.uniform(3, 9)
        if abs(x + w / 2) > 16:  # clear horizon under the moon
            h = rnd.uniform(3, 14) * (0.45 + 0.55 * min(1.0, (abs(x + w / 2) - 16) / 40))
            box("Ruin", (w, rnd.uniform(3, 8), h), (x + w / 2, rnd.uniform(58, 67), h / 2), BODY, bevel=0.2)
        x += w + rnd.uniform(0.5, 7)
    shoot("background", eye, aim, lens, through, moon_r(eye, lens, 0.36), army_on=args.bg_army,
          shadows_on=False, king_on=False, res=WIDE)
    if item:
        item.hide_render = item_was
