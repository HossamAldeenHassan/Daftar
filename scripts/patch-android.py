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
    """يفرض أيقونة دفتر صراحة في application — من غيرها بعض اللانشرات
    ومنتقي الـwidgets يعرضوا أيقونة Android الافتراضية."""
    text = mpath.read_text(encoding="utf-8")
    def set_attr(text, attr, value):
        pat = rf'(<application\b[^>]*?)\s{attr}="[^"]*"'
        if re.search(pat, text, re.S):
            return re.sub(pat, rf'\1 {attr}="{value}"', text, count=1, flags=re.S)
        return re.sub(r'(<application\b)', rf'\1 {attr}="{value}"', text, count=1)
    text = set_attr(text, 'android:icon', '@mipmap/ic_launcher')
    text = set_attr(text, 'android:roundIcon', '@mipmap/ic_launcher_round')
    text = set_attr(text, 'android:label', 'دفتر')
    mpath.write_text(text, encoding="utf-8")
    print("patch-android: application icon forced to @mipmap/ic_launcher (+round)")

# --- أيقونة «دفتر» v2.12.0 -------------------------------------------
# هندسة العلامة بإحداثيات وحدة (0..1) — مطابقة scripts/generate-icons.py،
# عدّل الاتنين مع بعض. الـforeground vector على viewport 108 والعلامة
# مرسومة بمقياس 84 وإزاحة 12 عشان تفضل جوه منطقة أمان الـadaptive
# icon (الوسط 72) مهما كان شكل قص اللانشر.
ICON_BG = "#F4ECDB"        # خلفية ورقية دافئة
_ICON_BOOK = (0.235, 0.175, 0.765, 0.825)
_ICON_BOOK_R = 0.055
_ICON_SPINE_X = 0.655
_ICON_STATIONS = [(0.345, 0.315), (0.545, 0.445),
                  (0.345, 0.575), (0.545, 0.705)]
_ICON_COLORS = {"page": "#FFFAF0", "ink": "#1D2B38", "olive": "#47603A",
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
    """(pathData, fill, stroke, strokeWidth) لكل جزء من العلامة."""
    c = _ICON_COLORS
    mono = "#000000"
    x0, y0, x1, y1 = (_v(_ICON_BOOK[0]), _v(_ICON_BOOK[1]),
                      _v(_ICON_BOOK[2]), _v(_ICON_BOOK[3]))
    r = 84 * _ICON_BOOK_R
    book = _rounded_rect(x0, y0, x1, y1, r)
    paths = []
    if monochrome:
        # صورة ظلية بلون واحد: النظام بيصبغها بلون الثيم
        paths.append((book, "#00000000", mono, 2.6))
        paths.append((_spine(), mono, None, None))
    else:
        paths.append((_circle(54, 54, 84 * 0.405), c["olive_soft"], None, None))
        paths.append((book, c["page"], None, None))
        paths.append((_spine(), c["olive"], None, None))
        strip = (f"M{_f(_v(_ICON_SPINE_X))},{_f(y0)}"
                 f"h{_f(84 * 0.012)}V{_f(y1)}h{_f(-84 * 0.012)}Z")
        paths.append((strip, c["amber"], None, None))
        for i in range(6):  # غرز الكعب الذهبية
            paths.append((_circle(_v(0.71), _v(0.255 + i * 0.098), 84 * 0.013),
                          c["gold"], None, None))
        for ly in (0.315, 0.445, 0.575, 0.705):  # سطور الصفحة
            paths.append((f"M{_f(_v(0.295))},{_f(_v(ly))}H{_f(_v(0.60))}",
                          "#00000000", c["rule"], 84 * 0.011))
    for px, py in _icon_dots():  # مسار النقاط
        paths.append((_circle(_v(px), _v(py), 84 * 0.0165),
                      mono if monochrome else c["amber"], None, None))
    for i, (sx, sy) in enumerate(_ICON_STATIONS):
        cx, cy, cr = _v(sx), _v(sy), 84 * 0.043
        if i == 0:
            paths.append((_circle(cx, cy, cr),
                          mono if monochrome else c["olive"], None, None))
            if not monochrome:
                paths.append((_circle(cx, cy, 84 * 0.016), c["page"], None, None))
        elif i == len(_ICON_STATIONS) - 1:
            paths.append((_circle(cx, cy, cr),
                          "#00000000" if monochrome else c["gold"],
                          mono if monochrome else c["ink"], 84 * 0.016))
            check = (f"M{_f(cx - 84 * 0.019)},{_f(cy + 84 * 0.001)}"
                     f"L{_f(cx - 84 * 0.006)},{_f(cy + 84 * 0.015)}"
                     f"L{_f(cx + 84 * 0.021)},{_f(cy - 84 * 0.017)}")
            paths.append((check, "#00000000",
                          mono if monochrome else c["ink"], 84 * 0.015))
        else:
            paths.append((_circle(cx, cy, cr),
                          "#00000000" if monochrome else c["page"],
                          mono if monochrome else c["olive"], 84 * 0.017))
            paths.append((_circle(cx, cy, 84 * 0.015),
                          mono if monochrome else c["ink"], None, None))
    if not monochrome:
        paths.append((book, "#00000000", c["ink"], 84 * 0.021))
    return paths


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


def patch_launcher_icon(res_dir):
    """يستبدل أيقونة Capacitor الافتراضية بأيقونة دفتر."""
    if not res_dir.is_dir():
        fail(f"{res_dir} does not exist — did `npx cap add android` run? "
             "Launcher icon cannot be set without it.")
    drawable = res_dir / "drawable"
    values = res_dir / "values"
    anydpi = res_dir / "mipmap-anydpi-v26"
    for folder in (drawable, values, anydpi):
        folder.mkdir(parents=True, exist_ok=True)
    (drawable / "ic_launcher_foreground.xml").write_text(
        _vector_xml(), encoding="utf-8")
    (drawable / "ic_launcher_monochrome.xml").write_text(
        _vector_xml(monochrome=True), encoding="utf-8")
    (values / "ic_launcher_background.xml").write_text(
        _BACKGROUND_XML, encoding="utf-8")
    (anydpi / "ic_launcher.xml").write_text(_ADAPTIVE_XML, encoding="utf-8")
    (anydpi / "ic_launcher_round.xml").write_text(
        _ADAPTIVE_XML, encoding="utf-8")
    _patch_legacy_pngs(res_dir)
    print(f"patch-android: launcher icon set in {res_dir} "
          f"(adaptive vector + {ICON_BG} background + monochrome)")


# --- Widgets دفتر v2.13.0: مهام/عادات/طلبات/متابعات فقط — ممنوع أي رقم مالي ---
def patch_widgets(manifest_path, res_dir):
    root = manifest_path.parent
    java_dir = root / "java/com/hossam/daftar"
    java_dir.mkdir(parents=True, exist_ok=True)
    (java_dir / "DaftarWidgetProvider.java").write_text("""package com.hossam.daftar;
import android.app.PendingIntent; import android.appwidget.AppWidgetManager; import android.appwidget.AppWidgetProvider;
import android.content.Context; import android.content.Intent; import android.content.SharedPreferences; import android.graphics.Color; import android.widget.RemoteViews;
public class DaftarWidgetProvider extends AppWidgetProvider {
  public static void updateAll(Context c){ AppWidgetManager m=AppWidgetManager.getInstance(c); Class<?>[] cls={DaftarWidgetProvider.class,DaftarWidget2x2.class,DaftarWidget4x2.class,DaftarWidget4x3.class}; for(Class<?> k:cls){ int[] ids=m.getAppWidgetIds(new android.content.ComponentName(c,k)); for(int id:ids) update(c,m,id); } } static int col(String v,String d){ try{return Color.parseColor(v);}catch(Exception e){return Color.parseColor(d);} }
  static void update(Context c,AppWidgetManager m,int id){ SharedPreferences p=c.getSharedPreferences("daftar_widget",Context.MODE_PRIVATE); android.os.Bundle o=m.getAppWidgetOptions(id); int w=o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH,250); int h=o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT,110); int layout=(w<180)?R.layout.daftar_widget_2x2:((h>=160)?R.layout.daftar_widget_4x3:R.layout.daftar_widget_4x2); RemoteViews v=new RemoteViews(c.getPackageName(),layout); v.setInt(R.id.widget_root,"setBackgroundColor",col(p.getString("bgColor","#F4ECDB"),"#F4ECDB")); v.setTextColor(R.id.widget_title,col(p.getString("titleColor","#1D2B38"),"#1D2B38")); v.setTextViewText(R.id.widget_title,p.getString("title","دفتر — مسار اليوم")); String tasks=p.getString("tasks","افتح دفتر وابدأ يومك"); if(tasks==null||tasks.isEmpty())tasks="افتح دفتر وابدأ يومك"; if(layout==R.layout.daftar_widget_4x3){ v.setTextViewText(R.id.widget_tasks,"مهام\\n"+tasks); v.setTextViewText(R.id.widget_habits,"عادات: "+p.getString("habits","")); v.setTextViewText(R.id.widget_shopping,"طلبات: "+p.getString("shopping","")); v.setTextViewText(R.id.widget_follow,"متابعات: "+p.getString("follow","")); } else { v.setTextColor(R.id.widget_body,col(p.getString("bodyColor","#47603A"),"#47603A")); v.setTextViewText(R.id.widget_body,(layout==R.layout.daftar_widget_2x2)?tasks:("مهام: "+tasks.replace("\\n"," • ")+"\\nعادات: "+p.getString("habits","")+"  •  طلبات: "+p.getString("shopping",""))); } Intent i=new Intent(c,MainActivity.class); PendingIntent pi=PendingIntent.getActivity(c,0,i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE); v.setOnClickPendingIntent(R.id.widget_root,pi); m.updateAppWidget(id,v); }
  public void onUpdate(Context c,AppWidgetManager m,int[] ids){ for(int id:ids) update(c,m,id); }
}
""", encoding="utf-8")
    (java_dir / "DaftarWidgetPlugin.java").write_text("""package com.hossam.daftar;
import android.content.Context; import android.content.SharedPreferences;
import com.getcapacitor.Plugin; import com.getcapacitor.PluginCall; import com.getcapacitor.annotation.CapacitorPlugin; import com.getcapacitor.PluginMethod;
@CapacitorPlugin(name="DaftarWidget") public class DaftarWidgetPlugin extends Plugin {
  @PluginMethod public void setSummary(PluginCall call){ SharedPreferences.Editor e=getContext().getSharedPreferences("daftar_widget",Context.MODE_PRIVATE).edit(); e.putString("title",call.getString("title","دفتر")); e.putString("tasks",call.getString("tasks","")); e.putString("habits",call.getString("habits","")); e.putString("shopping",call.getString("shopping","")); e.putString("follow",call.getString("follow","")); e.putString("bgColor",call.getString("bgColor","#F4ECDB")); e.putString("titleColor",call.getString("titleColor","#1D2B38")); e.putString("bodyColor",call.getString("bodyColor","#47603A")); e.putString("accentColor",call.getString("accentColor","#5C7A45")); e.apply(); DaftarWidgetProvider.updateAll(getContext()); call.resolve(); }
}
""", encoding="utf-8")
    layout=res_dir/"layout"; layout.mkdir(parents=True,exist_ok=True)
    drawable=res_dir/"drawable"; drawable.mkdir(parents=True,exist_ok=True)
    (drawable/"daftar_widget_bg.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><corners android:radius="24dp"/><solid android:color="#F4ECDB"/><stroke android:width="1dp" android:color="#D8C9A8"/></shape>
""",encoding="utf-8")
    def preview(name,w,h,rows):
        bars=""
        y=34
        for i in range(rows):
            bw=w-36-(i%2)*46
            bars+=f'<path android:pathData="M18,{y}h{bw}v13h-{bw}Z" android:fillColor="#{"5C7A45" if i==0 else "D8C9A8"}"/>'
            y+=24
        (drawable/f"{name}.xml").write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="{w}dp" android:height="{h}dp" android:viewportWidth="{w}" android:viewportHeight="{h}">
<path android:pathData="M12,0h{w-24}a12,12 0 0 1 12,12v{h-24}a12,12 0 0 1 -12,12h-{w-24}a12,12 0 0 1 -12,-12v-{h-24}a12,12 0 0 1 12,-12Z" android:fillColor="#F4ECDB"/>
<path android:pathData="M{w-58},14h40v10h-40Z" android:fillColor="#1D2B38"/>
{bars}</vector>
""",encoding="utf-8")
    preview("daftar_widget_preview_2x2",160,160,3)
    preview("daftar_widget_preview_4x2",320,160,3)
    preview("daftar_widget_preview_4x3",320,240,6)
    (layout/"daftar_widget_2x2.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent" android:orientation="vertical" android:padding="14dp" android:background="@drawable/daftar_widget_bg">
<TextView android:id="@+id/widget_title" android:layout_width="match_parent" android:layout_height="wrap_content" android:text="دفتر — مسار اليوم" android:textColor="#1D2B38" android:textSize="16sp" android:textStyle="bold" android:maxLines="2"/>
<TextView android:id="@+id/widget_body" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="8dp" android:text="افتح دفتر وابدأ يومك" android:textColor="#47603A" android:textSize="14sp" android:maxLines="4"/>
</LinearLayout>
""",encoding="utf-8")
    (layout/"daftar_widget_4x2.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent" android:orientation="vertical" android:padding="16dp" android:background="@drawable/daftar_widget_bg">
<TextView android:id="@+id/widget_title" android:layout_width="match_parent" android:layout_height="wrap_content" android:text="دفتر — مسار اليوم" android:textColor="#1D2B38" android:textSize="18sp" android:textStyle="bold"/>
<TextView android:id="@+id/widget_body" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="8dp" android:text="مهام اليوم وعاداتك وطلباتك" android:textColor="#47603A" android:textSize="14sp" android:maxLines="4"/>
</LinearLayout>
""",encoding="utf-8")
    (layout/"daftar_widget_4x3.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent" android:orientation="vertical" android:padding="16dp" android:background="@drawable/daftar_widget_bg">
<TextView android:id="@+id/widget_title" android:layout_width="match_parent" android:layout_height="wrap_content" android:text="دفتر — مسار اليوم" android:textColor="#1D2B38" android:textSize="18sp" android:textStyle="bold"/>
<TextView android:id="@+id/widget_tasks" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="8dp" android:text="مهام\nافتح دفتر وابدأ يومك" android:textColor="#1D2B38" android:textSize="14sp" android:maxLines="5"/>
<TextView android:id="@+id/widget_habits" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="6dp" android:text="عادات: " android:textColor="#47603A" android:textSize="13sp" android:maxLines="2"/>
<TextView android:id="@+id/widget_shopping" android:layout_width="match_parent" android:layout_height="wrap_content" android:text="طلبات: " android:textColor="#47603A" android:textSize="13sp" android:maxLines="2"/>
<TextView android:id="@+id/widget_follow" android:layout_width="match_parent" android:layout_height="wrap_content" android:text="متابعات: " android:textColor="#47603A" android:textSize="13sp" android:maxLines="2"/>
</LinearLayout>
""",encoding="utf-8")
    xml=res_dir/"xml"; xml.mkdir(parents=True,exist_ok=True)
    for name,w,h in [("daftar_widget_2x2",110,110),("daftar_widget_4x2",250,110),("daftar_widget_4x3",250,180)]:
        (xml/f"{name}.xml").write_text(f"""<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android" android:minWidth="{w}dp" android:minHeight="{h}dp" android:targetCellWidth="{2 if w==110 else 4}" android:targetCellHeight="{2 if h==110 else 3}" android:updatePeriodMillis="1800000" android:initialLayout="@layout/{name}" android:previewImage="@drawable/{name.replace('daftar_widget','daftar_widget_preview')}" android:description="@string/daftar_widget_desc" android:resizeMode="horizontal|vertical" android:widgetCategory="home_screen"/>
""",encoding="utf-8")
    values=res_dir/"values"; values.mkdir(parents=True,exist_ok=True)
    (values/"daftar_widget_strings.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="daftar_widget_desc">مهام وعادات وطلبات ومتابعات دفتر — من غير أي أرقام مالية</string></resources>\n',encoding="utf-8")
    mtext=manifest_path.read_text(encoding="utf-8")
    if "DaftarWidgetProvider" not in mtext:
        receivers="".join([f'<receiver android:name=".DaftarWidgetProvider" android:exported="true" android:label="دفتر {label}"><intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE"/></intent-filter><meta-data android:name="android.appwidget.provider" android:resource="@xml/{name}"/></receiver>' for name,label in [("daftar_widget_2x2","2×2"),("daftar_widget_4x2","4×2"),("daftar_widget_4x3","4×3")]])
        # Android requires unique receiver class per provider; use subclasses generated below instead
        receivers=""
        for cls,name,label in [("DaftarWidget2x2","daftar_widget_2x2","2×2"),("DaftarWidget4x2","daftar_widget_4x2","4×2"),("DaftarWidget4x3","daftar_widget_4x3","4×3")]:
            (java_dir/f"{cls}.java").write_text(f"package com.hossam.daftar;\npublic class {cls} extends DaftarWidgetProvider {{}}\n",encoding="utf-8")
            receivers+=f'<receiver android:name=".{cls}" android:exported="true" android:label="دفتر {label}"><intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE"/></intent-filter><meta-data android:name="android.appwidget.provider" android:resource="@xml/{name}"/></receiver>'
        mtext=mtext.replace("</application>",receivers+"</application>")
        manifest_path.write_text(mtext,encoding="utf-8")
    main=java_dir/"MainActivity.java"
    if main.is_file():
        mt=main.read_text(encoding="utf-8")
        if "DaftarWidgetPlugin" not in mt:
            mt=mt.replace("super.onCreate(savedInstanceState);","registerPlugin(DaftarWidgetPlugin.class);\n        super.onCreate(savedInstanceState);")
            main.write_text(mt,encoding="utf-8")
    print("patch-android: Daftar widgets 2x2/4x2/4x3 installed (no money data)")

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
    print(f"patch-android: {path} patched "
          f"(versionCode={args.version_code}, versionName={args.version_name}, "
          f"signing={'release' if args.signing else 'none/debug'})")


if __name__ == "__main__":
    main()
