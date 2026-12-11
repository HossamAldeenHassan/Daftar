#!/usr/bin/env python3
"""توليد أيقونات «دفتر» PNG من علامة الهوية (كريمي/ذهبي/كحلي).

الأيقونات ملفات ثنائية، فبنولّدها من الكود بدل رفعها يدويًا:
- محليًا:  python3 scripts/generate-icons.py   (يحتاج Pillow)
- في GitHub Actions بتتولد تلقائيًا قبل بناء الـAPK،
  وworkflow منفصل بيولّدها ويرفعها للمستودع عشان نسخة الويب.
"""
import os

from PIL import Image, ImageDraw

CREAM = (246, 241, 231, 255)   # #f6f1e7
GOLD = (184, 138, 46, 255)     # #b88a2e
NAVY = (32, 41, 58, 255)       # #20293a
SS = 4  # supersampling لحواف ناعمة


def draw_mark(size, maskable=False):
    s = size * SS
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable:
        # خلفية كاملة والعلامة داخل منطقة الأمان (80%)
        d.rectangle([0, 0, s, s], fill=CREAM)
        ring_r = s * 0.30
    else:
        radius = int(s * 0.22)
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=radius, fill=CREAM)
        ring_r = s * 0.335
    cx = cy = s / 2
    ring_w = max(2, int(s * 0.047))
    d.ellipse([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
              outline=GOLD, width=ring_w)
    dot_r = s * 0.07
    d.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=NAVY)
    return img.resize((size, size), Image.LANCZOS)


def main():
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "icons")
    os.makedirs(out, exist_ok=True)
    draw_mark(192).save(os.path.join(out, "icon-192.png"))
    draw_mark(512).save(os.path.join(out, "icon-512.png"))
    draw_mark(512, maskable=True).save(os.path.join(out, "icon-maskable-512.png"))
    draw_mark(180).save(os.path.join(out, "apple-touch-icon.png"))
    print("icons generated in", out)


if __name__ == "__main__":
    main()
