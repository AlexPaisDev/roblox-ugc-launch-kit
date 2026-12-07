---
name: roblox-ugc-launch-kit
description: End-to-end workflow for creating, validating, uploading and marketing any Roblox UGC Marketplace item - rigid accessories (hats, crowns, halos, hair, face items, necklaces, wings, backpacks, belts, tails), classic clothing (T-shirts, shirt and pants templates), layered clothing, bodies and heads, emotes, makeup, and avatar backgrounds. Builds accessories in Blender with clean UVs and baked textures, generates clothing templates, checks layered files, fit-checks and validates in Roblox Studio, explains fees, publishing advance and Marketplace policy, writes titles and descriptions, and makes launch marketing (cinematic or studio renders of blocky Roblox avatars, profile pictures, TikTok posters, X/TikTok posts). Use it whenever the user mentions Roblox UGC, the Marketplace, making any avatar item, clothing templates, layered cages, the Accessory Fitting Tool, UGC validation or upload, Roblox fees, avatar backgrounds, or promo pictures and posts for a Roblox item, even for one piece of it.
---

# Roblox UGC Launch Kit

Takes any Roblox avatar item from idea to launched product:
**design, build, check, upload, launch marketing.** Each phase ends with
something the user can look at, because the user's eyes are the real quality
gate. Show renders and screenshots often and ask before moving on.

Most requests touch one phase of one item type. Jump straight there, but
check its inputs exist.

## Step 0: which item family?

Read `references/catalog.md` to place the request. Then read that family's
reference:

| Family | Reference | Kit support |
|---|---|---|
| Rigid accessories (Hat, Hair, Face, Neck, Shoulder, Front, Back, Waist) | `references/rigid-accessories.md` + `references/blender-pipeline.md` | Full: generate, check, promo |
| Classic clothing (T-shirt, Shirt, Pants) | `references/classic-clothing.md` | Full: generate, promo |
| Layered clothing | `references/layered-clothing.md` | Guided + checker + product shots |
| Bodies, heads, emotes, animation packs, makeup | `references/bodies-heads-emotes.md` | Guided |
| Avatar backgrounds | `references/backgrounds.md` | Full: render, finish, zone check |

For money, eligibility and moderation rules, read
`references/policy-and-business.md`. Re-verify its numbers before the user
spends anything.

## Setup check (do this first, quietly)

- **Blender 4.2+:** find the executable, then run
  `blender -b --factory-startup --python-expr "import bpy; print(bpy.app.version_string)"`.
- **Python 3 + Pillow** for `finish.py` and `classic_clothing.py`
  (`pip install pillow`). Run them with `python -I`.
- **Roblox Studio MCP** (optional but best): `list_roblox_studios`,
  `execute_luau`, `screen_capture`, `get_roblox_skill`. Without it, give the
  user Studio steps to click through.
- **One working folder per item**, e.g. `ugc/<item-slug>/` with the
  generator, `out/`, `out/fitcheck/`, `out/promo/`, `out/pfp/`. Never commit
  `.rbxl` place files or licensed source files.

## Phase 1: Design brief

Ask briefly, then confirm a one-paragraph brief: item type (and attachment
or clothing type), silhouette, 2 to 3 colours, glow (an emissive mask raises
the upload fee to 500), target bodies (blocky/classic, Normal, Slender,
Rthro), brand name and colour mood. Match any sketch's proportions first.

Designs must be the user's own. Don't recreate franchise items, logos,
another creator's UGC or real brands. Steer "make it look like <famous
thing>" toward an original take, and say why: moderation removes it and the
fee is lost.

## Phase 2: Build

- **Rigid:** copy `scripts/example_accessory.py` (hat) or
  `scripts/example_wings.py` (Back item, off-centre box), set
  `up.blender_box("<type>", FIT)` and `check_bounds(..., asset_type="<type>")`,
  and build around the origin = attachment point.
  `blender -b --factory-startup --python my_item.py -- out normal`.
  Done means `fits_box=True`, `under_tris=True`, `uv_coverage >= 0.45`,
  and the user likes the preview.
- **Classic clothing:** `scripts/classic_clothing.py shirt|pants|tshirt|guide`.
- **Layered:** the user models it; run `scripts/layered_check.py` on the FBX
  and fix every FAIL.
- **Bodies/heads/emotes/makeup:** follow the guided reference; use the MCP's
  `auto_setup_avatar` / `generate_animation` where they help.
- **Background:** `render_promo.py --type background`, then
  `finish.py background` (see `backgrounds.md`).

Iterate by changing parameters, not by hand-editing meshes. When the bounds
force a compromise, tell the user what changed and why.

## Phase 3: Fit check and validation in Studio

Follow `references/studio-fitcheck.md`: a **separate Baseplate**, import,
Accessory Fitting Tool with the right type, set `AccessoryType`, validate
(`rbx-ugc-validation` skill), screenshots on each target body. Floating
items: the mesh may hover, but the attachment must stay on the head surface.

## Phase 4: Upload and put on sale

Follow `references/upload-and-publish.md` and
`references/policy-and-business.md`: pre-flight checklist, numbered upload
guide for the item's path (Studio for 3D items; Creator Hub Classics tab for
classic clothing; Creator Hub for backgrounds), title and description, fees
and advance explained factually.

**The user performs every upload, payment and on-sale step.** Don't click
Submit, Purchase or On Sale for them, and give no financial advice beyond
laying out costs and how rebates recoup the advance.

## Phase 5: Launch marketing

Follow `references/marketing.md`. `scripts/render_promo.py` builds the scene
in Blender:

```
blender -b out/item.blend --python scripts/render_promo.py -- --object Item --type back --out out/promo --preview
blender -b --factory-startup --python scripts/render_promo.py -- --type classic --shirt shirt.png --pants pants.png --theme studio --out out/promo
python -I scripts/finish.py poster out/promo/hero.png out/tiktok/1_hero.png --title "..." --subtitle "..."
python -I scripts/finish.py pfp out/promo/pfp.png out/pfp brand_pfp
```

- `--type` places the item on the right attachment of the blocky avatar and
  picks sensible shots. Back items turn the avatar so the back faces the
  camera; layered items are shown alone.
- Themes: `blood void frost gold` (horror trailer) or `studio` (clean
  catalog).
- `--scale 1.6` for ProportionsNormal items on blocky bodies; `1.0` for
  Classic-fit items.
- Always do a `--preview` pass and look at a contact sheet first.
- Deliver posters (hero first), the PFP (`pfp` for socials, `pfp_item` for
  the group icon), then post copy.

## Hard-won gotchas

- **Studio's viewport goes blank** in `screen_capture` when another Studio
  window has focus. Don't wrestle the desktop: render in Blender.
- **Studio's FBX importer drops the emissive map.** Re-apply glow in Studio.
- **AFT leaves `AccessoryType = Unknown`.** Set it before upload.
- **Blocky bodies scale ProportionsNormal accessories about 1.6x.**
- **Bake scale/rotation into a mesh before parenting and rotating it**, or
  parts swing around the parent's origin.
- **A strong bloom kills the silhouette** in profile pictures; keep the
  threshold high (about 215).
- **Classic template: the character's right limb is the left block** of the
  image. Swapped arm strips are the classic mistake.
- **Layered cages: never delete cage vertices or change cage UVs.**
- **Backgrounds: 1 upload per day**, and no fade of your own on the edges.
- **Studio rules:** one agent writes to Studio at a time; store original
  Lighting values before restyling and offer to restore them; never publish
  a place, and only `save_place` when asked.

## What good output looks like

1. The item files (FBX/.blend/PNGs), validated or checked, with fit-check
   screenshots.
2. The upload guide, title and description, and the fees the user confirmed.
3. Three 9:16 posters, two profile pictures with circle previews, and
   ready-to-paste post copy.

Name files by purpose (`1_hero.png`, `brand_pfp.png`), not by tool output
ids.
