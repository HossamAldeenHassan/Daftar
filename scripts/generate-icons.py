#!/usr/bin/env python3
"""توليد أيقونات «دفتر» PNG من لوجو حسام نفسه (v2.36.0).

اللوجو كلمة «دفتر» كاملة كما بعتها حسام، محفوظة نصيًا في
icons/logo-data.js (مقصوصة من الفراغ الشفاف بس). الأيقونة:
اللوجو كما هو على لوحة كريمية #f6f1e7 عشان حروفه السوداء
تبان، من غير إعادة رسم ولا علامة مستخرجة.

الأيقونات ملفات ثنائية، فبنولّدها من الكود بدل رفعها يدويًا:
- محليًا:  python3 scripts/generate-icons.py   (يحتاج Pillow)
- في GitHub Actions بتتولد تلقائيًا قبل بناء الـAPK،
  وscripts/patch-android.py بيستورد دوال الرسم من هنا عشان
  أيقونات أندرويد القديمة (قبل adaptive) وشاشة البداية.
"""
import base64
import io
import os
import re

from PIL import Image, ImageDraw

BG = (22, 19, 15, 255)        # #16130f — أسود دافئ
COPPER = (229, 139, 78, 255)  # #e58b4e — نحاسي
GOLD = (239, 200, 134, 255)   # #efc886 — ذهبي
SS = 4  # supersampling لحواف ناعمة


def _diamond(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)],
              fill=fill)


def load_logo():
    """اللوجو الأصلي من icons/logo-data.js (مصدر واحد للكل)."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "..", "icons", "logo-data.js")
    with open(path, encoding="utf-8") as f:
        m = re.search(r"base64,([A-Za-z0-9+/=]+)", f.read())
    if not m:
        raise RuntimeError("logo-data.js: no base64 logo found")
    return Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert("RGBA")


CREAM = (246, 241, 231, 255)  # #f6f1e7 — لوحة اللوجو


def draw_mark(size, maskable=False, background=True):
    """اللوجو نفسه على لوحة كريمية. maskable: اللوجو جوه منطقة
    الأمان. background=False: اللوجو على شفاف (foreground)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if background:
        if maskable:
            d.rectangle([0, 0, size, size], fill=CREAM)
        else:
            d.rounded_rectangle([0, 0, size - 1, size - 1],
                                radius=int(size * 0.22), fill=CREAM)
    logo = load_logo()
    frac = 0.72 if maskable else 0.86
    if not background:
        frac = 0.80
    w = int(size * frac)
    h = max(1, round(w * logo.height / logo.width))
    logo = logo.resize((w, h), Image.LANCZOS)
    img.alpha_composite(logo, ((size - w) // 2, (size - h) // 2))
    return img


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
    side = int(min(width, height) * 0.62)
    mark = draw_mark(side)
    img.alpha_composite(mark, ((width - side) // 2, (height - side) // 2))
    return img


def draw_svg():
    """نفس اللوجو مضمّنًا في SVG (ملف نصي بيترفع للريبو، فأيقونة
    الويب بتتحدث فورًا من غير رفع PNG يدوي؛ الـPNG بتتولد في CI)."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "..", "icons", "logo-data.js"),
              encoding="utf-8") as f:
        m = re.search(r"(data:image/webp;base64,[A-Za-z0-9+/=]+)", f.read())
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">\n'
        '<rect width="100" height="100" rx="22" fill="#f6f1e7"/>\n'
        f'<image href="{m.group(1)}" x="7" y="29" width="86" height="42" '
        'preserveAspectRatio="xMidYMid meet"/>\n'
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
