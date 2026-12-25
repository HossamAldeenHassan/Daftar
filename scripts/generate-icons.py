#!/usr/bin/env python3
"""توليد أيقونات «دفتر» PNG من علامة الهوية «مسار اليوم» (v2.12.0).

العلامة: دفتر بورق دافئ وكعب زيتوني على اليمين (كعب الكتاب العربي)
ومسار نقاط كهرماني بمحطات على الصفحة، آخر محطة ذهبية بعلامة صح —
نفس ألوان الواجهة الفاتحة في index.html:
  ورق #f4ecdb · صفحة #fffaf0 · حبر كحلي #1d2b38
  زيتوني #47603a · كهرماني #c97b1e · ذهبي #f0c97e

الأيقونات ملفات ثنائية، فبنولّدها من الكود بدل رفعها يدويًا:
- محليًا:  python3 scripts/generate-icons.py   (يحتاج Pillow)
- في GitHub Actions بتتولد تلقائيًا قبل بناء الـAPK،
  وscripts/patch-android.py بيستورد دوال الرسم من هنا عشان
  أيقونات أندرويد القديمة (قبل adaptive) وشاشة البداية.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

PAPER = (244, 236, 219, 255)    # #f4ecdb — خلفية ورقية دافئة
PAGE = (255, 250, 240, 255)     # #fffaf0 — صفحة الدفتر
INK = (29, 43, 56, 255)         # #1d2b38 — حبر كحلي
OLIVE = (71, 96, 58, 255)       # #47603a — الكعب الزيتوني
OLIVE_SOFT = (233, 239, 220, 255)  # #e9efdc — هالة خفيفة ورا الدفتر
AMBER = (201, 123, 30, 255)     # #c97b1e — نقاط المسار
GOLD = (240, 201, 126, 255)     # #f0c97e — محطة الوصول
RULE = (227, 213, 184, 255)     # سطور الصفحة الخفيفة
EDGE = (224, 210, 178, 255)     # #e0d2b2 — حد الخلفية
SS = 4  # supersampling لحواف ناعمة

# هندسة العلامة بإحداثيات وحدة (0..1) — نفسها في أيقونة أندرويد
# الـvector اللي بيولّدها scripts/patch-android.py.
BOOK = (0.235, 0.175, 0.765, 0.825)   # x0, y0, x1, y1
BOOK_R = 0.055
SPINE_X = 0.655                       # بداية الكعب من الشمال
STATIONS = [(0.345, 0.315), (0.545, 0.445), (0.345, 0.575), (0.545, 0.705)]


def _catmull_rom(points, samples=160):
    """نقط على منحنى ناعم بيعدّي بمحطات المسار."""
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    steps = samples // (len(points) - 1)
    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i:i + 4]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(points[-1])
    return out


def path_dots():
    """نقط المسار الكهرمانية بين المحطات (من غير ما تلمس المحطات)."""
    curve = _catmull_rom(STATIONS)
    dots, acc, last = [], 0.0, curve[0]
    for p in curve[1:]:
        acc += math.hypot(p[0] - last[0], p[1] - last[1])
        last = p
        if acc >= 0.052:
            acc = 0.0
            if all(math.hypot(p[0] - sx, p[1] - sy) > 0.062
                   for sx, sy in STATIONS):
                dots.append(p)
    return dots


def draw_mark(size, maskable=False, background=True):
    """العلامة كاملة. maskable: خلفية كاملة والعلامة جوه منطقة الأمان.
    background=False: خلفية شفافة (لأيقونة أندرويد الأمامية/البداية)."""
    s = size * SS
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = 0.86 if maskable else 1.0  # تصغير العلامة جوه منطقة أمان القص

    def X(v):
        return (0.5 + (v - 0.5) * k) * s

    def W(v):
        return max(1, int(v * k * s))

    if background:
        if maskable:
            d.rectangle([0, 0, s, s], fill=PAPER)
        else:
            d.rounded_rectangle([0, 0, s - 1, s - 1],
                                radius=int(s * 0.22), fill=PAPER,
                                outline=EDGE, width=max(1, int(s * 0.008)))
        # هالة زيتونية خفيفة ورا الدفتر
        hr = 0.405 * k * s
        d.ellipse([s / 2 - hr, s / 2 - hr, s / 2 + hr, s / 2 + hr],
                  fill=OLIVE_SOFT)

    x0, y0, x1, y1 = (X(BOOK[0]), X(BOOK[1]), X(BOOK[2]), X(BOOK[3]))
    r = BOOK_R * k * s

    # ظل ناعم تحت الدفتر
    shadow = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x0, y0 + 0.02 * k * s, x1, y1 + 0.02 * k * s], radius=r,
        fill=(29, 43, 56, 64))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(s * 0.012)))
    d = ImageDraw.Draw(img)

    # الصفحة
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=PAGE)

    # الكعب الزيتوني على اليمين، مقصوص على شكل الدفتر
    spine = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spine)
    sd.rectangle([X(SPINE_X), y0, x1, y1], fill=OLIVE)
    sd.rectangle([X(SPINE_X), y0, X(SPINE_X) + W(0.012), y1], fill=AMBER)
    # غرز الكعب: نقط ذهبية على خط الخياطة
    for i in range(6):
        cy = X(0.255 + i * 0.098)
        cr = 0.013 * k * s
        sd.ellipse([X(0.71) - cr, cy - cr, X(0.71) + cr, cy + cr], fill=GOLD)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], radius=r, fill=255)
    img.paste(spine, (0, 0), Image.composite(
        spine.split()[3], Image.new("L", (s, s), 0), mask))
    d = ImageDraw.Draw(img)

    # سطور الصفحة الخفيفة
    for ly in (0.315, 0.445, 0.575, 0.705):
        d.line([X(0.295), X(ly), X(0.60), X(ly)], fill=RULE,
               width=W(0.011))

    # مسار النقاط الكهرماني
    for px, py in path_dots():
        pr = 0.0165 * k * s
        d.ellipse([X(px) - pr, X(py) - pr, X(px) + pr, X(py) + pr],
                  fill=AMBER)

    # المحطات: أولى زيتونية، وسيطة كريمية بحلقة زيتونية،
    # وأخيرة ذهبية بعلامة صح كحلية (وصلنا)
    for i, (sx, sy) in enumerate(STATIONS):
        cx, cy, cr = X(sx), X(sy), 0.043 * k * s
        if i == 0:
            d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=OLIVE)
            ir = 0.016 * k * s
            d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=PAGE)
        elif i == len(STATIONS) - 1:
            d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=GOLD,
                      outline=INK, width=W(0.016))
            d.line([cx - 0.019 * k * s, cy + 0.001 * k * s,
                    cx - 0.006 * k * s, cy + 0.015 * k * s,
                    cx + 0.021 * k * s, cy - 0.017 * k * s],
                   fill=INK, width=W(0.015), joint="curve")
        else:
            d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=PAGE,
                      outline=OLIVE, width=W(0.017))
            ir = 0.015 * k * s
            d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=INK)

    # حد الدفتر الكحلي فوق كل حاجة
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, outline=INK,
                        width=W(0.021))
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
    """شاشة بداية: ورق دافئ والعلامة في النص بنفس أبعاد الملف الأصلي."""
    img = Image.new("RGBA", (width, height), PAPER)
    side = int(min(width, height) * 0.46)
    mark = draw_mark(side, background=False)
    img.alpha_composite(mark, ((width - side) // 2, (height - side) // 2))
    return img


def _hex(c):
    return "#%02x%02x%02x" % c[:3]


def draw_svg():
    """نفس العلامة SVG (ملف نصي بيترفع للريبو، فأيقونة الويب
    بتتحدث فورًا من غير رفع PNG يدوي؛ الـPNG بتتولد في CI)."""
    def n(v):
        return f"{v * 100:.2f}".rstrip("0").rstrip(".")

    x0, y0, x1, y1 = BOOK
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">',
        f'<rect width="100" height="100" rx="22" fill="{_hex(PAPER)}"/>',
        f'<circle cx="50" cy="50" r="40.5" fill="{_hex(OLIVE_SOFT)}"/>',
        f'<clipPath id="book"><rect x="{n(x0)}" y="{n(y0)}" '
        f'width="{n(x1 - x0)}" height="{n(y1 - y0)}" rx="{n(BOOK_R)}"/></clipPath>',
        f'<rect x="{n(x0)}" y="{n(y0 + 0.02)}" width="{n(x1 - x0)}" '
        f'height="{n(y1 - y0)}" rx="{n(BOOK_R)}" fill="{_hex(INK)}" opacity="0.16"/>',
        f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(x1 - x0)}" '
        f'height="{n(y1 - y0)}" rx="{n(BOOK_R)}" fill="{_hex(PAGE)}"/>',
        '<g clip-path="url(#book)">',
        f'<rect x="{n(SPINE_X)}" y="{n(y0)}" width="{n(x1 - SPINE_X)}" '
        f'height="{n(y1 - y0)}" fill="{_hex(OLIVE)}"/>',
        f'<rect x="{n(SPINE_X)}" y="{n(y0)}" width="1.2" '
        f'height="{n(y1 - y0)}" fill="{_hex(AMBER)}"/>',
    ]
    for i in range(6):
        parts.append(f'<circle cx="71" cy="{n(0.255 + i * 0.098)}" '
                     f'r="1.3" fill="{_hex(GOLD)}"/>')
    parts.append("</g>")
    for ly in (0.315, 0.445, 0.575, 0.705):
        parts.append(f'<line x1="29.5" y1="{n(ly)}" x2="60" y2="{n(ly)}" '
                     f'stroke="{_hex(RULE)}" stroke-width="1.1" '
                     'stroke-linecap="round"/>')
    for px, py in path_dots():
        parts.append(f'<circle cx="{n(px)}" cy="{n(py)}" r="1.65" '
                     f'fill="{_hex(AMBER)}"/>')
    for i, (sx, sy) in enumerate(STATIONS):
        if i == 0:
            parts.append(f'<circle cx="{n(sx)}" cy="{n(sy)}" r="4.3" '
                         f'fill="{_hex(OLIVE)}"/>')
            parts.append(f'<circle cx="{n(sx)}" cy="{n(sy)}" r="1.6" '
                         f'fill="{_hex(PAGE)}"/>')
        elif i == len(STATIONS) - 1:
            parts.append(f'<circle cx="{n(sx)}" cy="{n(sy)}" r="4.3" '
                         f'fill="{_hex(GOLD)}" stroke="{_hex(INK)}" '
                         'stroke-width="1.6"/>')
            parts.append(
                f'<polyline points="{n(sx - 0.019)},{n(sy + 0.001)} '
                f'{n(sx - 0.006)},{n(sy + 0.015)} '
                f'{n(sx + 0.021)},{n(sy - 0.017)}" fill="none" '
                f'stroke="{_hex(INK)}" stroke-width="1.5" '
                'stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            parts.append(f'<circle cx="{n(sx)}" cy="{n(sy)}" r="4.3" '
                         f'fill="{_hex(PAGE)}" stroke="{_hex(OLIVE)}" '
                         'stroke-width="1.7"/>')
            parts.append(f'<circle cx="{n(sx)}" cy="{n(sy)}" r="1.5" '
                         f'fill="{_hex(INK)}"/>')
    parts.append(f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(x1 - x0)}" '
                 f'height="{n(y1 - y0)}" rx="{n(BOOK_R)}" fill="none" '
                 f'stroke="{_hex(INK)}" stroke-width="2.1"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "icons")
    os.makedirs(out, exist_ok=True)
    draw_mark(192).save(os.path.join(out, "icon-192.png"))
    draw_mark(512).save(os.path.join(out, "icon-512.png"))
    draw_mark(512, maskable=True).save(os.path.join(out, "icon-maskable-512.png"))
    draw_mark(180).save(os.path.join(out, "apple-touch-icon.png"))
    with open(os.path.join(out, "icon.svg"), "w", encoding="utf-8") as f:
        f.write(draw_svg())
    print("icons generated in", out)


if __name__ == "__main__":
    main()
