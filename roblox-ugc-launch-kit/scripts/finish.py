# SPDX-License-Identifier: GPL-3.0-or-later
"""Finishing pass for promo renders (Pillow only, no numpy).

  poster: 9:16 TikTok / Reels / Shorts frame with grade, bloom, grain,
          letterbox bars and trailer-style title text.
      python -I finish.py poster in.png out.png --title "The Dark King" \
          --subtitle "HE WEARS THE CROWN" [--kicker "OUT NOW"] [--theme blood] [--no-bars]
          [--text-pos auto|top|bottom]

  pfp:    square profile picture: grade, bloom, round vignette, grain, plus a
          circle-cropped preview (how Roblox / TikTok / Discord / X show it).
      python -I finish.py pfp in.png out_dir name [--theme blood]
      -> out_dir/name.png (1024), name_2048.png, name_circle.png

  background: an upload-ready avatar background: exactly 2560x1440, RGB with no
          alpha, no edge fade of its own (Roblox adds one), under 20 MB.
      python -I finish.py background in.png out.jpg [--theme void] [--zones zones.png]
          --zones also writes a preview with the template zones drawn on
          (approximate: confirm against Roblox's official background template)

Themes match render_promo.py: blood, void, frost, gold, studio (bright catalog
look: no bloom, no black vignette, dark text).
Fonts: --title-font / --sub-font take a .ttf path; otherwise the first font
found from a per-OS list is used (Chiller/Impact on Windows, Impact on macOS,
DejaVu on Linux), falling back to Pillow's built-in font.
"""

import argparse
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

TITLE_FONTS = [
    "C:/Windows/Fonts/CHILLER.TTF", "C:/Windows/Fonts/impact.ttf",
    "/System/Library/Fonts/Supplemental/Impact.ttf", "/Library/Fonts/Impact.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
SUB_FONTS = [
    "C:/Windows/Fonts/bahnschrift.ttf", "C:/Windows/Fonts/arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
# title fill, title glow, subtitle fill, subtitle glow
TEXT_COLOURS = {
    "blood": ((235, 20, 20), (200, 0, 0), (230, 200, 200), (120, 0, 0)),
    "void": ((200, 120, 255), (120, 0, 220), (225, 210, 240), (70, 0, 120)),
    "frost": ((150, 225, 255), (0, 140, 230), (215, 235, 245), (0, 70, 120)),
    "gold": ((255, 200, 80), (220, 120, 0), (245, 230, 200), (120, 60, 0)),
    "studio": ((28, 28, 32), (0, 0, 0), (55, 55, 62), (0, 0, 0)),
}
BG_W, BG_H = 2560, 1440


def font(path, candidates, size):
    for p in ([path] if path else []) + candidates:
        if p and os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


def bloom(img, threshold, gain, r_small, r_big, scale):
    hi = img.point(lambda v: max(0, v - threshold) * gain)
    glow = ImageChops.add(hi.filter(ImageFilter.GaussianBlur(r_small)),
                          hi.filter(ImageFilter.GaussianBlur(r_big)), scale=scale)
    return ImageChops.add(img, glow)


def grade(img, theme):
    """Crush haze toward black and keep the theme colour rich."""
    r, g, b = img.split()
    if theme == "blood":
        r = r.point(lambda v: int(255 * (v / 255) ** 1.35))
        g = g.point(lambda v: int(255 * (v / 255) ** 1.6 * 0.85))
        b = b.point(lambda v: int(255 * (v / 255) ** 1.6 * 0.9))
        out = Image.merge("RGB", (r, g, b))
    elif theme == "studio":  # gentle: keep the clean light background
        return ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.05)).enhance(1.05)
    else:
        out = Image.merge("RGB", [c.point(lambda v: int(255 * (v / 255) ** 1.3)) for c in (r, g, b)])
        out = ImageEnhance.Color(out).enhance(1.15)
    return ImageEnhance.Contrast(out).enhance(1.12)


def surround(img, theme):
    """What vignettes fade toward: black for the dark themes, a slightly darker
    copy of the image for studio (a black edge looks dirty on a light backdrop)."""
    return ImageEnhance.Brightness(img).enhance(0.82) if theme == "studio" else Image.new("RGB", img.size)


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def grain(img, amount, seed=7):
    rnd = random.Random(seed)
    w, h = img.size
    small = Image.new("L", (w // 2, h // 2))
    small.putdata([128 + rnd.randint(-amount, amount) for _ in range(small.width * small.height)])
    noise = small.resize((w, h), Image.NEAREST).convert("RGB")
    return ImageChops.add(img, noise, 1.0, -128)  # zero-mean: does not lift blacks


def aberration(img, px=3):
    r, g, b = img.split()
    return Image.merge("RGB", (ImageChops.offset(r, px, 0), g, ImageChops.offset(b, -px, 0)))


def glow_text(img, xy, text, fnt, fill, glow_col, radius):
    layer = Image.new("RGB", img.size, (0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=fnt, fill=glow_col, anchor="mm")
    img = ImageChops.add(img, layer.filter(ImageFilter.GaussianBlur(radius)))
    img = ImageChops.add(img, layer.filter(ImageFilter.GaussianBlur(max(1, radius // 3))))
    ImageDraw.Draw(img).text(xy, text, font=fnt, fill=fill, anchor="mm",
                             stroke_width=2, stroke_fill=(12, 0, 0))
    return img


def fit_text(text, path, candidates, size, max_w):
    f = font(path, candidates, size)
    while size > 20 and f.getbbox(text)[2] - f.getbbox(text)[0] > max_w:
        size -= 6
        f = font(path, candidates, size)
    return f


def poster(a):
    W, H = 1080, 1920
    studio = a.theme == "studio"
    img = cover(Image.open(a.input).convert("RGB"), W, H)
    if not studio:
        img = bloom(img, 205, 3, 10, 60, 2.0)
    img = grade(img, a.theme)
    if not studio:
        img = aberration(img)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((-W * 0.25, -H * 0.05, W * 1.25, H * 1.05), fill=255)
    img = Image.composite(img, surround(img, a.theme), mask.filter(ImageFilter.GaussianBlur(220)))
    img = grain(img, 6 if studio else 16)
    if not a.no_bars and not studio:
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, W, 70), fill=(0, 0, 0))
        d.rectangle((0, H - 70, W, H), fill=(0, 0, 0))
    tf, tg, sf, sg = TEXT_COLOURS[a.theme]
    # dark shots leave the bottom third for text; studio shots have their space above the head
    top = a.text_pos == "top" or (a.text_pos == "auto" and studio)
    ty, sy, ky = (250, 390, H - 95) if top else (H - 360, H - 220, 150)
    if a.title:
        f = fit_text(a.title, a.title_font, TITLE_FONTS, 190, W - 120)
        img = glow_text(img, (W // 2, ty), a.title, f, tf, tg, 26)
    if a.subtitle:
        spaced = "  ".join(a.subtitle.upper())
        f2 = fit_text(spaced, a.sub_font, SUB_FONTS, 40, W - 140)
        img = glow_text(img, (W // 2, sy), spaced, f2, sf, sg, 10)
    if a.kicker:
        f3 = font(a.sub_font, SUB_FONTS, 34)
        img = glow_text(img, (W // 2, ky), "  ".join(a.kicker.upper()), f3, sf, sg, 8)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    img.save(a.output)
    print("FINISH poster ->", a.output)


def pfp(a):
    img = Image.open(a.input).convert("RGB")
    S = min(img.size)
    img = img.crop(((img.width - S) // 2, (img.height - S) // 2,
                    (img.width + S) // 2, (img.height + S) // 2))
    # restrained bloom: a strong one bleeds over the item and kills its silhouette
    if a.theme != "studio":
        img = bloom(img, 215, 4, S * 0.006, S * 0.03, 2.5)
    img = grade(img, a.theme)
    mask = Image.new("L", (S, S), 0)
    pad = S * 0.06
    ImageDraw.Draw(mask).ellipse((pad, pad, S - pad, S - pad), fill=255)
    img = Image.composite(img, surround(img, a.theme), mask.filter(ImageFilter.GaussianBlur(S * 0.09)))
    img = grain(img, 6 if a.theme == "studio" else 10, seed=3)
    os.makedirs(a.out_dir, exist_ok=True)
    full = img.resize((1024, 1024), Image.LANCZOS)
    full.save(os.path.join(a.out_dir, f"{a.name}.png"))
    img.save(os.path.join(a.out_dir, f"{a.name}_{S}.png"))
    circ = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    m = Image.new("L", (4096, 4096), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 4095, 4095), fill=255)
    circ.paste(full, (0, 0), m.resize((1024, 1024), Image.LANCZOS))
    circ.save(os.path.join(a.out_dir, f"{a.name}_circle.png"))
    print("FINISH pfp ->", a.out_dir, a.name)


def zones_preview(img, path):
    """Approximate template zones (Roblox's docs: faded edge, safe centre incl.
    horizon, distorted floor, avatar at the lower centre)."""
    W, H = img.size
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    f = font(None, SUB_FONTS, 30)
    e = int(H * 0.08)  # faded edge band
    for box in ((0, 0, W, e), (0, H - e, W, H), (0, 0, e, H), (W - e, 0, W, H)):
        d.rectangle(box, fill=(255, 40, 40, 70))
    d.rectangle((W * 0.2, H * 0.12, W * 0.8, H * 0.66), outline=(60, 255, 90, 255), width=5)
    d.text((W * 0.2 + 16, H * 0.12 + 12), "SAFE AREA: important content", font=f, fill=(60, 255, 90, 255))
    hy = int(H * 0.58)
    for x in range(0, W, 60):
        d.line((x, hy, x + 34, hy), fill=(255, 220, 40, 255), width=4)
    d.text((e + 12, hy - 40), "HORIZON (tall things above it)", font=f, fill=(255, 220, 40, 255))
    d.rectangle((W * 0.42, H * 0.42, W * 0.58, H * 0.95), outline=(80, 180, 255, 255), width=5)
    d.text((W * 0.5, H * 0.95 - 26), "AVATAR", font=f, fill=(80, 180, 255, 255), anchor="mm")
    d.text((e + 12, H * 0.8), "FLOOR: distorted, use texture + gradients\nkeep it clear under the avatar",
           font=f, fill=(255, 140, 140, 255))
    d.text((e + 12, e + 12), "EDGE FADES (Roblox)", font=f, fill=(255, 140, 140, 255))
    d.text((W - e - 12, H - e - 12), "approximate guide: check Roblox's official background template",
           font=f, fill=(255, 255, 255, 255), anchor="rd")
    out = img.convert("RGBA")
    out.alpha_composite(over)
    out.convert("RGB").save(path)


def background(a):
    dark = a.theme != "studio"
    img = cover(Image.open(a.input).convert("RGB"), BG_W, BG_H)  # RGB: drops any alpha
    if dark:
        img = bloom(img, 210, 3, 6, 40, 1.6)
    img = grade(img, a.theme)
    img = grain(img, 8 if dark else 4, seed=5)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)) or ".", exist_ok=True)
    if a.output.lower().endswith((".jpg", ".jpeg")):
        img.save(a.output, quality=92, subsampling=0)
    else:
        img.save(a.output)
    mb = os.path.getsize(a.output) / 1e6
    print(f"FINISH background -> {a.output} {img.size[0]}x{img.size[1]} {img.mode} {mb:.1f} MB"
          + ("  WARNING: over 20 MB, save as .jpg" if mb > 20 else ""))
    if a.zones:
        zones_preview(img, a.zones)
        print("FINISH zones preview ->", a.zones)


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("poster")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--title", default="")
    p.add_argument("--subtitle", default="")
    p.add_argument("--kicker", default="")
    p.add_argument("--theme", default="blood", choices=sorted(TEXT_COLOURS))
    p.add_argument("--title-font", default=None)
    p.add_argument("--sub-font", default=None)
    p.add_argument("--no-bars", action="store_true")
    p.add_argument("--text-pos", default="auto", choices=("auto", "top", "bottom"),
                   help="auto: bottom for dark themes, top for studio")
    q = sub.add_parser("pfp")
    q.add_argument("input")
    q.add_argument("out_dir")
    q.add_argument("name")
    q.add_argument("--theme", default="blood", choices=sorted(TEXT_COLOURS))
    r = sub.add_parser("background")
    r.add_argument("input")
    r.add_argument("output", help=".jpg (smaller) or .png")
    r.add_argument("--theme", default="blood", choices=sorted(TEXT_COLOURS))
    r.add_argument("--zones", default=None, help="also write a zones preview image here")
    a = ap.parse_args(argv)
    {"poster": poster, "pfp": pfp, "background": background}[a.cmd](a)


if __name__ == "__main__":
    main(sys.argv[1:])
