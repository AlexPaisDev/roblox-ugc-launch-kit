# Classic clothing: T-shirts, Shirts, Pants

Classic clothing is 2D images that Roblox wraps around the avatar's body
parts. They show best on blocky/classic bodies, which is where most classic
clothing sells. They're the fastest items to make, so they suit brand merch ("logo tee") and full outfits.

| Item | Image | Where it shows |
|---|---|---|
| T-shirt (ShirtGraphic) | One square image, e.g. 512 x 512, transparent around the art | Front of the torso only |
| Shirt | The 585 x 559 Shirt template | Torso and both arms |
| Pants | The 585 x 559 Pants template (same layout) | Legs, and the torso under the shirt |

On the torso Roblox draws pants first, the shirt over them, and a T-shirt
over both. So pants only need the waistband area of the torso.

## The template layout

Regions (x, y, w, h) in the 585 x 559 image:

| Part | Regions |
|---|---|
| Torso | Up (231,8,128,64), Right (165,74,64,128), Front (231,74,128,128), Left (361,74,64,128), Back (427,74,128,128), Down (231,204,128,64) |
| Character's **right** arm/leg (left block of the image) | Up (217,289,64,64); strip Left (19,355), Back (85,355), Right (151,355), Front (217,355), each 64x128; Down (217,485,64,64) |
| Character's **left** arm/leg (right block of the image) | Up (308,289,64,64); strip Front (308,355), Left (374,355), Back (440,355), Right (506,355), each 64x128; Down (308,485,64,64) |

The image is drawn as if you face the avatar, so the character's right side
is on the image's left. Everything outside the regions should stay
transparent.

## Generating them

`scripts/classic_clothing.py` (Pillow only, run with `python -I`):

```
python -I scripts/classic_clothing.py shirt out/shirt.png --base "#1b1b22" --accent "#c81e2c" \
    --pattern pinstripe --front-art logo.png --text "BRAND" --cuffs "#c81e2c"
python -I scripts/classic_clothing.py pants out/pants.png --base "#141418" --accent "#c81e2c" --shoes "#0a0a0a"
python -I scripts/classic_clothing.py tshirt out/tshirt.png --front-art logo.png --text "BRAND"
python -I scripts/classic_clothing.py guide out/guide.png           # labelled region map
python -I scripts/classic_clothing.py overlay official.png out/check.png
```

- **Patterns:** `solid stripes pinstripe checker gradient grunge`.
- **Shirt extras:** `--front-art`/`--back-art` (any PNG, fitted to the torso
  front/back), `--text`, `--cuffs` (sleeve hems).
- **Pants extras:** `--shoes` paints the bottom of each leg; `--waist` sets
  how much of the torso the waistband covers.
- **Shading:** soft per-face shading is on by default, so flat boxes read as
  cloth. `--no-shading` turns it off.
- **`overlay`** draws the script's regions over Roblox's official template
  image (if the user has it). That's a quick way to confirm the layout still
  matches before selling.

For hand-drawn designs, generate the `guide` and give it to the user as a
layer in their paint app. Or take their art and place it with `--front-art`
and `--back-art`.

## Checking in Studio

In a Baseplate, insert a blocky rig (Avatar tab > Character/Rig Builder >
Block). Add `Shirt`, `Pants` and `ShirtGraphic` instances to it, and set
`ShirtTemplate`, `PantsTemplate` and `Graphic` to image asset IDs (the user
can import the PNGs as images through the Asset Manager). Look at it from all
sides: arm-strip mix-ups show as sleeves with the back pattern on the front.
Without Studio, `render_promo.py` (below) shows the same mapping.

## Upload

Creator Hub > Creations > Avatar Items > the **Classics** tab (upload
classic clothing) > choose Shirt / Pants / T-shirt > upload the PNG, name and
describe it, and confirm the fee shown. The user clicks; see
`upload-and-publish.md`.

## Promo for classic clothing

The render avatar can wear the PNGs directly. They're UV-mapped onto its
blocky parts exactly like Roblox does:

```
blender -b --factory-startup --python scripts/render_promo.py -- --type classic \
    --shirt out/shirt.png --pants out/pants.png [--tshirt out/tshirt.png] --theme studio --out out/promo
```

- Default shots: `front`, `back` (square catalog views), `hero`, `pfp`.
- `--theme studio` gives clean catalog pictures (grey avatar, soft light).
  The dark themes give the horror-poster look.
- `--shirt/--pants/--tshirt` also work with any other `--type`, e.g. the
  brand's hat *and* tee on one avatar.
- Finish: `finish.py poster ... --theme studio` (text goes to the top
  automatically) and `finish.py pfp ... --theme studio`.
