# Blender build pipeline

The pipeline runs headless Blender 4.2+ (tested on 5.x) with
`scripts/ugc_pipeline.py`. It builds **rigid accessories of every type**.
Start every new item by copying the closest example and replacing its
geometry section:

- `scripts/example_accessory.py`: "Shard Halo", a Hat (centred box).
- `scripts/example_wings.py`: "Ember Wings", a Back item (off-centre box,
  mirrored left/right).

Set the type in two places: `BOX = up.blender_box("<type>", FIT)` and
`up.check_bounds(low, FIT, asset_type="<type>")`. The keys are `hat hair
face neck shoulder_neck shoulder_collar shoulder_arm front back waist`, and
the sizes are in `rigid-accessories.md`.

## Running

```
blender -b --factory-startup --python my_item.py -- <out_dir> [normal|slender|classic] [glow_hex]
```

- `--factory-startup` ignores the user's add-ons and preferences, so runs are
  reproducible.
- Grep the output for lines starting with `UGC `: coverage, bounds, tris, bake
  and export.
- Find Blender on Windows under `C:\Program Files\Blender Foundation\Blender
  <ver>\blender.exe` or a portable folder. On macOS it's
  `/Applications/Blender.app/Contents/MacOS/Blender`. Ask the user if it isn't
  on PATH.

## Writing a generator: the rules that matter

1. **Build with bmesh from parameters and a fixed seed.** Every design tweak
   is then a number change plus a re-run, and the result is reproducible.
   Express sizes relative to one characteristic size (for example the ring
   radius `R`), so the design keeps its look across Normal, Slender and
   Classic fits.
2. **Record UV seams while you create geometry.** You know the topology at
   that moment, so cutting is trivial; afterwards it's guesswork. Cut every
   closed shell into one strip or one disc:
   - **Tube or vine:** one lengthwise cut, plus a crosswise cut every
     1/4 to 1/8 of its length. One long strip packs badly.
   - **Blade, spike or horn:** one edge line from base to tip, plus the base
     cap.
   - **Bipyramid or crystal:** a path tip, equator vertex, other tip.
   - **Ball or bead:** a meridian from pole to pole.

   Smart Project on organic shapes makes hundreds of tiny islands and wastes
   most of the texture.
3. **Clamp to the box while growing.** Use `clamp_length_to_box(base, dir,
   length, box)` so spikes, horns and petals shorten instead of breaking the
   bounds. Bounds failures found after the fact force a redesign. For
   off-centre boxes (Hair, Back, Waist), pass `center=` the box centre
   relative to the attachment. For Back on Normal that's
   `(0, (3.246 - 1.623) / 2, 0)`, because +Y is behind.
4. **Build around the attachment point.** The origin is where the item
   attaches (head top for hats, between the shoulder blades for Back...).
   Studio then places it right, and `render_promo.py --anchor attach` puts
   it on the right spot of the promo avatar.
5. **Paint with vertex attributes, not hand textures.** Store per-vertex
   floats such as "Glow" (0 to 1) or "Wear", and drive the procedural source
   material from them through an Attribute node. Then bake.
6. **Bake from a detail copy.** `make_detail_copy()` subdivides and displaces
   a copy for the normal bake only. The game mesh stays low-poly.
7. **Shade flat on sharp edges.** `crease_deg` (default 38°) marks edges
   sharper than that as flat-shaded. That gives faceted blades and soft
   rings.

## Checks to show the user after every build

- `UGC bounds ... fits_box=True under_tris=True`. Both must be true.
- `UGC uv_coverage=0.xx`: aim for 0.45 or more.
- Preview renders: `<prefix>_preview_{perspective,front,side,top}.png`. Show
  the perspective one, and the front/side ones when proportions matter.

## Texture quality loop

When the user says the textures "look low quality", improve these in order:

1. UV coverage (seams and packing). This is the biggest lever.
2. Texture size (`TEX = 2048`).
3. Bake samples (16 anti-aliases edges) and margin (16 px avoids black seams
   in mipmaps).
4. Detail strength on the high-poly copy.

Keep before/after crops of the same spot. The user judges with their eyes,
not with numbers. Ask about style before changing colours. One user wanted
the stone kept near-black even after higher contrast was suggested.

## Export

`export_fbx()` writes FBX with embedded textures:

- `axis_forward="Z"` and `axis_up="Y"`, so Studio's importer gets Y-up;
- `apply_scale_options="FBX_SCALE_UNITS"`, so 1 BU = 1 stud;
- the textures, so Studio can map them.

`save_blend()` keeps a `.blend` for promo renders (`render_promo.py --object`).
