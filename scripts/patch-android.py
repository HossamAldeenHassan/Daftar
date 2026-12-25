#!/usr/bin/env python3
"""بيظبط ملفات أندرويد اللي Capacitor بيولّدها في CI:

- versionCode / versionName من أرقام الـworkflow (run_number).
- صلاحيات الإشعارات المحلية في AndroidManifest.xml
  (POST_NOTIFICATIONS + SCHEDULE_EXACT_ALARM) — بتتضاف مرة واحدة
  بس، وإعادة التشغيل ما بتكررهاش.
- أيقونة «دفتر» (v2.12.0): adaptive icon بـvector foreground
  (دفتر ورقي وكعب زيتوني ومسار نقاط) على خلفية ورقية #16130F
  + نسخة monochrome لثيم أندرويد 13، بدل أيقونة Capacitor
  الافتراضية. وأيقونات ما قبل adaptive وشاشة البداية بتتولد
  PNG من scripts/generate-icons.py لو Pillow موجودة (موجودة
  في الـworkflow) — تحذير بصوت عالي لو مش موجودة.
- لو --signing: بيضيف signingConfigs.release بيقرأ من متغيرات بيئة
  (KEYSTORE_PATH, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD) —
  كلمات السر ما بتتكتبش في الملف أبدًا، وبيوصّلها بـbuildTypes.release.

أي anchor مش موجود = فشل بصوت عالي وexit 1، مش تخطّي في صمت.
الاستخدام:
  python3 scripts/patch-android.py --version-code 42 --version-name 2.2.0 [--signing]
"""
import argparse
import math
import re
import sys
from pathlib import Path

SIGNING_BLOCK = """    signingConfigs {
        release {
            storeFile file(System.getenv("KEYSTORE_PATH"))
            storePassword System.getenv("KEYSTORE_PASSWORD")
            keyAlias System.getenv("KEY_ALIAS")
            keyPassword System.getenv("KEY_PASSWORD")
        }
    }
"""


def fail(msg):
    print(f"::error::patch-android: {msg}", file=sys.stderr)
    sys.exit(1)


def replace_once(text, pattern, repl, what):
    new, n = re.subn(pattern, repl, text, count=1)
    if n != 1:
        fail(f"anchor not found for {what} (pattern: {pattern!r}). "
             "The Capacitor android template may have changed — fix scripts/patch-android.py.")
    return new


NOTIFICATION_PERMISSIONS = [
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.SCHEDULE_EXACT_ALARM",
    # v2.24.0: ميكروفون شيت «فضّي دماغك» — تعرف صوتي على الجهاز
    "android.permission.RECORD_AUDIO",
]


def patch_manifest(mpath):
    """يضمن صلاحيات الإشعارات المحلية في الـmanifest المولّد.

    idempotent: الصلاحية الموجودة ما بتتكررش. أي anchor مفقود
    (ملف مش موجود أو مفيش وسم <manifest) = فشل بصوت عالي.
    """
    if not mpath.is_file():
        fail(f"{mpath} does not exist — did `npx cap add android` run? "
             "Notification permissions cannot be added without it.")
    mtext = mpath.read_text(encoding="utf-8")
    missing = [perm for perm in NOTIFICATION_PERMISSIONS
               if f'android:name="{perm}"' not in mtext
               and f"android:name='{perm}'" not in mtext]
    if not missing:
        print(f"patch-android: {mpath} already has notification permissions")
        return
    # حط الصلاحيات بعد وسم فتح <manifest ...> على طول
    m = re.search(r"<manifest\b[^>]*>", mtext)
    if not m:
        fail(f"anchor not found for <manifest ...> in {mpath} — "
             "cannot insert notification permissions. "
             "The Capacitor android template may have changed — "
             "fix scripts/patch-android.py.")
    block = "".join(
        f'\n    <uses-permission android:name="{perm}" />'
        for perm in missing)
    mtext = mtext[:m.end()] + block + mtext[m.end():]
    mpath.write_text(mtext, encoding="utf-8")
    print(f"patch-android: {mpath} patched "
          f"(added {', '.join(missing)})")


def patch_application_icon(mpath):
    """يفرض أيقونة دفتر صراحة في application ويعطّل Auto Backup
    للسحابة عشان البيانات تفضل محلية على الجهاز بس."""
    text = mpath.read_text(encoding="utf-8")
    def set_attr(text, attr, value):
        pat = rf'(<application\b[^>]*?)\s{attr}="[^"]*"'
        if re.search(pat, text, re.S):
            return re.sub(pat, rf'\1 {attr}="{value}"', text, count=1, flags=re.S)
        return re.sub(r'(<application\b)', rf'\1 {attr}="{value}"', text, count=1)
    text = set_attr(text, 'android:icon', '@mipmap/ic_launcher')
    text = set_attr(text, 'android:roundIcon', '@mipmap/ic_launcher_round')
    text = set_attr(text, 'android:label', 'دفتر')
    text = set_attr(text, 'android:allowBackup', 'false')
    mpath.write_text(text, encoding="utf-8")
    print("patch-android: application icon forced to @mipmap/ic_launcher (+round), allowBackup=false")

# --- أيقونة «دفتر» v2.12.0 -------------------------------------------
# هندسة العلامة بإحداثيات وحدة (0..1) — مطابقة scripts/generate-icons.py،
# عدّل الاتنين مع بعض. الـforeground vector على viewport 108 والعلامة
# مرسومة بمقياس 84 وإزاحة 12 عشان تفضل جوه منطقة أمان الـadaptive
# icon (الوسط 72) مهما كان شكل قص اللانشر.
ICON_BG = "#F6F1E7"        # كريمي — لوحة لوجو حسام الأصلي v2.36
_ICON_BOOK = (0.235, 0.175, 0.765, 0.825)
_ICON_BOOK_R = 0.055
_ICON_SPINE_X = 0.655
_ICON_STATIONS = [(0.345, 0.315), (0.545, 0.445),
                  (0.345, 0.575), (0.545, 0.705)]
_ICON_COLORS = {"page": "#FFFAF0", "ink": "#E58B4E", "olive": "#47603A",
                "olive_soft": "#E9EFDC", "amber": "#C97B1E",
                "gold": "#F0C97E", "rule": "#E3D5B8"}


def _icon_dots():
    """نقط المسار بين المحطات — نفس منحنى generate-icons.py."""
    pts = [_ICON_STATIONS[0]] + list(_ICON_STATIONS) + [_ICON_STATIONS[-1]]
    curve, steps = [], 53
    for i in range(len(pts) - 3):
        p0, p1, p2, p3 = pts[i:i + 4]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            curve.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    curve.append(_ICON_STATIONS[-1])
    dots, acc, last = [], 0.0, curve[0]
    for p in curve[1:]:
        acc += math.hypot(p[0] - last[0], p[1] - last[1])
        last = p
        if acc >= 0.052:
            acc = 0.0
            if all(math.hypot(p[0] - sx, p[1] - sy) > 0.062
                   for sx, sy in _ICON_STATIONS):
                dots.append(p)
    return dots


def _v(v):
    return 12 + 84 * v


def _f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _circle(cx, cy, r):
    return (f"M{_f(cx - r)},{_f(cy)}a{_f(r)},{_f(r)} 0 1,0 {_f(2 * r)},0"
            f"a{_f(r)},{_f(r)} 0 1,0 {_f(-2 * r)},0Z")


def _rounded_rect(x0, y0, x1, y1, r):
    return (f"M{_f(x0 + r)},{_f(y0)}H{_f(x1 - r)}"
            f"A{_f(r)},{_f(r)} 0 0 1 {_f(x1)},{_f(y0 + r)}"
            f"V{_f(y1 - r)}A{_f(r)},{_f(r)} 0 0 1 {_f(x1 - r)},{_f(y1)}"
            f"H{_f(x0 + r)}A{_f(r)},{_f(r)} 0 0 1 {_f(x0)},{_f(y1 - r)}"
            f"V{_f(y0 + r)}A{_f(r)},{_f(r)} 0 0 1 {_f(x0 + r)},{_f(y0)}Z")


def _spine():
    """الكعب: مستطيل بزوايا يمين مدوّرة بس (الشمال حد مستقيم)."""
    x0, y0, x1, y1 = (_v(_ICON_SPINE_X), _v(_ICON_BOOK[1]),
                      _v(_ICON_BOOK[2]), _v(_ICON_BOOK[3]))
    r = 84 * _ICON_BOOK_R
    return (f"M{_f(x0)},{_f(y0)}H{_f(x1 - r)}"
            f"A{_f(r)},{_f(r)} 0 0 1 {_f(x1)},{_f(y0 + r)}"
            f"V{_f(y1 - r)}A{_f(r)},{_f(r)} 0 0 1 {_f(x1 - r)},{_f(y1)}"
            f"H{_f(x0)}Z")


def _icon_paths(monochrome=False):
    """(pathData, fill, stroke, strokeWidth) — علامة اللوجو v2.35:
    شريط علامة نحاسي/ذهبي ونقطتان معيّنتان فوقه."""
    mono = "#000000"
    copper = mono if monochrome else "#E58B4E"
    gold = mono if monochrome else "#EFC886"
    def diamond(cx, cy, r):
        return (f"M{_f(cx)},{_f(cy - r)}L{_f(cx + r)},{_f(cy)}"
                f"L{_f(cx)},{_f(cy + r)}L{_f(cx - r)},{_f(cy)}Z")
    # إحداثيات viewport 108: العلامة جوه منطقة الأمان
    lx, rx = _v(0.42), _v(0.58)
    top, bot, notch = _v(0.33), _v(0.80), _v(0.70)
    w = 84 * 0.085
    return [
        (diamond(lx, _v(0.215), 84 * 0.052), gold, None, None),
        (diamond(rx, _v(0.215), 84 * 0.052), copper, None, None),
        (f"M{_f(lx)},{_f(top)}V{_f(bot)}L54,{_f(notch)}",
         "#00000000", copper, w),
        (f"M54,{_f(notch)}L{_f(rx)},{_f(bot)}V{_f(top)}",
         "#00000000", gold, w),
    ]


def _vector_xml(monochrome=False):
    lines = ['<?xml version="1.0" encoding="utf-8"?>',
             '<vector xmlns:android="http://schemas.android.com/apk/res/android"',
             '    android:width="108dp" android:height="108dp"',
             '    android:viewportWidth="108" android:viewportHeight="108">']
    for data, fill, stroke, width in _icon_paths(monochrome):
        attrs = [f'android:pathData="{data}"', f'android:fillColor="{fill}"']
        if stroke:
            attrs += [f'android:strokeColor="{stroke}"',
                      f'android:strokeWidth="{_f(width)}"',
                      'android:strokeLineCap="round"',
                      'android:strokeLineJoin="round"']
        lines.append("    <path " + " ".join(attrs) + " />")
    lines.append("</vector>")
    return "\n".join(lines) + "\n"


_ADAPTIVE_XML = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
    <monochrome android:drawable="@drawable/ic_launcher_monochrome" />
</adaptive-icon>
"""

_BACKGROUND_XML = f"""<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">{ICON_BG}</color>
</resources>
"""

_LEGACY_DENSITIES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96,
                     "xxhdpi": 144, "xxxhdpi": 192}


def _patch_legacy_pngs(res_dir):
    """أيقونات ما قبل adaptive (أندرويد < 8) وشاشة البداية PNG
    مولّدة من نفس رسم generate-icons.py — مش ملفات مرفوعة يدويًا.
    Pillow موجودة في الـworkflow؛ لو مش موجودة تحذير واضح
    والـadaptive vector شغالة على أي حال."""
    try:
        import importlib.util
        gen_path = Path(__file__).resolve().parent / "generate-icons.py"
        spec = importlib.util.spec_from_file_location("daftar_icons", gen_path)
        gen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen)
        from PIL import Image
    except ImportError as e:
        print(f"::warning::patch-android: Pillow unavailable ({e}) — "
              "legacy launcher PNGs and splash keep the Capacitor "
              "default; adaptive vector icon still applied.",
              file=sys.stderr)
        return
    nodpi = res_dir / "drawable-nodpi"
    nodpi.mkdir(parents=True, exist_ok=True)
    gen.draw_foreground(432).save(nodpi / "ic_launcher_foreground.png")
    for density, size in _LEGACY_DENSITIES.items():
        folder = res_dir / f"mipmap-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        gen.draw_mark(size).save(folder / "ic_launcher.png")
        gen.draw_round(size).save(folder / "ic_launcher_round.png")
        gen.draw_foreground(size * 108 // 48).save(
            folder / "ic_launcher_foreground.png")
    splashes = 0
    for splash in sorted(res_dir.glob("drawable*/splash.png")):
        with Image.open(splash) as old:
            width, height = old.size
        gen.draw_splash(width, height).save(splash)
        splashes += 1
    print(f"patch-android: legacy launcher PNGs regenerated "
          f"({len(_LEGACY_DENSITIES)} densities), {splashes} splash "
          "image(s) redrawn on warm paper")


def _remove_conflicting_launcher_icons(res_dir):
    """يحذف ملفات أيقونة Capacitor/Android الافتراضية اللي بتتغلب على
    drawable/ic_launcher_foreground.xml في أندرويد 7+ (مثل drawable-v24)."""
    removed = []
    for pattern in (
        "drawable-*/ic_launcher_foreground.*",
        "drawable*/ic_launcher_background.*",
        "drawable*/ic_launcher_monochrome.*",
        "drawable-anydpi-*/ic_launcher_foreground.*",
        "mipmap-anydpi-v26/ic_launcher*.xml",
    ):
        for path in sorted(res_dir.glob(pattern)):
            if path.is_file():
                path.unlink()
                removed.append(str(path.relative_to(res_dir)))
    if removed:
        print("patch-android: removed conflicting launcher resources: " + ", ".join(removed))


def patch_launcher_icon(res_dir):
    """يستبدل أيقونة Capacitor الافتراضية بأيقونة دفتر."""
    if not res_dir.is_dir():
        fail(f"{res_dir} does not exist — did `npx cap add android` run? "
             "Launcher icon cannot be set without it.")
    _remove_conflicting_launcher_icons(res_dir)
    drawable = res_dir / "drawable"
    values = res_dir / "values"
    anydpi = res_dir / "mipmap-anydpi-v26"
    for folder in (drawable, values, anydpi):
        folder.mkdir(parents=True, exist_ok=True)
    # v2.36: الـforeground صورة اللوجو الأصلي PNG في drawable-nodpi
    # (بيتولد في _patch_legacy_pngs) — مفيش vector تقريبي جنبه.
    stale_fg = drawable / "ic_launcher_foreground.xml"
    if stale_fg.exists():
        stale_fg.unlink()
    (drawable / "ic_launcher_monochrome.xml").write_text(
        _vector_xml(monochrome=True), encoding="utf-8")
    (values / "ic_launcher_background.xml").write_text(
        _BACKGROUND_XML, encoding="utf-8")
    (anydpi / "ic_launcher.xml").write_text(_ADAPTIVE_XML, encoding="utf-8")
    (anydpi / "ic_launcher_round.xml").write_text(
        _ADAPTIVE_XML, encoding="utf-8")
    if (res_dir / "drawable-v24" / "ic_launcher_foreground.xml").exists():
        fail("drawable-v24/ic_launcher_foreground.xml still exists after cleanup!")
    if (res_dir / "drawable" / "ic_launcher_background.xml").exists():
        fail("drawable/ic_launcher_background.xml still exists after cleanup!")
    _patch_legacy_pngs(res_dir)
    print(f"patch-android: launcher icon set in {res_dir} "
          f"(adaptive vector + {ICON_BG} background + monochrome)")


def _draw_widget_previews(res_dir):
    """يولّد معاينات PNG حقيقية للـwidgets في drawable-nodpi
    عشان منتقي الـwidgets في أندرويد ما يطلعهاش مربعات بيضاء فاضية."""
    drawable = res_dir / "drawable"
    for stale in sorted(drawable.glob("daftar_widget_preview_*.xml")):
        stale.unlink()
    nodpi = res_dir / "drawable-nodpi"
    nodpi.mkdir(parents=True, exist_ok=True)
    try:
        import importlib.util
        gen_path = Path(__file__).resolve().parent / "generate-icons.py"
        spec = importlib.util.spec_from_file_location("daftar_icons", gen_path)
        gen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen)
        from PIL import Image, ImageDraw
    except ImportError as e:
        print(f"::warning::patch-android: Pillow unavailable ({e}) — "
              "falling back to vector XML widget previews.", file=sys.stderr)
        for name, w, h, rows in (
            ("daftar_widget_preview_2x2", 160, 160, 3),
            ("daftar_widget_preview_4x2", 320, 160, 3),
            ("daftar_widget_preview_4x3", 320, 240, 5),
            ("daftar_widget_preview_capture", 320, 110, 2),
            ("daftar_widget_preview_agenda", 320, 160, 3),
            ("daftar_widget_preview_focus", 160, 160, 3),
            ("daftar_widget_preview_line", 320, 80, 1),
        ):
            bars = "".join(
                f'<path android:pathData="M18,{44 + i * 24}h{w - 36 - (i % 2) * 46}v12h-{w - 36 - (i % 2) * 46}Z" '
                f'android:fillColor="#{"5C7A45" if i == 0 else "D8C9A8"}"/>'
                for i in range(rows)
            )
            (drawable / f"{name}.xml").write_text(
                f'<?xml version="1.0" encoding="utf-8"?>\n'
                f'<vector xmlns:android="http://schemas.android.com/apk/res/android" '
                f'android:width="{w}dp" android:height="{h}dp" '
                f'android:viewportWidth="{w}" android:viewportHeight="{h}">'
                f'<path android:pathData="M18,0h{w-36}a18,18 0 0 1 18,18v{h-36}'
                f'a18,18 0 0 1 -18,18h-{w-36}a18,18 0 0 1 -18,-18v-{h-36}'
                f'a18,18 0 0 1 18,-18Z" android:fillColor="#16130F" '
                f'android:strokeColor="#3D3325" android:strokeWidth="2"/>'
                f'<path android:pathData="M{w-96},14h78v16h-78Z" android:fillColor="#E58B4E"/>'
                f'{bars}</vector>\n', encoding="utf-8")
        return

    paper = (22, 19, 15, 255)
    card = (29, 25, 19, 255)
    border = (61, 51, 37, 255)
    ink = (246, 239, 224, 255)
    olive = (229, 139, 78, 255)
    olive_soft = (46, 33, 20, 255)
    amber = (239, 200, 134, 255)
    rule = (44, 38, 28, 255)

    specs = (
        ("daftar_widget_preview_2x2", 320, 320, 3),
        ("daftar_widget_preview_4x2", 640, 320, 3),
        ("daftar_widget_preview_4x3", 640, 480, 5),
        ("daftar_widget_preview_capture", 640, 320, 2),
        ("daftar_widget_preview_agenda", 640, 320, 3),
        ("daftar_widget_preview_focus", 320, 320, 3),
        ("daftar_widget_preview_line", 640, 160, 1),
    )
    for name, w, h, rows in specs:
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([4, 4, w - 5, h - 5], radius=44, fill=paper, outline=border, width=4)
        # Header badge + Daftar mark on right (RTL)
        mark_sz = 64
        mark = gen.draw_mark(mark_sz, background=False)
        img.alpha_composite(mark, (w - mark_sz - 28, 26))
        title_w = 130 if w == 320 else 230
        d.rounded_rectangle([w - mark_sz - 40 - title_w, 40, w - mark_sz - 40, 62], radius=11, fill=ink)
        # Compact olive pill on left
        d.rounded_rectangle([28, 38, 108, 66], radius=14, fill=olive_soft, outline=olive, width=2)
        d.rounded_rectangle([42, 48, 94, 56], radius=4, fill=olive)
        # Progress strip
        bar_y = 104
        d.rounded_rectangle([28, bar_y, w - 28, bar_y + 12], radius=6, fill=rule)
        d.rounded_rectangle([int(w * 0.36), bar_y, w - 28, bar_y + 12], radius=6, fill=olive)
        # Content row cards
        y = 136
        row_h = max(44, (h - y - 28 - (rows - 1) * 14) // rows)
        for i in range(rows):
            d.rounded_rectangle([28, y, w - 28, y + row_h], radius=16, fill=card, outline=rule, width=2)
            dot_c = amber if i == 0 else olive
            cy = y + row_h // 2
            d.ellipse([w - 64, cy - 10, w - 44, cy + 10], fill=dot_c)
            lw = w - 120 - (i % 2) * (60 if w == 320 else 130)
            lx = max(46, w - 78 - lw)
            d.rounded_rectangle([lx, cy - 8, w - 78, cy + 8], radius=8, fill=ink if i == 0 else olive)
            y += row_h + 14
        img.save(nodpi / f"{name}.png")
    print("patch-android: raster PNG widget previews generated in drawable-nodpi/")


# --- Widgets دفتر v2.18.0: مهام/عادات/طلبات/متابعات فقط — ممنوع أي رقم مالي ---
_WIDGET_THEMES = {
    "copper_light": ("#F6F1E7", "#E3D5BD"),
    "copper_dark":  ("#16130F", "#3D3325"),
    "green_light": ("#16130F", "#3D3325"),
    "green_dark":  ("#131A16", "#2F4236"),
    "blue_light":  ("#F3F6F8", "#CFDDE7"),
    "blue_dark":   ("#101922", "#3B566E"),
    "violet_light":("#F7F4F8", "#DDD0E5"),
    "violet_dark": ("#191423", "#55436E"),
}


def patch_widgets(manifest_path, res_dir):
    root = manifest_path.parent
    java_dir = root / "java/com/hossam/daftar"
    java_dir.mkdir(parents=True, exist_ok=True)
    (java_dir / "DaftarWidgetProvider.java").write_text("""package com.hossam.daftar;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Bundle;
import android.widget.RemoteViews;

public class DaftarWidgetProvider extends AppWidgetProvider {
  protected int defaultLayout() {
    return R.layout.daftar_widget_4x2;
  }

  public static void updateAll(Context c) {
    AppWidgetManager m = AppWidgetManager.getInstance(c);
    Object[][] defs = {
      { DaftarWidget2x2.class, R.layout.daftar_widget_2x2 },
      { DaftarWidget4x2.class, R.layout.daftar_widget_4x2 },
      { DaftarWidget4x3.class, R.layout.daftar_widget_4x3 },
      { DaftarWidgetCapture.class, R.layout.daftar_widget_capture },
      { DaftarWidgetAgenda.class, R.layout.daftar_widget_agenda },
      { DaftarWidgetFocus.class, R.layout.daftar_widget_focus },
      { DaftarWidgetLine.class, R.layout.daftar_widget_line }
    };
    for (Object[] d : defs) {
      Class<?> k = (Class<?>) d[0];
      int layoutId = (Integer) d[1];
      int[] ids = m.getAppWidgetIds(new ComponentName(c, k));
      for (int id : ids) update(c, m, id, layoutId);
    }
  }

  static int col(String v, String d) {
    try { return Color.parseColor(v); } catch (Exception e) { return Color.parseColor(d); }
  }

  static int bgForTheme(String key) {
    if ("copper_dark".equals(key)) return R.drawable.daftar_widget_bg_copper_dark;
    if ("copper_light".equals(key)) return R.drawable.daftar_widget_bg_copper_light;
    if ("green_dark".equals(key)) return R.drawable.daftar_widget_bg_green_dark;
    if ("blue_light".equals(key)) return R.drawable.daftar_widget_bg_blue_light;
    if ("blue_dark".equals(key)) return R.drawable.daftar_widget_bg_blue_dark;
    if ("violet_light".equals(key)) return R.drawable.daftar_widget_bg_violet_light;
    if ("violet_dark".equals(key)) return R.drawable.daftar_widget_bg_violet_dark;
    return R.drawable.daftar_widget_bg_copper_dark;
  }

  static void update(Context c, AppWidgetManager m, int id, int fallbackLayout) {
    SharedPreferences p = c.getSharedPreferences("daftar_widget", Context.MODE_PRIVATE);
    int layout = fallbackLayout;
    String themeKey = p.getString("themeKey", "copper_dark");
    int titleColor = col(p.getString("titleColor", "#E58B4E"), "#E58B4E");
    int bodyColor = col(p.getString("bodyColor", "#47603A"), "#47603A");
    int accentColor = col(p.getString("accentColor", "#5C7A45"), "#5C7A45");
    String title = p.getString("title", "دفتر — نبض اليوم");
    String progress = p.getString("progress", "");
    String tasks = p.getString("tasks", "");
    if (tasks == null || tasks.isEmpty()) tasks = "افتح دفتر وابدأ يومك";
    String habits = p.getString("habits", "");
    String shopping = p.getString("shopping", "");
    String follow = p.getString("follow", "");

    RemoteViews v = new RemoteViews(c.getPackageName(), layout);
    v.setInt(R.id.widget_root, "setBackgroundResource", bgForTheme(themeKey));
    v.setTextViewText(R.id.widget_title, title);
    v.setTextColor(R.id.widget_title, titleColor);
    String metaText = (progress != null && !progress.isEmpty()) ? ("عادات: " + progress) : "يومك محلي";
    v.setTextViewText(R.id.widget_meta, metaText);
    v.setTextColor(R.id.widget_meta, accentColor);

    String agenda = p.getString("agenda", "");
    String tasksLeft = p.getString("tasksLeft", "0");
    String dateLabel = p.getString("dateLabel", "");
    String dayPct = p.getString("dayPct", "0");
    if (layout == R.layout.daftar_widget_capture) {
      v.setTextViewText(R.id.widget_title, "سجل مهمة، فكرة، طلب…");
      v.setTextColor(R.id.widget_title, titleColor);
    } else if (layout == R.layout.daftar_widget_agenda) {
      v.setTextViewText(R.id.widget_title, "المواعيد القادمة — الأجندة");
      v.setTextColor(R.id.widget_title, titleColor);
      v.setTextViewText(R.id.widget_meta, dateLabel.isEmpty() ? "اليوم" : dateLabel);
      v.setTextColor(R.id.widget_meta, accentColor);
      String body = agenda.isEmpty() ? "مفيش مواعيد جاية — دوس وضيف موعد" : agenda;
      if (!follow.isEmpty()) body = body + "\\nمتابعة: " + follow.replace("\\n", "، ");
      v.setTextViewText(R.id.widget_body, body);
      v.setTextColor(R.id.widget_body, bodyColor);
    } else if (layout == R.layout.daftar_widget_focus) {
      String first = tasks.split("\\n")[0];
      v.setTextViewText(R.id.widget_title, "المهمة الحالية");
      v.setTextColor(R.id.widget_title, titleColor);
      v.setTextViewText(R.id.widget_body, first + (shopping.isEmpty() ? "" : "\\nطلبات: " + shopping.replace("\\n", " • ")));
      v.setTextColor(R.id.widget_body, bodyColor);
      v.setTextViewText(R.id.widget_meta, "تم الإنجاز ✓");
      v.setTextColor(R.id.widget_meta, titleColor);
    } else if (layout == R.layout.daftar_widget_line) {
      v.setTextViewText(R.id.widget_title, "باقي " + tasksLeft + " مهام · " + dayPct + "% من اليوم");
      v.setTextColor(R.id.widget_title, titleColor);
      v.setTextViewText(R.id.widget_meta, dateLabel);
      v.setTextColor(R.id.widget_meta, accentColor);
    } else if (layout == R.layout.daftar_widget_4x3) {
      v.setTextViewText(R.id.widget_tasks, "مهام\\n" + tasks);
      v.setTextColor(R.id.widget_tasks, titleColor);
      v.setTextViewText(R.id.widget_habits, "عادات: " + (habits.isEmpty() ? "—" : habits.replace("\\n", " • ")));
      v.setTextColor(R.id.widget_habits, bodyColor);
      v.setTextViewText(R.id.widget_shopping, "طلبات: " + (shopping.isEmpty() ? "—" : shopping.replace("\\n", " • ")));
      v.setTextColor(R.id.widget_shopping, bodyColor);
      v.setTextViewText(R.id.widget_follow, "أجندة: " + (agenda.isEmpty() ? "—" : agenda.replace("\\n", " • ")));
      v.setTextColor(R.id.widget_follow, bodyColor);
    } else if (layout == R.layout.daftar_widget_2x2) {
      v.setTextViewText(R.id.widget_title, "العادات اليومية");
      v.setTextColor(R.id.widget_title, titleColor);
      v.setTextViewText(R.id.widget_body, habits.isEmpty() ? "افتح دفتر وابدأ عادة" : habits);
      v.setTextColor(R.id.widget_body, bodyColor);
    } else {
      /* يومي 4x2: نبض اليوم + مهام */
      v.setTextViewText(R.id.widget_pct, dayPct + "%");
      v.setTextColor(R.id.widget_pct, titleColor);
      v.setTextViewText(R.id.widget_meta, dateLabel.isEmpty() ? metaText : dateLabel);
      v.setTextColor(R.id.widget_meta, accentColor);
      v.setTextViewText(R.id.widget_body, tasks);
      v.setTextColor(R.id.widget_body, bodyColor);
    }

    Intent i = new Intent(c, MainActivity.class);
    PendingIntent pi = PendingIntent.getActivity(c, id, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    v.setOnClickPendingIntent(R.id.widget_root, pi);
    m.updateAppWidget(id, v);
  }

  @Override
  public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
    for (int id : ids) update(c, m, id, defaultLayout());
  }

  @Override
  public void onAppWidgetOptionsChanged(Context c, AppWidgetManager m, int id, Bundle newOptions) {
    super.onAppWidgetOptionsChanged(c, m, id, newOptions);
    update(c, m, id, defaultLayout());
  }
}
""", encoding="utf-8")
    (java_dir / "DaftarWidgetPlugin.java").write_text("""package com.hossam.daftar;
import android.content.Context;
import android.content.SharedPreferences;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "DaftarWidget")
public class DaftarWidgetPlugin extends Plugin {
  @PluginMethod
  public void setSummary(PluginCall call) {
    SharedPreferences.Editor e = getContext().getSharedPreferences("daftar_widget", Context.MODE_PRIVATE).edit();
    e.putString("title", call.getString("title", "دفتر — نبض اليوم"));
    e.putString("tasks", call.getString("tasks", ""));
    e.putString("habits", call.getString("habits", ""));
    e.putString("shopping", call.getString("shopping", ""));
    e.putString("follow", call.getString("follow", ""));
    e.putString("progress", call.getString("progress", ""));
    e.putString("agenda", call.getString("agenda", ""));
    e.putString("dateLabel", call.getString("dateLabel", ""));
    e.putString("dayPct", call.getString("dayPct", "0"));
    e.putString("tasksLeft", call.getString("tasksLeft", "0"));
    e.putString("themeKey", call.getString("themeKey", "copper_dark"));
    e.putString("titleColor", call.getString("titleColor", "#E58B4E"));
    e.putString("bodyColor", call.getString("bodyColor", "#47603A"));
    e.putString("accentColor", call.getString("accentColor", "#5C7A45"));
    e.apply();
    DaftarWidgetProvider.updateAll(getContext());
    call.resolve();
  }
}
""", encoding="utf-8")
    layout = res_dir / "layout"
    drawable = res_dir / "drawable"
    xml = res_dir / "xml"
    xml_v31 = res_dir / "xml-v31"
    values = res_dir / "values"
    for folder in (layout, drawable, xml, xml_v31, values):
        folder.mkdir(parents=True, exist_ok=True)

    for key, (solid, stroke) in _WIDGET_THEMES.items():
        (drawable / f"daftar_widget_bg_{key}.xml").write_text(
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">'
            f'<corners android:radius="22dp"/>'
            f'<solid android:color="{solid}"/>'
            f'<stroke android:width="1dp" android:color="{stroke}"/>'
            f'</shape>\n', encoding="utf-8")
    (drawable / "daftar_widget_bg.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">'
        '<corners android:radius="22dp"/>'
        '<solid android:color="#16130F"/>'
        '<stroke android:width="1dp" android:color="#3D3325"/>'
        '</shape>\n', encoding="utf-8")

    (drawable / "daftar_widget_chip_accent.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <corners android:radius="18dp"/>
    <solid android:color="#E58B4E"/>
</shape>
""", encoding="utf-8")
    (drawable / "daftar_widget_chip.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">'
        '<corners android:radius="14dp"/>'
        '<solid android:color="#2A2118"/>'
        '<stroke android:width="1dp" android:color="#E58B4E"/>'
        '</shape>\n', encoding="utf-8")
    (drawable / "daftar_widget_mic.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">'
        '<solid android:color="#E58B4E"/>'
        '</shape>\n', encoding="utf-8")
    (drawable / "daftar_widget_ring.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="ring" '
        'android:innerRadiusRatio="2.6" android:thicknessRatio="9" android:useLevel="false">'
        '<solid android:color="#E58B4E"/>'
        '</shape>\n', encoding="utf-8")

    _draw_widget_previews(res_dir)

    (layout / "daftar_widget_2x2.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:layoutDirection="rtl"
    android:padding="14dp"
    android:background="@drawable/daftar_widget_bg">
    <TextView
        android:id="@+id/widget_title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="العادات اليومية"
        android:textColor="#E58B4E"
        android:textSize="15sp"
        android:textStyle="bold"
        android:singleLine="true"
        android:ellipsize="end"/>
    <TextView
        android:id="@+id/widget_meta"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="2dp"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="يومك محلي"
        android:textColor="#EFC886"
        android:textSize="11sp"
        android:textStyle="bold"
        android:singleLine="true"
        android:ellipsize="end"/>
    <TextView
        android:id="@+id/widget_body"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:layout_marginTop="8dp"
        android:gravity="start|top"
        android:textDirection="rtl"
        android:text="افتح دفتر وابدأ عادة"
        android:textColor="#F6EFE0"
        android:textSize="13sp"
        android:lineSpacingExtra="5dp"
        android:maxLines="4"
        android:ellipsize="end"/>
</LinearLayout>
""", encoding="utf-8")
    (layout / "daftar_widget_4x2.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="horizontal"
    android:layoutDirection="rtl"
    android:padding="16dp"
    android:background="@drawable/daftar_widget_bg">
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="match_parent"
        android:layout_weight="1"
        android:orientation="vertical">
        <TextView
            android:id="@+id/widget_title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:gravity="start"
            android:textDirection="rtl"
            android:text="دفتر — نبض اليوم"
            android:textColor="#E58B4E"
            android:textSize="16sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"/>
        <TextView
            android:id="@+id/widget_meta"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="2dp"
            android:gravity="start"
            android:textDirection="rtl"
            android:text="اليوم"
            android:textColor="#EFC886"
            android:textSize="12sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"/>
        <TextView
            android:id="@+id/widget_body"
            android:layout_width="match_parent"
            android:layout_height="0dp"
            android:layout_weight="1"
            android:layout_marginTop="6dp"
            android:gravity="start|top"
            android:textDirection="rtl"
            android:text="مهام اليوم"
            android:textColor="#F6EFE0"
            android:textSize="13sp"
            android:lineSpacingExtra="3dp"
            android:maxLines="3"
            android:ellipsize="end"/>
    </LinearLayout>
    <FrameLayout
        android:layout_width="84dp"
        android:layout_height="84dp"
        android:layout_gravity="center_vertical"
        android:layout_marginStart="12dp">
        <View
            android:layout_width="84dp"
            android:layout_height="84dp"
            android:background="@drawable/daftar_widget_ring"/>
        <TextView
            android:id="@+id/widget_pct"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:gravity="center"
            android:text="0%"
            android:textColor="#F6EFE0"
            android:textSize="19sp"
            android:textStyle="bold"
            android:singleLine="true"/>
    </FrameLayout>
</LinearLayout>
""", encoding="utf-8")
    (layout / "daftar_widget_4x3.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:layoutDirection="rtl"
    android:padding="16dp"
    android:background="@drawable/daftar_widget_bg">
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:gravity="center_vertical">
        <TextView
            android:id="@+id/widget_title"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="start"
            android:textDirection="rtl"
            android:text="دفتر — نبض اليوم"
            android:textColor="#E58B4E"
            android:textSize="17sp"
            android:textStyle="bold"
            android:maxLines="1"/>
        <TextView
            android:id="@+id/widget_meta"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textDirection="rtl"
            android:text="يومك محلي"
            android:textColor="#5C7A45"
            android:textSize="12sp"
            android:textStyle="bold"
            android:maxLines="1"/>
    </LinearLayout>
    <TextView
        android:id="@+id/widget_tasks"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="10dp"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="مهام\\nافتح دفتر وابدأ يومك"
        android:textColor="#E58B4E"
        android:textSize="14sp"
        android:lineSpacingExtra="2dp"
        android:maxLines="4"/>
    <TextView
        android:id="@+id/widget_habits"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="8dp"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="عادات: —"
        android:textColor="#47603A"
        android:textSize="13sp"
        android:maxLines="2"/>
    <TextView
        android:id="@+id/widget_shopping"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="طلبات: —"
        android:textColor="#47603A"
        android:textSize="13sp"
        android:maxLines="2"/>
    <TextView
        android:id="@+id/widget_follow"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="متابعات: —"
        android:textColor="#47603A"
        android:textSize="13sp"
        android:maxLines="2"/>
</LinearLayout>
""", encoding="utf-8")

    (layout / "daftar_widget_capture.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:layoutDirection="rtl"
    android:padding="12dp"
    android:background="@drawable/daftar_widget_bg">
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:gravity="center_vertical">
        <TextView
            android:id="@+id/widget_title"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="start"
            android:textDirection="rtl"
            android:text="سجل مهمة، فكرة، طلب…"
            android:textColor="#F6EFE0"
            android:textSize="15sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"/>
        <TextView
            android:layout_width="44dp"
            android:layout_height="44dp"
            android:gravity="center"
            android:text="🎙"
            android:textSize="18sp"
            android:background="@drawable/daftar_widget_mic"/>
    </LinearLayout>
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="10dp"
        android:orientation="horizontal">
        <TextView
            android:layout_width="0dp"
            android:layout_height="36dp"
            android:layout_weight="1"
            android:gravity="center"
            android:textDirection="rtl"
            android:text="✓ مهمة"
            android:textColor="#F6EFE0"
            android:textSize="13sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"
            android:background="@drawable/daftar_widget_chip"/>
        <TextView
            android:layout_width="0dp"
            android:layout_height="36dp"
            android:layout_weight="1"
            android:layout_marginStart="8dp"
            android:gravity="center"
            android:textDirection="rtl"
            android:text="✎ ملاحظة"
            android:textColor="#F6EFE0"
            android:textSize="13sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"
            android:background="@drawable/daftar_widget_chip"/>
        <TextView
            android:layout_width="0dp"
            android:layout_height="36dp"
            android:layout_weight="1"
            android:layout_marginStart="8dp"
            android:gravity="center"
            android:textDirection="rtl"
            android:text="▦ موعد"
            android:textColor="#F6EFE0"
            android:textSize="13sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"
            android:background="@drawable/daftar_widget_chip"/>
        <TextView
            android:layout_width="0dp"
            android:layout_height="36dp"
            android:layout_weight="1"
            android:layout_marginStart="8dp"
            android:gravity="center"
            android:textDirection="rtl"
            android:text="🛒 طلبات"
            android:textColor="#F6EFE0"
            android:textSize="13sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"
            android:background="@drawable/daftar_widget_chip"/>
    </LinearLayout>
</LinearLayout>
""", encoding="utf-8")
    (layout / "daftar_widget_agenda.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:layoutDirection="rtl"
    android:padding="16dp"
    android:background="@drawable/daftar_widget_bg">
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="horizontal"
        android:gravity="center_vertical">
        <TextView
            android:id="@+id/widget_title"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:gravity="start"
            android:textDirection="rtl"
            android:text="المواعيد القادمة — الأجندة"
            android:textColor="#E58B4E"
            android:textSize="16sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"/>
        <TextView
            android:id="@+id/widget_meta"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:textDirection="rtl"
            android:text="اليوم"
            android:textColor="#EFC886"
            android:textSize="12sp"
            android:textStyle="bold"
            android:singleLine="true"
            android:ellipsize="end"/>
    </LinearLayout>
    <TextView
        android:id="@+id/widget_body"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:layout_marginTop="8dp"
        android:gravity="start|top"
        android:textDirection="rtl"
        android:text="مفيش مواعيد جاية"
        android:textColor="#F6EFE0"
        android:textSize="14sp"
        android:lineSpacingExtra="5dp"
        android:maxLines="4"
        android:ellipsize="end"/>
</LinearLayout>
""", encoding="utf-8")

    (layout / "daftar_widget_focus.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:layoutDirection="rtl"
    android:padding="14dp"
    android:background="@drawable/daftar_widget_bg">
    <TextView
        android:id="@+id/widget_title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="المهمة الحالية"
        android:textColor="#E58B4E"
        android:textSize="13sp"
        android:textStyle="bold"
        android:singleLine="true"
        android:ellipsize="end"/>
    <TextView
        android:id="@+id/widget_body"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:layout_marginTop="6dp"
        android:gravity="start|top"
        android:textDirection="rtl"
        android:text="افتح دفتر وابدأ"
        android:textColor="#F6EFE0"
        android:textSize="15sp"
        android:textStyle="bold"
        android:lineSpacingExtra="5dp"
        android:maxLines="4"
        android:ellipsize="end"/>
    <TextView
        android:id="@+id/widget_meta"
        android:layout_width="wrap_content"
        android:layout_height="36dp"
        android:gravity="center"
        android:paddingLeft="14dp"
        android:paddingRight="14dp"
        android:textDirection="rtl"
        android:text="تم الإنجاز ✓"
        android:textColor="#14100C"
        android:textSize="13sp"
        android:textStyle="bold"
        android:singleLine="true"
        android:background="@drawable/daftar_widget_chip_accent"/>
</LinearLayout>
""", encoding="utf-8")
    (layout / "daftar_widget_line.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:layoutDirection="rtl"
    android:gravity="center_vertical"
    android:padding="14dp"
    android:background="@drawable/daftar_widget_bg">
    <TextView
        android:id="@+id/widget_title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="باقي مهام النهاردة"
        android:textColor="#E58B4E"
        android:textSize="15sp"
        android:textStyle="bold"
        android:singleLine="true"
        android:ellipsize="end"/>
    <TextView
        android:id="@+id/widget_meta"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="3dp"
        android:gravity="start"
        android:textDirection="rtl"
        android:text="سطر اليوم"
        android:textColor="#EFC886"
        android:textSize="12sp"
        android:singleLine="true"
        android:ellipsize="end"/>
</LinearLayout>
""", encoding="utf-8")

    widget_specs = (
        ("DaftarWidget2x2", "daftar_widget_2x2", "2×2", 110, 110, 2, 2),
        ("DaftarWidget4x2", "daftar_widget_4x2", "4×2", 250, 110, 4, 2),
        ("DaftarWidget4x3", "daftar_widget_4x3", "4×3", 250, 180, 4, 3),
        ("DaftarWidgetCapture", "daftar_widget_capture", "التقاط سريع 4×1", 250, 110, 4, 1),
        ("DaftarWidgetAgenda", "daftar_widget_agenda", "أجندة 4×2", 250, 110, 4, 2),
        ("DaftarWidgetFocus", "daftar_widget_focus", "التركيز 2×2", 110, 110, 2, 2),
        ("DaftarWidgetLine", "daftar_widget_line", "سطر اليوم 2×1", 180, 50, 2, 1),
    )
    for cls, name, label, w, h, cw, ch in widget_specs:
        preview_name = name.replace("daftar_widget", "daftar_widget_preview")
        (xml / f"{name}.xml").write_text(
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android" '
            f'android:minWidth="{w}dp" android:minHeight="{h}dp" '
            f'android:targetCellWidth="{cw}" android:targetCellHeight="{ch}" '
            f'android:updatePeriodMillis="1800000" '
            f'android:initialLayout="@layout/{name}" '
            f'android:previewImage="@drawable/{preview_name}" '
            f'android:description="@string/daftar_widget_desc" '
            f'android:resizeMode="horizontal|vertical" '
            f'android:widgetCategory="home_screen"/>\n', encoding="utf-8")
        (xml_v31 / f"{name}.xml").write_text(
            f'<?xml version="1.0" encoding="utf-8"?>\n'
            f'<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android" '
            f'android:minWidth="{w}dp" android:minHeight="{h}dp" '
            f'android:targetCellWidth="{cw}" android:targetCellHeight="{ch}" '
            f'android:updatePeriodMillis="1800000" '
            f'android:initialLayout="@layout/{name}" '
            f'android:previewLayout="@layout/{name}" '
            f'android:previewImage="@drawable/{preview_name}" '
            f'android:description="@string/daftar_widget_desc" '
            f'android:resizeMode="horizontal|vertical" '
            f'android:widgetCategory="home_screen"/>\n', encoding="utf-8")
        (java_dir / f"{cls}.java").write_text(
            f"package com.hossam.daftar;\n"
            f"public class {cls} extends DaftarWidgetProvider {{\n"
            f"  @Override protected int defaultLayout() {{ return R.layout.{name}; }}\n"
            f"}}\n", encoding="utf-8")

    (values / "daftar_widget_strings.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<resources><string name="daftar_widget_desc">مهام وعادات وطلبات ومتابعات دفتر — من غير أي أرقام مالية</string></resources>\n',
        encoding="utf-8")

    mtext = manifest_path.read_text(encoding="utf-8")
    if "DaftarWidget2x2" not in mtext:
        receivers = "".join(
            f'<receiver android:name=".{cls}" android:exported="true" android:label="دفتر {label}">'
            f'<intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE"/></intent-filter>'
            f'<meta-data android:name="android.appwidget.provider" android:resource="@xml/{name}"/></receiver>'
            for cls, name, label, *_ in widget_specs
        )
        mtext = mtext.replace("</application>", receivers + "</application>")
        manifest_path.write_text(mtext, encoding="utf-8")
    main = java_dir / "MainActivity.java"
    if main.is_file():
        mt = main.read_text(encoding="utf-8")
        if "DaftarWidgetPlugin" not in mt:
            mt = mt.replace("super.onCreate(savedInstanceState);",
                            "registerPlugin(DaftarWidgetPlugin.class);\n        super.onCreate(savedInstanceState);")
            main.write_text(mt, encoding="utf-8")
    print("patch-android: Daftar widgets day/capture/habits/agenda/focus/line/full installed (PNG previews + xml-v31 + themed bg, no money data)")


# --- تعرف صوتي عربي أصلي v2.24.0 ---------------------------------------
# بلجن Capacitor محلي على SpeechRecognizer بتاع الجهاز نفسه.
# يفضّل on-device/offline لو متاح، ومفيش صوت بيروح لسيرفر من عندنا.
# إذن RECORD_AUDIO بيطلب أول دوسة على الميكروفون بس.

def patch_speech(manifest_path):
    root = manifest_path.parent
    java_dir = root / "java/com/hossam/daftar"
    java_dir.mkdir(parents=True, exist_ok=True)
    (java_dir / "DaftarSpeechPlugin.java").write_text("""package com.hossam.daftar;

import android.Manifest;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;

import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

import java.util.ArrayList;

@CapacitorPlugin(
    name = "DaftarSpeech",
    permissions = {
        @Permission(strings = { Manifest.permission.RECORD_AUDIO }, alias = "microphone")
    }
)
public class DaftarSpeechPlugin extends Plugin {
  private SpeechRecognizer recognizer;
  private boolean listening = false;
  /* v2.26: محاولات متدرجة — on-device ar-EG، ثم خدمة الجهاز ar-EG،
     ثم ar، ثم لغة الجهاز الافتراضية. فرض ar-EG + offline بس كان
     بيخلي خدمة الجهاز ترفض على موبايلات العربي شغال فيها في الكيبورد. */
  private int attempt = 0;
  private boolean heardSpeech = false;

  @PluginMethod
  public void available(PluginCall call) {
    JSObject ret = new JSObject();
    ret.put("available", SpeechRecognizer.isRecognitionAvailable(getContext()));
    call.resolve(ret);
  }

  @PluginMethod
  public void start(PluginCall call) {
    if (getPermissionState("microphone") != PermissionState.GRANTED) {
      requestPermissionForAlias("microphone", call, "microphonePermissionCallback");
      return;
    }
    begin(call);
  }

  @PermissionCallback
  public void microphonePermissionCallback(PluginCall call) {
    if (getPermissionState("microphone") == PermissionState.GRANTED) {
      begin(call);
    } else {
      call.reject("permission-denied", "permission-denied");
    }
  }

  private void emitState(boolean on) {
    listening = on;
    JSObject data = new JSObject();
    data.put("listening", on);
    notifyListeners("speechState", data);
  }

  private void emitError(String code) {
    emitState(false);
    JSObject data = new JSObject();
    data.put("code", code);
    notifyListeners("speechError", data);
    destroyRecognizer();
  }

  private void destroyRecognizer() {
    if (recognizer != null) {
      try { recognizer.destroy(); } catch (Exception ignored) {}
      recognizer = null;
    }
  }

  private String errorCode(int error) {
    switch (error) {
      case SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS: return "permission-denied";
      case SpeechRecognizer.ERROR_NO_MATCH: return "no-speech";
      case SpeechRecognizer.ERROR_SPEECH_TIMEOUT: return "speech-timeout";
      case SpeechRecognizer.ERROR_NETWORK: return "network";
      case SpeechRecognizer.ERROR_NETWORK_TIMEOUT: return "network-timeout";
      case SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED: return "language-not-supported";
      case SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE: return "language-unavailable";
      case SpeechRecognizer.ERROR_RECOGNIZER_BUSY: return "busy";
      case SpeechRecognizer.ERROR_CLIENT: return "client";
      case SpeechRecognizer.ERROR_SERVER: return "server";
      default: return "unavailable";
    }
  }

  private void begin(final PluginCall call) {
    attempt = 0;
    heardSpeech = false;
    getActivity().runOnUiThread(() -> {
      if (!SpeechRecognizer.isRecognitionAvailable(getContext())) {
        call.reject("unavailable", "unavailable");
        return;
      }
      startAttempt();
      JSObject ret = new JSObject();
      ret.put("started", true);
      call.resolve(ret);
    });
  }

  private boolean shouldRetry(int error) {
    if (attempt >= 3 || heardSpeech) return false;
    switch (error) {
      case SpeechRecognizer.ERROR_LANGUAGE_NOT_SUPPORTED:
      case SpeechRecognizer.ERROR_LANGUAGE_UNAVAILABLE:
      case SpeechRecognizer.ERROR_CLIENT:
      case SpeechRecognizer.ERROR_SERVER:
      case SpeechRecognizer.ERROR_NETWORK:
      case SpeechRecognizer.ERROR_NETWORK_TIMEOUT:
        return true;
      case SpeechRecognizer.ERROR_NO_MATCH:
        /* نموذج العربي على الجهاز ممكن يكون مش نازل: جرّب خدمة الجهاز مرة */
        return attempt == 0;
      default:
        return false;
    }
  }

  private void startAttempt() {
    destroyRecognizer();
    try {
      if (attempt == 0 && Build.VERSION.SDK_INT >= 31
          && SpeechRecognizer.isOnDeviceRecognitionAvailable(getContext())) {
        recognizer = SpeechRecognizer.createOnDeviceSpeechRecognizer(getContext());
      } else {
        recognizer = SpeechRecognizer.createSpeechRecognizer(getContext());
      }
    } catch (Exception e) {
      if (attempt < 3) { attempt++; startAttempt(); }
      else emitError("unavailable");
      return;
    }
    recognizer.setRecognitionListener(new RecognitionListener() {
      @Override public void onReadyForSpeech(Bundle params) { emitState(true); }
      @Override public void onBeginningOfSpeech() { heardSpeech = true; }
      @Override public void onRmsChanged(float rmsdB) {}
      @Override public void onBufferReceived(byte[] buffer) {}
      @Override public void onEndOfSpeech() {}
      @Override public void onError(int error) {
        if (shouldRetry(error)) {
          attempt++;
          heardSpeech = false;
          startAttempt();
        } else {
          emitError(errorCode(error));
        }
      }
      @Override public void onResults(Bundle results) {
        ArrayList<String> matches =
            results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
        emitState(false);
        if (matches != null && !matches.isEmpty()
            && matches.get(0) != null && !matches.get(0).trim().isEmpty()) {
          JSObject data = new JSObject();
          data.put("text", matches.get(0));
          notifyListeners("speechResult", data);
        } else if (shouldRetry(SpeechRecognizer.ERROR_NO_MATCH)) {
          attempt++;
          heardSpeech = false;
          startAttempt();
          return;
        } else {
          JSObject data = new JSObject();
          data.put("code", "no-speech");
          notifyListeners("speechError", data);
        }
        destroyRecognizer();
      }
      @Override public void onPartialResults(Bundle partialResults) {}
      @Override public void onEvent(int eventType, Bundle params) {}
    });
    Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
    intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
        RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
    /* ar-EG ثم ar ثم افتراضي الجهاز — من غير فرض لغة واحدة بس */
    if (attempt <= 1) {
      intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ar-EG");
      intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, "ar-EG");
    } else if (attempt == 2) {
      intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ar");
      intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, "ar");
    }
    intent.putExtra(RecognizerIntent.EXTRA_ONLY_RETURN_LANGUAGE_PREFERENCE, false);
    intent.putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, attempt == 0);
    intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1);
    intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, false);
    try {
      recognizer.startListening(intent);
      emitState(true);
    } catch (Exception e) {
      if (attempt < 3) { attempt++; startAttempt(); }
      else emitError("unavailable");
    }
  }

  @PluginMethod
  public void stop(PluginCall call) {
    getActivity().runOnUiThread(() -> {
      if (recognizer != null) {
        try { recognizer.stopListening(); } catch (Exception ignored) {}
      }
      emitState(false);
      call.resolve();
    });
  }

  @Override
  protected void handleOnDestroy() {
    destroyRecognizer();
    super.handleOnDestroy();
  }
}
""", encoding="utf-8")

    # queries لخدمة التعرف الصوتي (أندرويد 11+ package visibility)
    mtext = manifest_path.read_text(encoding="utf-8")
    if "android.speech.RecognitionService" not in mtext:
        queries = ('    <queries>'
                   '<intent><action android:name="android.speech.RecognitionService" /></intent>'
                   '<intent><action android:name="android.speech.action.RECOGNIZE_SPEECH" /></intent>'
                   '</queries>\n')
        mtext = mtext.replace("</manifest>", queries + "</manifest>", 1)
        manifest_path.write_text(mtext, encoding="utf-8")

    main = java_dir / "MainActivity.java"
    if main.is_file():
        mt = main.read_text(encoding="utf-8")
        if "DaftarSpeechPlugin" not in mt:
            mt = mt.replace("super.onCreate(savedInstanceState);",
                            "registerPlugin(DaftarSpeechPlugin.class);\n        super.onCreate(savedInstanceState);", 1)
            main.write_text(mt, encoding="utf-8")
    print("patch-android: DaftarSpeech native Arabic speech plugin installed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version-code", required=True, type=int)
    ap.add_argument("--version-name", required=True)
    ap.add_argument("--signing", action="store_true",
                    help="inject release signing config (env vars read at Gradle time)")
    ap.add_argument("--gradle", default="android/app/build.gradle")
    ap.add_argument("--manifest",
                    default="android/app/src/main/AndroidManifest.xml")
    ap.add_argument("--res", default=None,
                    help="android res dir (default: <manifest dir>/res)")
    args = ap.parse_args()

    path = Path(args.gradle)
    if not path.is_file():
        fail(f"{path} does not exist — did `npx cap add android` run?")
    text = path.read_text(encoding="utf-8")
    original = text

    # --- الإصدار: versionCode 1 / versionCode = 1 / versionName "1.0" / '1.0' ---
    text = replace_once(
        text, r"(?m)^(\s*versionCode\s*=?\s*)\d+",
        rf"\g<1>{args.version_code}", "versionCode")
    text = replace_once(
        text, r"""(?m)^(\s*versionName\s*=?\s*)("[^"]*"|'[^']*')""",
        rf'\g<1>"{args.version_name}"', "versionName")

    if args.signing:
        if "signingConfigs" in text:
            fail("signingConfigs already present in build.gradle — refusing to patch twice.")
        # حط بلوك التوقيع قبل buildTypes على طول (جوه android { })
        m = re.search(r"(?m)^(\s*)buildTypes\s*\{", text)
        if not m:
            fail("anchor not found for buildTypes { — cannot insert signingConfigs. "
                 "The Capacitor android template may have changed — fix scripts/patch-android.py.")
        text = text[:m.start()] + SIGNING_BLOCK + text[m.start():]
        # وصّل التوقيع بنوع البناء release
        text = replace_once(
            text, r"(buildTypes\s*\{\s*release\s*\{)",
            r"\1\n            signingConfig signingConfigs.release",
            "buildTypes.release")

    if text == original:
        fail("patch produced no changes — something is wrong.")

    path.write_text(text, encoding="utf-8")
    patch_manifest(Path(args.manifest))
    patch_application_icon(Path(args.manifest))
    res_dir = (Path(args.res) if args.res
               else Path(args.manifest).parent / "res")
    patch_launcher_icon(res_dir)
    patch_widgets(Path(args.manifest), res_dir)
    patch_speech(Path(args.manifest))
    print(f"patch-android: {path} patched "
          f"(versionCode={args.version_code}, versionName={args.version_name}, "
          f"signing={'release' if args.signing else 'none/debug'})")


if __name__ == "__main__":
    main()
