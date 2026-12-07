# Selling on the Marketplace: requirements, money, policy

Checked against Roblox's Creator Hub docs updated 2026-12-04. Roblox changes
these often. **Before the user spends anything, re-verify the numbers they
depend on:**

- With the Roblox Studio MCP: load the `rbx-docs-search` skill, or call
  `http_get` on a docs page with `.md` added, e.g.
  `https://create.roblox.com/docs/marketplace/marketplace-fees-and-commissions.md`.
- Without it: open
  https://create.roblox.com/docs/marketplace/marketplace-fees-and-commissions
  and https://create.roblox.com/docs/marketplace/marketplace-policy.
- The live publishing advances and price ranges are only on the pricing
  calculator: https://create.roblox.com/dashboard/creations/pricing (the user
  may need to be signed in).

If a live source disagrees with this file, trust the live source and tell the
user what changed.

## How Claude handles money

Present the numbers as facts and let the user decide. Claude isn't a
financial advisor: don't say whether an item "will make money" or whether
to spend. **The user performs every step that spends Robux**: upload,
publishing, Limited listings. Claude writes the guide, checks the item and
explains the costs.

## Who can upload and sell

| Step | Requirement |
|---|---|
| Upload an avatar item | Government ID verification on the account, or a linked parental account that is ID-verified |
| Publish (put on sale) | ID verification, 2-step verification, and a Roblox Plus or Premium 1000/2200 subscription |

Items can be created under the user's account or under a **group
(community)**. A group builds a brand, collects earnings in group funds and
lets a team manage items.

## Costs

| Cost | Amount | When |
|---|---|---|
| Upload fee | 80 Robux standard; 500 with an emissive mask; 200 for a background | At upload, per submission. Not refunded if moderation rejects the item. |
| Publishing advance | Depends on the item type, Limited or not, and emissive use (the calculator listed 10 to 2,500 Robux) | Once, when the item is first put on sale. Not charged again when an item goes off sale and back on. |
| Per-unit fee | Market-based, per unit | Only for **free** Limiteds, instead of the advance. Roblox keeps all of it. |

### How the publishing advance comes back

The advance is refundable through **rebates**. After each sale, Roblox's
platform share pays the creator a rebate until the whole advance is repaid;
then the platform keeps its share again. In Roblox's example (1,000 Robux
advance, item sold in a game at 400): the creator gets 120 Robux commission
plus 120 Robux rebate per sale, so the advance is fully back after the 9th
sale. Rebates are tracked under **My Transactions > Publishing Advance
Rebates**, and they are paid without the 30-day escrow that holds
commissions.

## What the creator earns

| Sale | Creator | Others |
|---|---|---|
| Marketplace purchase | 30% | Roblox the rest |
| In-game purchase | 30% | Game owner 40%, Roblox the rest |

**Progressive revenue share:** pricing above the item type's price floor
raises the creator's total share:

| Price ÷ price floor | Creator share |
|---|---|
| 1× | 30% |
| 1.3× | 37% |
| 1.5× | 41% |
| 2× | 50% |
| 2.5× | 57% |
| 3× | 62% |
| 3.5× | 65% |
| 4× | 67% |
| 5× | 69% |
| 6× and above | 70% |

- Commissions are held in escrow for about 30 days before they are paid out.
- Each item type has a **price range**. Limiteds can be priced at 0 or at
  least the Limited price floor. Read the current ranges on the pricing
  calculator, not from memory.
- **Limiteds:** if the creator enables reselling, Plus/Premium members can
  resell, and the original creator earns 10% of each resale. Bought Limiteds
  can have a holding period of up to 30 days before resale.

## Marketplace policy: what gets items removed

Moderation rejects or removes items, and **upload fees are not refunded**.
Check every design against these before upload:

- **Originality and IP.** Only the user's own designs, or IP they have
  written permission to use. No franchise characters, logos, brands, real
  people or copies of another creator's item. If a brief is "make it look
  like <famous thing>", steer toward an original take and explain why.
- **No Roblox branding**: no Roblox logos, "official" badges or anything that
  looks like a Roblox-made item.
- **Content rules** (Community Standards apply to every asset): nothing
  political, religious, sexual, gory, drug-related or hateful, and no
  real-world violent symbols. Horror styling (dark colours, glowing eyes) is
  fine; gore is not. Crowns and halos are fine, but avoid sacred religious
  iconography.
- **No obscuring other players.** Oversized items that block other avatars
  or the camera get removed, even if they fit the bounds.
- **No excessive text** on items, and no text that advertises, links, or
  asks for anything.
- **Correct category.** Miscategorised items are removed:
  - Hair goes in the Hair category.
  - Non-hair items that sit mostly above the neck go in Hat or Face.
  - Layered tops and bottoms must use the right Top/Bottom type.
- **Attachment rule.** The accessory's attachment point must sit on the
  visible surface of the head mesh. Floating designs are allowed: Roblox's
  Hat category explicitly covers items "floating near the top region of the
  avatar's head". Hover the *mesh*, keep the attachment on the head.
- **Honest listings.** Don't claim "limited" or "rare" unless it's a real
  Limited, and don't promise glow that only shows in some lighting.

Full text: https://create.roblox.com/docs/marketplace/marketplace-policy
