#!/usr/bin/env python3
"""توليد أيقونات «دفتر» PNG من اللوجو الرسمي الجديد (v2.35.0).

العلامة مستخرجة من لوجو حسام: شريط علامة دفتر (bookmark) نصفه
نحاسي #e58b4e ونصفه ذهبي #efc886، وفوقه نقطتان معيّنتان، على
خلفية سوداء دافئة #16130f — نفس هوية الواجهة النحاسية.

الأيقونات ملفات ثنائية، فبنولّدها من الكود بدل رفعها يدويًا:
- محليًا:  python3 scripts/generate-icons.py   (يحتاج Pillow)
- في GitHub Actions بتتولد تلقائيًا قبل بناء الـAPK،
  وscripts/patch-android.py بيستورد دوال الرسم من هنا عشان
  أيقونات أندرويد القديمة (قبل adaptive) وشاشة البداية.
"""
import os

from PIL import Image, ImageDraw

BG = (22, 19, 15, 255)        # #16130f — أسود دافئ
COPPER = (229, 139, 78, 255)  # #e58b4e — نحاسي
GOLD = (239, 200, 134, 255)   # #efc886 — ذهبي
SS = 4  # supersampling لحواف ناعمة


def _diamond(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
              fill=fill)


def draw_mark(size, maskable=False, background=True):
    """العلامة كاملة. maskable: خلفية كاملة والعلامة جوه منطقة الأمان.
    background=False: خلفية شفافة (لأيقونة أندرويد الأمامية/البداية)."""
    s = size * SS
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = 0.82 if maskable else 1.0

    def X(v):
        return (0.5 + (v - 0.5) * k) * s

    if background:
        if maskable:
            d.rectangle([0, 0, s, s], fill=BG)
        else:
            d.rounded_rectangle([0, 0, s - 1, s - 1],
                                radius=int(s * 0.22), fill=BG)

    # النقطتان المعيّنتان فوق الشريط (من نقطتي اللوجو)
    _diamond(d, X(0.42), X(0.215), 0.052 * k * s, GOLD)
    _diamond(d, X(0.58), X(0.215), 0.052 * k * s, COPPER)

    # شريط العلامة: عمودان وسنّ سفلي، شمال نحاسي ويمين ذهبي
    w = 0.085 * k * s          # سمك العمود
    top, bot, notch = X(0.33), X(0.80), X(0.70)
    lx, rx = X(0.42), X(0.58)
    d.line([(lx, top), (lx, bot), (s / 2, notch)], fill=COPPER,
           width=int(w), joint="curve")
    d.line([(s / 2, notch), (rx, bot), (rx, top)], fill=GOLD,
           width=int(w), joint="curve")
    return img.resize((size, size), Image.LANCZOS)


def draw_round(size):
    """نسخة دائرية لأيقونات أندرويد القديمة (ic_launcher_round)."""
    img = draw_mark(size, maskable=True)
    mask = Image.new("L", (size * SS, size * SS), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * SS, size * SS], fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask.resize((size, size), Image.LANCZOS))
    return out


def draw_foreground(size):
    """العلامة على شفاف بمقاس منطقة أمان الـadaptive icon."""
    inner = draw_mark(int(size * 0.78), background=False)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    off = (size - inner.width) // 2
    out.alpha_composite(inner, (off, off))
    return out


def draw_splash(width, height):
    """شاشة بداية: أسود دافئ والعلامة في النص بنفس أبعاد الملف الأصلي."""
    img = Image.new("RGBA", (width, height), BG)
    side = int(min(width, height) * 0.46)
    mark = draw_mark(side, background=False)
    img.alpha_composite(mark, ((width - side) // 2, (height - side) // 2))
    return img


def draw_svg():
    """نفس العلامة SVG (ملف نصي بيترفع للريبو، فأيقونة الويب
    بتتحدث فورًا من غير رفع PNG يدوي؛ الـPNG بتتولد في CI)."""
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">\n'
        '<rect width="100" height="100" rx="22" fill="#16130f"/>\n'
        '<rect x="36.8" y="16.3" width="10.4" height="10.4" rx="1.6" '
        'transform="rotate(45 42 21.5)" fill="#efc886"/>\n'
        '<rect x="52.8" y="16.3" width="10.4" height="10.4" rx="1.6" '
        'transform="rotate(45 58 21.5)" fill="#e58b4e"/>\n'
        '<path d="M42 33v47L50 70" fill="none" stroke="#e58b4e" '
        'stroke-width="8.5" stroke-linejoin="round"/>\n'
        '<path d="M50 70L58 80V33" fill="none" stroke="#efc886" '
        'stroke-width="8.5" stroke-linejoin="round"/>\n'
        '</svg>\n'
    )


def main():
    out = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "icons")
    os.makedirs(out, exist_ok=True)
    draw_mark(192).save(os.path.join(out, "icon-192.png"))
    draw_mark(512).save(os.path.join(out, "icon-512.png"))
    draw_mark(512, maskable=True).save(
        os.path.join(out, "icon-maskable-512.png"))
    draw_mark(180).save(os.path.join(out, "apple-touch-icon.png"))
    with open(os.path.join(out, "icon.svg"), "w", encoding="utf-8") as f:
        f.write(draw_svg())
    print("icons generated in", out)


if __name__ == "__main__":
    main()
