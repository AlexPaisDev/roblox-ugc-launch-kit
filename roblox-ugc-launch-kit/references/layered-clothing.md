# Layered clothing (guided)

Layered clothing is a 3D garment that stretches over any body shape and
stacks with other layers: jackets over shirts, skirts over pants. It's
harder than a rigid accessory because it needs **cages** and **skinning**,
so the kit guides it rather than generating it. The user (or their artist)
models the garment; Claude supplies the specs, checks the file, walks the
Studio steps and makes the product shots.

Checked against Roblox's "Layered accessory specifications" (2026-12).
Re-verify before relying on a number.

## Types

T-Shirt, Shirt, Sweater, Jacket, Pants, Shorts, Dress/Skirt, Shoes.
**Bodysuits** (one piece covering upper and lower body) and **Full Masks**
(enclosing the whole head) are detected automatically. Tops attach to
`BodyFrontAttachment`, bottoms to `WaistCenterAttachment`. Choose the type
honestly: a jacket uploaded as a T-shirt is a miscategorisation and can be
removed.

## Requirements

| Rule | Value |
|---|---|
| Size | Clothing fits in an 8 x 8 x 8 stud box |
| Triangles | 4,000 or fewer on the render mesh |
| Textures | Up to 2048 x 2048 (albedo, normal, roughness, metalness) |
| Meshes | One render mesh, plus `<Mesh>_InnerCage` and `<Mesh>_OuterCage` |
| Cages | Start from Roblox's cage templates. Move cage vertices; **never delete cage vertices or change cage UVs**: Roblox matches the cages by them. |
| Skinning | Skinned to the R15 skeleton, at most 4 bone influences per vertex, or rely on Roblox's automatic skinning transfer |
| Transforms | Applied (rotation 0, scale 1) before export |
| Eyebrows / eyelashes | Layered eyebrows and eyelashes (1.5 x 0.5 x 0.5 studs) can only be sold bundled with a body or makeup, not alone |

## Workflow

1. **Get the official templates.** Roblox's Creator Hub docs link the
   mannequin and cage template files (search "layered clothing cage
   templates"). Ask the user before downloading anything, and keep the files
   in the item folder.
2. **Model the garment** over the mannequin in Blender, low-poly, under
   4,000 triangles, with a little thickness (layers stack outward).
3. **Fit the cages.**
   - The **inner cage** describes the body the garment was made for: keep
     it close to the template's body.
   - The **outer cage** wraps the garment's outside: push its vertices out
     until they just enclose the garment. The next layer worn on top
     deforms to this cage, so a lumpy outer cage makes everything above it
     lumpy.
   - Name them exactly `<Mesh>_InnerCage` and `<Mesh>_OuterCage`.
4. **Skin** the garment to the R15 armature (copy weights from the
   mannequin with a Data Transfer modifier, then limit to 4 influences and
   normalise), or skip it and enable automatic skinning transfer in Studio.
5. **Export FBX** with the render mesh, both cages and the armature.
6. **Check before Studio:**

   ```
   blender -b --factory-startup --python scripts/layered_check.py -- item.fbx --type jacket
   ```

   It prints `LAYERED OK/WARN/FAIL` lines and a final result. It checks:
   - the naming;
   - that both cages have the same vertex count and have UVs;
   - triangles and size;
   - the armature, influences and unweighted vertices;
   - transforms, watertightness and n-gons;
   - texture size.

   Fix every FAIL. It can't judge fit: that's the Studio step.
7. **Studio:** import with the 3D Importer, open the **Accessory Fitting
   Tool**, pick the clothing type, and check it on several bodies (Normal,
   Slender, Classic, Rthro) and **over and under other layers**. Run the
   validation (`rbx-ugc-validation` skill and the layered validation tool),
   then generate the accessory. Details: `studio-fitcheck.md`.
8. **Upload** from Studio like a rigid accessory (`upload-and-publish.md`).

## Promo for layered items

The blocky render avatar can't wear layered clothing realistically, so:

- **Product shots of the garment alone:**

  ```
  blender -b --factory-startup --python scripts/render_promo.py -- --fbx item.fbx --type layered --theme frost --out promo
  ```

  This makes `product` (9:16) and `pfp_item` (square). Cages and helper
  meshes are dropped automatically. Use `--theme studio` for clean catalog
  shots.
- **Worn shots:** Studio screenshots of the garment on a few different
  avatars (`screen_capture`). They sell layered clothing best, because the
  buyer wants to see it on bodies like theirs.
