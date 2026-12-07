# Roblox UGC Launch Kit: a Claude skill

**Turn an idea into a launched Roblox Marketplace item with Claude.** It
builds the item, checks it, guides the upload, and makes the launch
marketing, for every UGC category.

Free and open source, by [AlexPaisDev](https://github.com/AlexPaisDev). Not
affiliated with or endorsed by Roblox Corporation or Anthropic.

## What it covers

| Category | What Claude does with this kit |
|---|---|
| **Rigid accessories:** hats, crowns, halos, hair, face items, necklaces, shoulder pets, wings, backpacks, capes, belts, tails | Builds the item procedurally in Blender (low-poly, clean UVs, baked 2048 textures, inside the right Roblox size box for its type), fit-checks and validates it in Studio, renders promo shots on a blocky avatar |
| **Classic clothing:** T-shirts, Shirts, Pants | Generates the 585x559 templates and T-shirt images (patterns, logos, text, cuffs, shoes), renders the outfit on a blocky avatar |
| **Layered clothing:** jackets, hoodies, dresses, shoes | Guides the cage and skinning workflow, checks your FBX before you pay the upload fee, renders product shots |
| **Bodies, dynamic heads, emotes, animation packs, makeup** | Guided specs and checks, plus Roblox Studio's AI tools where they help |
| **Avatar backgrounds** | Renders a 2560x1440 scene, finishes it to Roblox's exact specs, checks the template zones |
| **Selling** | Fees, publishing advance, revenue share and Marketplace policy explained plainly; upload guides; search-friendly titles and descriptions |
| **Launch marketing** | Cinematic 9:16 posters (horror-trailer themes or a clean studio look), brand profile pictures with circle previews, X/TikTok post copy |

Ask Claude things like:

- "Make me floating wings with glowing ember tips as a Back accessory."
- "Design a black pinstripe shirt and pants with my logo for blocky avatars."
- "Check my layered jacket FBX before I upload it."
- "Make a purple moonrise avatar background."
- "Make horror-movie TikTok posters and a PFP for my item launch."
- "What will it cost to put this on sale, and how does the advance come back?"

## Requirements

- **Claude Code** (desktop app or CLI) is recommended, because it can run
  Blender and Python for you.
- **Blender 4.2 or newer** (free, blender.org). An NVIDIA GPU makes renders
  take seconds; CPU works, just slower.
- **Python 3** with Pillow (`pip install pillow`).
- **Roblox Studio.** For hands-free fit checks, also connect the Roblox
  Studio MCP server to Claude.
- An eligible Roblox account (ID-verified; publishing also needs 2-step
  verification and Roblox Plus or Premium) and Robux for the fees you choose
  to pay.

## Install

**Claude Code:** copy the `roblox-ugc-launch-kit` folder into
`~/.claude/skills/`, which makes it available in every project. Use
`<your-project>/.claude/skills/` instead for a single project. Start a new
session, and the skill loads when you talk about Roblox UGC.

**Claude apps (claude.ai / desktop):** upload `roblox-ugc-launch-kit.skill`
(from the GitHub release) in your Skills settings. The Blender steps need an
environment that can run Blender, such as Claude Code.

## What's inside

```
roblox-ugc-launch-kit/
├── SKILL.md                       the workflow Claude follows (routes to the right category)
├── references/
│   ├── catalog.md                 every category, what's built, kit support, how to pick
│   ├── policy-and-business.md     eligibility, fees, advance, revenue share, Marketplace policy
│   ├── rigid-accessories.md       size boxes and attachments for every type, design tips
│   ├── blender-pipeline.md        generator rules, UV seam strategy, texture quality loop
│   ├── classic-clothing.md        template layout, generator, Studio check, upload
│   ├── layered-clothing.md        cages, skinning, checker, Studio steps
│   ├── bodies-heads-emotes.md     bodies, dynamic heads, emotes, animation packs, makeup
│   ├── backgrounds.md             specs, template zones, render + finish
│   ├── studio-fitcheck.md         Studio steps, Luau snippets, validation, Studio gotchas
│   ├── upload-and-publish.md      pre-flight, upload paths, titles and descriptions
│   └── marketing.md               shots per type, poster and PFP rules, post templates
└── scripts/
    ├── ugc_pipeline.py            Blender pipeline: seams → UV pack → checks → bakes → FBX
    ├── example_accessory.py       example Hat ("Shard Halo")
    ├── example_wings.py           example Back item ("Ember Wings")
    ├── classic_clothing.py        Shirt/Pants templates and T-shirts (Pillow)
    ├── layered_check.py           pre-upload checker for layered clothing (Blender)
    ├── render_promo.py            blocky-avatar scene: every item type, 5 themes, 8 shots
    └── finish.py                  posters, PFPs and upload-ready backgrounds (Pillow)
```

## Notes

- Roblox changes its limits and fees often. The skill tells Claude to
  re-check the current Roblox docs before relying on any number.
- Claude guides you through uploading and putting items on sale, but you
  click the buttons that spend Robux.
- Make original designs. Items copying franchises or other creators get
  removed, and the fees aren't refunded.

## License

Scripts: GPL-3.0-or-later. Documentation: CC BY 4.0. What you make with the
kit is yours. See `LICENSE.md`.
