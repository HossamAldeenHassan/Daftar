#!/usr/bin/env python3
"""ودجات دفتر الأصلية (v2.31) — بيولّدها patch-android.py.

أربع ودجات كلها بتقرا نفس اللقطة اللي التطبيق بيكتبها في SharedPreferences
(مفتاح snapshot — JSON)، وبتتبع الثيم واللون المحفوظين:
  MyDayWidget   4x2  حلقة اليوم + 3 مهام بحالة حقيقية + زرار +
  CaptureWidget 4x1  شريط التقاط سريع + 3 شيب + زرار +
  HabitsWidget  2x2  3 عادات بحلقاتها وحالتها
  NextUpWidget  4x2  أقرب موعدين بالوقت وشيب المساحة
الضغط على مهمة/عادة بيبعت broadcast بيكتب العملية في طابور
(queued_actions) والتطبيق بينفّذها أول ما يفتح — الودجت ما بيقدرش
يكتب في IndexedDB بنفسه.
"""
from pathlib import Path

CARD_DARK = "#16130F"
CARD_LIGHT = "#FFFDF8"
TEXT_DARK = "#F6F1E8"
TEXT_LIGHT = "#241F18"
SUB_DARK = "#A89E90"
SUB_LIGHT = "#5B5245"

DRAWABLES = {
    "daftar_w_card": CARD_DARK,
    "daftar_w_card_light": CARD_LIGHT,
    "daftar_w_ring_o": "#E58B4E",
    "daftar_w_ring_b": "#6AA8E8",
    "daftar_w_ring_v": "#B98CF0",
    "daftar_w_pill_o": "#E58B4E",
    "daftar_w_pill_b": "#6AA8E8",
    "daftar_w_pill_v": "#B98CF0",
    "daftar_w_bar_o": "#E58B4E",
    "daftar_w_bar_b": "#6AA8E8",
    "daftar_w_bar_v": "#B98CF0",
    "daftar_w_circle_btn": "#26FFFFFF",
}

JAVA_SNAP = '''package com.hossam.daftar;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.net.Uri;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

public class WidgetSnap {
  static SharedPreferences prefs(Context c) {
    return c.getSharedPreferences("daftar_widget", Context.MODE_PRIVATE);
  }
  static JSONObject snap(Context c) {
    try { return new JSONObject(prefs(c).getString("snapshot", "{}")); }
    catch (Exception e) { return new JSONObject(); }
  }
  static int col(String v, String fallback) {
    try { return Color.parseColor(v); } catch (Exception e) { return Color.parseColor(fallback); }
  }
  static boolean dark(Context c) { return !"light".equals(prefs(c).getString("theme", "dark")); }
  static int accent(Context c) { return col(prefs(c).getString("accentColor", "#E58B4E"), "#E58B4E"); }
  static int textColor(Context c) { return col(dark(c) ? "#F6F1E8" : "#241F18", "#F6F1E8"); }
  static int subColor(Context c) { return col(dark(c) ? "#A89E90" : "#5B5245", "#A89E90"); }

  static void base(Context c, RemoteViews v) {
    v.setInt(R.id.widget_root, "setBackgroundResource",
        dark(c) ? R.drawable.daftar_w_card : R.drawable.daftar_w_card_light);
  }
  static PendingIntent openApp(Context c, int id) {
    Intent i = new Intent(c, MainActivity.class);
    i.setData(Uri.parse("daftar://open/" + id));
    return PendingIntent.getActivity(c, id, i,
        PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
  }
  static PendingIntent capture(Context c, int id, String kind) {
    Intent i = new Intent(c, MainActivity.class);
    i.setData(Uri.parse("daftar://capture/" + kind));
    i.putExtra("daftar_capture", kind);
    i.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
    return PendingIntent.getActivity(c, 1000 + id + kind.hashCode() % 500, i,
        PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
  }
  static PendingIntent toggle(Context c, int id, String type, String itemId) {
    Intent i = new Intent(c, WidgetActionReceiver.class);
    i.setAction("com.hossam.daftar.WIDGET_TOGGLE");
    i.setData(Uri.parse("daftar://toggle/" + type + "/" + itemId));
    i.putExtra("type", type);
    i.putExtra("id", itemId);
    return PendingIntent.getBroadcast(c, (type + itemId).hashCode() & 0x7fffffff, i,
        PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
  }
  static JSONArray arr(JSONObject o, String key) {
    try { JSONArray a = o.optJSONArray(key); return a == null ? new JSONArray() : a; }
    catch (Exception e) { return new JSONArray(); }
  }
  static JSONObject at(JSONArray a, int i) {
    try { return a.optJSONObject(i); } catch (Exception e) { return null; }
  }
  static String str(JSONObject o, String k, String d) {
    if (o == null) return d;
    String v = o.optString(k, "");
    return v == null || v.isEmpty() ? d : v;
  }
  static void refresh(Context c) {
    MyDayWidgetProvider.updateAll(c);
    CaptureWidgetProvider.updateAll(c);
    HabitsWidgetProvider.updateAll(c);
    NextUpWidgetProvider.updateAll(c);
    FocusWidgetProvider.updateAll(c);
    LineWidgetProvider.updateAll(c);
  }
}
'''

JAVA_MYDAY = '''package com.hossam.daftar;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

public class MyDayWidgetProvider extends AppWidgetProvider {
  public static void updateAll(Context c) {
    AppWidgetManager m = AppWidgetManager.getInstance(c);
    int[] ids = m.getAppWidgetIds(new ComponentName(c, MyDayWidgetProvider.class));
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
  static RemoteViews build(Context c, int id) {
    RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.daftar_widget_myday);
    WidgetSnap.base(c, v);
    JSONObject s = WidgetSnap.snap(c);
    int accent = WidgetSnap.accent(c);
    int text = WidgetSnap.textColor(c);
    int sub = WidgetSnap.subColor(c);
    JSONArray tasks0 = WidgetSnap.arr(s, "tasks");
    int shown = 0, doneCount = 0;
    for (int i = 0; i < tasks0.length() && i < 3; i++) {
      JSONObject t0 = WidgetSnap.at(tasks0, i);
      if (t0 == null) continue;
      shown++;
      if (t0.optBoolean("done", false)) doneCount++;
    }
    int pct = shown > 0 ? Math.round(doneCount * 100f / shown) : s.optInt("dayPct", 0);
    v.setTextViewText(R.id.md_pct, pct + "%");
    v.setTextColor(R.id.md_pct, accent);
    int[] rings = { R.id.md_ring_o, R.id.md_ring_b, R.id.md_ring_v };
    String accentKey = WidgetSnap.prefs(c).getString("accent", "orange");
    int pick = "blue".equals(accentKey) ? 1 : ("violet".equals(accentKey) ? 2 : 0);
    for (int k = 0; k < rings.length; k++) {
      v.setViewVisibility(rings[k], k == pick ? View.VISIBLE : View.GONE);
      v.setProgressBar(rings[k], 100, pct, false);
    }
    v.setTextViewText(R.id.md_label, WidgetSnap.str(s, "dayLabel", "نبض اليوم"));
    v.setTextColor(R.id.md_label, sub);
    v.setTextViewText(R.id.md_date, WidgetSnap.str(s, "dateLabel", "النهاردة"));
    v.setTextColor(R.id.md_date, text);
    JSONArray tasks = WidgetSnap.arr(s, "tasks");
    int[] titleIds = { R.id.md_t1, R.id.md_t2, R.id.md_t3 };
    int[] markIds = { R.id.md_c1, R.id.md_c2, R.id.md_c3 };
    int[] rowIds = { R.id.md_row1, R.id.md_row2, R.id.md_row3 };
    for (int i = 0; i < 3; i++) {
      JSONObject t = WidgetSnap.at(tasks, i);
      if (t == null) { v.setViewVisibility(rowIds[i], View.GONE); continue; }
      v.setViewVisibility(rowIds[i], View.VISIBLE);
      boolean done = t.optBoolean("done", false);
      v.setTextViewText(titleIds[i], t.optString("title", ""));
      v.setTextColor(titleIds[i], done ? sub : text);
      v.setImageViewResource(markIds[i], done ? R.drawable.daftar_w_tick : R.drawable.daftar_w_circle);
      v.setInt(markIds[i], "setColorFilter", done ? accent : sub);
      v.setOnClickPendingIntent(rowIds[i], WidgetSnap.toggle(c, id + i, "task", t.optString("id", "")));
    }
    JSONArray habits = WidgetSnap.arr(s, "habits");
    int[] dots = { R.id.md_h1, R.id.md_h2, R.id.md_h3 };
    for (int i = 0; i < 3; i++) {
      JSONObject h = WidgetSnap.at(habits, i);
      if (h == null) { v.setViewVisibility(dots[i], View.GONE); continue; }
      v.setViewVisibility(dots[i], View.VISIBLE);
      boolean done = h.optBoolean("done", false);
      v.setImageViewResource(dots[i], done ? R.drawable.daftar_w_tick : R.drawable.daftar_w_circle);
      v.setInt(dots[i], "setColorFilter", done ? accent : sub);
    }
    v.setTextViewText(R.id.md_hb, "أهداف العادات");
    v.setTextColor(R.id.md_hb, sub);
    v.setTextColor(R.id.md_plus, accent);
    v.setOnClickPendingIntent(R.id.md_plus, WidgetSnap.capture(c, id, "auto"));
    v.setOnClickPendingIntent(R.id.md_open, WidgetSnap.openApp(c, id));
    return v;
  }
  @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
}
'''

JAVA_CAPTURE = '''package com.hossam.daftar;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.widget.RemoteViews;

public class CaptureWidgetProvider extends AppWidgetProvider {
  public static void updateAll(Context c) {
    AppWidgetManager m = AppWidgetManager.getInstance(c);
    int[] ids = m.getAppWidgetIds(new ComponentName(c, CaptureWidgetProvider.class));
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
  static RemoteViews build(Context c, int id) {
    RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.daftar_widget_capture);
    WidgetSnap.base(c, v);
    int accent = WidgetSnap.accent(c);
    int text = WidgetSnap.textColor(c);
    int sub = WidgetSnap.subColor(c);
    v.setTextViewText(R.id.cp_hint, "سجل مهمة، فكرة، مصروف…");
    v.setTextColor(R.id.cp_hint, sub);
    v.setInt(R.id.cp_plus, "setBackgroundResource",
        "blue".equals(WidgetSnap.prefs(c).getString("accent", "orange")) ? R.drawable.daftar_w_pill_b
        : ("violet".equals(WidgetSnap.prefs(c).getString("accent", "orange")) ? R.drawable.daftar_w_pill_v
        : R.drawable.daftar_w_pill_o));
    int[] chips = { R.id.cp_task, R.id.cp_money, R.id.cp_event, R.id.cp_note };
    int[] labels = { R.id.cp_task_t, R.id.cp_money_t, R.id.cp_event_t, R.id.cp_note_t };
    int[] icons = { R.id.cp_task_i, R.id.cp_money_i, R.id.cp_event_i, R.id.cp_note_i };
    String[] kinds = { "task", "expense", "event", "note" };
    for (int i = 0; i < chips.length; i++) {
      v.setTextColor(labels[i], text);
      v.setInt(icons[i], "setColorFilter", sub);
      v.setOnClickPendingIntent(chips[i], WidgetSnap.capture(c, id, kinds[i]));
    }
    v.setOnClickPendingIntent(R.id.cp_plus, WidgetSnap.capture(c, id, "voice"));
    return v;
  }
  @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
}
'''

JAVA_HABITS = '''package com.hossam.daftar;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

public class HabitsWidgetProvider extends AppWidgetProvider {
  public static void updateAll(Context c) {
    AppWidgetManager m = AppWidgetManager.getInstance(c);
    int[] ids = m.getAppWidgetIds(new ComponentName(c, HabitsWidgetProvider.class));
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
  static RemoteViews build(Context c, int id) {
    RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.daftar_widget_habits);
    WidgetSnap.base(c, v);
    JSONObject s = WidgetSnap.snap(c);
    int accent = WidgetSnap.accent(c);
    int text = WidgetSnap.textColor(c);
    int sub = WidgetSnap.subColor(c);
    v.setTextColor(R.id.hb_title, text);
    JSONArray habits = WidgetSnap.arr(s, "habits");
    int[] tiles = { R.id.hb_c1, R.id.hb_c2, R.id.hb_c3, R.id.hb_c4 };
    int[] names = { R.id.hb_n1, R.id.hb_n2, R.id.hb_n3, R.id.hb_n4 };
    int[] states = { R.id.hb_s1, R.id.hb_s2, R.id.hb_s3, R.id.hb_s4 };
    int[] marks = { R.id.hb_m1, R.id.hb_m2, R.id.hb_m3, R.id.hb_m4 };
    for (int i = 0; i < 4; i++) {
      JSONObject h = WidgetSnap.at(habits, i);
      if (h == null) { v.setViewVisibility(tiles[i], View.GONE); continue; }
      v.setViewVisibility(tiles[i], View.VISIBLE);
      int target = Math.max(1, h.optInt("target", 1));
      int value = Math.max(0, h.optInt("value", 0));
      boolean done = target > 1 ? value >= target : h.optBoolean("done", false);
      v.setTextViewText(names[i], h.optString("title", "عادة"));
      v.setTextColor(names[i], text);
      v.setTextViewText(states[i], target > 1 ? ("\u2066" + value + " / " + target + "\u2069") : (done ? "خلص" : "لسه"));
      v.setTextColor(states[i], done ? accent : sub);
      v.setImageViewResource(marks[i], done ? R.drawable.daftar_w_tick : R.drawable.daftar_w_circle);
      v.setInt(marks[i], "setColorFilter", done ? accent : sub);
      v.setOnClickPendingIntent(tiles[i], WidgetSnap.toggle(c, id + i, "habit", h.optString("id", "")));
    }
    v.setOnClickPendingIntent(R.id.hb_root_open, WidgetSnap.openApp(c, id));
    return v;
  }
  @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
}
'''

JAVA_NEXTUP = '''package com.hossam.daftar;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

public class NextUpWidgetProvider extends AppWidgetProvider {
  public static void updateAll(Context c) {
    AppWidgetManager m = AppWidgetManager.getInstance(c);
    int[] ids = m.getAppWidgetIds(new ComponentName(c, NextUpWidgetProvider.class));
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
  static RemoteViews build(Context c, int id) {
    RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.daftar_widget_nextup);
    WidgetSnap.base(c, v);
    JSONObject s = WidgetSnap.snap(c);
    int accent = WidgetSnap.accent(c);
    int text = WidgetSnap.textColor(c);
    int sub = WidgetSnap.subColor(c);
    v.setTextColor(R.id.nx_title, text);
    JSONArray evs = WidgetSnap.arr(s, "events");
    int[] rows = { R.id.nx_r1, R.id.nx_r2, R.id.nx_r3 };
    int[] times = { R.id.nx_t1, R.id.nx_t2, R.id.nx_t3 };
    int[] names = { R.id.nx_n1, R.id.nx_n2, R.id.nx_n3 };
    int[] chips = { R.id.nx_c1, R.id.nx_c2, R.id.nx_c3 };
    int[] nexts = { R.id.nx_x1, R.id.nx_x2, R.id.nx_x3 };
    for (int i = 0; i < 3; i++) {
      JSONObject e = WidgetSnap.at(evs, i);
      if (e == null) { v.setViewVisibility(rows[i], View.GONE); continue; }
      v.setViewVisibility(rows[i], View.VISIBLE);
      v.setTextViewText(times[i], e.optString("time", ""));
      v.setTextColor(times[i], sub);
      v.setTextViewText(names[i], e.optString("title", ""));
      v.setTextColor(names[i], text);
      String space = e.optString("space", "");
      v.setTextViewText(chips[i], space);
      v.setTextColor(chips[i], sub);
      v.setViewVisibility(chips[i], space.isEmpty() ? View.GONE : View.VISIBLE);
      String nx = e.optString("next", "");
      v.setTextViewText(nexts[i], nx);
      v.setTextColor(nexts[i], accent);
      v.setViewVisibility(nexts[i], nx.isEmpty() ? View.GONE : View.VISIBLE);
    }
    v.setOnClickPendingIntent(R.id.widget_root, WidgetSnap.openApp(c, id));
    return v;
  }
  @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
}
'''

JAVA_RECEIVER = '''package com.hossam.daftar;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONObject;

public class WidgetActionReceiver extends BroadcastReceiver {
  @Override public void onReceive(Context c, Intent i) {
    if (i == null || !"com.hossam.daftar.WIDGET_TOGGLE".equals(i.getAction())) return;
    String type = i.getStringExtra("type");
    String id = i.getStringExtra("id");
    if (type == null || id == null || id.isEmpty()) return;
    SharedPreferences p = WidgetSnap.prefs(c);
    try {
      JSONArray q = new JSONArray(p.getString("queued_actions", "[]"));
      JSONObject a = new JSONObject();
      a.put("type", type); a.put("id", id);
      q.put(a);
      SharedPreferences.Editor e = p.edit();
      e.putString("queued_actions", q.toString());
      JSONObject snap = WidgetSnap.snap(c);
      JSONArray key = "task".equals(type) ? snap.optJSONArray("tasks") : snap.optJSONArray("habits");
      if (key != null) {
        for (int k = 0; k < key.length(); k++) {
          JSONObject row = key.optJSONObject(k);
          if (row != null && id.equals(row.optString("id"))) row.put("done", !row.optBoolean("done", false));
        }
        e.putString("snapshot", snap.toString());
      }
      e.apply();
    } catch (Exception ex) { /* تجاهل — التطبيق هيعيد المزامنة */ }
    WidgetSnap.refresh(c);
  }
}
'''

JAVA_PLUGIN = '''package com.hossam.daftar;
import android.content.SharedPreferences;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

@CapacitorPlugin(name = "DaftarWidget")
public class DaftarWidgetPlugin extends Plugin {
  @PluginMethod
  public void setSummary(PluginCall call) {
    SharedPreferences p = WidgetSnap.prefs(getContext());
    SharedPreferences.Editor e = p.edit();
    String[] keys = { "title", "tasks", "habits", "shopping", "follow", "themeKey",
        "bgColor", "titleColor", "bodyColor", "accentColor", "progress" };
    for (String k : keys) {
      String v = call.getString(k);
      if (v != null) e.putString(k, v);
    }
    e.apply();
    WidgetSnap.refresh(getContext());
    call.resolve();
  }
  @PluginMethod
  public void setSnapshot(PluginCall call) {
    String json = call.getString("json", "{}");
    SharedPreferences p = WidgetSnap.prefs(getContext());
    SharedPreferences.Editor e = p.edit();
    e.putString("snapshot", json);
    if (call.getString("theme") != null) e.putString("theme", call.getString("theme"));
    if (call.getString("accentColor") != null) e.putString("accentColor", call.getString("accentColor"));
    e.apply();
    WidgetSnap.refresh(getContext());
    call.resolve();
  }
  @PluginMethod
  public void takeQueuedActions(PluginCall call) {
    SharedPreferences p = WidgetSnap.prefs(getContext());
    String q = p.getString("queued_actions", "[]");
    p.edit().putString("queued_actions", "[]").apply();
    JSObject r = new JSObject();
    r.put("actions", q);
    call.resolve(r);
  }
  @PluginMethod
  public void getPendingCapture(PluginCall call) {
    JSObject r = new JSObject();
    r.put("kind", MainActivity.pendingCapture == null ? "" : MainActivity.pendingCapture);
    MainActivity.pendingCapture = null;
    call.resolve(r);
  }
}
'''

CARD_XML = '''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
  <corners android:radius="22dp"/>
  <solid android:color="{color}"/>
  <stroke android:width="1dp" android:color="#22FFFFFF"/>
</shape>
'''

def ring_xml(color):
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">'
            '<item android:id="@android:id/background"><shape android:shape="ring" '
            'android:innerRadiusRatio="3" android:thicknessRatio="9" android:useLevel="false">'
            '<solid android:color="#26FFFFFF"/></shape></item>'
            '<item android:id="@android:id/progress"><shape android:shape="ring" '
            'android:innerRadiusRatio="3" android:thicknessRatio="9" android:useLevel="true">'
            '<solid android:color="' + color + '"/></shape></item></layer-list>\n')

def pill_xml(color):
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">'
            '<corners android:radius="14dp"/><solid android:color="' + color + '"/></shape>\n')


def bar_xml(color):
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">'
            '<item android:id="@android:id/background"><shape android:shape="rectangle">'
            '<corners android:radius="2dp"/><solid android:color="#26FFFFFF"/></shape></item>'
            '<item android:id="@android:id/progress"><shape android:shape="rectangle">'
            '<corners android:radius="2dp"/><solid android:color="' + color + '"/></shape></item></layer-list>\n')


VEC_TICK = ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android" '
            'android:width="16dp" android:height="16dp" android:viewportWidth="24" android:viewportHeight="24">'
            '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="2.4" '
            'android:strokeLineCap="round" android:strokeLineJoin="round" '
            'android:pathData="M4,12.5L9.5,18L20,6.5"/></vector>\n')

VEC_CIRCLE = ('<?xml version="1.0" encoding="utf-8"?>\n'
              '<vector xmlns:android="http://schemas.android.com/apk/res/android" '
              'android:width="16dp" android:height="16dp" android:viewportWidth="24" android:viewportHeight="24">'
              '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.8" '
              'android:pathData="M12,3A9,9 0 1,0 12,21A9,9 0 1,0 12,3Z"/></vector>\n')

VEC_ICONS = {
    "daftar_w_circle_btn": ('<?xml version="1.0" encoding="utf-8"?>'
        '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="oval">'
        '<stroke android:width="1dp" android:color="#33FFFFFF"/><solid android:color="#00000000"/></shape>'),
    "daftar_w_i_task": ('<?xml version="1.0" encoding="utf-8"?>'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="16dp" android:height="16dp" '
        'android:viewportWidth="24" android:viewportHeight="24">'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="2.2" '
        'android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M4,12.5L9.5,18L20,6.5"/></vector>'),
    "daftar_w_i_money": ('<?xml version="1.0" encoding="utf-8"?>'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="16dp" android:height="16dp" '
        'android:viewportWidth="24" android:viewportHeight="24">'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.7" '
        'android:pathData="M3,6.5A3,3 0 0,1 6,3.5H18A3,3 0 0,1 21,6.5V17.5A3,3 0 0,1 18,20.5H6A3,3 0 0,1 3,17.5Z"/>'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.7" '
        'android:pathData="M15,9.5A3.5,3.5 0 1,1 8,9.5A3.5,3.5 0 1,1 15,9.5"/></vector>'),
    "daftar_w_i_event": ('<?xml version="1.0" encoding="utf-8"?>'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="16dp" android:height="16dp" '
        'android:viewportWidth="24" android:viewportHeight="24">'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.7" '
        'android:pathData="M4,6.5A2.5,2.5 0 0,1 6.5,4H17.5A2.5,2.5 0 0,1 20,6.5V18.5A2.5,2.5 0 0,1 17.5,21H6.5A2.5,2.5 0 0,1 4,18.5Z"/>'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.7" '
        'android:strokeLineCap="round" android:pathData="M8,2.5V6M16,2.5V6M4,9.5H20"/></vector>'),
    "daftar_w_i_note": ('<?xml version="1.0" encoding="utf-8"?>'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="16dp" android:height="16dp" '
        'android:viewportWidth="24" android:viewportHeight="24">'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.7" '
        'android:strokeLineJoin="round" android:pathData="M5,3.5H14L19,8.5V20.5H5Z"/>'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.7" '
        'android:strokeLineCap="round" android:pathData="M8,11H16M8,15H13"/></vector>'),
    "daftar_w_i_mic": ('<?xml version="1.0" encoding="utf-8"?>'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="16dp" android:height="16dp" '
        'android:viewportWidth="24" android:viewportHeight="24">'
        '<path android:fillColor="#FFFFFFFF" android:pathData="M12,3.2A2.9,2.9 0 0,1 14.9,6.1V11.4A2.9,2.9 0 0,1 9.1,11.4V6.1A2.9,2.9 0 0,1 12,3.2Z"/>'
        '<path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF" android:strokeWidth="1.9" '
        'android:strokeLineCap="round" android:pathData="M5.8,11.4A6.2,6.2 0 0,0 18.2,11.4M12,17.6V20.4"/></vector>'),
}


L_MYDAY = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:layoutDirection="rtl" android:padding="12dp"
    android:background="@drawable/daftar_w_card">
  <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
      android:orientation="horizontal" android:gravity="center_vertical">
    <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
        android:orientation="vertical" android:gravity="center">
      <FrameLayout android:layout_width="78dp" android:layout_height="78dp">
        <ProgressBar android:id="@+id/md_ring_o" style="?android:attr/progressBarStyleHorizontal"
            android:layout_width="match_parent" android:layout_height="match_parent"
            android:max="100" android:progress="0" android:progressDrawable="@drawable/daftar_w_ring_o"/>
        <ProgressBar android:id="@+id/md_ring_b" style="?android:attr/progressBarStyleHorizontal"
            android:layout_width="match_parent" android:layout_height="match_parent"
            android:max="100" android:progress="0" android:progressDrawable="@drawable/daftar_w_ring_b"/>
        <ProgressBar android:id="@+id/md_ring_v" style="?android:attr/progressBarStyleHorizontal"
            android:layout_width="match_parent" android:layout_height="match_parent"
            android:max="100" android:progress="0" android:progressDrawable="@drawable/daftar_w_ring_v"/>
        <TextView android:id="@+id/md_pct" android:layout_width="match_parent" android:layout_height="match_parent"
            android:gravity="center" android:text="0%" android:textColor="#E58B4E" android:textSize="18sp"
            android:textStyle="bold"/>
      </FrameLayout>
      <TextView android:id="@+id/md_label" android:layout_width="wrap_content" android:layout_height="wrap_content"
          android:text="باقي اليوم" android:textColor="#A89E90" android:textSize="10sp" android:maxLines="1"/>
    </LinearLayout>
    <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1.5"
        android:orientation="vertical" android:paddingStart="8dp" android:gravity="center_vertical">
      <TextView android:id="@+id/md_date" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:text="النهاردة" android:textColor="#F6F1E8" android:textSize="11sp" android:textStyle="bold"
          android:maxLines="1"/>
      <LinearLayout android:id="@+id/md_row1" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="5dp">
        <ImageView android:id="@+id/md_c1" android:layout_width="16dp" android:layout_height="16dp"
            android:src="@drawable/daftar_w_circle" android:contentDescription="حالة المهمة"/>
        <TextView android:id="@+id/md_t1" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:paddingStart="6dp" android:text="مهمة"
            android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
      </LinearLayout>
      <LinearLayout android:id="@+id/md_row2" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="4dp">
        <ImageView android:id="@+id/md_c2" android:layout_width="16dp" android:layout_height="16dp"
            android:src="@drawable/daftar_w_circle" android:contentDescription="حالة المهمة"/>
        <TextView android:id="@+id/md_t2" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:paddingStart="6dp" android:text="مهمة"
            android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
      </LinearLayout>
      <LinearLayout android:id="@+id/md_row3" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="4dp">
        <ImageView android:id="@+id/md_c3" android:layout_width="16dp" android:layout_height="16dp"
            android:src="@drawable/daftar_w_circle" android:contentDescription="حالة المهمة"/>
        <TextView android:id="@+id/md_t3" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:paddingStart="6dp" android:text="مهمة"
            android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
      </LinearLayout>
    </LinearLayout>
  </LinearLayout>
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="8dp">
    <TextView android:id="@+id/md_hb" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="أهداف العادات" android:textColor="#A89E90" android:textSize="9sp"/>
    <ImageView android:id="@+id/md_h1" android:layout_width="14dp" android:layout_height="14dp"
        android:layout_marginStart="6dp" android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العادة"/>
    <ImageView android:id="@+id/md_h2" android:layout_width="14dp" android:layout_height="14dp"
        android:layout_marginStart="4dp" android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العادة"/>
    <ImageView android:id="@+id/md_h3" android:layout_width="14dp" android:layout_height="14dp"
        android:layout_marginStart="4dp" android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العادة"/>
    <TextView android:id="@+id/md_open" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:paddingStart="8dp" android:text="افتح دفتر"
        android:textColor="#A89E90" android:textSize="9sp" android:maxLines="1"/>
    <TextView android:id="@+id/md_plus" android:layout_width="26dp" android:layout_height="26dp"
        android:gravity="center" android:text="+" android:textColor="#E58B4E" android:textSize="17sp"
        android:textStyle="bold" android:background="@drawable/daftar_w_circle_btn"/>
  </LinearLayout>
</LinearLayout>
'''

L_CAPTURE = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:layoutDirection="rtl" android:padding="10dp"
    android:background="@drawable/daftar_w_card" android:gravity="center_vertical">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="horizontal" android:gravity="center_vertical">
    <TextView android:id="@+id/cp_hint" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:text="سجل مهمة، فكرة، مصروف…"
        android:textColor="#A89E90" android:textSize="11sp" android:maxLines="1"/>
    <LinearLayout android:id="@+id/cp_plus" android:layout_width="34dp" android:layout_height="34dp"
        android:orientation="horizontal" android:gravity="center" android:background="@drawable/daftar_w_pill_o">
      <ImageView android:id="@+id/cp_plus_i" android:layout_width="16dp" android:layout_height="16dp"
          android:src="@drawable/daftar_w_i_mic" android:contentDescription="التقاط بالصوت"
          android:tint="#16130F"/>
    </LinearLayout>
  </LinearLayout>
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="8dp">
    <LinearLayout android:id="@+id/cp_task" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical">
      <ImageView android:id="@+id/cp_task_i" android:layout_width="13dp" android:layout_height="13dp"
          android:src="@drawable/daftar_w_i_task" android:contentDescription="مهمة"/>
      <TextView android:id="@+id/cp_task_t" android:layout_width="wrap_content" android:layout_height="wrap_content"
          android:paddingStart="4dp" android:text="مهمة" android:textColor="#F6F1E8" android:textSize="10sp"/>
    </LinearLayout>
    <LinearLayout android:id="@+id/cp_money" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical">
      <ImageView android:id="@+id/cp_money_i" android:layout_width="13dp" android:layout_height="13dp"
          android:src="@drawable/daftar_w_i_money" android:contentDescription="مصروف"/>
      <TextView android:id="@+id/cp_money_t" android:layout_width="wrap_content" android:layout_height="wrap_content"
          android:paddingStart="4dp" android:text="مصروف" android:textColor="#F6F1E8" android:textSize="10sp"/>
    </LinearLayout>
    <LinearLayout android:id="@+id/cp_event" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical">
      <ImageView android:id="@+id/cp_event_i" android:layout_width="13dp" android:layout_height="13dp"
          android:src="@drawable/daftar_w_i_event" android:contentDescription="موعد"/>
      <TextView android:id="@+id/cp_event_t" android:layout_width="wrap_content" android:layout_height="wrap_content"
          android:paddingStart="4dp" android:text="موعد" android:textColor="#F6F1E8" android:textSize="10sp"/>
    </LinearLayout>
    <LinearLayout android:id="@+id/cp_note" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical">
      <ImageView android:id="@+id/cp_note_i" android:layout_width="13dp" android:layout_height="13dp"
          android:src="@drawable/daftar_w_i_note" android:contentDescription="ملاحظة"/>
      <TextView android:id="@+id/cp_note_t" android:layout_width="wrap_content" android:layout_height="wrap_content"
          android:paddingStart="4dp" android:text="ملاحظة" android:textColor="#F6F1E8" android:textSize="10sp"/>
    </LinearLayout>
  </LinearLayout>
</LinearLayout>
'''

L_HABITS = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:layoutDirection="rtl" android:padding="10dp"
    android:background="@drawable/daftar_w_card">
  <TextView android:id="@+id/hb_title" android:layout_width="match_parent" android:layout_height="wrap_content"
      android:text="العادات والروتين" android:textColor="#F6F1E8" android:textSize="11sp"
      android:textStyle="bold" android:maxLines="1"/>
  <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
      android:orientation="horizontal" android:paddingTop="6dp">
    <LinearLayout android:id="@+id/hb_c1" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="match_parent" android:orientation="vertical" android:gravity="center_vertical"
        android:paddingEnd="4dp">
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
          android:orientation="horizontal" android:gravity="center_vertical">
        <ImageView android:id="@+id/hb_m1" android:layout_width="14dp" android:layout_height="14dp"
            android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العادة"/>
        <TextView android:id="@+id/hb_n1" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:paddingStart="5dp" android:text="عادة"
            android:textColor="#F6F1E8" android:textSize="10.5sp" android:maxLines="1"/>
      </LinearLayout>
      <TextView android:id="@+id/hb_s1" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:paddingStart="19dp" android:text="لسه" android:textColor="#A89E90" android:textSize="9sp"/>
    </LinearLayout>
    <LinearLayout android:id="@+id/hb_c2" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="match_parent" android:orientation="vertical" android:gravity="center_vertical"
        android:paddingStart="4dp">
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
          android:orientation="horizontal" android:gravity="center_vertical">
        <ImageView android:id="@+id/hb_m2" android:layout_width="14dp" android:layout_height="14dp"
            android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العادة"/>
        <TextView android:id="@+id/hb_n2" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:paddingStart="5dp" android:text="عادة"
            android:textColor="#F6F1E8" android:textSize="10.5sp" android:maxLines="1"/>
      </LinearLayout>
      <TextView android:id="@+id/hb_s2" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:paddingStart="19dp" android:text="لسه" android:textColor="#A89E90" android:textSize="9sp"/>
    </LinearLayout>
  </LinearLayout>
  <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
      android:orientation="horizontal" android:paddingTop="4dp">
    <LinearLayout android:id="@+id/hb_c3" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="match_parent" android:orientation="vertical" android:gravity="center_vertical"
        android:paddingEnd="4dp">
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
          android:orientation="horizontal" android:gravity="center_vertical">
        <ImageView android:id="@+id/hb_m3" android:layout_width="14dp" android:layout_height="14dp"
            android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العادة"/>
        <TextView android:id="@+id/hb_n3" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:paddingStart="5dp" android:text="عادة"
            android:textColor="#F6F1E8" android:textSize="10.5sp" android:maxLines="1"/>
      </LinearLayout>
      <TextView android:id="@+id/hb_s3" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:paddingStart="19dp" android:text="لسه" android:textColor="#A89E90" android:textSize="9sp"/>
    </LinearLayout>
    <LinearLayout android:id="@+id/hb_c4" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="match_parent" android:orientation="vertical" android:gravity="center_vertical"
        android:paddingStart="4dp">
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
          android:orientation="horizontal" android:gravity="center_vertical">
        <ImageView android:id="@+id/hb_m4" android:layout_width="14dp" android:layout_height="14dp"
            android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العادة"/>
        <TextView android:id="@+id/hb_n4" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:paddingStart="5dp" android:text="عادة"
            android:textColor="#F6F1E8" android:textSize="10.5sp" android:maxLines="1"/>
      </LinearLayout>
      <TextView android:id="@+id/hb_s4" android:layout_width="match_parent" android:layout_height="wrap_content"
          android:paddingStart="19dp" android:text="لسه" android:textColor="#A89E90" android:textSize="9sp"/>
    </LinearLayout>
  </LinearLayout>
  <TextView android:id="@+id/hb_root_open" android:layout_width="match_parent" android:layout_height="wrap_content"
      android:paddingTop="4dp" android:text="افتح دفتر" android:textColor="#A89E90" android:textSize="9sp"/>
</LinearLayout>
'''

L_NEXTUP = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:layoutDirection="rtl" android:padding="12dp"
    android:background="@drawable/daftar_w_card">
  <TextView android:id="@+id/nx_title" android:layout_width="match_parent" android:layout_height="wrap_content"
      android:text="الأجندة" android:textColor="#F6F1E8" android:textSize="11sp" android:textStyle="bold"
      android:maxLines="1"/>
  <LinearLayout android:id="@+id/nx_r1" android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="7dp">
    <TextView android:id="@+id/nx_t1" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="" android:textColor="#A89E90" android:textSize="10sp" android:minWidth="42dp"/>
    <TextView android:id="@+id/nx_n1" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:paddingStart="6dp" android:text="موعد"
        android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
    <TextView android:id="@+id/nx_c1" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:paddingStart="4dp" android:text="" android:textColor="#A89E90" android:textSize="9sp"/>
    <TextView android:id="@+id/nx_x1" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:minWidth="44dp" android:gravity="end" android:paddingStart="6dp" android:text=""
        android:textColor="#E58B4E" android:textSize="8.5sp"/>
  </LinearLayout>
  <LinearLayout android:id="@+id/nx_r2" android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="5dp">
    <TextView android:id="@+id/nx_t2" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="" android:textColor="#A89E90" android:textSize="10sp" android:minWidth="42dp"/>
    <TextView android:id="@+id/nx_n2" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:paddingStart="6dp" android:text="موعد"
        android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
    <TextView android:id="@+id/nx_c2" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:paddingStart="4dp" android:text="" android:textColor="#A89E90" android:textSize="9sp"/>
    <TextView android:id="@+id/nx_x2" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:minWidth="44dp" android:gravity="end" android:paddingStart="6dp" android:text=""
        android:textColor="#E58B4E" android:textSize="8.5sp"/>
  </LinearLayout>
  <LinearLayout android:id="@+id/nx_r3" android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="5dp">
    <TextView android:id="@+id/nx_t3" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:text="" android:textColor="#A89E90" android:textSize="10sp" android:minWidth="42dp"/>
    <TextView android:id="@+id/nx_n3" android:layout_width="0dp" android:layout_weight="1"
        android:layout_height="wrap_content" android:paddingStart="6dp" android:text="موعد"
        android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
    <TextView android:id="@+id/nx_c3" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:paddingStart="4dp" android:text="" android:textColor="#A89E90" android:textSize="9sp"/>
    <TextView android:id="@+id/nx_x3" android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:minWidth="44dp" android:gravity="end" android:paddingStart="6dp" android:text=""
        android:textColor="#E58B4E" android:textSize="8.5sp"/>
  </LinearLayout>
</LinearLayout>
'''

JAVA_FOCUS = '''package com.hossam.daftar;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;

public class FocusWidgetProvider extends AppWidgetProvider {
  public static void updateAll(Context c) {
    AppWidgetManager m = AppWidgetManager.getInstance(c);
    int[] ids = m.getAppWidgetIds(new ComponentName(c, FocusWidgetProvider.class));
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
  static int pillRes(Context c) {
    String k = WidgetSnap.prefs(c).getString("accent", "orange");
    if ("blue".equals(k)) return R.drawable.daftar_w_pill_b;
    if ("violet".equals(k)) return R.drawable.daftar_w_pill_v;
    return R.drawable.daftar_w_pill_o;
  }
  static RemoteViews build(Context c, int id) {
    RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.daftar_widget_focus);
    WidgetSnap.base(c, v);
    JSONObject s = WidgetSnap.snap(c);
    int accent = WidgetSnap.accent(c);
    int text = WidgetSnap.textColor(c);
    int sub = WidgetSnap.subColor(c);
    JSONObject f = s.optJSONObject("focus");
    String title = WidgetSnap.str(f, "title", "");
    v.setTextColor(R.id.fc_head, sub);
    v.setTextColor(R.id.fc_shophead, sub);
    v.setTextColor(R.id.fc_title, text);
    v.setTextColor(R.id.fc_meta, sub);
    v.setTextColor(R.id.fc_done, 0xFF16130F);
    v.setTextColor(R.id.fc_open, sub);
    v.setInt(R.id.fc_done, "setBackgroundResource", pillRes(c));
    v.setTextColor(R.id.fc_add, accent);
    v.setOnClickPendingIntent(R.id.fc_open, WidgetSnap.openApp(c, id));
    if (!title.isEmpty()) {
      v.setViewVisibility(R.id.fc_focus, View.VISIBLE);
      v.setViewVisibility(R.id.fc_shop, View.GONE);
      v.setTextViewText(R.id.fc_title, title);
      v.setTextViewText(R.id.fc_meta, WidgetSnap.str(f, "meta", ""));
      v.setOnClickPendingIntent(R.id.fc_done, WidgetSnap.toggle(c, id, "task", f.optString("id", "")));
      return v;
    }
    v.setViewVisibility(R.id.fc_focus, View.GONE);
    v.setViewVisibility(R.id.fc_shop, View.VISIBLE);
    JSONArray shop = WidgetSnap.arr(s, "shopping");
    int[] rows = { R.id.fc_s1, R.id.fc_s2, R.id.fc_s3 };
    int[] dots = { R.id.fc_d1, R.id.fc_d2, R.id.fc_d3 };
    int[] names = { R.id.fc_n1, R.id.fc_n2, R.id.fc_n3 };
    for (int i = 0; i < 3; i++) {
      JSONObject it = WidgetSnap.at(shop, i);
      if (it == null) { v.setViewVisibility(rows[i], View.GONE); continue; }
      v.setViewVisibility(rows[i], View.VISIBLE);
      boolean done = it.optBoolean("done", false);
      v.setTextViewText(names[i], it.optString("title", ""));
      v.setTextColor(names[i], done ? sub : text);
      v.setImageViewResource(dots[i], done ? R.drawable.daftar_w_tick : R.drawable.daftar_w_circle);
      v.setInt(dots[i], "setColorFilter", done ? accent : sub);
      v.setOnClickPendingIntent(rows[i], WidgetSnap.capture(c, id + i, "note"));
    }
    v.setOnClickPendingIntent(R.id.fc_add, WidgetSnap.capture(c, id, "note"));
    return v;
  }
  @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
}
'''

JAVA_LINE = '''package com.hossam.daftar;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONObject;

public class LineWidgetProvider extends AppWidgetProvider {
  public static void updateAll(Context c) {
    AppWidgetManager m = AppWidgetManager.getInstance(c);
    int[] ids = m.getAppWidgetIds(new ComponentName(c, LineWidgetProvider.class));
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
  static RemoteViews build(Context c, int id) {
    RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.daftar_widget_line);
    WidgetSnap.base(c, v);
    JSONObject s = WidgetSnap.snap(c);
    int text = WidgetSnap.textColor(c);
    JSONObject ln = s.optJSONObject("line");
    int remaining = ln == null ? 0 : ln.optInt("remaining", 0);
    String next = WidgetSnap.str(ln, "next", "");
    int pct = s.optInt("dayPct", 0);
    String head = remaining > 0 ? ("باقي " + remaining + " مهام") : "خلصت مهام النهاردة";
    if (!next.isEmpty()) head = head + " \u00b7 " + next;
    v.setTextViewText(R.id.ln_text, head);
    v.setTextColor(R.id.ln_text, text);
    int[] bars = { R.id.ln_bar_o, R.id.ln_bar_b, R.id.ln_bar_v };
    String k = WidgetSnap.prefs(c).getString("accent", "orange");
    int pick = "blue".equals(k) ? 1 : ("violet".equals(k) ? 2 : 0);
    for (int i = 0; i < bars.length; i++) {
      v.setViewVisibility(bars[i], i == pick ? View.VISIBLE : View.GONE);
      v.setProgressBar(bars[i], 100, pct, false);
    }
    v.setOnClickPendingIntent(R.id.widget_root, WidgetSnap.openApp(c, id));
    return v;
  }
  @Override public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
    for (int id : ids) m.updateAppWidget(id, build(c, id));
  }
}
'''

L_FOCUS = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:layoutDirection="rtl" android:padding="12dp"
    android:background="@drawable/daftar_w_card">
  <LinearLayout android:id="@+id/fc_focus" android:layout_width="match_parent" android:layout_height="match_parent"
      android:orientation="vertical">
    <TextView android:id="@+id/fc_head" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="المهمة الحالية" android:textColor="#A89E90" android:textSize="10sp"/>
    <TextView android:id="@+id/fc_title" android:layout_width="match_parent" android:layout_height="0dp"
        android:layout_weight="1" android:paddingTop="3dp" android:text="مهمة"
        android:textColor="#F6F1E8" android:textSize="13sp" android:textStyle="bold" android:maxLines="3"/>
    <TextView android:id="@+id/fc_meta" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="" android:textColor="#A89E90" android:textSize="10sp" android:maxLines="1"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
        android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="7dp">
      <TextView android:id="@+id/fc_done" android:layout_width="wrap_content" android:layout_height="wrap_content"
          android:text="تم الإنجاز" android:textColor="#16130F" android:textSize="11sp" android:textStyle="bold"
          android:background="@drawable/daftar_w_pill_o" android:paddingStart="12dp" android:paddingEnd="12dp"
          android:paddingTop="6dp" android:paddingBottom="6dp"/>
      <TextView android:id="@+id/fc_open" android:layout_width="0dp" android:layout_weight="1"
          android:layout_height="wrap_content" android:paddingStart="8dp" android:text="افتح دفتر"
          android:textColor="#A89E90" android:textSize="9sp"/>
    </LinearLayout>
  </LinearLayout>
  <LinearLayout android:id="@+id/fc_shop" android:layout_width="match_parent" android:layout_height="match_parent"
      android:orientation="vertical" android:visibility="gone">
    <TextView android:id="@+id/fc_shophead" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="مشتريات المنزل" android:textColor="#A89E90" android:textSize="10sp"/>
    <LinearLayout android:id="@+id/fc_s1" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="7dp">
      <ImageView android:id="@+id/fc_d1" android:layout_width="16dp" android:layout_height="16dp"
          android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العنصر"/>
      <TextView android:id="@+id/fc_n1" android:layout_width="0dp" android:layout_weight="1"
          android:layout_height="wrap_content" android:paddingStart="6dp" android:text="عنصر"
          android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
    </LinearLayout>
    <LinearLayout android:id="@+id/fc_s2" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="4dp">
      <ImageView android:id="@+id/fc_d2" android:layout_width="16dp" android:layout_height="16dp"
          android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العنصر"/>
      <TextView android:id="@+id/fc_n2" android:layout_width="0dp" android:layout_weight="1"
          android:layout_height="wrap_content" android:paddingStart="6dp" android:text="عنصر"
          android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
    </LinearLayout>
    <LinearLayout android:id="@+id/fc_s3" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:orientation="horizontal" android:gravity="center_vertical" android:paddingTop="4dp">
      <ImageView android:id="@+id/fc_d3" android:layout_width="16dp" android:layout_height="16dp"
          android:src="@drawable/daftar_w_circle" android:contentDescription="حالة العنصر"/>
      <TextView android:id="@+id/fc_n3" android:layout_width="0dp" android:layout_weight="1"
          android:layout_height="wrap_content" android:paddingStart="6dp" android:text="عنصر"
          android:textColor="#F6F1E8" android:textSize="11sp" android:maxLines="1"/>
    </LinearLayout>
    <TextView android:id="@+id/fc_add" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:paddingTop="8dp" android:text="+ عنصر جديد" android:textColor="#E58B4E" android:textSize="10sp"/>
  </LinearLayout>
</LinearLayout>
'''

L_LINE = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:layoutDirection="rtl" android:padding="12dp"
    android:gravity="center_vertical" android:background="@drawable/daftar_w_card">
  <TextView android:id="@+id/ln_text" android:layout_width="match_parent" android:layout_height="wrap_content"
      android:text="باقي 0 مهام" android:textColor="#F6F1E8" android:textSize="13sp" android:textStyle="bold"
      android:maxLines="1"/>
  <FrameLayout android:layout_width="match_parent" android:layout_height="4dp" android:layout_marginTop="7dp">
    <ProgressBar android:id="@+id/ln_bar_o" style="?android:attr/progressBarStyleHorizontal"
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:max="100" android:progress="0" android:progressDrawable="@drawable/daftar_w_bar_o"/>
    <ProgressBar android:id="@+id/ln_bar_b" style="?android:attr/progressBarStyleHorizontal"
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:max="100" android:progress="0" android:progressDrawable="@drawable/daftar_w_bar_b"/>
    <ProgressBar android:id="@+id/ln_bar_v" style="?android:attr/progressBarStyleHorizontal"
        android:layout_width="match_parent" android:layout_height="match_parent"
        android:max="100" android:progress="0" android:progressDrawable="@drawable/daftar_w_bar_v"/>
  </FrameLayout>
</LinearLayout>
'''

PROVIDERS = [
    ("MyDayWidgetProvider", "يومي", "daftar_widget_myday_info", 250, 110, 4, 2),
    ("CaptureWidgetProvider", "التقاط سريع", "daftar_widget_capture_info", 250, 60, 4, 1),
    ("HabitsWidgetProvider", "العادات اليومية", "daftar_widget_habits_info", 110, 110, 2, 2),
    ("NextUpWidgetProvider", "المواعيد القادمة", "daftar_widget_nextup_info", 250, 110, 4, 2),
    ("FocusWidgetProvider", "المهمة الحالية", "daftar_widget_focus_info", 110, 110, 2, 2),
    ("LineWidgetProvider", "سطر اليوم", "daftar_widget_line_info", 250, 40, 2, 1),
]


def _info_xml(name, w, h, mw, mh):
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android" '
            f'android:minWidth="{w}dp" android:minHeight="{h}dp" '
            f'android:targetCellWidth="{mw}" android:targetCellHeight="{mh}" '
            'android:updatePeriodMillis="0" android:initialLayout="@layout/' + name + '" '
            'android:resizeMode="horizontal|vertical" android:widgetCategory="home_screen"/>\n')


def patch(root, res_dir, manifest_path):
    """root = مجلد android/app/src/main، res_dir = res، manifest_path = AndroidManifest.xml"""
    java_dir = root / "java/com/hossam/daftar"
    java_dir.mkdir(parents=True, exist_ok=True)
    for name, body in [("WidgetSnap", JAVA_SNAP), ("MyDayWidgetProvider", JAVA_MYDAY),
                       ("CaptureWidgetProvider", JAVA_CAPTURE), ("HabitsWidgetProvider", JAVA_HABITS),
                       ("NextUpWidgetProvider", JAVA_NEXTUP), ("FocusWidgetProvider", JAVA_FOCUS),
                       ("LineWidgetProvider", JAVA_LINE), ("WidgetActionReceiver", JAVA_RECEIVER),
                       ("DaftarWidgetPlugin", JAVA_PLUGIN)]:
        (java_dir / (name + ".java")).write_text(body, encoding="utf-8")

    layout = res_dir / "layout"; drawable = res_dir / "drawable"; xml = res_dir / "xml"
    for d in (layout, drawable, xml):
        d.mkdir(parents=True, exist_ok=True)
    for key, color in DRAWABLES.items():
        if key.startswith("daftar_w_ring"):
            (drawable / (key + ".xml")).write_text(ring_xml(color), encoding="utf-8")
        elif key.startswith("daftar_w_pill"):
            (drawable / (key + ".xml")).write_text(pill_xml(color), encoding="utf-8")
        elif key == "daftar_w_circle_btn":
            continue
        elif key.startswith("daftar_w_bar"):
            (drawable / (key + ".xml")).write_text(bar_xml(color), encoding="utf-8")
        else:
            (drawable / (key + ".xml")).write_text(CARD_XML.format(color=color), encoding="utf-8")
    for icon_name, icon_xml in VEC_ICONS.items():
        (drawable / (icon_name + ".xml")).write_text(icon_xml, encoding="utf-8")
    (drawable / "daftar_w_tick.xml").write_text(VEC_TICK, encoding="utf-8")
    (drawable / "daftar_w_circle.xml").write_text(VEC_CIRCLE, encoding="utf-8")
    for name, body in [("daftar_widget_myday", L_MYDAY), ("daftar_widget_capture", L_CAPTURE),
                       ("daftar_widget_habits", L_HABITS), ("daftar_widget_nextup", L_NEXTUP),
                       ("daftar_widget_focus", L_FOCUS), ("daftar_widget_line", L_LINE)]:
        (layout / (name + ".xml")).write_text(body, encoding="utf-8")
    for cls, label, info, w, h, mw, mh in PROVIDERS:
        (xml / (info + ".xml")).write_text(_info_xml("daftar_widget_" + cls.replace("WidgetProvider", "").lower(), w, h, mw, mh), encoding="utf-8")

    mtext = manifest_path.read_text(encoding="utf-8")
    recv = ""
    for cls, label, info, w, h, mw, mh in PROVIDERS:
        if cls in mtext:
            continue
        recv += (f'<receiver android:name=".{cls}" android:exported="true" android:label="دفتر — {label}">'
                 '<intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE"/></intent-filter>'
                 f'<meta-data android:name="android.appwidget.provider" android:resource="@xml/{info}"/></receiver>')
    if "WidgetActionReceiver" not in mtext:
        recv += ('<receiver android:name=".WidgetActionReceiver" android:exported="false">'
                 '<intent-filter><action android:name="com.hossam.daftar.WIDGET_TOGGLE"/></intent-filter></receiver>')
    if recv:
        mtext = mtext.replace("</application>", recv + "</application>")
        manifest_path.write_text(mtext, encoding="utf-8")

    # MainActivity: التقاط النوع من الودجت
    main = java_dir / "MainActivity.java"
    if main.exists():
        t = main.read_text(encoding="utf-8")
        if "pendingCapture" not in t:
            t = t.replace("public class MainActivity extends BridgeActivity {",
                          "public class MainActivity extends BridgeActivity {\n  public static String pendingCapture = null;", 1)
            t = t.replace("super.onCreate(savedInstanceState);",
                          "super.onCreate(savedInstanceState);\n    readCapture(getIntent());", 1)
            if "readCapture" not in t:
                t = t.rstrip().rstrip("}") + '''
  private void readCapture(android.content.Intent intent) {
    try {
      if (intent != null && intent.getStringExtra("daftar_capture") != null) {
        pendingCapture = intent.getStringExtra("daftar_capture");
      }
    } catch (Exception e) { }
  }
  @Override public void onNewIntent(android.content.Intent intent) {
    super.onNewIntent(intent);
    readCapture(intent);
  }
}
'''
            main.write_text(t, encoding="utf-8")
    print("patch-widgets v2.31: 6 ودجات + مستقبل الضغط + البلجن")
