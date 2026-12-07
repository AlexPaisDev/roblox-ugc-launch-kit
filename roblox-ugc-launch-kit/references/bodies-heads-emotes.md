# Bodies, heads, emotes, animation packs, makeup (guided)

These are the most technical Marketplace items. The kit doesn't generate
them. Claude guides the user with the specs, uses the Roblox Studio MCP
tools that help, and checks the result. Numbers are from Roblox's docs
(2026-12). These specs change more than any other category, so **fetch the
current page before starting** (`rbx-docs-search`, or `http_get` on the
`.md` docs URL).

## Bodies

- A body is **15 meshes**: Head, UpperTorso, LowerTorso, and for each side
  UpperArm, LowerArm, Hand, UpperLeg, LowerLeg, Foot. It's rigged to the R15
  skeleton, skinned, and has cages so layered clothing fits it.
- **Triangle budgets:**

  | Part | Max triangles |
  |---|---|
  | Head | 4,000 |
  | Torso (upper + lower) | 1,750 |
  | Each limb (arm or leg, 3 parts) | 1,248 |
  | Whole body | 10,742 |

- **Orientation:** follow the docs' export settings (character facing +Z, Y
  up in the exported file).
- **Modesty layers** for human-like bodies must be fully opaque and a
  different colour from the skin tone, and must not be sexually suggestive.
- **No accessories** modelled into the body: hats, hair and so on are sold
  separately.
- **Studio help:** the MCP's `auto_setup_avatar` (Avatar Auto Setup) turns
  one mesh into a rigged, caged, skinned avatar body. It's a strong starting
  point; check the result in the Avatar Setup tool. `generate_avatar` can
  draft a whole character from a prompt. Use either only for the user's own
  original character, never a franchise one.
- **Validate** with the `rbx-ugc-validation` skill and the Avatar Setup
  tool's checks before upload.

## Dynamic heads

- Facial animation through **FACS poses**. Avatar bodies need at least the
  **17 required poses** listed in the docs (eyes closed, looks, jaw and lip
  movement and so on) to support avatar chat.
- Eyes and mouth have geometry requirements: e.g. the mouth landmark
  vertices sit on the second loop from the mouth opening, so landmark
  validation can find them.
- Test animation in Studio's Animation Editor (face capture or the pose
  sliders) before upload.

## Emotes and animation packs

- **Emotes** are short animations (under about 10 seconds) on the standard
  R15 rig, authored as curve animations.
- **Animation packs** replace the avatar's walk, run, jump, idle, fall,
  climb and swim animations as a set.
- **Studio help:** the MCP's `generate_animation` drafts an animation from a
  text prompt on a rig. Refine it in the Animation Editor; generated motion
  usually needs timing and pose cleanup to feel good.
- Keep moves original and appropriate. No real-world dance trademarks or
  celebrity signature moves without permission, and nothing suggestive.
- Check eligibility in Creator Hub before promising the user they can sell
  emotes: upload access for some categories has been staged.

## Makeup

- Face, lip and eye makeup is a texture placed on a **template head**: the
  mesh is named with the `TransferTarget_` prefix, and the textures
  `TransferTexture_Eyes_01`, `TransferTexture_Lips_01` and
  `TransferTexture_Face_01`.
- Marketplace makeup textures are limited to **1K** (1024 px).
- Makeup can be bundled with layered eyebrows/eyelashes. Those can't be sold
  alone.

## Promo for these items

- **Bodies and heads:** Studio screenshots (`screen_capture`) in a dark,
  lit scene; or render an exported FBX with
  `render_promo.py --type layered`, which shows the item on its own.
- **Emotes:** a screen recording from Studio (Play mode) or the MCP's
  `video_capture` works best. Still frames of the peak pose work as posters.
- **Makeup:** close-up head screenshots in Studio under soft light.
