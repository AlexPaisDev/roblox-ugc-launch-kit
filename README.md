# Roblox UGC Launch Kit

**A free [Claude](https://claude.com) skill that takes any Roblox UGC item
from idea to launch:** build it, check it, upload it, and market it.

![Promo posters made with the kit](docs/images/posters.jpg)

Tell Claude what you want to make. With this skill it follows a tested
workflow for every Marketplace category:

| Category | What you get |
|---|---|
| **Rigid accessories:** hats, crowns, halos, hair, face items, necklaces, shoulder items, wings, backpacks, belts, tails | A Blender-built item (low-poly, clean UVs, baked 2048 textures) that fits the right Roblox size box for its type, a Studio fit check and validation, promo renders |
| **Classic clothing:** T-shirts, Shirts, Pants | Generated 585x559 templates and T-shirt images, rendered on a blocky avatar |
| **Layered clothing** | The cage and skinning workflow, plus a checker that catches broken files before you pay the upload fee |
| **Bodies, heads, emotes, makeup** | Guided specs and checks, plus Roblox Studio's AI tools |
| **Avatar backgrounds** | A rendered 2560x1440 scene, finished to Roblox's specs, with a template-zone check |
| **Selling** | Fees, publishing advance, revenue share and Marketplace policy in plain words, upload guides, search-friendly titles and descriptions |
| **Launch marketing** | 9:16 posters in horror-trailer or clean studio looks, brand profile pictures, X/TikTok post copy |

## Gallery

Everything below was made by the kit's scripts from its own examples.

**Catalog shots of a generated classic outfit** (`classic_clothing.py` +
`render_promo.py --type classic --theme studio`):

![Classic shirt and pants, front and back](docs/images/classic.jpg)

**Profile pictures and item shots** (`--shots pfp,pfp_item`, circle preview from `finish.py pfp`):

![Profile pictures](docs/images/pfps.jpg)

**An avatar background**, upload-ready at 2560x1440 (`--type background` +
`finish.py background`), and its zone check:

![Avatar background and zone check](docs/images/background.jpg)

**The build step:** the example hat straight out of the Blender pipeline:

![Example item build](docs/images/build.jpg)

## Install

**Claude Code** (recommended: it can run Blender and Python for you):

```
git clone https://github.com/AlexPaisDev/roblox-ugc-launch-kit
cp -r roblox-ugc-launch-kit/roblox-ugc-launch-kit ~/.claude/skills/
```

On Windows, copy the inner `roblox-ugc-launch-kit` folder to
`%USERPROFILE%\.claude\skills\`. Start a new session and talk about your
Roblox item; the skill loads by itself.

**Claude apps (claude.ai / desktop):** download `roblox-ugc-launch-kit.skill`
from the [latest release](https://github.com/AlexPaisDev/roblox-ugc-launch-kit/releases/latest)
and upload it in your Skills settings. The Blender steps need an environment
that can run Blender, such as Claude Code.

## Requirements

- [Blender](https://www.blender.org) 4.2 or newer (an NVIDIA GPU makes renders take seconds)
- Python 3 with Pillow (`pip install pillow`)
- Roblox Studio; optionally the Roblox Studio MCP server connected to Claude for hands-free fit checks
- An eligible Roblox account and Robux for the fees you choose to pay

## Try it

- "Make me floating wings with glowing ember tips as a Back accessory."
- "Design a black pinstripe shirt and pants with my logo for blocky avatars."
- "Check my layered jacket FBX before I upload it."
- "Make a purple moonrise avatar background."
- "Make horror-movie TikTok posters and a profile picture for my item launch."
- "What will it cost to put this on sale, and how does the advance come back?"

Full details of what's inside: [the skill's README](roblox-ugc-launch-kit/README.md).

## Good to know

- Roblox changes limits and fees often. The skill makes Claude re-check the
  current Roblox docs before relying on any number.
- Claude guides you through uploading and putting items on sale, but you
  click every button that spends Robux.
- Make original designs. Items copying franchises or other creators get
  removed, and fees aren't refunded.

## License

- Scripts (`roblox-ugc-launch-kit/scripts/`): [GPL-3.0-or-later](LICENSE).
- Documentation (`SKILL.md`, `references/`, READMEs): [CC BY 4.0](LICENSE-docs).
- What you make with the kit is yours.

Not affiliated with, endorsed by, or sponsored by Roblox Corporation or
Anthropic. "Roblox" and "Claude" are trademarks of their respective owners.
