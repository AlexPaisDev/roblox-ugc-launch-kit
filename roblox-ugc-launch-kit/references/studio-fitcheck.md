# Studio fit check and validation

This covers 3D items: rigid accessories, layered clothing and bodies.
Classic clothing has its own short check at the end. Backgrounds need no
Studio step (`backgrounds.md`).

Use a **new Baseplate place** for fit checks, never the user's game: a fit
check adds rigs, test accessories and lighting changes. Only one agent
should drive Studio at a time. If the user may be working in it, ask before
changing anything. Never publish, and only save when asked.

The Roblox Studio MCP tools used here:

| Tool | Use |
|---|---|
| `list_roblox_studios` | Find the `studio_id` and confirm which place is open |
| `execute_luau` | Run code in the Edit datamodel |
| `screen_capture` | Screenshots, with optional camera position and look-at |
| `get_roblox_skill` | Load `rbx-ugc-validation` and `rbx-docs-search` |

Studio UI steps (Import 3D, Accessory Fitting Tool) may need computer use.
Ask the user for access, or have them click while you direct.

## 1. Import

1. Avatar/Home tab, then **Import 3D**, then the FBX.
2. Check the scale (1 BU = 1 stud) and that textures came through.
3. Name the import carefully. Pressing Tab in the name field can leave a
   literal `\t` in the model name. Click elsewhere instead, or rename it by
   script afterwards.
4. If the Import button seems to do nothing, click it once more. The first
   click sometimes doesn't register.

## 2. Measure the target heads

Build test rigs, then read the head bounding boxes:

```lua
local hd = Instance.new("HumanoidDescription")
local rig = game.Players:CreateHumanoidModelFromDescription(hd, Enum.HumanoidRigType.R15)
rig.Parent = workspace
local head = rig:FindFirstChild("Head")
local cf, size = head.CFrame, head.Size  -- MeshPart size = visual bounds
print(size, cf.Position.Y + size.Y / 2)  -- width/height/depth and head-top height
```

Don't trust raycasts: they hit the head's box collision, not the visible
mesh. `CollisionFidelity` can't be set from scripts, and `EditableMesh` may
lack permission. Use bounding boxes.

Test the rigs the audience uses. The Accessory Fitting Tool (AFT) offers
these: Realistic Normal, Slender, Classic. Also test blocky R6/R15, Rthro,
Mannequin and a skinned-head avatar. The R6 and R15 Block bodies come from
the Rig Builder or a HumanoidDescription.

## 3. Accessory Fitting Tool

1. Avatar tab, then **Accessory Fitting Tool**, then select the imported
   MeshPart.
2. Set the type to the item's type (table below), check it on each body
   preset, and adjust position and scale.
3. Click the button that generates the accessory (the label differs between
   Studio versions). It creates an `Accessory` with a `Handle` and an
   attachment.
4. **AFT leaves `AccessoryType = Unknown`.** Set it before upload:

   ```lua
   local acc = workspace:FindFirstChild("MyItem", true)
   acc.AccessoryType = Enum.AccessoryType.Hat -- or the type from the table
   ```

| Item | `Enum.AccessoryType` | Attachment the AFT uses |
|---|---|---|
| Hat | `Hat` | HatAttachment |
| Hair | `Hair` | HairAttachment |
| Face (glasses, masks) | `Face` | FaceFrontAttachment / FaceCenterAttachment |
| Neck | `Neck` | NeckAttachment |
| Shoulder | `Shoulder` | NeckAttachment, Right/LeftCollarAttachment or Right/LeftShoulderAttachment |
| Front | `Front` | BodyFrontAttachment |
| Back (wings, capes, backpacks) | `Back` | BodyBackAttachment |
| Waist (belts, tails) | `Waist` | WaistFront/Center/BackAttachment |
| Layered tops | `TShirt`, `Shirt`, `Sweater`, `Jacket` | BodyFrontAttachment |
| Layered bottoms | `Pants`, `Shorts`, `DressSkirt` | WaistCenterAttachment |
| Layered shoes | `LeftShoe`, `RightShoe` | the foot attachments |

If an enum name doesn't exist in the user's Studio, list them with
`Enum.AccessoryType:GetEnumItems()` rather than guessing.

### Floating offset (halo designs)

Move the Handle's HatAttachment instead of the mesh. Lowering
`HatAttachment.Position.Y` in Handle space raises the item. For one crown
0.58 studs tall, -0.538 gave a 0.25 stud gap on a Normal head. Compute the
value for each item by measuring the head top and the item's bounding-box
bottom, then re-measure on each body (table in `rigid-accessories.md`).
Keep the attachment itself on the head surface: Marketplace policy requires
it, even for floating designs.

## 4. Validate

```lua
local AvatarCreationService = game:GetService("AvatarCreationService")
local acc = workspace:FindFirstChild("MyItem", true)
local ok, result = pcall(function()
    return AvatarCreationService:ValidateUGCAccessoryAsync(nil, acc, acc.AccessoryType)
end)
print(ok, result)
```

`PASSED` is what you want. Also load the `rbx-ugc-validation` Roblox skill:
it runs the current checks, which change over time. Fix failures in the
generator, not by hand, so the next build stays valid.

## Layered clothing in Studio

1. Import the FBX with the render mesh, both cages and the armature (run
   `layered_check.py` first).
2. In the AFT pick the layered type (Jacket, Pants, ...). The tool builds a
   `WrapLayer` from the cages. Use its cage editing to fix pinching or
   clipping, moving vertices only.
3. Preview on several bodies **and with other layers**: put a shirt under a
   jacket and a jacket over a hoodie. Problems show up between layers, not on
   a bare body.
4. Validate with the `rbx-ugc-validation` skill. Fix in Blender and
   re-import, so the source file stays the truth.

## Bodies and heads in Studio

Use the Avatar Setup tool (or the MCP's `auto_setup_avatar`) and its
built-in checks, test the FACS poses in the Animation Editor, then run the
`rbx-ugc-validation` skill. Specs: `bodies-heads-emotes.md`.

## 5. Screenshots

Use `screen_capture` with `camera_position` and `look_at_position` for front,
side and top views, and for the halo on each body type. Save them next to the
item (`out/fitcheck/`) and show the user.

## Classic clothing check

Insert a blocky rig (Avatar tab > Rig Builder > Block), add `Shirt`, `Pants`
and `ShirtGraphic`, and set their template IDs. Look from the front, back and
both sides: swapped arm strips are the usual mistake. Without Studio,
`render_promo.py --type classic --shirt ... --pants ... --shots front,back`
shows the same mapping.

## Studio gotchas (all hit in real sessions)

- **The viewport goes blank** in `screen_capture`: only the view cube draws.
  This happens when another Studio window (Start Page, a second place) is in
  front or the place window is minimized, and focus tricks may not bring it
  back. Don't fight the user's desktop. Render promo shots in Blender with
  `render_promo.py`, which looks better anyway.
- **Joints are read-only in edit mode.** On generated rigs (AnimationConstraint
  joints), `Motor6D.C0` is read-only, and changing joints doesn't move parts in
  Edit mode. Pose with CFrames on anchored copies, or don't pose.
- **Some Lighting properties are unreadable.** `Lighting.Technology` throws a
  capability error. Statements earlier in the same script still applied, so
  check state before re-running.
- **The place reopens with a new `studio_id`.** Call `list_roblox_studios`
  again.
- **Keep lighting changes reversible.** Before restyling a place's Lighting
  for photos, store the originals as attributes, for example
  `folder:SetAttribute("orig_ClockTime", Lighting.ClockTime)`. Offer to
  restore them afterwards.
- **`generate_avatar` is unreliable.** It can return INTERNAL_ERROR or time
  out, yet still produce a model later. Check the workspace before retrying.
