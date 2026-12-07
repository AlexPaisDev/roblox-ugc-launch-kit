# What can be sold: the Roblox UGC catalog

Every Marketplace avatar item falls into one of these families. Find the
user's item here first. Each family has its own build, check and upload path,
and its own reference file.

Fees and limits were checked against Roblox's docs on 2026-12-04. Re-verify
anything money depends on (`policy-and-business.md` says how).

| Family | Types | What gets built | Kit support | Read |
|---|---|---|---|---|
| **Rigid accessories** | Hat, Hair, Face, Neck, Shoulder, Front, Back, Waist | One textured mesh in an `Accessory` | **Full:** Blender generator, bounds per type, fit check, validation, promo | `rigid-accessories.md` |
| **Classic clothing** | T-shirt, Shirt, Pants | PNG images (square T-shirt image; 585×559 Shirt/Pants template) | **Full:** template generator, promo on a blocky avatar | `classic-clothing.md` |
| **Layered clothing** | T-shirt, Shirt, Sweater, Jacket, Pants, Shorts, Dress/Skirt, Shoes; Bodysuits and Full Masks are auto-detected | Skinned mesh + inner/outer cages | **Guided:** workflow, pre-upload checker, product shots | `layered-clothing.md` |
| **Bodies and heads** | Bodies (15 parts), dynamic heads | Rigged, skinned body; head with FACS poses | **Guided:** specs, Studio tools, checks | `bodies-heads-emotes.md` |
| **Emotes and animation packs** | Emotes, animation packs | Animations on the standard R15 rig | **Guided:** specs, Studio `generate_animation` | `bodies-heads-emotes.md` |
| **Makeup** | Face, lips, eyes | Textures on a template head | **Guided:** specs and naming | `bodies-heads-emotes.md` |
| **Avatar backgrounds** | Background | One 2560×1440 image | **Full:** rendered scene, finishing, zone check | `backgrounds.md` |

"Full" means the kit's scripts make the item. "Guided" means Claude walks the
user through it with the right specs and checks, but the asset is made in
their own tools (Blender, Maya, Studio).

## Upload fees (pay once per submission)

| Item | Fee |
|---|---|
| Standard (accessories, clothing, bodies, emotes, ...) | 80 Robux |
| Anything with an emissive mask | 500 Robux |
| Background | 200 Robux |

The upload screen always shows the exact fee before the user confirms: read
it there, especially for classic clothing, whose fee has differed from the
standard one in the past. The fee is not refunded if moderation rejects the
item. Putting the item on sale costs a separate **publishing advance**, which
depends on the item type (see `policy-and-business.md`).

## Picking the family from a vague request

| The user says | Family |
|---|---|
| hat, crown, halo, horns, cap, headphones, glasses, mask (rigid) | Rigid: Hat or Face |
| hair, ponytail, bangs | Rigid: Hair (must be listed as Hair) |
| scarf, chain, necklace, cape collar | Rigid: Neck |
| shoulder pet, pauldron | Rigid: Shoulder |
| wings, backpack, cape, tail, sword on back | Rigid: Back (a tail can also sit on WaistBackAttachment) |
| belt, holster, waist bag | Rigid: Waist |
| badge, chest armour, tie | Rigid: Front |
| shirt, hoodie, pants for **blocky/classic** avatars, "template", "2D clothes" | Classic clothing |
| jacket, hoodie, dress that **wraps and stretches** on any body | Layered clothing |
| T-shirt (logo on the chest) | Classic T-shirt (one image); a layered T-shirt is a 3D garment |
| a whole character, body, head | Bodies and heads |
| dance, emote, walk/run style | Emotes and animation packs |
| makeup, lipstick, eyeliner | Makeup |
| profile backdrop, avatar background | Background |

If it's still unclear, ask one question: "Is it a 3D thing the avatar wears
(rigid), a 2D shirt/pants template, or a 3D garment that stretches to fit
(layered)?"
