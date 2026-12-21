/* فحوص نظام تصميم «مسار اليوم» v2.11 — قراءة نصية للتوكنز والقواعد */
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

t('version files agree on 2.11.0 and apk stays unpublished', () => {
  assert.equal(version.version, '2.11.0');
  assert.equal(pkg.version, '2.11.0');
  assert.equal(version.apkReady, false);
  assert.ok(html.includes("const APP_VERSION = '2.11.0';"));
  assert.ok(sw.includes("life-os-v2.11.0"));
});
t('v2.10 surfaces use theme tokens, no hard-coded light panels', () => {
  for (const sel of ['.qconfirm{', '.alltask{', '.radar{', '.mapcard{'])
    assert.ok(html.includes(sel), sel);
  assert.ok(html.includes('background:var(--gold-soft)'));
  assert.ok(html.includes('background:var(--surface-2)'));
});
t('masar light is default, night is explicit saved choice', () => {
  assert.ok(html.includes("var dark=t==='dark';"));
  assert.ok(html.includes("const dark = pref === 'dark';"));
  assert.ok(html.includes('مسار اليوم — فاتح (الافتراضي)'));
  assert.ok(html.includes('مسار اليوم — ليلي'));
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
console.log(`\n${passed} design tests passed`);
