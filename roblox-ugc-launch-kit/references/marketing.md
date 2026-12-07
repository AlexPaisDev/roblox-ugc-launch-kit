# Launch kit: promo pictures, profile pictures, social copy

## The look that works

Black blocky (classic, square-bodied) avatars with glowing slanted eyes,
standing under a giant textured moon in fog, lit from behind by the theme
colour. The accessory is the only detailed, lit thing in the frame. It reads
as a movie poster, stops scrolling, and keeps the item as the hero.

Users often ask for "the original Roblox style, not the realistic one, square
bodies". `render_promo.py` builds exactly those bodies:

- 2x2x1 torso;
- 1x2x1 arms and legs;
- a rounded-cylinder head.

Faces are eyes only, with no smile: anything more makes it look like a toy
ad.

Themes:

| Theme | Colour |
|---|---|
| `blood` | red horror (the original) |
| `void` | purple |
| `frost` | cyan |
| `gold` | royal amber |
| `studio` | bright neutral catalog look: grey avatar, soft light, no fog or moon |

Match the theme to the item's colours. Use `studio` when the buyer needs to
see the item clearly (clothing, catalog thumbnails); use the dark themes for
hype. A dark item needs a bright moon
behind it, so it shows as a silhouette.

## Shot list (`render_promo.py --shots ...`)

| Shot | Size | Purpose |
|---|---|---|
| `hero` | 1080x1920 | Full king plus two shadow figures, item against the moon. Lead image. |
| `closeup` | 1080x1920 | Auto-framed on the item (one half of very wide items like wings). Shows detail. |
| `army` | 1080x1920 | Low angle, king off-centre, crowd of glowing eyes in the fog. Hype or "join us" post. |
| `pfp` | 2048 sq | Head plus item centred in the moon disc. Brand profile picture (best at small sizes: the eyes read). |
| `pfp_item` | 2048 sq | The item alone, logo style. Group icon or secondary avatar. |
| `product` | 1080x1920 | The item alone, 9:16. For items that aren't worn by the blocky avatar (layered clothing, bodies). |
| `front`, `back` | 2048 sq | Catalog views of the whole avatar, front and back. Best with `--theme studio`. |
| `background` | 2560x1440 | Avatar background scene: no avatar, moon in the safe area, skyline on the horizon. |

## Shots per item type (`--type`)

`--type` places the item on the matching attachment of the blocky avatar
(the item's origin is its attachment point; use `--anchor bbox` for FBX
files built elsewhere) and picks the default shots:

| `--type` | Default shots | Notes |
|---|---|---|
| `hat`, `hair` | hero, closeup, army, pfp, pfp_item | Hats float by default (`--mode float --gap 0.4`); `--mode sit` rests on the head. |
| `face`, `neck`, `shoulder`, `front`, `waist` | same | `--side left` for the left shoulder; `--attachment WaistBackAttachment` for tails. |
| `back` | same | The avatar turns (`--yaw 160`) so wings or capes face the camera. |
| `classic` | front, back, hero, pfp | Needs `--shirt/--pants/--tshirt` PNGs; they're mapped onto the body like Roblox does. |
| `layered` | product, pfp_item | Cages are dropped automatically. Add Studio screenshots of it worn. |
| `background` | background | Finish with `finish.py background`. |

`--shirt/--pants/--tshirt` work with any type, so one render can show a
brand's hat and tee together. `--offset X,Y,Z` nudges the item; `--scale`
is 1.6 for ProportionsNormal items on blocky bodies, 1.0 for Classic-fit
ones.

## Workflow

1. **Look-dev.** Run with `--preview` (half resolution, 48 samples; seconds
   on a GPU). Put the shots side by side in one contact sheet and look at it
   before any full render.
2. **Common fixes:**

   | Problem | Fix |
   |---|---|
   | Everything glows / looks flat | Lower the fog density or the back-spot power. Horror is mostly black. |
   | Item too small or clipped | The close-up and PFPs auto-frame from the item's bounds. Adjust the factors in `shoot()` calls. |
   | Eyes turn white | The theme's eye strength is too high (two channels clipping). |
   | Item lost against the moon | Lower `--glow`, or check the item is dark enough to silhouette. |

3. **Final render** (no `--preview`, 256 samples).
4. **Finish:**
   - `finish.py poster <shot>.png out.png --title "..." --subtitle "..." [--kicker "OUT NOW"] [--theme studio]`
     (text goes at the bottom on dark themes and at the top on `studio`;
     override with `--text-pos top|bottom`)
   - `finish.py pfp pfp.png out_dir brand_pfp [--theme studio]`
   - `finish.py background background.png background.jpg --theme void --zones zones.png`
5. **Check the profile picture small.** Look at `<name>_circle.png` at 110 px
   and 64 px. If the subject isn't recognisable at 64 px, crop tighter or use
   the head shot. Glowing eyes survive downscaling; thin spikes don't.

The PFP bloom must stay restrained. A strong bloom spills over the item and
turns it into a red smear; a crisp dark item against a bright disc is the
strongest icon.

## Poster text

- **Title:** the item's "character name", not its product name. Use 2 to 3
  words ("The Dark King", "Shard Halo").
- **Subtitle:** a short ominous line ("HE WEARS THE CROWN", "THE VOID
  REMEMBERS").
- **Kicker** (optional, top): "OUT NOW", "COMING SOON", or a date.
- Avoid religious terms for crowns and halos when the item might read as
  sacred iconography. Avoid franchise names and Roblox logos. Use no fake
  "official" badges.

## Social copy templates

Keep each post under 280 characters (X). Use 3 to 4 hashtags at most. Lead
the post with the hero or PFP image.

**Launch**

```
The <Character> has risen. <emoji><emoji>

<Item Name> — <one-line hook: what it does / looks like>. Built for blocky and every other avatar style.

Out now on the Roblox Marketplace.

#Roblox #RobloxUGC #UGC #RobloxAvatar
```

**Teaser** (before it's on sale)

```
Something is rising under the <moon colour> moon. <emoji>

The <Item Name> is coming to the Roblox Marketplace.

Who's wearing it first? <emoji>

#Roblox #RobloxUGC #UGC #ComingSoon
```

**Short**

```
<one-word command, lowercase>. <emoji>

<Item Name> — now on the Roblox Marketplace.

#Roblox #RobloxUGC #UGC
```

Posting tips to pass on:

- Put the item link in the **first reply**, not the post: link posts get
  less reach on X.
- Attach 2 to 4 images, strongest first.
- End with a question. Then answer the first replies quickly.
- On TikTok, post the posters as a photo carousel (hero, close-up, army) or
  a slow zoom. Put the text hook on the first image.

## Brand kit checklist (for "make my brand accounts")

- [ ] PFP: `pfp` for X and TikTok, `pfp_item` for the Roblox group icon.
- [ ] Banner: render `hero` or `army`, then crop to 1500x500 for X or
      1920x1080 for YouTube. Keep the subject centred, because profile UI
      covers the edges.
- [ ] Bio line: "<Brand> — dark UGC for Roblox avatars. New drops under the
      moon. 🔗 <group link>"
- [ ] Use the same theme colour on every platform.
