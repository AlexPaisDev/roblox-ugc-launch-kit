# Rigid accessories: every type

Rigid accessories are one textured mesh in an `Accessory`, attached to one
point on the body: hats, hair, face items, necklaces, shoulder items, front
items, wings and backpacks, belts. Checked against Roblox's "Rigid accessory
specifications" (2026-12). Re-verify before relying on a number
(`policy-and-business.md` says how).

## Bounding boxes per type

The item must fit inside its type's box, **measured around the attachment
point** (the mesh origin, when built with `ugc_pipeline.py`). Each body-scale
fit has its own box. Studs, Roblox axes W x H x D (H is up):

| Type | Normal | Slender | Classic | Attachment |
|---|---|---|---|---|
| Hat | 1.87 x 2.5 x 1.87 | 1.78 x 2.5 x 1.78 | 3 x 4 x 3 | HatAttachment |
| Hair | 1.87 x 3.12 x 2.18 | 1.78 x 3.12 x 2.08 | 3 x 5 x 3.5 | HairAttachment |
| Face | 1.87 x 1.25 x 1.25 | 1.78 x 1.25 x 1.18 | 3 x 2 x 2 | FaceFrontAttachment / FaceCenterAttachment |
| Neck | 2.95 x 3.68 x 2.16 | 2.59 x 3.39 x 1.92 | 3 x 3 x 2 | NeckAttachment |
| Shoulder (both shoulders) | 6.90 x 3.68 x 3.24 | 6.05 x 3.39 x 2.88 | 7 x 3 x 3 | NeckAttachment |
| Shoulder (collar) | 2.95 x 3.68 x 3.24 | 2.59 x 3.39 x 2.88 | 3 x 3 x 3 | Right/LeftCollarAttachment |
| Shoulder (moves with arm) | 2.67 x 4.40 x 3.09 | 2.37 x 3.96 x 2.75 | 3 x 3 x 3 | Right/LeftShoulderAttachment |
| Front | 2.95 x 3.68 x 3.24 | 2.59 x 3.39 x 2.88 | 3 x 3 x 3 | BodyFrontAttachment |
| Back | 9.86 x 8.59 x 4.87 | 8.64 x 7.91 x 4.32 | 10 x 7 x 4.5 | BodyBackAttachment |
| Waist | 3.94 x 4.29 x 7.57 | 3.76 x 3.29 x 6.73 | 4 x 3.5 x 7 | WaistFront/Center/BackAttachment |

**Off-centre boxes.** Most boxes are centred on the attachment. These are
not (Normal values; Classic in brackets):

- **Hair:** 1.25 up / 1.875 down [2 / 3]; 0.9375 in front / 1.25 behind
  [1.5 / 2]. Hair hangs down the back.
- **Back:** 1.623 in front / 3.246 behind [1.5 / 3]. Wings and capes grow
  backwards.
- **Waist:** 1.842 up / 2.457 down [1.5 / 2].

In code, `ugc_pipeline.RIGID_BOXES[fit][type]` holds every box and
`ugc_pipeline.blender_box(type, fit)` returns it in Blender axes
(W, D, H). Type keys: `hat hair face neck shoulder_neck shoulder_collar
shoulder_arm front back waist`. For an off-centre box, pass the box centre
to `clamp_length_to_box(..., center=CENTER)` (see `example_wings.py`).
Blender is Z-up with the front at -Y, so "behind" is +Y.

## Geometry and textures (all rigid types)

- **4,000 triangles or fewer**, one mesh, one material. The pipeline prints
  `tris=N/4000`.
- **Watertight** shells, quads preferred, no loose verts or zero-area faces.
- The `MeshPart` uses Material **Plastic**, Transparency 0 and VertexColor
  1,1,1, and the `Accessory` holds nothing but the Handle (no scripts,
  sounds, lights or extra parts).
- **Textures up to 2048 x 2048:** albedo, tangent normal (OpenGL convention,
  as Blender bakes it), roughness, optionally metalness and an emissive mask.
  **An emissive mask raises the upload fee to 500 Robux** and can raise the
  publishing advance. Ask the user before relying on glow.
- Studio's FBX importer drops the emissive map. Re-apply it on the
  SurfaceAppearance by hand, or the item won't glow.
- Texel density matters more than resolution. UV coverage under 0.25 wastes
  the texture; recorded seams reach 0.45 to 0.6 (`blender-pipeline.md`).
- Faceted low-poly designs read well at Roblox camera distances. Details
  thinner than about 0.03 studs vanish or shimmer.

## Body scaling

- `AvatarPartScaleType = ProportionsNormal` accessories show about **1.6x
  larger on Classic/blocky bodies** (R6 and R15 Block). That's why promo
  renders use `--scale 1.6`. Items built with fit `classic` render at
  `--scale 1.0`.
- Head and body sizes vary widely. A ring that fits a Normal head is about
  2x too wide for a "Realistic" head (0.52 W x 0.92 H x 0.69 D studs).
  Fit-check on the bodies the audience uses (`studio-fitcheck.md`).

## Floating designs (halos, crowns, orbiting items)

Floating avoids head-shape problems: the item hovers instead of gripping.
It is allowed: the Hat category explicitly includes items floating near the
top of the head. **But the attachment point must stay on the visible surface
of the head**. Raise the mesh relative to the attachment; don't move the
attachment into the air.

Measured gaps between head top and item bottom, for a halo authored with a
0.25-stud gap on Normal:

| Body | Gap (studs) |
|---|---|
| Normal (AFT test) | 0.25 |
| R6 Block | 0.50 |
| R15 Block | 0.40 |
| Mannequin | 0.18 |
| Rthro | 0.20 |
| Skinned heads | 0.05 (nearly touching) |

## Per-type design tips

| Type | Tips |
|---|---|
| Hat | Brims and crowns: keep the inner radius generous, heads vary. Floating crowns and halos fit everything. |
| Hair | Must be listed as Hair. Build around the head, hanging down the back (the box allows 1.25 behind). Test with and without hats: hair is often worn under one. |
| Face | Glasses, masks, visors. Keep it close to the face but clear of the nose on Rthro heads. A face item covering the whole head is a Full Mask: it may be auto-detected as one. |
| Neck | Scarves, chains, collars. Wide but shallow (Normal depth 2.16). |
| Shoulder | Pick the attachment by behaviour: NeckAttachment for pieces across both shoulders, Collar for one side that stays still, Shoulder for pieces that should swing with the arm (pets, pauldrons). |
| Front | Badges, chest plates, ties. Thin and close to the chest. |
| Back | Wings, capes, backpacks, swords. The biggest box (9.86 wide on Normal), but "don't obscure other players": huge wings can still be moderated. |
| Waist | Belts, holsters, bags; tails on WaistBackAttachment. The box goes 2.457 down: room for long tails. |

## Building one

1. Copy the closest example next to the item:
   - `scripts/example_accessory.py` ("Shard Halo", a hat), or
   - `scripts/example_wings.py` ("Ember Wings", a Back item with an
     off-centre box, mirrored geometry and a clamp to the box centre).
2. Set the type: `BOX = up.blender_box("<type>", FIT)` and
   `up.check_bounds(low, FIT, asset_type="<type>")`.
3. Build geometry around the origin = the attachment point, so Studio places
   it correctly and `render_promo.py --anchor attach` works.
4. Run, then check `fits_box=True under_tris=True` and `uv_coverage >= 0.45`.
5. Fit check in Studio with the Accessory Fitting Tool set to the same type,
   then set `AccessoryType` (`studio-fitcheck.md`).
