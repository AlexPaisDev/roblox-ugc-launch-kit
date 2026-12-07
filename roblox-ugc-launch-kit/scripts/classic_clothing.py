# SPDX-License-Identifier: GPL-3.0-or-later
"""Classic (2D) clothing generator: Shirt / Pants templates (585x559) and T-shirts.

Pillow only. Run with `python -I`.

  python -I classic_clothing.py shirt out/shirt.png --base "#1b1b22" --accent "#c81e2c" \
      --pattern stripes --front-art logo.png --text "DARK KING" --cuffs "#c81e2c"
  python -I classic_clothing.py pants out/pants.png --base "#15151a" --accent "#c81e2c" --shoes "#0b0b0d"
  python -I classic_clothing.py tshirt out/tshirt.png --front-art logo.png --text "DARK KING"
  python -I classic_clothing.py guide out/template_guide.png          # labelled region map
  python -I classic_clothing.py overlay official_shirt_template.png out/check.png
        # draws this script's region outlines over Roblox's official template
        # so you can confirm the layout still matches before selling

Layout (pixels, x, y, w, h) follows Roblox's classic template: torso FRONT/BACK
128x128, torso sides 64x128, torso UP/DOWN 128x64, limb sides 64x128 and limb
UP/DOWN 64x64. In the template the character's RIGHT arm/leg is the block on
the LEFT of the image. Areas outside regions stay transparent.

Design notes baked into the defaults:
- Pants only paint the lower part of the torso (waistband + belt), so the
  shirt shows above them; shoes sit at the bottom of leg sides only, so they
  don't read as part of the trousers.
- Soft per-region shading (top light, darker edges) gives depth on flat boxes.
"""

import argparse
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 585, 559
TORSO = {"U": (231, 8, 128, 64), "R": (165, 74, 64, 128), "F": (231, 74, 128, 128),
         "L": (361, 74, 64, 128), "B": (427, 74, 128, 128), "D": (231, 204, 128, 64)}
# character's right limb (left block of the image): strip order L, B, R, F
LIMB_R = {"U": (217, 289, 64, 64), "L": (19, 355, 64, 128), "B": (85, 355, 64, 128),
          "R": (151, 355, 64, 128), "F": (217, 355, 64, 128), "D": (217, 485, 64, 64)}
# character's left limb (right block of the image): strip order F, L, B, R
LIMB_L = {"U": (308, 289, 64, 64), "F": (308, 355, 64, 128), "L": (374, 355, 64, 128),
          "B": (440, 355, 64, 128), "R": (506, 355, 64, 128), "D": (308, 485, 64, 64)}
SIDES = ("F", "B", "L", "R")
FONTS = ["C:/Windows/Fonts/impact.ttf", "C:/Windows/Fonts/arialbd.ttf",
         "/System/Library/Fonts/Supplemental/Impact.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def hexrgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def font(size):
    for p in FONTS:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


def pattern_tile(w, h, kind, base, accent, seed=1):
    """Fabric fill for one region."""
    img = Image.new("RGBA", (w, h), base)
    d = ImageDraw.Draw(img)
    if kind == "stripes":
        for y in range(0, h, 16):
            d.rectangle((0, y, w, y + 5), fill=accent)
    elif kind == "pinstripe":
        for x in range(4, w, 12):
            d.line((x, 0, x, h), fill=accent, width=1)
    elif kind == "checker":
        for y in range(0, h, 16):
            for x in range((y // 16 % 2) * 16, w, 32):
                d.rectangle((x, y, x + 15, y + 15), fill=accent)
    elif kind == "gradient":
        for y in range(h):
            t = y / max(1, h - 1)
            d.line((0, y, w, y), fill=tuple(int(base[i] * (1 - t) + accent[i] * t) for i in range(3)) + (255,))
    elif kind == "grunge":
        rnd = random.Random(seed)
        for _ in range(w * h // 40):
            x, y = rnd.randrange(w), rnd.randrange(h)
            r = rnd.randint(1, 3)
            d.ellipse((x - r, y - r, x + r, y + r), fill=accent[:3] + (rnd.randint(25, 70),))
    return img


def shade(region):
    """Top light + darker edges so flat boxes read as cloth."""
    w, h = region.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rectangle((3, 3, w - 4, h - 4), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(max(2, min(w, h) // 10)))
    grad = Image.linear_gradient("L").resize((w, h)).point(lambda v: 255 - v // 4)
    k = ImageChops.multiply(m, grad).point(lambda v: 150 + v * 105 // 255)
    r, g, b, a = region.split()
    r, g, b = (ImageChops.multiply(c, k) for c in (r, g, b))
    return Image.merge("RGBA", (r, g, b, a))


def paste_region(canvas, box, img):
    x, y, w, h = box
    canvas.alpha_composite(img.resize((w, h)), (x, y))


def fit_art(path, w, h, pad=0.1):
    art = Image.open(path).convert("RGBA")
    s = min(w * (1 - 2 * pad) / art.width, h * (1 - 2 * pad) / art.height)
    art = art.resize((max(1, int(art.width * s)), max(1, int(art.height * s))), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.alpha_composite(art, ((w - art.width) // 2, (h - art.height) // 2))
    return out


def text_art(text, w, h, color):
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    size = h
    f = font(size)
    while size > 8 and f.getbbox(text)[2] > w * 0.86:
        size -= 2
        f = font(size)
    ImageDraw.Draw(out).text((w // 2, h // 2), text, font=f, fill=color, anchor="mm")
    return out


def build(a):
    base, accent = hexrgb(a.base), hexrgb(a.accent)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    limbs = (LIMB_R, LIMB_L)
    seed = 0

    def fabric(box, kind=None):
        nonlocal seed
        seed += 1
        x, y, w, h = box
        return pattern_tile(w, h, kind or a.pattern, base, accent, seed)

    if a.kind == "shirt":
        for key, box in TORSO.items():
            paste_region(canvas, box, shade(fabric(box)) if a.shading else fabric(box))
        for limb in limbs:
            for key, box in limb.items():
                reg = fabric(box)
                if a.cuffs and key in SIDES:
                    ImageDraw.Draw(reg).rectangle((0, box[3] - a.cuff_px, box[2], box[3]), fill=hexrgb(a.cuffs))
                if a.cuffs and key == "D":
                    reg = Image.new("RGBA", box[2:], hexrgb(a.cuffs))
                paste_region(canvas, box, shade(reg) if a.shading else reg)
    else:  # pants: waistband on the lower torso, legs, shoes
        waist = int(128 * a.waist)
        for key in ("F", "B", "L", "R"):
            x, y, w, h = TORSO[key]
            reg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            band = fabric((x, y, w, waist))
            ImageDraw.Draw(band).rectangle((0, 0, w, 6), fill=accent)  # belt
            reg.alpha_composite(band, (0, h - waist))
            paste_region(canvas, TORSO[key], shade(reg) if a.shading else reg)
        paste_region(canvas, TORSO["D"], fabric(TORSO["D"]))
        for limb in limbs:
            for key, box in limb.items():
                reg = fabric(box)
                if a.shoes and key in SIDES:
                    ImageDraw.Draw(reg).rectangle((0, box[3] - a.shoe_px, box[2], box[3]), fill=hexrgb(a.shoes))
                if a.shoes and key == "D":
                    reg = Image.new("RGBA", box[2:], hexrgb(a.shoes))
                paste_region(canvas, box, shade(reg) if a.shading else reg)

    # art and text on the torso front / back
    fx, fy, fw, fh = TORSO["F"]
    if a.front_art:
        canvas.alpha_composite(fit_art(a.front_art, fw, fh, 0.18), (fx, fy))
    if a.text:
        ty = fy + (fh * 3 // 4 if a.front_art else fh // 2) - 14
        canvas.alpha_composite(text_art(a.text, fw, 28, hexrgb(a.text_color)), (fx, ty))
    if a.back_art:
        bx, by, bw, bh = TORSO["B"]
        canvas.alpha_composite(fit_art(a.back_art, bw, bh, 0.15), (bx, by))
    return canvas


def tshirt(a):
    s = 512
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    if a.front_art:
        img.alpha_composite(fit_art(a.front_art, s, s, 0.06))
    if a.text:
        y = s - 120 if a.front_art else s // 2 - 60
        img.alpha_composite(text_art(a.text, s, 120, hexrgb(a.text_color)), (0, y))
    return img


def guide(path):
    img = Image.new("RGBA", (W, H), (40, 40, 46, 255))
    d = ImageDraw.Draw(img)
    f = font(14)
    for name, regions, col in (("TORSO", TORSO, (200, 60, 60)), ("RIGHT limb", LIMB_R, (60, 140, 220)),
                               ("LEFT limb", LIMB_L, (70, 190, 110))):
        for key, (x, y, w, h) in regions.items():
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=col + (255,), outline=(255, 255, 255, 255))
            d.text((x + w // 2, y + h // 2), key, font=f, fill=(255, 255, 255, 255), anchor="mm")
    d.text((8, 8), "Classic template regions (585x559)\nRIGHT limb = character's right", font=f,
           fill=(230, 230, 230, 255))
    img.save(path)


def overlay(official, path):
    base = Image.open(official).convert("RGBA").resize((W, H))
    d = ImageDraw.Draw(base)
    for regions in (TORSO, LIMB_R, LIMB_L):
        for x, y, w, h in regions.values():
            d.rectangle((x, y, x + w - 1, y + h - 1), outline=(255, 0, 255, 255), width=1)
    base.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=("shirt", "pants", "tshirt", "guide", "overlay"))
    ap.add_argument("out", help="output png (for overlay: the official template path)")
    ap.add_argument("out2", nargs="?", help="overlay output png")
    ap.add_argument("--base", default="#202028")
    ap.add_argument("--accent", default="#c81e2c")
    ap.add_argument("--pattern", default="solid",
                    choices=("solid", "stripes", "pinstripe", "checker", "gradient", "grunge"))
    ap.add_argument("--front-art")
    ap.add_argument("--back-art")
    ap.add_argument("--text", default="")
    ap.add_argument("--text-color", default="#f2f2f2")
    ap.add_argument("--cuffs", help="shirt sleeve hem colour")
    ap.add_argument("--cuff-px", type=int, default=14)
    ap.add_argument("--shoes", help="pants: shoe colour at the bottom of the legs")
    ap.add_argument("--shoe-px", type=int, default=22)
    ap.add_argument("--waist", type=float, default=0.38, help="pants: fraction of torso height covered")
    ap.add_argument("--no-shading", dest="shading", action="store_false")
    a = ap.parse_args()
    if a.kind == "guide":
        guide(a.out)
    elif a.kind == "overlay":
        overlay(a.out, a.out2)
    else:
        img = tshirt(a) if a.kind == "tshirt" else build(a)
        os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
        img.save(a.out)
    print("CLASSIC", a.kind, "->", a.out2 or a.out)


if __name__ == "__main__":
    main()
