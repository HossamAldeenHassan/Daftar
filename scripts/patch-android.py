#!/usr/bin/env python3
"""بيظبط ملفات أندرويد اللي Capacitor بيولّدها في CI:

- versionCode / versionName من أرقام الـworkflow (run_number).
- صلاحيات الإشعارات المحلية في AndroidManifest.xml
  (POST_NOTIFICATIONS + SCHEDULE_EXACT_ALARM) — بتتضاف مرة واحدة
  بس، وإعادة التشغيل ما بتكررهاش.
- أيقونة «دفتر» (v2.12.0): adaptive icon بـvector foreground
  (دفتر ورقي وكعب زيتوني ومسار نقاط) على خلفية ورقية #F4ECDB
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

# --- أيقونة «دفتر» الرسمية v2.33.0 (من logo.webp / logo-source.png) -----
# أيقونة أندرويد المتكيفة بتستخدم طبقة foreground PNG شفافة في drawable-nodpi
# مولّدة من الشعار الرسمي بهوامش أمان (68% جوه 108dp) + خلفية ورق دافئ #F6F1E7
# + نسخة monochrome نظيفة لثيمات أندرويد 13+.
ICON_BG = "#F6F1E7"        # خلفية ورقية دافئة مطابقة للشعار الرسمي
_ICON_COLORS = {"paper": "#F6F1E7", "ink": "#121A22", "copper": "#D9814F",
                "gold": "#E8C17F"}


def _f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _mono_vector_xml():
    """نسخة monochrome نظيفة من شعار «دفتر» (شريط علامة مرجعية + 3 نقط ماسية + إطار)."""
    return """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <!-- 3 diamond dots -->
    <path android:fillColor="#000000"
        android:pathData="M61.5,33.5L64.5,36.5L61.5,39.5L58.5,36.5Z" />
    <path android:fillColor="#000000"
        android:pathData="M43.5,37.0L46.3,39.8L43.5,42.6L40.7,39.8Z" />
    <path android:fillColor="#000000"
        android:pathData="M37.5,37.0L40.3,39.8L37.5,42.6L34.7,39.8Z" />
    <!-- Simplified Arabic mark + notched bookmark silhouette -->
    <path android:fillColor="#000000"
        android:pathData="M71.5,44.5L76.2,41.6L80.0,44.6C82.4,46.4 83.6,49.0 83.6,52.2V56.2L80.4,59.4H70.0V54.2H78.4V52.4C78.4,50.8 77.8,49.6 76.5,48.6L71.5,44.5Z" />
    <path android:fillColor="#000000"
        android:pathData="M61.5,41.4C65.8,41.4 69.0,44.6 69.0,49.6V55.8L65.8,59.4H53.4V54.2H63.8V50.4C63.8,48.2 62.6,46.6 60.8,46.6C59.2,46.6 58.2,47.6 58.2,49.0C58.2,50.4 59.2,51.2 60.8,51.2H63.0V54.8H60.4C56.2,54.8 53.2,52.2 53.2,48.2C53.2,44.2 56.8,41.4 61.5,41.4Z" />
    <path android:fillColor="#000000"
        android:pathData="M46.4,54.2V59.4H29.4C25.6,59.4 23.4,57.2 22.8,53.6L22.2,48.8L27.2,48.0L27.8,52.2C28.0,53.6 29.0,54.2 30.4,54.2H34.6V46.0H39.8V54.2H46.4Z" />
    <path android:fillColor="#000000"
        android:pathData="M28.2,54.0C28.2,59.2 25.2,63.6 19.0,66.4L16.6,62.0C20.6,60.2 22.8,57.6 23.2,54.0H28.2Z" />
    <path android:fillColor="#000000"
        android:pathData="M47.0,52.0C49.6,52.0 51.6,54.0 51.6,56.6V68.4L47.0,64.8L42.4,68.4V56.6C42.4,54.0 44.4,52.0 47.0,52.0Z" />
</vector>
"""


def _fallback_fg_xml():
    """احتياطي vector فقط لو Pillow غير متاحة وقت البناء."""
    return """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#D9814F"
        android:pathData="M61.5,33.5L64.5,36.5L61.5,39.5L58.5,36.5Z" />
    <path android:fillColor="#D9814F"
        android:pathData="M43.5,37.0L46.3,39.8L43.5,42.6L40.7,39.8Z" />
    <path android:fillColor="#E8C17F"
        android:pathData="M37.5,37.0L40.3,39.8L37.5,42.6L34.7,39.8Z" />
    <path android:fillColor="#121A22"
        android:pathData="M71.5,44.5L76.2,41.6L80.0,44.6C82.4,46.4 83.6,49.0 83.6,52.2V56.2L80.4,59.4H70.0V54.2H78.4V52.4C78.4,50.8 77.8,49.6 76.5,48.6L71.5,44.5Z" />
    <path android:fillColor="#121A22"
        android:pathData="M61.5,41.4C65.8,41.4 69.0,44.6 69.0,49.6V55.8L65.8,59.4H53.4V54.2H63.8V50.4C63.8,48.2 62.6,46.6 60.8,46.6C59.2,46.6 58.2,47.6 58.2,49.0C58.2,50.4 59.2,51.2 60.8,51.2H63.0V54.8H60.4C56.2,54.8 53.2,52.2 53.2,48.2C53.2,44.2 56.8,41.4 61.5,41.4Z" />
    <path android:fillColor="#121A22"
        android:pathData="M46.4,54.2V59.4H29.4C25.6,59.4 23.4,57.2 22.8,53.6L22.2,48.8L27.2,48.0L27.8,52.2C28.0,53.6 29.0,54.2 30.4,54.2H34.6V46.0H39.8V54.2H46.4Z" />
    <path android:fillColor="#121A22"
        android:pathData="M28.2,54.0C28.2,59.2 25.2,63.6 19.0,66.4L16.6,62.0C20.6,60.2 22.8,57.6 23.2,54.0H28.2Z" />
    <path android:fillColor="#D9814F"
        android:pathData="M42.4,56.6C42.4,54.0 44.4,52.0 47.0,52.0V64.8L42.4,68.4Z" />
    <path android:fillColor="#E8C17F"
        android:pathData="M51.6,56.6C51.6,54.0 49.6,52.0 47.0,52.0V64.8L51.6,68.4Z" />
</vector>
"""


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
    """أيقونات ما قبل adaptive + foreground عالي الدقة + شاشة بداية داكنة دافئة
    مولّدة من الشعار الرسمي عبر generate-icons.py."""
    try:
        import importlib.util
        gen_path = Path(__file__).resolve().parent / "generate-icons.py"
        spec = importlib.util.spec_from_file_location("daftar_icons", gen_path)
        gen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen)
        from PIL import Image
    except ImportError as e:
        print(f"::warning::patch-android: Pillow unavailable ({e}) — "
              "using vector fallback for adaptive foreground.",
              file=sys.stderr)
        drawable = res_dir / "drawable"
        drawable.mkdir(parents=True, exist_ok=True)
        (drawable / "ic_launcher_foreground.xml").write_text(
            _fallback_fg_xml(), encoding="utf-8")
        return False

    nodpi = res_dir / "drawable-nodpi"
    nodpi.mkdir(parents=True, exist_ok=True)
    # طبقة foreground PNG واحدة عالية الدقة لأيقونة أندرويد 8+ المتكيفة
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
        gen.draw_splash(width, height, dark=True).save(splash)
        splashes += 1
    print(f"patch-android: official logo PNGs generated "
          f"({len(_LEGACY_DENSITIES)} densities + nodpi adaptive fg), "
          f"{splashes} dark splash image(s) updated")
    return True


def _remove_conflicting_launcher_icons(res_dir):
    """يحذف ملفات أيقونة Capacitor/Android الافتراضية اللي بتتغلب على
    أيقونة دفتر الرسمية في أندرويد 7+ (مثل drawable-v24 وdrawable/ic_launcher_foreground.xml)."""
    removed = []
    for pattern in (
        "drawable/ic_launcher_foreground.*",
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
    """يستبدل أيقونة Capacitor الافتراضية بشعار «دفتر» الرسمي v2.33.0."""
    if not res_dir.is_dir():
        fail(f"{res_dir} does not exist — did `npx cap add android` run? "
             "Launcher icon cannot be set without it.")
    _remove_conflicting_launcher_icons(res_dir)
    drawable = res_dir / "drawable"
    values = res_dir / "values"
    anydpi = res_dir / "mipmap-anydpi-v26"
    for folder in (drawable, values, anydpi):
        folder.mkdir(parents=True, exist_ok=True)
    (drawable / "ic_launcher_monochrome.xml").write_text(
        _mono_vector_xml(), encoding="utf-8")
    (values / "ic_launcher_background.xml").write_text(
        _BACKGROUND_XML, encoding="utf-8")
    (anydpi / "ic_launcher.xml").write_text(_ADAPTIVE_XML, encoding="utf-8")
    (anydpi / "ic_launcher_round.xml").write_text(
        _ADAPTIVE_XML, encoding="utf-8")
    if (res_dir / "drawable-v24" / "ic_launcher_foreground.xml").exists():
        fail("drawable-v24/ic_launcher_foreground.xml still exists after cleanup!")
    if (res_dir / "drawable" / "ic_launcher_background.xml").exists():
        fail("drawable/ic_launcher_background.xml still exists after cleanup!")
    used_png = _patch_legacy_pngs(res_dir)
    kind = "adaptive PNG foreground" if used_png else "adaptive vector fallback"
    print(f"patch-android: official launcher icon set in {res_dir} "
          f"({kind} + {ICON_BG} background + monochrome)")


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
                f'a18,18 0 0 1 18,-18Z" android:fillColor="#F4ECDB" '
                f'android:strokeColor="#D8C9A8" android:strokeWidth="2"/>'
                f'<path android:pathData="M{w-96},14h78v16h-78Z" android:fillColor="#1D2B38"/>'
                f'{bars}</vector>\n', encoding="utf-8")
        return

    obsidian = (22, 19, 15, 255)      # #16130F
    card = (32, 27, 21, 255)          # #201B15
    border = (48, 40, 32, 255)        # #302820
    ivory = (246, 241, 231, 255)      # #F6F1E7
    copper = (217, 129, 79, 255)      # #D9814F
    copper_soft = (56, 36, 24, 255)
    gold = (232, 193, 127, 255)       # #E8C17F
    track = (42, 36, 29, 255)

    specs = (
        ("daftar_widget_preview_2x2", 320, 320, 3),
        ("daftar_widget_preview_4x2", 640, 320, 3),
        ("daftar_widget_preview_4x3", 640, 480, 5),
    )
    for name, w, h, rows in specs:
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([4, 4, w - 5, h - 5], radius=44, fill=obsidian, outline=border, width=4)
        # Official Daftar dark mark on right (RTL)
        mark_sz = 64
        mark = gen._load_logo(dark_surface=True).resize((mark_sz, mark_sz), Image.LANCZOS)
        img.alpha_composite(mark, (w - mark_sz - 28, 24))
        title_w = 120 if w == 320 else 220
        d.rounded_rectangle([w - mark_sz - 40 - title_w, 42, w - mark_sz - 40, 62], radius=10, fill=ivory)
        # Compact copper pill on left
        d.rounded_rectangle([28, 38, 108, 66], radius=14, fill=copper_soft, outline=copper, width=2)
        d.rounded_rectangle([42, 48, 94, 56], radius=4, fill=gold)
        # Copper-gold progress strip
        bar_y = 104
        d.rounded_rectangle([28, bar_y, w - 28, bar_y + 12], radius=6, fill=track)
        d.rounded_rectangle([int(w * 0.34), bar_y, w - 28, bar_y + 12], radius=6, fill=copper)
        # Content row cards
        y = 136
        row_h = max(44, (h - y - 28 - (rows - 1) * 14) // rows)
        for i in range(rows):
            d.rounded_rectangle([28, y, w - 28, y + row_h], radius=16, fill=card, outline=border, width=2)
            dot_c = copper if i == 0 else gold
            cy = y + row_h // 2
            d.ellipse([w - 64, cy - 10, w - 44, cy + 10], fill=dot_c)
            lw = w - 120 - (i % 2) * (60 if w == 320 else 130)
            lx = max(46, w - 78 - lw)
            d.rounded_rectangle([lx, cy - 8, w - 78, cy + 8], radius=8, fill=ivory if i == 0 else gold)
            y += row_h + 14
        img.save(nodpi / f"{name}.png")
    print("patch-android: obsidian/copper PNG widget previews generated in drawable-nodpi/")


# --- Widgets دفتر v2.18.0: مهام/عادات/طلبات/متابعات فقط — ممنوع أي رقم مالي ---
_WIDGET_THEMES = {
    "green_light": ("#F4ECDB", "#D8C9A8"),
    "green_dark":  ("#131A16", "#2F4236"),
    "blue_light":  ("#F3F6F8", "#CFDDE7"),
    "blue_dark":   ("#101922", "#3B566E"),
    "violet_light":("#F7F4F8", "#DDD0E5"),
    "violet_dark": ("#191423", "#55436E"),
}


def patch_widgets(manifest_path, res_dir):
    """v2.31: الودجات القديمة (2x2/4x2/4x3) اتشالت — البديل في scripts/widgets-android.py.
    اللاuncher بيعرض بس الودجات الحالية (6)."""
    return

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
        reg = ("    registerPlugin(DaftarSpeechPlugin.class);\n"
               "    registerPlugin(DaftarWidgetPlugin.class);\n")
        if "DaftarSpeechPlugin" not in mt:
            if "super.onCreate(savedInstanceState);" in mt:
                mt = mt.replace("super.onCreate(savedInstanceState);",
                                reg + "    super.onCreate(savedInstanceState);", 1)
            else:
                mt = mt.replace("public class MainActivity extends BridgeActivity {",
                                "public class MainActivity extends BridgeActivity {\n"
                                "  @Override public void onCreate(android.os.Bundle b) {\n"
                                + reg +
                                "    super.onCreate(b);\n  }", 1)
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
    import importlib.util
    _wp = Path(__file__).resolve().parent / "widgets-android.py"
    _spec = importlib.util.spec_from_file_location("widgets_android", _wp)
    _mod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mod)
    _mod.patch(Path(args.manifest).parent, res_dir, Path(args.manifest))
    patch_speech(Path(args.manifest))
    print(f"patch-android: {path} patched "
          f"(versionCode={args.version_code}, versionName={args.version_name}, "
          f"signing={'release' if args.signing else 'none/debug'})")


if __name__ == "__main__":
    main()
