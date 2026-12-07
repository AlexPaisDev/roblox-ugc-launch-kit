# Avatar backgrounds

A background is one image shown behind the avatar. In the avatar editor
it's wrapped on a curved backdrop (a cyclorama) and seen from a moving
camera; on the web profile it's shown flat, behind the avatar thumbnail.

## Requirements (Roblox docs, 2026-12; re-verify)

| Rule | Value |
|---|---|
| Size | Exactly **2560 x 1440** |
| Colour | sRGB, **no alpha channel** |
| File | .jpg, .png, .tga or .bmp, up to 20 MB |
| Upload fee | 200 Robux |
| Rate limit | 1 background upload per day |
| Content | Community Standards and Marketplace policy, like every item |

## Template zones

| Zone | Where | Rule |
|---|---|---|
| Transparent edge | The border | Roblox fades it into the UI. Keep it free of important detail, and **don't add your own fade**. |
| Safe area | Centre, including the horizon | Important content goes here. It stays visible at every camera position. |
| Distortion area | Foreground floor and the outer regions | The curve foreshortens it. Use ground textures and gradients, not detailed subjects. |
| Avatar location | Lower centre | The avatar stands here. Keep the floor under it clear. |
| Horizon line | Between floor and far background | Tall things (trees, buildings) go above it, in the far background. |

## Making one

1. **Render the scene** (no avatar, no item):

   ```
   blender -b --factory-startup --python scripts/render_promo.py -- --type background --theme void --out out/bg --preview
   ```

   It frames the horizon about 58% down, the moon in the upper safe area
   (the avatar will stand in front of its lower half, like a halo), and a
   blocky skyline on the horizon kept low in the middle. The floor is soft,
   reflective ground with no detail. Themes: `blood void frost gold`
   (`studio` gives a plain grey backdrop). `--bg-army` adds the crowd of
   silhouettes in the distance. Do a `--preview` first, then the final
   without it.
2. **Finish for upload:**

   ```
   python -I scripts/finish.py background out/bg/background.png out/bg/background.jpg --theme void --zones out/bg/zones.png
   ```

   This forces exactly 2560 x 1440 RGB, grades it, adds light grain, saves
   it as JPG (well under 20 MB) and writes a zones preview.
3. **Check `zones.png`** with the user. The overlay is approximate: if they
   have Roblox's official template image, compare against it. Make sure
   nothing important is in the edge band or right under the avatar.
4. **Upload** (the user clicks): Creator Hub > Avatar Items > upload a
   Background, confirm the 200 Robux fee. Mind the one-per-day limit when
   planning a collection launch.

## Ideas that work

- One strong light source (moon, sun, portal) in the safe area, behind where
  the avatar's head will be.
- A dark or simple floor with a soft gradient: the avatar must stand out.
- A brand series: the same scene in each theme colour, sold as a collection
  (one upload per day).
