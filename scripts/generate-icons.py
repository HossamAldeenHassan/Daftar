#!/usr/bin/env python3
"""توليد أيقونات «دفتر» PNG من الشعار الرسمي logo.webp / logo-source.png (v2.33.0).

الهوية الرسمية: خط عربي هندسي «دفتر» بحبر فحمي عميق (#121A22) على ورق
دافئ (#F6F1E7)، مع شريط علامة مرجعية نحاسي (#D9814F) وذهبي رملي (#E8C17F)
وثلاث نقاط ماسية.
للشاشات الداكنة: icons/logo-dark.png (خط عاجي دافئ #F6F1E7 مع الحفاظ على
ألوان الشريط والنقاط).
"""
import os
from pathlib import Path

from PIL import Image, ImageDraw

PAPER = (246, 241, 231, 255)      # #F6F1E7 — خلفية ورقية دافئة
EDGE = (224, 211, 186, 255)       # #E0D3BA — حد خارجي ناعم
OBSIDIAN = (11, 10, 8, 255)       # #0B0A08 — خلفية شاشة البداية الداكنة
INK = (18, 26, 34, 255)           # #121A22 — حبر الشعار
COPPER = (217, 129, 79, 255)      # #D9814F — نحاسي الشريط
GOLD = (232, 193, 127, 255)       # #E8C17F — ذهبي رملي

ICONS_DIR = Path(__file__).resolve().parent.parent / "icons"


def _load_logo(dark_surface=False):
    """تحميل الشعار الرسمي الشفاف (PNG أولاً لضمان العمل حتى لو غاب libwebp)."""
    candidates = (
        [ICONS_DIR / "logo-dark.png", ICONS_DIR / "logo-source.png", ICONS_DIR / "logo.webp"]
        if dark_surface
        else [ICONS_DIR / "logo-source.png", ICONS_DIR / "logo.webp"]
    )
    for path in candidates:
        if path.is_file():
            return Image.open(path).convert("RGBA")
    # احتياطي هندسي بسيط لو فُقدت ملفات المصدر
    img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fg = PAPER if dark_surface else INK
    d.rounded_rectangle([116, 86, 396, 426], radius=40, outline=fg, width=28)
    d.polygon([(220, 86), (292, 86), (292, 260), (256, 224), (220, 260)], fill=COPPER)
    d.polygon([(256, 86), (292, 86), (292, 260), (256, 224)], fill=GOLD)
    return img


def _paste_centered(canvas, logo, scale):
    side = max(1, int(min(canvas.width, canvas.height) * scale))
    resized = logo.resize((side, side), Image.LANCZOS)
    x = (canvas.width - resized.width) // 2
    y = (canvas.height - resized.height) // 2
    canvas.alpha_composite(resized, (x, y))
    return canvas


def draw_mark(size, maskable=False, background=True):
    """الأيقونة الرسمية. maskable=True: خلفية كاملة + هامش أمان للقص."""
    logo = _load_logo(dark_surface=False)
    if not background:
        out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        return _paste_centered(out, logo, 0.90)

    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if maskable:
        d = ImageDraw.Draw(out)
        d.rectangle([0, 0, size, size], fill=PAPER)
        return _paste_centered(out, logo, 0.72)

    ss = 4
    hi = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)
    d.rounded_rectangle(
        [0, 0, size * ss - 1, size * ss - 1],
        radius=int(size * ss * 0.22),
        fill=PAPER,
        outline=EDGE,
        width=max(1, int(size * ss * 0.012)),
    )
    out = hi.resize((size, size), Image.LANCZOS)
    return _paste_centered(out, logo, 0.88)


def draw_round(size):
    """نسخة دائرية لأيقونات أندرويد القديمة (ic_launcher_round)."""
    base = draw_mark(size, maskable=True)
    ss = 4
    mask = Image.new("L", (size * ss, size * ss), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * ss - 1, size * ss - 1], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(base, (0, 0), mask.resize((size, size), Image.LANCZOS))
    return out


def draw_foreground(size):
    """طبقة foreground لأيقونة أندرويد المتكيفة (جوه منطقة أمان 66-72dp)."""
    logo = _load_logo(dark_surface=False)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    return _paste_centered(out, logo, 0.68)


def draw_splash(width, height, dark=True):
    """شاشة بداية: داكنة دافئة افتراضيًا (#0B0A08) بالشعار العاجي النحاسي."""
    bg = OBSIDIAN if dark else PAPER
    img = Image.new("RGBA", (width, height), bg)
    logo = _load_logo(dark_surface=dark)
    side = int(min(width, height) * 0.54)
    resized = logo.resize((side, side), Image.LANCZOS)
    img.alpha_composite(resized, ((width - side) // 2, (height - side) // 2))
    return img


def main():
    os.makedirs(ICONS_DIR, exist_ok=True)
    draw_mark(192).save(ICONS_DIR / "icon-192.png")
    draw_mark(512).save(ICONS_DIR / "icon-512.png")
    draw_mark(512, maskable=True).save(ICONS_DIR / "icon-maskable-512.png")
    draw_mark(180, maskable=True).save(ICONS_DIR / "apple-touch-icon.png")
    print("official Daftar icons generated in", ICONS_DIR)


if __name__ == "__main__":
    main()
