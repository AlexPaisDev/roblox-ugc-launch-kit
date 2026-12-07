# Upload and publish (the user clicks, Claude guides)

The user does every step that spends Robux, accepts terms or publishes.
Claude writes the guide, the title and the description, and checks the item
first. Menu names move between Studio and Creator Hub versions. If a label
below doesn't match what the user sees, look it up (`rbx-docs-search`)
rather than guessing.

## Pre-flight checklist (Claude verifies)

All items:

- [ ] The design is original, nothing in it breaks Marketplace policy, and
      it's in the right category (`policy-and-business.md`).
- [ ] The user knows the upload fee, the publishing advance and the
      eligibility requirements (`policy-and-business.md`, re-verified), and
      who owns the item: personal account or group/community.

Per family:

| Family | Check |
|---|---|
| Rigid accessory | Validation `PASSED`; `AccessoryType` set (AFT leaves it Unknown); fit-check screenshots on every target body; emissive map re-applied if the glow matters (and the user accepts the 500 Robux fee) |
| Layered clothing | `layered_check.py` has no FAIL; AFT preview on several bodies and over/under other layers; validation passed |
| Classic clothing | 585 x 559 PNG (Shirt/Pants) or a square PNG (T-shirt); transparent outside the regions; checked on a blocky rig or with `render_promo.py --type classic` |
| Background | Exactly 2560 x 1440, RGB, no alpha, under 20 MB; zones checked; today's upload not used yet (1 per day) |
| Body / head / emote / makeup | The current docs' checklist for that type, and the Avatar Setup or validation checks passed |

## Upload paths

### 3D items: rigid accessories, layered clothing, bodies (from Studio)

1. In Studio, select the **Accessory** (not the bare MeshPart), or the body
   model.
2. Right-click it, then choose the save/upload option (**Save to Roblox** or
   **Upload to Roblox**), or use the upload button at the end of the
   Accessory Fitting Tool or Avatar Setup.
3. **Creator:** pick the group/community if they're building a brand.
4. **Name and description:** paste the ones Claude wrote (templates below).
5. Review the fee shown, then **Submit**. The fee is charged now, even if
   moderation rejects the item.

### Classic clothing (from Creator Hub)

1. Creator Hub > Creations > **Avatar Items** > the **Classics** tab (switch
   to the group first if needed).
2. Pick the asset type (**T-Shirt**, **Shirt** or **Pants**) and choose the
   PNG.
3. Name and description, review the fee shown, then upload.

### Backgrounds (from Creator Hub)

1. Creator Hub > Creations > Avatar Items > upload a **Background**.
2. Choose the 2560 x 1440 JPG/PNG, name and description, review the
   200 Robux fee, then upload. Only one background per day.

### Emotes, animation packs, makeup

Follow the current docs page for the type: upload access and the steps for
these categories change more often than the others. Check that the user's
account can upload them before promising anything.

## After moderation: put it on sale

1. Moderation usually takes minutes to hours. Check the status in Creator
   Hub > Creations > Avatar Items (the group's section for group items).
2. Open the item's configure/sales page, set the price inside the type's
   price range, and turn **On Sale** on. The one-time **publishing
   advance** is charged at this point. Read the advance and the price range
   from that page or the pricing calculator, not from memory.
3. Pricing above the floor raises the creator's revenue share (the table is
   in `policy-and-business.md`). Lay it out; the user decides the price.

If the user asks "do I have to pay that?", explain the mechanics plainly:
the upload fee pays for moderation; the advance is paid once per item to
list it and comes back through sales rebates; a collection of 5 items means
5 advances. Give the numbers and let them decide. Never push them to spend.

## Title templates

Lead with what it looks like, then the vibe. Roblox search matches words in
the title, so plain words beat clever ones; 3 to 6 words is enough. No other
brands, franchises, real people, or "Roblox".

| Family | Pattern | Examples |
|---|---|---|
| Hat / Face / Neck / Front | `<Vibe> <Key feature> <Item noun>` | "Dark King Floating Spiked Crown", "Void Shard Halo" |
| Hair | `<Colour> <Style> Hair` | "Black Messy Wolf Cut Hair" |
| Back / Shoulder / Waist | `<Vibe> <Item noun>` (+ "Wings", "Backpack", "Tail") | "Ember Glow Feather Wings" |
| Classic clothing | `<Vibe> <Garment> <Detail>`; say "Shirt" or "Pants" | "Black Pinstripe Shard Logo Shirt" |
| Layered clothing | `<Vibe> <Garment>`, the real garment type | "Oversized Cropped Puffer Jacket" |
| Background | `<Place/Mood> Background` | "Purple Moonrise Ruins Background" |
| Emote | `<Name> Emote` or `<Action> Emote` | "Shadow Bow Emote" |

## Description template (for search and for the buyer)

```
<One vivid sentence: what it is and how it feels.>

✦ <Feature 1: e.g. floats above your head like a halo>
✦ <Feature 2: e.g. hand-made glowing red details>
✦ <Feature 3: e.g. fits blocky, classic and realistic avatars>

Part of the <Brand> <Collection> collection.
Tags: <6-10 natural search words: crown, halo, dark, king, spiked, gothic, horror>
```

- Write tags as words people actually type. Don't spam repeats.
- Stay honest. Don't promise "neon glow" if it only shows in some lighting.
  Don't say "limited" or "only N made" unless it's a real Limited.
- Classic clothing: say which avatar style it's made for ("made for blocky
  avatars"). Layered: say it fits every body type and layers with others.

## After launch

- Put the item link in the brand accounts' bios and in the first reply under
  each post.
- Watch moderation messages. A rejected item can often be resubmitted after
  a fix, but the upload fee is charged again.
