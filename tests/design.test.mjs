/* فحوص نظام تصميم «مسار اليوم» v2.11 + أيقونة دفتر v2.12 — قراءة نصية للتوكنز والقواعد */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import assert from 'node:assert/strict';

const here = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
const version = JSON.parse(readFileSync(join(here, '..', 'version.json'), 'utf8'));
const pkg = JSON.parse(readFileSync(join(here, '..', 'package.json'), 'utf8'));
const sw = readFileSync(join(here, '..', 'sw.js'), 'utf8');
let passed = 0;
const t = (name, fn) => { fn(); passed++; console.log('ok -', name); };

t('version files agree on 2.33.0 and apk stays unpublished', () => {
  assert.equal(version.version, '2.33.0');
  assert.equal(pkg.version, '2.33.0');
  assert.equal(version.apkReady, false);
  assert.ok(html.includes("const APP_VERSION = '2.33.0';"));
  assert.ok(sw.includes("life-os-v2.33.0"));
  const lock = JSON.parse(readFileSync(join(here, '..', 'package-lock.json'), 'utf8'));
  assert.equal(lock.version, '2.33.0');
  assert.equal(lock.packages[''].version, '2.33.0');
});
t('v2.10 surfaces use theme tokens, no hard-coded light panels', () => {
  for (const sel of ['.qconfirm{', '.alltask{', '.radar{', '.mapcard{'])
    assert.ok(html.includes(sel), sel);
  assert.ok(html.includes('background:var(--gold-soft)'));
  assert.ok(html.includes('background:var(--surface-2)'));
});
t('color themes green blue violet with morning evening auto-time', () => {
  for (const x of ['data-color="blue"','data-color="violet"','برتقالي','أزرق','بنفسجي','فاتح','داكن','حسب الوقت','daftar-color-theme','setColorTheme','auto-time'])
    assert.ok(html.includes(x), x);
  // v2.31: الودجات بقت في scripts/widgets-android.py وبتقرا الثيم واللون المحفوظين
  const wid = readFileSync(join(here, '..', 'scripts', 'widgets-android.py'), 'utf8');
  assert.ok(wid.includes('setBackgroundResource'));
  assert.ok(wid.includes('getString("theme"') && wid.includes('getString("accentColor"'));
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

t('v2.33 official logo: calligraphic wordmark, copper bookmark, adaptive android', () => {
  const manifest = JSON.parse(readFileSync(join(here, '..', 'manifest.json'), 'utf8'));
  assert.equal(manifest.theme_color, '#f6f1e7');
  assert.equal(manifest.background_color, '#f6f1e7');
  assert.ok(manifest.icons.some(i => i.src === 'icons/icon.svg'));
  assert.ok(html.includes('<link rel="icon" type="image/svg+xml" href="icons/icon.svg">'));
  assert.ok(html.includes('icons/logo-dark.png') && html.includes('icons/logo-source.png'));
  const svg = readFileSync(join(here, '..', 'icons', 'icon.svg'), 'utf8');
  for (const color of ['#F6F1E7', '#121A22', '#D9814F', '#E8C17F'])
    assert.ok(svg.includes(color), color);
  const gen = readFileSync(join(here, '..', 'scripts', 'generate-icons.py'), 'utf8');
  assert.ok(gen.includes('logo-source.png') && gen.includes('logo-dark.png'));
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  assert.ok(patch.includes('patch_launcher_icon'));
  assert.ok(patch.includes('ic_launcher_foreground'));
  assert.ok(patch.includes('ic_launcher_monochrome'));
  assert.ok(patch.includes('ICON_BG = "#F6F1E7"'));
  assert.ok(!sw.includes('#07111f'));
});

t('v2.33 prompt completions: 4 calendar views, health sparkline & measurements, doc preview, capture spaces, privacy-safe widgets', () => {
  for (const x of ['agendaDayTimeline', 'agendaUpcomingList', 'agendaFilter', 'healthSleepSparkPoints', 'saveHealthMeasurement', 'docPreview', 'docFolderFilter', 'filteredLifeDocs', 'qcap-spaces', 'newTaskNote', 'نبض اليوم', 'data-space="self"'])
    assert.ok(html.includes(x), 'missing ' + x);
  const wid = readFileSync(join(here, '..', 'scripts', 'widgets-android.py'), 'utf8');
  for (const forbidden of ['amountMinor', 'zakat', 'docVault', 'vaultKey'])
    assert.ok(!wid.includes(forbidden), 'widget leaked ' + forbidden);
});

t('life modes switchable anytime without deleting data', () => {
  for (const x of ['LIFE_MODES','موظف','البيت','الشغل والبيع','الطلبات','المناسبات','setLifeMode','lifeModeSelect','modeShowsWork','مش بيحذف بيانات'])
    assert.ok(html.includes(x), x);
});
t('v2.17 widget previews, forced launcher icon, account wrap, day planner', () => {
  const patch = readFileSync(join(here, '..', 'scripts', 'patch-android.py'), 'utf8');
  // v2.31: الودجات القديمة اتشالت (previewImage/daftar_widget_4x3.xml)، والأيقونة لسه مفروضة
  for (const x of ['patch_application_icon','@mipmap/ic_launcher'])
    assert.ok(patch.includes(x), x);
  const wid = readFileSync(join(here, '..', 'scripts', 'widgets-android.py'), 'utf8');
  assert.ok(wid.includes('_info_xml') && wid.includes('appwidget-provider'));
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
    '_draw_widget_previews'
  ]) assert.ok(patch.includes(x), x);
  // v2.31: زوايا الودجات المستديرة بقت من drawables في widgets-android.py
  const wid = readFileSync(join(here, '..', 'scripts', 'widgets-android.py'), 'utf8');
  assert.ok(wid.includes('setBackgroundResource') && wid.includes('layoutDirection="rtl"'));
  assert.ok(!wid.includes('setBackgroundColor'), 'must preserve rounded corners via setBackgroundResource');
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
  /* v2.28: التنقل بقى أربعة عناصر ثابتة + زر إضافة سريعة، والمودات بقت طبقة فوق الكيانات */
  const bar = html.slice(mobileBarStart, mobileBarEnd);
  for (const x of ["navTo('day')", "navTo('modes')", "go('agenda')", "go('alerts')", "openCapture()"]) assert.ok(bar.includes(x), 'dock item ' + x);
  assert.ok(bar.includes('class="plus"'), 'raised plus slot');
  assert.ok(html.includes('class="fab"'), 'quick capture fab');
  assert.ok(html.includes("{ key:'work', label:'العمل', icon:'briefcase'"), 'work mode still exists as a mode');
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
    'legacyTodayTools'
  ]) assert.ok(html.includes(x), x);
  /* v2.31: التصميم الجديد بيستخدم تدرّج واحد في حلقة اليوم بس — بره طبقة الثيم لسه ممنوع */
  assert.ok(!/linear-gradient|radial-gradient/.test(html.slice(0, html.indexOf('v2.31 — طبقة الثيم')).replace(/-webkit-mask-image:[^;}]*/g,'').replace(/(^|[;{\s])mask-image:[^;}]*/g,'')), 'zero linear/radial gradients outside the v2.31 layer');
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
console.log(`\n${passed} design tests passed`);
