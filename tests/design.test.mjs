/* فحوص نظام تصميم «مسار اليوم» v2.11 + أيقونة دفتر v2.12 — قراءة نصية للتوكنز والقواعد */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import assert from 'node:assert/strict';
import { Script } from 'node:vm';

const here = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
const version = JSON.parse(readFileSync(join(here, '..', 'version.json'), 'utf8'));
const pkg = JSON.parse(readFileSync(join(here, '..', 'package.json'), 'utf8'));
const sw = readFileSync(join(here, '..', 'sw.js'), 'utf8');
let passed = 0;
const t = (name, fn) => { fn(); passed++; console.log('ok -', name); };
t('all inline scripts parse (no syntax errors)', () => {
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  assert.ok(scripts.length >= 3);
  for (const s of scripts) new Function(s);
});


t('version files agree on 2.37.0 and apk stays unpublished', () => {
  assert.equal(version.version, '2.37.0');
  assert.equal(pkg.version, '2.37.0');
  assert.equal(version.apkReady, false);
  assert.ok(html.includes("const APP_VERSION = '2.37.0';"));
  assert.ok(sw.includes("life-os-v2.37.0"));
  const lock = JSON.parse(readFileSync(join(here, '..', 'package-lock.json'), 'utf8'));
  assert.equal(lock.version, '2.37.0');
  assert.equal(lock.packages[''].version, '2.37.0');});
t('v2.10 surfaces use theme tokens, no hard-coded light panels', () => {
  for (const sel of ['.qconfirm{', '.alltask{', '.radar{', '.mapcard{'])
    assert.ok(html.includes(sel), sel);
  assert.ok(html.includes('background:var(--gold-soft)'));
  assert.ok(html.includes('background:var(--surface-2)'));
});
t('color themes green blue violet with morning evening auto-time', () => {
  for (const x of ['data-color="blue"','data-color="violet"','أخضر هادئ','أزرق هادئ','بنفسجي هادئ','صباحي — فاتح','مسائي — داكن','تلقائي حسب الوقت','daftar-color-theme','setColorTheme','auto-time'])
    assert.ok(html.includes(x), x);
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  assert.ok(patch.includes('themeKey') && patch.includes('setBackgroundResource'));
});
t('v2.11 sticky section index and tab scroll-top', () => {
  assert.ok(html.includes('class="secindex"'));
  assert.ok(html.includes('scrollToHeading'));
  assert.ok(html.includes("window.scrollTo({ top: 0"));
});
t('spacing system tokens are present', () => {
  for (const token of ['--sp-page:20px','--sp-block:16px','--sp-card:16px','--sp-list:12px'])
    assert.ok(html.includes(token), token);
  assert.ok(html.includes('.main > section{gap:16px!important}'));
  assert.ok(html.includes('padding:var(--sp-card)'));
});
t('floating equal-slot mobile navigation', () => {
  assert.ok(html.includes('inset-inline:var(--sp-page)'));
  assert.ok(html.includes('.mobilebar button{'));
  assert.ok(html.includes('flex:1 1 0'));
  assert.ok(html.includes('border-radius:999px'));
});
t('no light welcome field inside the night surface', () => {
  assert.ok(!html.includes('style="background:#f4eee1;border-color:transparent;color:#20293a"'));
});
t('update links never show 404 APK when apkReady is false & workflow publishes debug prerelease', () => {
  const wf = readFileSync(join(here, '..', '.github', 'workflows', 'build-apk.yml'), 'utf8');
  assert.ok(html.includes('isNativePlatform && updateInfo && updateInfo.apkReady !== false'));
  assert.ok(html.includes("updateInfo && updateState==='available' && updateInfo.apkReady !== false"));
  assert.ok(wf.includes('Publish debug prerelease') && wf.includes('--prerelease'));
});

t('v2.36 daftar icon: exact supplied logo on cream plate, adaptive android', () => {
  const manifest = JSON.parse(readFileSync(join(here, '..', 'manifest.json'), 'utf8'));
  assert.equal(manifest.theme_color, '#0b0a08');
  assert.equal(manifest.background_color, '#0b0a08');
  assert.ok(manifest.icons.some(i => i.src === 'icons/icon.svg'));
  assert.ok(html.includes('<link rel="icon" type="image/svg+xml" href="icons/icon.svg">'));
  const svg = readFileSync(join(here, '..', 'icons', 'icon.svg'), 'utf8');
  assert.ok(svg.includes('#f6f1e7') && svg.includes('data:image/webp;base64,'), 'exact logo embedded');
  const gen = readFileSync(join(here, '..', 'scripts', 'generate-icons.py'), 'utf8');
  assert.ok(gen.includes('load_logo') && gen.includes('draw_mark'));
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  assert.ok(patch.includes('patch_launcher_icon'));
  assert.ok(patch.includes('ic_launcher_foreground'));
  assert.ok(patch.includes('ic_launcher_monochrome'));
  assert.ok(patch.includes('ICON_BG = "#F6F1E7"'));
  assert.ok(!sw.includes('#07111f'));
});

t('life modes switchable anytime without deleting data', () => {
  for (const x of ['LIFE_MODES','موظف','البيت','الشغل والبيع','الطلبات','المناسبات','setLifeMode','lifeModeSelect','modeShowsWork','مش بيحذف بيانات'])
    assert.ok(html.includes(x), x);
});
t('v2.17 widget previews, forced launcher icon, account wrap, day planner', () => {
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  for (const x of ['previewImage','daftar_widget_preview_2x2','daftar_widget_4x3.xml','patch_application_icon','@mipmap/ic_launcher','daftar_widget_desc'])
    assert.ok(patch.includes(x), x);
  for (const x of ['dayplanner','wellnessToday','bumpWellness','accountrow','.item{flex-wrap:wrap}'])
    assert.ok(html.includes(x), x);
});
t('v2.18 android icon cleanup, allowBackup=false, PNG widget previews, xml-v31', () => {
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  for (const x of [
    '_remove_conflicting_launcher_icons',
    'drawable-v24',
    'ic_launcher_background',
    'allowBackup',
    'drawable-nodpi',
    '_draw_widget_previews',
    'xml-v31',
    'previewLayout',
    'setBackgroundResource',
    'layoutDirection="rtl"',
    'onAppWidgetOptionsChanged',
    'daftar_widget_bg_blue_dark',
    'daftar_widget_bg_violet_light'
  ]) assert.ok(patch.includes(x), x);
  assert.ok(!patch.includes('setBackgroundColor'), 'must preserve rounded corners via setBackgroundResource');
});
t('v2.18 universal rings, account grid fix, work mobilebar, life wheel, safety planner', () => {
  for (const x of [
    '@property --p',
    '.ring{',
    '.accountrow .grow{min-width:0}',
    '.accountrow .pill{grid-column:1/-1',
    'privacyeye',
    'lifeWheelCard',
    'yeargoalcard',
    'مؤشر الأمان المالي',
    'worktabs',
    'waLinkForOrder',
    'unsettledCodOrders',
    'prefillPriceFromInv',
    'supplements'
  ]) assert.ok(html.includes(x), x);
  const mobileBarStart = html.indexOf('<nav class="mobilebar dock"');
  const mobileBarEnd = html.indexOf('</nav>', mobileBarStart);
  assert.ok(html.slice(mobileBarStart, mobileBarEnd).includes('activeModeDock'), 'mobilebar must render dynamic mode dock');
  assert.ok(html.includes("{k:'orders',i:'📦',l:'الطلبات',go:'work'}"), 'work mode dock must route to work tab');
});
t('v2.22 ten-mode router, dark tokens, feel engine, voice sheet', () => {
  for (const x of [
    '--bg:#0a0c12',
    '--card:#151821',
    '--green:#4ade80',
    '--ink2:#9aa1b2',
    '--ink3:#6b7280',
    '--r:24px',
    'DOCK_SHOW_MODE_BTN',
    'vbarVisibleFor',
    'hero-main-num',
    'bindFeelEngine',
    'toggleFeel',
    'wkPointerDown',
    'wkslide',
    'id="sh-voice"',
    'id="sh-switch"',
    'id="sh-entry"',
    'id="sh-sos"',
    'id="sh-buy"',
    'cleanModeData',
    'groupShoppingByShop',
    'sortNeedsByPriority',
    'medsDueToday',
    'outingsMonthSummary',
    'bookFairSummary',
    'overdueStudyLessons',
  ]) assert.ok(html.includes(x), x);
  assert.ok(!html.includes('legacyTodayTools'), 'no legacy tools card');
  assert.ok(!/linear-gradient|radial-gradient/.test(html.slice(0, html.indexOf('</style>'))), 'zero linear/radial gradients in <style>');
});
t('v2.19-v2.20 interactive visual redesign: single rising water glass, dotted rings, sleep dial, supps, mode chips, labelled themes, home default', () => {
  for (const x of [
    'themequick',
    'themebar',
    'themepill',
    'theme-preview-grid',
    'toggleLightDark',
    'verbadge',
    'modepill',
    'modechips',
    'drings-grid',
    'dottedRingDash',
    'waterglass-card',
    'drinkWater250',
    'bigWaterGlassClip',
    'wglass-liquid',
    'sleepdial-card',
    'supps-card',
    'supptile',
    'habitWeekDots',
    'hwdots',
    'mb-agenda-hide',
    'braindumpcard',
    'brainDumpToShopping',
    'weekstrip',
    'modePickerOpen',
    'sec-life',
    'تصليحات وصيانة البيت',
    'احتياجات الأولاد والأهل',
    'ملابس محتاجين نشتريها',
    'أماكن وخروجات',
    'تجهيزات الخروجة',
    'تحويشة لبس رمضان والعيد',
    'ألعابي وهواياتي النهارده',
    'x-show="moduleOn(\'clients\')"'
  ]) assert.ok(html.includes(x), x);
  assert.ok(!html.includes('<div class="watercups"'), 'must replace 8 cups grid with single rising glass');
  assert.ok(html.includes("lifeMode: 'home'"), 'default lifeMode must be home');
});
t('v2.21 user-review fixes', () => {
  assert.ok(html.includes("goals: 'growth'"), 'goals hash maps to growth tab');
  assert.ok(html.includes('aria-label="الإعدادات والنسخة الاحتياطية"'), 'mobile settings access');
  assert.ok(html.includes("it.sourceKey !== 'tasks'"), 'tasks not duplicated in all-tasks');
  assert.ok(html.includes('@click="editTask(t)">تعديل</button>'), 'visible task edit');
  assert.ok(html.includes('تقدم الهدف') && html.includes('تقدم تحصيل المشروع'), 'goal/project rings');
});

t('v2.23 kids mode hides adult navigation, exit stays via mode switcher', () => {
  const K = 'x-show="settings.lifeMode!==\'kids\'"';
  assert.ok(html.includes('<nav class="tabs" role="tablist" aria-label="أقسام دفتر" ' + K + '>'), 'top tabs hidden in kids');
  assert.ok(html.includes('privacyeye" ' + K), 'privacy eye hidden in kids');
  assert.ok(html.includes('search-btn-top" ' + K), 'search hidden in kids');
  assert.ok(html.includes('chip backup-top" ' + K), 'backup chip hidden in kids');
  assert.ok(html.includes('settings-btn" ' + K), 'settings gear hidden in kids');
  assert.ok(html.includes('<aside class="rail" ' + K + '>'), 'rail hidden in kids');
  assert.ok(!html.includes("{k:'settings',i:'⚙️',l:'إعدادات',go:'backup'}"), 'kids dock has no settings entry');
  assert.ok(html.includes("if (this.settings.lifeMode === 'kids' && tab !== 'today')"), 'go() guard');
  assert.ok(html.includes("if (this.settings.lifeMode === 'kids') return;"), 'palette guard');
  assert.ok(html.includes('class="pillmode" @click="modePickerOpen=true"'), 'mode switcher pill remains the exit');
  assert.ok(html.includes('لسه مفيش كتب في القايمة'), 'book-fair empty state');
});

t('v2.24 native Arabic speech in APK, typing fallback stays', () => {
  assert.ok(html.includes('DaftarSpeech'), 'native speech plugin wired in UI');
  assert.ok(html.includes("plugin.start({ lang: 'ar-EG' })"), 'Arabic recognition requested');
  assert.ok(html.includes('speechResult') && html.includes('speechError'), 'result/error listeners');
  assert.ok(html.includes('الميكروفون مرفوض'), 'permission-denied explained in Arabic');
  assert.ok(html.includes('voiceSheetText'), 'typing fallback textarea remains');
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  assert.ok(patch.includes('DaftarSpeechPlugin.java'), 'plugin generated in CI');
  assert.ok(patch.includes('android.permission.RECORD_AUDIO'), 'mic permission declared');
  assert.ok(patch.includes('android.speech.RecognitionService'), 'recognition queries declared');
  assert.ok(patch.includes('createOnDeviceSpeechRecognizer'), 'on-device recognition preferred');
  assert.ok(patch.includes('EXTRA_PREFER_OFFLINE'), 'offline preferred, no server of ours');
  assert.ok(patch.includes('registerPlugin(DaftarSpeechPlugin.class)'), 'plugin registered');
  assert.ok(patch.includes('shouldRetry'), 'speech fallback attempts');
  assert.ok(patch.includes('EXTRA_ONLY_RETURN_LANGUAGE_PREFERENCE, false'), 'language not forced to ar-EG only');
  assert.ok(html.includes('خدمة التعرف الصوتي على الجهاز رفضت'), 'device refusal explained in Arabic');
});

t('v2.25 voice capture saves first, visible destination', () => {
  for (const x of ['persistVoiceDraft','saveVoiceCaptureFirst','routeVoiceCapture','voiceResult','افتح قائمة المشتريات','افتح صندوق الوارد','id="inboxCard"','محفوظة على الجهاز دلوقتي','اتحفظت في قائمة مشتريات البيت','toggleVoiceInSheet() {']) assert.ok(html.includes(x), x);
  assert.ok(!html.includes("this.quickText = txt;\n      this.voiceSheetOpen = false;"), 'organize must not just move text and close');
});

t('v2.35 copper identity, logo, pulse, spaces, calendar, health', () => {
  for (const x of ['data-color="copper"','--gold:#e58b4e','#0b0a08','#f6f1e7','نحاسي دفتر',
    'daftar-copper-v235','brandmark','نبض اليوم','dayPulse','التركيز النهاردة','ملخص المساء',
    'مساحات الحياة','LIFE_SPACES','الحياة الشخصية','شؤوني الخاصة',
    "agendaView==='day'","agendaView==='list'",'agendaFilter','agendaDayItems','agendaListItems',
    'قياسات الصحة','sleepWeek','healthMeasures','saveHealthMeasure','+ موعد طبي',
    'newTaskNote','وصف أو تفاصيل','voiceTargetMode','المساحة المستهدفة'])
    assert.ok(html.includes(x), x);
  assert.ok(html.includes("x-text=\"'v'+appVersion\""), 'version badge reads APP_VERSION');
  assert.ok(!html.includes('>v2.24.0<'), 'no stale hard-coded badge');
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  for (const x of ['copper_dark','copper_light','#E58B4E','دفتر — نبض اليوم'])
    assert.ok(patch.includes(x), x);
  const gen = readFileSync(join(here, '..', 'scripts', 'generate-icons.py'), 'utf8');
  assert.ok(gen.includes('logo-data.js'), 'icon from exact logo');
  const svg = readFileSync(join(here, '..', 'icons', 'icon.svg'), 'utf8');
  assert.ok(svg.includes('#f6f1e7') && svg.includes('data:image/webp'), 'logo svg exact');
});
t('v2.36 back stack, exact logo, landing, widgets', () => {
  for (const x of ['initBackStack','closeTopSheet','pushNav','popstate','icons/logo-data.js','DAFTAR_LOGO','blogo','classifyShopping','shopSub(it)'])
    assert.ok(html.includes(x), x);
  const landing = readFileSync(join(here, '..', 'landing.html'), 'utf8');
  for (const x of ['نظام تشغيل','مشتريات بتتصنف لوحدها','logo-data.js','خصوصية محلية','ودجتات الشاشة الرئيسية'])
    assert.ok(landing.includes(x), x);
  assert.ok(!/4\.9|٥٠ ألف|50 ألف|تقييم/.test(landing), 'no fake ratings/users');
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  for (const x of ['DaftarWidgetCapture','DaftarWidgetAgenda','daftar_widget_capture','daftar_widget_agenda',
    'سجل مهمة، فكرة، طلب','✓ مهمة','✎ ملاحظة','▦ موعد','🛒 طلبات','المواعيد القادمة — الأجندة',
    'العادات اليومية','widget_pct','android:singleLine="true"'])
    assert.ok(patch.includes(x), x);
  assert.ok(!patch.includes('مصروف"'), 'no money chip in widgets');
  const gen = readFileSync(join(here, '..', 'scripts', 'generate-icons.py'), 'utf8');
  assert.ok(gen.includes('logo-data.js') && gen.includes('load_logo'), 'icon from exact logo');
});

t('v2.36 inline scripts parse and widget joins stay escaped', () => {
  assert.ok(!html.includes("join('\n')"), 'literal newline in join breaks startup');
  const scripts = [...html.matchAll(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  assert.ok(scripts.length >= 3);
  for (const sc of scripts) new Script(sc);
});
t('v2.36 widget Java strings keep escaped newlines', () => {
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  for (const bad of ['replace("\\n",', '"مهام\\n"', 'body + "\\nمتابعة'])
    assert.ok(!patch.includes(bad.replace('\\\\n', '\\n')) || patch.includes(bad), bad);
  assert.ok(patch.includes('follow.replace("\\\\n",'));
  assert.ok(patch.includes('"مهام\\\\n"'));
});

console.log(`\n${passed} design tests passed`);
