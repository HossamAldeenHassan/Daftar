/* اختبارات أسوأ يوم لدفتر (SPEC.md): تكرار إرسال، تعديلات سريعة متكررة،
   حجم بيانات كبير، وبيانات بايظة/جزئية. نفس استخراج المنطق النقي من
   index.html زي logic.test.mjs. التشغيل: node tests/worst-day.test.mjs */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const here = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
const start = html.indexOf('<script>/* ================= أدوات مساعدة');
const end = html.indexOf('/* ================= قاعدة البيانات ================= */');
assert.ok(start >= 0 && end > start, 'pure section markers found');
const src = html.slice(start + '<script>'.length, end);
const ctx = vm.createContext({ console, crypto: globalThis.crypto,
  btoa: globalThis.btoa, atob: globalThis.atob,
  TextEncoder, TextDecoder, setTimeout, clearTimeout, URLSearchParams });
vm.runInContext(src + `
;globalThis.__x = { monthTotals, validateBackupData, encryptBackupText,
  decryptBackupText, planCommitments, parseSms, smsFingerprint, smsDuplicate,
  parseCsvText, guessCsvMapping, csvImportPlan, dataHealthCheck,
  transitionTaskState, taskStateOf, applyQuoteTransition, appendAuditLog,
  cleanSettingsRows };`, ctx);
const X = ctx.__x;
const TODAY = '2026-12-11';

let passed = 0;
const t = (name, fn) => { fn(); passed++; console.log('ok -', name); };
const ta = async (name, fn) => { await fn(); passed++; console.log('ok -', name); };

/* ---- تكرار الإرسال / idempotency ---- */
t('worst-day: same SMS submitted 5x is one entry, rest duplicates', () => {
  const p = X.parseSms('InstaPay: تم استلام 500 جنيه من أحمد. رقم العملية: ABC123', TODAY);
  const entries = [];
  let added = 0;
  for (let i = 0; i < 5; i++) {
    if (!X.smsDuplicate(entries, p, TODAY)) {
      entries.push({ id: 'e' + i, kind: 'income', status: 'paid', date: TODAY,
        amountMinor: p.amountMinor, smsRef: p.reference,
        smsProvider: p.provider, smsFingerprint: X.smsFingerprint(p, TODAY),
        personName: 'أحمد' });
      added++;
    }
  }
  assert.equal(added, 1);
  assert.equal(entries.length, 1);
});

t('worst-day: re-importing same CSV file adds zero rows second time', () => {
  const csv = 'الاسم,المبلغ,الاتجاه,تاريخ الاستحقاق\n' +
    'أحمد,1250,ليّ,2026-12-20\nسارة,500,عليّ,2026-12-25\n';
  const rows = X.parseCsvText(csv);
  const mapping = X.guessCsvMapping(rows[0]);
  const first = X.csvImportPlan(rows.slice(1), mapping, [], e => e.personName);
  assert.equal(first.valid, 2);
  /* زي applyCsvImport بالظبط: الكل receivable والاتجاه في direction */
  const existing = first.rows.filter(r => r.include).map((r, i) => ({
    id: 'x' + i, kind: 'receivable',
    status: 'due', direction: r.direction, amountMinor: r.amountMinor,
    dueDate: r.dueDate, personName: r.person }));
  const second = X.csvImportPlan(rows.slice(1), mapping, existing,
    e => e.personName);
  assert.equal(second.valid, 0);
  assert.ok(second.rows.every(r => r.duplicate && !r.include));
});

t('worst-day: commitment generation re-run plans nothing new', () => {
  const tpl = { id: 't1', kind: 'commitment', recurrence: 'monthly',
    status: 'due', amountMinor: 350000, dueDate: '2026-10-15',
    date: '2026-10-15' };
  const planned = X.planCommitments([tpl], TODAY);
  assert.ok(planned.length >= 2);
  const withGenerated = [tpl, ...planned.map((g, i) => ({
    id: 'g' + i, kind: 'commitment', status: 'due', templateId: 't1',
    genMonth: g.genMonth, dueDate: g.dueDate, date: g.dueDate,
    amountMinor: 350000 }))];
  assert.equal(X.planCommitments(withGenerated, TODAY).length, 0);
});

/* ---- تعديلات سريعة / متكررة ---- */
t('worst-day: rapid task state flips settle, no field leakage', () => {
  let task = { id: 't1', title: 'مهمة', status: 'open', dueDate: TODAY };
  for (let i = 0; i < 50; i++) {
    task = X.transitionTaskState(task, 'waiting', { who: 'العميل' }, TODAY);
    task = X.transitionTaskState(task, 'resume', {}, TODAY);
  }
  assert.equal(X.taskStateOf(task), ''); /* '' = نشطة */
  assert.equal(task.waitingFor, '');
  assert.equal(task.id, 't1');
  assert.equal(task.title, 'مهمة');
});

t('worst-day: double quote approval does not double the value', () => {
  const p = { status: 'جديد', valueMinor: 100000, quoteState: 'sent',
    quoteAmountMinor: 120000, quoteSentDate: '2026-12-01',
    quoteValidUntil: '2026-12-20' };
  const once = X.applyQuoteTransition(p, 'approved', TODAY, 0);
  const twice = X.applyQuoteTransition(once, 'approved', TODAY, 0);
  assert.equal(once.valueMinor, 120000);
  assert.equal(twice.valueMinor, 120000);
  assert.equal(twice.quoteState, 'approved');
});

t('worst-day: audit log under 5000 rapid appends stays capped', () => {
  let log = [];
  for (let i = 0; i < 5000; i++) {
    log = X.appendAuditLog(log, { id: 'a' + i,
      at: '2026-12-11T00:00:00Z', action: 'edit', label: 'حدث ' + i });
  }
  assert.ok(log.length <= 300);
  assert.equal(log[log.length - 1].id, 'a4999');
});

/* ---- حجم كبير ---- */
t('worst-day: 50k entries month totals correct and fast', () => {
  const entries = [];
  let income = 0, expense = 0;
  for (let i = 0; i < 50000; i++) {
    const isIncome = i % 3 !== 0;
    const amountMinor = (i % 997) * 100 + 100;
    const day = String((i % 11) + 1).padStart(2, '0'); /* <= TODAY */
    entries.push({ id: 'e' + i, kind: isIncome ? 'income' : 'expense',
      status: 'paid', date: '2026-12-' + day, amountMinor,
      category: 'تصنيف' + (i % 40) });
    if (isIncome) income += amountMinor; else expense += amountMinor;
  }
  const t0 = Date.now();
  const mt = X.monthTotals(entries, '2026-12', TODAY);
  const elapsed = Date.now() - t0;
  assert.equal(mt.incomeMinor, income);
  assert.equal(mt.expenseMinor, expense);
  assert.ok(elapsed < 5000, 'monthTotals 50k took ' + elapsed + 'ms');
});

t('worst-day: health check over 50k rows finds planted dup ids', () => {
  const entries = [];
  for (let i = 0; i < 50000; i++) {
    entries.push({ id: 'e' + i, accountId: 'a1', amountMinor: 100,
      date: '2026-12-01' });
  }
  entries.push({ id: 'e7', accountId: 'a1', amountMinor: 100,
    date: '2026-12-01' }); /* مكرر مزروع */
  const t0 = Date.now();
  const res = X.dataHealthCheck({ accounts: [{ id: 'a1' }], entries,
    tasks: [] });
  assert.ok(Date.now() - t0 < 5000, 'health check too slow');
  assert.equal(res.ok, false);
});

/* ---- بيانات بايظة / جزئية ---- */
t('worst-day: partial/corrupt backup payloads rejected pre-write', () => {
  const bad = [
    null, undefined, 42, 'نص', [], {},
    { app: 'life-os' },
    { app: 'life-os', schemaVersion: 2 },
    { app: 'life-os', schemaVersion: 2, data: null },
    { app: 'life-os', schemaVersion: 2, data: { entries: 'مش مصفوفة' } },
    { app: 'life-os', schemaVersion: 99, data: {} },
    { app: 'other-app', schemaVersion: 2, data: {} },
  ];
  for (const p of bad) {
    assert.notEqual(X.validateBackupData(p), '',
      'should reject: ' + JSON.stringify(p));
  }
});

t('worst-day: junk settings rows clean to safe defaults, never throw', () => {
  const junk = [null, 42, 'x', {}, { key: 'prefs', value: 'بايظ' },
    { key: 'prefs', value: { zakatRate: 'مش رقم', theme: 123,
      modules: 'x', commissions: [null, 5, {}], auditLog: 'x' } }];
  for (const row of junk) {
    const out = X.cleanSettingsRows([row]);
    assert.ok(Array.isArray(out));
  }
});

await ta('worst-day: tampered encrypted backup refuses to decrypt', async () => {
  const enc = await X.encryptBackupText('{"hello":"دفتر"}', 'كلمة-سر-قوية');
  assert.equal(await X.decryptBackupText(enc, 'كلمة-سر-قوية'),
    '{"hello":"دفتر"}');
  const tampered = { ...enc,
    data: (enc.data[0] === 'A' ? 'B' : 'A') + enc.data.slice(1) };
  await assert.rejects(() => X.decryptBackupText(tampered, 'كلمة-سر-قوية'));
  await assert.rejects(() => X.decryptBackupText(enc, 'غلط'));
});

console.log('\n' + passed + ' worst-day tests passed');
