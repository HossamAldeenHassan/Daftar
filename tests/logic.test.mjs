/* اختبارات منطق دفتر: بتستخرج الدوال النقية من index.html نفسه
   (من أول أدوات المساعدة لحد قبل قاعدة البيانات) وبتشغلها في Node.
   التشغيل: node tests/logic.test.mjs */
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
;globalThis.__x = { toMinor, toLatinDigits, parseNumInput, parseQuick, normAr,
  zakatBaseMinor, zakatWindow, isIncomeZakatEntry, settlementRemaining,
  settlementStatus, csvCell, csvSignedMinor, monthTotals, budgetSpentMinor,
  goldZakat, validateBackupData, sanitizeImportLinks, encryptBackupText,
  decryptBackupText, planCommitments, commitmentSkippedMonths, MAX_MINOR,
  nextTaskOccurrence, firstTaskOccurrence, normalizeRepeat, subtaskProgress,
  resetSubtasks, entryDirection, paymentKindForDirection,
  appliedPaymentsMinor, receivableOutstandingMinor, debtSummary,
  subscriptionSummary, cancelledSavingsMinor, nextMonthlyRenewal,
  isSnoozed, snoozeUntilTomorrow,
  jarBalanceMinor, jarsEarmarkedMinor, jarMonthlyNeeded, donutSegments,
  sixMonthBars, calendarGrid, reviewAnalytics, pomodoroElapsed,
  parseShareParams, nativeNotifPlan, stableNotifId, catStyleFor,
  cleanCatStyles, cleanSettingsRows, addDaysISO,
  APP_VERSION, parseSemver, compareSemver, cleanUpdateManifest,
  updateCheckDue, updateDecision, backupReminderState,
  obligationsForecast, mergeVoiceTranscript,
  parseSms, smsFingerprint, smsDuplicate, cleanSmsRules, smsCategoryFor,
  dailyAllowance, hijriApproxDate, nextHijriApprox, seasonalSuggestion,
  returnState, mitTasksOf, canAddMit, reconciliation, reconTrust,
  cleanReservoir, reservoirSuggestion, distributeMinor, reservoirCoverage,
  pipelineState, followUpLadder, followUpTemplate, clientConcentration,
  clientLateness, dormantClients, backupTestSummary, bnplCalc, commitmentsRatio,
  collectionQueue, habitMonthAttendance, computeStreak,
  ZAKAT_METHODS, zakatMethodOf, nisabForMethod, cleanGoldPieces,
  goldPieceCalc, goldZakatV2, taskStateOf, isTaskDeferred, isTaskWaiting,
  isTaskOnHold, isTaskActive, taskReviewDue, taskFollowUpDue,
  taskWaitingDays, transitionTaskState, REVIEW_STEPS, cleanReviewDraft,
  reviewWizardStep, reviewWizardProgress, cleanNuqut, nuqutSummary,
  cleanDocuments, cleanMeds, memoryDueItems, isTaxEntry, taxRegisterRows,
  taxRegisterSummary, taxRegisterCSV, cleanLockConfig, pinHashB64,
  verifyPin, constantTimeEqual, pinThrottleDelaySec, pinThrottleState,
  lockShouldEngage, isValidPin, normalizePin, daysBetween,
  REMINDER_STEPS, DEFAULT_REMINDER_TEMPLATES, cleanReminderTemplates,
  renderReminderTemplate, cleanReminderLog, debtReminderQueue,
  personInsights, PERSON_TAGS, cleanPersonTags, personTagOf,
  filterGroupsByTag, balanceConfirmText, parseCsvText, guessCsvMapping,
  parseCsvDate, csvDirectionOf, csvImportPlan,
  homeSummary, incomeSplit, isSalaryCategory, dealProfit,
  heroNumber, cleanHeroMode, compactMinor,
  PRO_TEMPLATES, planProTemplate, monthKey,
  budgetAlerts, homeInsights, cleanInsightDismissals, dataHealthCheck,
  CLIENT_STATES, QUOTE_LABELS, cleanTimeline, appendTimeline, timelineOf,
  lastTouchDate, forgottenTier, forgottenItems, forgottenText,
  quoteStateOf, quoteAmountOf, applyQuoteTransition, quoteText,
  cleanCommissions, commissionSummary, projectProfit, trueProfitSummary,
  cleanCatalog, MODULE_DEFS, cleanModules, moduleOn,
  cleanAuditLog, appendAuditLog,
  evalMathExpr, cleanCoupons, couponStatus, hasDangerousKeys,
  cleanPriceHistory, appendPriceHistory, subscriptionRadar,
  quickConfirmModel, MODULE_MAP, ALL_TASK_SOURCES, collectAllTasks, parseShoppingText, parseVoiceShoppingItems, routeVoiceCapture, VOICE_DRAFT_KEY, parseInvoiceLines, cleanPriceMemory, cleanBusiness, businessSummary, parseWhatsAppOrder, pricingCalc, walletUsage, splitCapital, cleanLifeWheel, lifeWheelPoints, safetyPlannerCalc, waMeUrl, renderQuickReply, cleanWellness, cleanHealthMeasures, LIFE_SPACES, cleanYearPlan, DEFAULT_BIZ_TEMPLATES, cleanLifeSpace, waterCupAction, weekStripDays, LIFE_MODES, LIFE_MODE_ALIASES, cleanLifeMode, modeModulesFor, modePlaceholder, waterGlassAdd, waterGlassStats, DEFAULT_SUPPLEMENTS, sleepDialArc, dottedRingDash, habitWeekDots, cleanFeel, cleanModeData, groupShoppingByShop, classifyShopping, shoppingCatOf, shoppingItemSub, bizNum, SPACE20, cleanSpaces20, cleanSpacePrefs, sortNeedsByPriority, medsDueToday, outingsMonthSummary, occasionDaysLeft, bookFairSummary, overdueStudyLessons, DOCK_SHOW_MODE_BTN, vbarVisibleFor, SCHEMA_VERSION, EXPORT_SCHEMA_VERSION, COLOR_THEMES, LIFE_MODE_KEYS_ALL, cleanShoppingItems, cleanMeds, mergeUnknownPrefs, guardedUnknownCopy, UNKNOWN_DROP, PREFS_KEYS };`, ctx);
const X = ctx.__x;

let passed = 0;
const t = (name, fn) => { fn(); passed++; console.log('ok -', name); };
const ta = async (name, fn) => { await fn(); passed++; console.log('ok -', name); };

/* ---- toMinor ---- */
t('toMinor arabic digits and thousands', () => {
  assert.equal(X.toMinor('١٬٢٥٠٫٥٠'), 125050);
  assert.equal(X.toMinor('1.250'), 125000);
  assert.equal(X.toMinor('12.50'), 1250);
  assert.equal(X.toMinor('-50'), -5000);
  assert.equal(X.toMinor(''), 0);
});
t('parseNumInput arabic + zero', () => {
  assert.equal(X.parseNumInput('٥٠'), 50);
  assert.equal(X.parseNumInput('٠'), 0);
  assert.ok(Number.isNaN(X.parseNumInput('')));
});

/* ---- parser: number words ---- */
const TODAY = '2026-12-11'; /* جمعة */
t('parser مية وخمسين', () => {
  const p = X.parseQuick('صرفت مية وخمسين مواصلات', TODAY);
  assert.equal(p.kind, 'expense'); assert.equal(p.amountMinor, 15000);
});
t('parser ألف ونص / نص ألف / خمسة آلاف / ميتين', () => {
  assert.equal(X.parseQuick('قبضت ألف ونص من أحمد', TODAY).amountMinor, 150000);
  assert.equal(X.parseQuick('صرفت نص ألف أكل', TODAY).amountMinor, 50000);
  assert.equal(X.parseQuick('قبضت خمسة آلاف', TODAY).amountMinor, 500000);
  assert.equal(X.parseQuick('صرفت ميتين جنيه', TODAY).amountMinor, 20000);
  assert.equal(X.parseQuick('دخلت تلتمية', TODAY).kind, 'income');
  assert.equal(X.parseQuick('دخلت تلتمية', TODAY).amountMinor, 30000);
  assert.equal(X.parseQuick('جالي ستين جنيه', TODAY).amountMinor, 6000);
});
t('parser الأسبوع الجاي / الشهر الجاي / كمان أسبوع', () => {
  assert.equal(X.parseQuick('مهمة أراجع الحسابات الأسبوع الجاي', TODAY).dateISO, '2026-12-18');
  const pq = X.parseQuick('اجتماع مع أحمد بكرة ٣ العصر', TODAY);
  assert.equal(pq.time, '15:00'); assert.ok(!pq.title.includes('العصر'), pq.title);
  assert.equal(X.parseQuick('مهمة أراجع الحسابات الشهر الجاي', TODAY).dateISO, '2027-01-11');
  assert.equal(X.parseQuick('فكرني أكلم العميل كمان أسبوع', TODAY).dateISO, '2026-12-18');
  assert.equal(X.parseQuick('فكرني أكلم العميل كمان شهر', TODAY).dateISO, '2027-01-11');
});
t('parser أول الشهر / آخر الشهر', () => {
  assert.equal(X.parseQuick('هدفع ٥٠٠٠ الإيجار أول الشهر', TODAY).dateISO, '2027-01-01');
  assert.equal(X.parseQuick('مهمة جرد آخر الشهر', TODAY).dateISO, '2026-12-31');
});
t('parser كل جمعة repeat + title clean', () => {
  const p = X.parseQuick('مهمة مراجعة كل جمعة', TODAY);
  assert.equal(p.kind, 'task');
  assert.deepEqual({ ...p.repeat }, { freq: 'weekly', weekday: 5 });
  assert.equal(p.dateISO, TODAY); /* النهاردة جمعة */
  assert.ok(!p.title.includes('جمعة'));
});
t('parser كل شهر commitment monthly', () => {
  const p = X.parseQuick('إيجار ٥٠٠٠ كل شهر', TODAY);
  assert.equal(p.kind, 'commitment'); assert.equal(p.recurrence, 'monthly');
  assert.equal(p.amountMinor, 500000);
  const p2 = X.parseQuick('عليا ٣٠٠ نت كل أول شهر', TODAY);
  assert.equal(p2.recurrence, 'monthly'); assert.equal(p2.dateISO, '2027-01-01');
});
t('parser كل يوم / كل يومين task repeat', () => {
  assert.deepEqual({ ...X.parseQuick('مهمة قراءة كل يوم', TODAY).repeat }, { freq: 'daily' });
  assert.deepEqual({ ...X.parseQuick('مهمة رياضة كل يومين', TODAY).repeat },
    { freq: 'daily', interval: 2 });
});
t('parser client name 4 words', () => {
  const p = X.parseQuick('ليا عند أحمد محمد علي حسن ٥٠٠', TODAY);
  assert.equal(p.kind, 'receivable');
  assert.equal(p.clientName, 'أحمد محمد علي حسن');
  assert.equal(p.amountMinor, 50000);
});
t('parser strips الجاية from title', () => {
  const p = X.parseQuick('مهمة اجتماع الجمعة الجاية', TODAY);
  assert.ok(!p.title.includes('الجاية'));
  assert.equal(p.dateISO, '2026-12-18');
});
t('parser past explicit date rolls year', () => {
  assert.equal(X.parseQuick('مهمة تجديد 12/1', TODAY).dateISO, '2027-01-12');
  assert.equal(X.parseQuick('مهمة تجديد 20/12', TODAY).dateISO, '2026-12-20');
});
t('parser numeric beats small word', () => {
  const p = X.parseQuick('اشتريت خمسة كتب بـ٢٠٠', TODAY);
  assert.equal(p.amountMinor, 20000);
});

/* ---- zakat window ---- */
const zak = (id, date, createdAt, extra = {}) => ({ id, kind: 'sadaqah',
  status: 'suggested', date, createdAt, zakatKind: 'income',
  zakatCoveredUntil: date, note: 'زكاة مستحقة عن دخل لحد ' + date, ...extra });
const inc = (id, date, createdAt, amountMinor) => ({ id, kind: 'income',
  status: 'paid', date, createdAt, amountMinor });
t('zakat window reopens after deleting last zakat', () => {
  const entries = [inc('i1', '2026-12-01', '2026-12-01T10:00:00Z', 100000),
    zak('z1', '2026-12-05', '2026-12-05T10:00:00Z')];
  let w = X.zakatWindow(entries);
  assert.equal(w.coveredUntil, '2026-12-05');
  assert.equal(X.zakatBaseMinor(entries, w.coveredUntil, w.lastZakatAt, TODAY), 0);
  w = X.zakatWindow(entries.filter(e => e.id !== 'z1'));
  assert.equal(w.found, false);
  assert.equal(X.zakatBaseMinor(entries, w.coveredUntil, w.lastZakatAt, TODAY), 100000);
});
t('zakat backdated income recorded after zakat enters base', () => {
  const entries = [zak('z1', '2026-12-05', '2026-12-05T10:00:00Z'),
    inc('i-old', '2026-11-20', '2026-12-01T10:00:00Z', 50000),
    inc('i-back', '2026-11-25', '2026-12-09T10:00:00Z', 70000),
    inc('i-same', '2026-12-05', '2026-12-05T12:00:00Z', 30000)];
  const w = X.zakatWindow(entries);
  assert.equal(X.zakatBaseMinor(entries, w.coveredUntil, w.lastZakatAt, TODAY), 100000);
});
t('gold zakat entry does not close income window', () => {
  const g = { id: 'g', kind: 'sadaqah', status: 'suggested', date: TODAY,
    createdAt: TODAY + 'T10:00:00Z', zakatKind: 'gold', note: 'زكاة ذهب عن حول' };
  assert.equal(X.zakatWindow([g]).found, false);
});

/* ---- settlement ---- */
t('settlement remaining/status honest after write-off', () => {
  assert.equal(X.settlementRemaining(100000, 40000, 60000), 0);
  assert.equal(X.settlementStatus(100000, 40000, 60000), 'paid');
  /* دفعة اتحذفت: الشطب الجزئي ما بيجمّدش الحالة */
  assert.equal(X.settlementRemaining(100000, 0, 60000), 40000);
  assert.equal(X.settlementStatus(100000, 0, 60000), 'due');
});

/* ---- month totals future exclusion ---- */
t('monthTotals/budget exclude future-dated paid', () => {
  const entries = [
    { kind: 'income', status: 'paid', date: '2026-12-20', amountMinor: 90000 },
    { kind: 'income', status: 'paid', date: '2026-12-10', amountMinor: 10000 },
    { kind: 'expense', status: 'paid', date: '2026-12-25', amountMinor: 5000, category: 'أكل' },
    { kind: 'expense', status: 'paid', date: '2026-12-09', amountMinor: 3000, category: 'أكل' }];
  const mt = X.monthTotals(entries, '2026-12', TODAY);
  assert.equal(mt.incomeMinor, 10000); assert.equal(mt.expenseMinor, 3000);
  assert.equal(X.budgetSpentMinor(entries, 'أكل', '2026-12', TODAY), 3000);
});

/* ---- gold ---- */
t('gold karat nisab on pure grams + needPrice + rate', () => {
  const noPrice = X.goldZakat({ goldGrams: 100, goldKarat: 21,
    goldPricePerGramMinor: 0, hawlStartDate: '2025-01-01', today: TODAY });
  assert.equal(noPrice.aboveNisab, true); assert.equal(noPrice.needPrice, true);
  assert.equal(noPrice.zakatMinor, 0);
  const under = X.goldZakat({ goldGrams: 90, goldKarat: 18,
    goldPricePerGramMinor: 300000, hawlStartDate: '2025-01-01', today: TODAY });
  assert.equal(under.aboveNisab, false); /* 67.5 صافي */
  const due = X.goldZakat({ goldGrams: 100, goldKarat: 24,
    goldPricePerGramMinor: 100000, hawlStartDate: '2025-01-01', today: TODAY,
    zakatRate: 5 });
  assert.equal(due.zakatMinor, Math.round(100 * 100000 * 0.05));
});

/* ---- csv ---- */
t('csvCell formula guard + signed amounts', () => {
  assert.equal(X.csvCell('=SUM(A1)'), '"\'=SUM(A1)"');
  assert.equal(X.csvCell('  +cmd'), '"\'  +cmd"');
  assert.equal(X.csvCell('\n@x'), '"\'\n@x"');
  assert.equal(X.csvCell('-123.45'), '"-123.45"');
  assert.equal(X.csvSignedMinor({ kind: 'expense', amountMinor: 500 }), -500);
  assert.equal(X.csvSignedMinor({ kind: 'commitment', amountMinor: 500 }), -500);
  assert.equal(X.csvSignedMinor({ kind: 'income', amountMinor: 500 }), 500);
  assert.equal(X.csvSignedMinor({ kind: 'receivable', amountMinor: 500 }), 500);
  assert.equal(X.csvSignedMinor({ kind: 'transfer', amountMinor: 500 }), 0);
});

/* ---- commitments backfill ---- */
t('planCommitments backfills up to 12 months + skipped count', () => {
  const tpl = { id: 't1', kind: 'commitment', recurrence: 'monthly',
    status: 'due', amountMinor: 1000, dueDate: '2025-01-15', date: '2025-01-15' };
  const planned = X.planCommitments([tpl], TODAY);
  assert.equal(planned.length, 12);
  assert.ok(X.commitmentSkippedMonths([tpl], TODAY) > 0);
});

/* ---- backup validation ---- */
const goodPayload = () => ({ app: 'life-os', schemaVersion: 2, data: {
  clients: [{ id: 'c1', name: 'أحمد', contact: '0100', note: '' }],
  projects: [{ id: 'p1', clientId: 'c1', name: 'موقع', valueMinor: 100000,
    status: 'شغال', waitingFor: '', nextStep: 'تسليم' }],
  tasks: [{ id: 't1', title: 'مهمة', status: 'open', estimateMin: 30,
    repeat: { freq: 'weekly', weekday: 5 } }],
  entries: [{ id: 'e1', kind: 'income', status: 'paid', amountMinor: 50000,
    date: '2026-12-01', accountId: 'a1', clientId: 'c1', projectId: 'p1',
    note: 'دفعة', currency: 'ج.م', charityType: 'زكاة', writeOffMinor: 0 }],
  accounts: [{ id: 'a1', name: 'كاش', openingMinor: 0 }],
  events: [{ id: 'ev1', title: 'ميتنج', start: '2026-12-12T10:00',
    end: '2026-12-12T11:00', location: 'المكتب', type: 'ميتنج', uid: 'u1' }],
  inbox: [], goals: [{ id: 'g1', title: 'هدف', target: 100, current: 10,
    measure: 'جنيه', status: 'نشط' }],
  learning: [{ id: 'l1', topic: 'صيني', source: 'كورس', url: 'https://x',
    progress: 40, state: 'شغال' }],
  settings: [{ key: 'prefs', value: { zakatRate: 2.5 } },
    { key: 'review:2026-12-11', value: { achievement: 'خلصت', problem: '',
      next: 'أكمل', incomeWeek: 1000 } }],
  dailyNotes: [{ id: '2026-12-11', date: '2026-12-11', successLine: 'يوم حلو' }],
  habits: [], habitLogs: [],
  gam3eyas: [{ id: 'gm1', name: 'جمعية', amountMinor: 100000, members: 10,
    startMonth: '2026-01', myTurnMonth: '2026-06', paidMonths: ['2026-01', '2026-02'],
    linkMoney: true }],
  budgets: [{ id: 'b1', category: 'أكل', limitMinor: 300000 }] } });
t('validateBackup accepts good payload', () => {
  assert.equal(X.validateBackupData(goodPayload()), '');
});
t('validateBackup rejects bad cases', () => {
  const bad = (mutate, label) => {
    const p = goodPayload(); mutate(p);
    assert.notEqual(X.validateBackupData(p), '', label);
  };
  bad(p => { p.data.entries[0].note = 42; }, 'entry note type');
  bad(p => { p.data.entries[0].note = 'x'.repeat(5000); }, 'entry note length');
  bad(p => { p.data.entries[0].writeOffMinor = 999999; }, 'writeOff > amount');
  bad(p => { p.data.entries[0].linkId = 'e1'; }, 'self link');
  bad(p => { p.data.entries[0].templateId = 'e1'; }, 'self template');
  bad(p => { p.data.clients[0].contact = {}; }, 'client contact type');
  bad(p => { p.data.projects[0].waitingFor = 5; }, 'project waitingFor');
  bad(p => { p.data.events[0].end = '2026-12-11T09:00'; }, 'event end<start');
  bad(p => { p.data.events[0].uid = 7; }, 'event uid type');
  bad(p => { p.data.goals[0].target = -1; }, 'goal target negative');
  bad(p => { p.data.learning[0].progress = 140; }, 'learning progress');
  bad(p => { p.data.dailyNotes[0].successLine = 3; }, 'daily successLine');
  bad(p => { p.data.settings[1].value.achievement = 'x'.repeat(3000); }, 'review length');
  bad(p => { p.data.gam3eyas[0].myTurnMonth = '2027-06'; }, 'gam3eya turn out of range');
  bad(p => { p.data.gam3eyas[0].paidMonths = ['2027-01']; }, 'gam3eya paid out of range');
  bad(p => { p.data.entries[0].accountId = 'ghost'; }, 'dangling account link');
});
t('sanitizeImportLinks revives referenced deleted + nulls dead links', () => {
  const p = goodPayload();
  p.data.accounts[0].deletedAt = '2026-12-01T00:00:00Z';
  p.data.tasks[0].goalId = 'g1';
  p.data.goals[0].deletedAt = '2026-12-01T00:00:00Z';
  const res = X.sanitizeImportLinks(p.data);
  assert.equal(p.data.accounts[0].deletedAt, null);
  assert.equal(res.revived, 1);
  assert.equal(p.data.tasks[0].goalId, '');
  assert.equal(res.nulled, 1);
});

/* ---- encryption envelope ---- */
await ta('encryption envelope v1 roundtrip + legacy decrypt', async () => {
  const sealed = await X.encryptBackupText('{"hello":"دفتر"}', 'secret-123');
  assert.equal(sealed.v, 1);
  assert.equal(sealed.kdf.iterations, 210000);
  assert.equal(await X.decryptBackupText(sealed, 'secret-123'), '{"hello":"دفتر"}');
  const legacy = { app: 'life-os', encrypted: true,
    salt: sealed.salt, iv: sealed.iv, data: sealed.data };
  assert.equal(await X.decryptBackupText(legacy, 'secret-123'), '{"hello":"دفتر"}');
  await assert.rejects(() => X.decryptBackupText(sealed, 'wrong-pass'));
});

/* ---- Phase 2A: recurring tasks ---- */
t('next occurrence daily / every 2 / every N skip missed', () => {
  assert.equal(X.nextTaskOccurrence({ freq: 'daily' }, TODAY, TODAY), '2026-12-12');
  /* متأخرة ٣ أيام: بتتخطى اللي فات، مفيش تراكم */
  assert.equal(X.nextTaskOccurrence({ freq: 'daily' }, '2026-12-08', TODAY), '2026-12-12');
  assert.equal(X.nextTaskOccurrence({ freq: 'daily', interval: 2 }, '2026-12-08', TODAY), '2026-12-12');
  assert.equal(X.nextTaskOccurrence({ freq: 'daily', interval: 3 }, TODAY, TODAY), '2026-12-14');
  /* إتمام بدري: اللي بعد الاستحقاق نفسه مش بكرة */
  assert.equal(X.nextTaskOccurrence({ freq: 'daily' }, '2026-12-20', TODAY), '2026-12-21');
});
t('next occurrence weekly weekday skip missed + early', () => {
  /* النهاردة جمعة؛ مهمة كل جمعة استحقاقها النهاردة -> الجمعة الجاية */
  assert.equal(X.nextTaskOccurrence({ freq: 'weekly', weekday: 5 }, TODAY, TODAY), '2026-12-18');
  /* متأخرة ٣ أسابيع واتعملت النهاردة (جمعة) -> الجمعة الجاية بس */
  assert.equal(X.nextTaskOccurrence({ freq: 'weekly', weekday: 5 }, '2026-11-20', TODAY), '2026-12-18');
  /* كل جمعة واتعملت الاتنين قبل معادها -> الجمعة اللي بعد الاستحقاق */
  assert.equal(X.nextTaskOccurrence({ freq: 'weekly', weekday: 5 }, '2026-12-18', '2026-12-14'), '2026-12-25');
  assert.equal(X.firstTaskOccurrence({ freq: 'weekly', weekday: 5 }, TODAY), TODAY);
  assert.equal(X.firstTaskOccurrence({ freq: 'weekly', weekday: 6 }, TODAY), '2026-12-12');
});
t('next occurrence monthly clamp 31 -> Feb 28/29 no drift', () => {
  assert.equal(X.nextTaskOccurrence({ freq: 'monthly', day: 31 }, '2027-01-31', '2027-01-31'), '2027-02-28');
  assert.equal(X.nextTaskOccurrence({ freq: 'monthly', day: 31 }, '2028-01-31', '2028-01-31'), '2028-02-29');
  /* بعد فبراير المقصوص بيرجع ٣١ مارس (اليوم الأصلي محفوظ) */
  assert.equal(X.nextTaskOccurrence({ freq: 'monthly', day: 31 }, '2027-02-28', '2027-02-28'), '2027-03-31');
  assert.equal(X.nextTaskOccurrence({ freq: 'monthly', day: 1 }, '2026-12-01', TODAY), '2027-01-01');
  /* متأخرة شهور: أول مرة جاية بس */
  assert.equal(X.nextTaskOccurrence({ freq: 'monthly', day: 15 }, '2026-09-15', TODAY), '2026-12-15');
  assert.equal(X.firstTaskOccurrence({ freq: 'monthly', day: 31 }, '2027-02-10'), '2027-02-28');
  assert.equal(X.nextTaskOccurrence(null, TODAY, TODAY), '');
  assert.equal(X.normalizeRepeat({ freq: 'yearly' }), null);
});
t('parser كل ٣ أيام + subtask progress/reset', () => {
  assert.deepEqual({ ...X.parseQuick('مهمة رياضة كل 3 أيام', TODAY).repeat },
    { freq: 'daily', interval: 3 });
  const subs = [{ id: '1', title: 'أ', done: true }, { id: '2', title: 'ب', done: false },
    { id: '3', title: 'ج', done: true }, { id: '4', title: 'د', done: false },
    { id: '5', title: 'هـ', done: false }];
  assert.deepEqual({ ...X.subtaskProgress(subs) }, { done: 2, total: 5, pct: 40 });
  assert.ok(X.resetSubtasks(subs).every(x => !x.done));
  assert.deepEqual({ ...X.subtaskProgress(null) }, { done: 0, total: 0, pct: 0 });
});

/* ---- Phase 2A: debt direction ---- */
t('parser عليّ لأحمد / مديون لأحمد = out, ليا عند = in', () => {
  const a = X.parseQuick('عليّ لأحمد 500', TODAY);
  assert.equal(a.kind, 'receivable'); assert.equal(a.direction, 'out');
  assert.equal(a.clientName, 'أحمد'); assert.equal(a.amountMinor, 50000);
  const b = X.parseQuick('مديون لأحمد 500', TODAY);
  assert.equal(b.direction, 'out'); assert.equal(b.clientName, 'أحمد');
  const c = X.parseQuick('عليا 500 لأحمد محمد', TODAY);
  assert.equal(c.direction, 'out'); assert.equal(c.clientName, 'أحمد محمد');
  const d = X.parseQuick('ليا عند أحمد 500', TODAY);
  assert.equal(d.direction, 'in'); assert.equal(d.clientName, 'أحمد');
});
t('settlement direction out: expense payments settle payable', () => {
  assert.equal(X.paymentKindForDirection('out'), 'expense');
  assert.equal(X.paymentKindForDirection('in'), 'income');
  assert.equal(X.entryDirection({}), 'in'); /* بيانات قديمة */
  const payable = { id: 'r1', kind: 'receivable', direction: 'out',
    status: 'due', amountMinor: 50000, writeOffMinor: 0 };
  const entries = [payable,
    { id: 'p1', kind: 'expense', status: 'paid', linkId: 'r1', amountMinor: 20000, date: TODAY },
    { id: 'p2', kind: 'income', status: 'paid', linkId: 'r1', amountMinor: 99900, date: TODAY },
    { id: 'p3', kind: 'expense', status: 'paid', linkId: 'r1', amountMinor: 5000, date: '2027-01-01' }];
  /* الدخل المرتبط والمستقبلي ما بيسوّوش دين عليّ */
  assert.equal(X.appliedPaymentsMinor(entries, payable, TODAY), 20000);
  assert.equal(X.receivableOutstandingMinor(payable, 20000), 30000);
  assert.equal(X.csvSignedMinor(payable), -50000);
  assert.equal(X.csvSignedMinor({ kind: 'receivable', amountMinor: 500 }), 500);
});
t('debtSummary groups by person, net + overdue', () => {
  const entries = [
    { id: 'a', kind: 'receivable', direction: 'in', status: 'due',
      amountMinor: 100000, personName: 'أحمد', dueDate: '2026-12-01' },
    { id: 'b', kind: 'receivable', direction: 'out', status: 'due',
      amountMinor: 40000, personName: 'أحمد', dueDate: '2026-12-20' },
    { id: 'c', kind: 'receivable', status: 'due', amountMinor: 30000,
      personName: 'سارة', dueDate: '2026-12-20' },
    { id: 'd', kind: 'receivable', direction: 'out', status: 'paid',
      amountMinor: 10000, personName: 'سارة', dueDate: '2026-12-01' }];
  const sum = X.debtSummary(entries, { a: 25000, d: 10000 }, null, TODAY);
  assert.equal(sum.inMinor, 105000);   /* 750 + 300 */
  assert.equal(sum.outMinor, 40000);
  assert.equal(sum.netMinor, 65000);
  assert.equal(sum.groups[0].person, 'أحمد');  /* المتأخر الأول */
  assert.equal(sum.groups[0].overdueMinor, 75000);
  assert.equal(sum.groups[0].netMinor, 35000);
});

/* ---- Phase 2A: subscriptions + snooze ---- */
t('parser اشتراك نتفليكس كل شهر; دفعت اشتراك = expense', () => {
  const p = X.parseQuick('اشتراك نتفليكس 200 كل شهر', TODAY);
  assert.equal(p.kind, 'commitment'); assert.equal(p.subscription, true);
  assert.equal(p.recurrence, 'monthly'); assert.equal(p.title, 'نتفليكس');
  assert.equal(p.amountMinor, 20000);
  const paid = X.parseQuick('دفعت اشتراك نتفليكس 200', TODAY);
  assert.equal(paid.kind, 'expense'); assert.equal(paid.subscription, false);
});
t('subscription totals, renewal clamp, cancelled savings, stale', () => {
  const tpl = (id, amountMinor, extra = {}) => ({ id, kind: 'commitment',
    recurrence: 'monthly', subscription: true, status: 'due', amountMinor,
    note: id, dueDate: '2026-01-31', date: '2026-01-31', ...extra });
  const entries = [tpl('netflix', 20000, { lastUsedAt: TODAY }),
    tpl('gym', 50000, { lastUsedAt: '2026-10-01' }),
    tpl('old', 30000, { status: 'void', cancelledAt: '2026-09-15' }),
    { id: 'rent', kind: 'commitment', recurrence: 'monthly', status: 'due',
      amountMinor: 99900, dueDate: '2026-12-01' }];
  const sum = X.subscriptionSummary(entries, TODAY);
  assert.equal(sum.monthlyMinor, 70000);
  assert.equal(sum.yearlyMinor, 840000);
  assert.equal(sum.count, 2);
  /* اتلغى سبتمبر، النهاردة ديسمبر: ٣ شهور × ٣٠٠ */
  assert.equal(sum.savedMinor, 90000);
  assert.equal(X.cancelledSavingsMinor(entries[2], '2026-09-20'), 0);
  assert.equal(X.nextMonthlyRenewal('2026-01-31', '2027-02-10'), '2027-02-28');
  assert.equal(sum.active.find(i => i.entry.id === 'gym').stale, true);
  assert.equal(sum.active.find(i => i.entry.id === 'netflix').stale, false);
});
t('snooze visibility: hidden until tomorrow', () => {
  const until = X.snoozeUntilTomorrow(TODAY);
  assert.equal(until, '2026-12-12');
  assert.equal(X.isSnoozed({ snoozedUntil: until }, TODAY), true);
  assert.equal(X.isSnoozed({ snoozedUntil: until }, '2026-12-12'), false);
  assert.equal(X.isSnoozed({ snoozedUntil: '' }, TODAY), false);
  assert.equal(X.isSnoozed({}, TODAY), false);
});
t('validateBackup Phase 2A fields + old payload still ok', () => {
  const p = goodPayload();
  p.data.tasks[0].subtasks = [{ id: 's1', title: 'خطوة', done: true }];
  p.data.tasks[0].doneLog = [{ at: '2026-12-11T10:00:00Z', dueDate: TODAY }];
  p.data.tasks[0].doneCount = 3;
  p.data.tasks[0].snoozedUntil = '2026-12-12';
  p.data.entries.push({ id: 'e2', kind: 'receivable', direction: 'out',
    status: 'due', amountMinor: 50000, date: TODAY, accountId: 'a1',
    personName: 'أحمد', snoozedUntil: '2026-12-12', note: 'عليّ لأحمد' });
  p.data.entries.push({ id: 'e3', kind: 'commitment', recurrence: 'monthly',
    subscription: true, status: 'void', amountMinor: 20000, date: TODAY,
    dueDate: TODAY, accountId: 'a1', lastUsedAt: '2026-11-01',
    cancelledAt: '2026-12-01', note: 'نتفليكس' });
  assert.equal(X.validateBackupData(p), '');
  const bad = (mutate, label) => {
    const q = goodPayload(); mutate(q);
    assert.notEqual(X.validateBackupData(q), '', label);
  };
  bad(q => { q.data.entries[0].direction = 'sideways'; }, 'bad direction');
  bad(q => { q.data.entries[0].subscription = 'yes'; }, 'bad subscription');
  bad(q => { q.data.entries[0].snoozedUntil = '2026-02-30'; }, 'bad snooze date');
  bad(q => { q.data.tasks[0].subtasks = [{ id: 's', title: 5 }]; }, 'bad subtask');
  bad(q => { q.data.tasks[0].doneLog = [{ at: 'مش تاريخ' }]; }, 'bad doneLog');
  bad(q => { q.data.tasks[0].doneCount = -1; }, 'bad doneCount');
});


/* ---- Phase 2B: حصّالات ---- */
t('jar balance/earmark: in-out, future excluded, clamp per jar', () => {
  const jars = [
    { id: 'j1', name: 'العربية', goalMinor: 1000000, targetDate: '2027-06-11', accountId: 'a1' },
    { id: 'j2', name: 'السفر', goalMinor: 0, accountId: 'a1' },
    { id: 'j3', name: 'محذوفة', goalMinor: 0, deletedAt: '2026-12-01T00:00:00Z' }];
  const entries = [
    { jarId: 'j1', jarDir: 'in', status: 'paid', date: '2026-12-01', amountMinor: 50000 },
    { jarId: 'j1', jarDir: 'in', status: 'paid', date: '2026-12-20', amountMinor: 99900 },
    { jarId: 'j1', jarDir: 'out', status: 'paid', date: '2026-12-05', amountMinor: 20000 },
    { jarId: 'j1', jarDir: 'in', status: 'due', date: '2026-12-05', amountMinor: 70000 },
    { jarId: 'j2', jarDir: 'out', status: 'paid', date: '2026-12-05', amountMinor: 30000 },
    { jarId: 'j3', jarDir: 'in', status: 'paid', date: '2026-12-05', amountMinor: 40000 }];
  assert.equal(X.jarBalanceMinor(entries, 'j1', TODAY), 30000);
  /* j2 سالبة بتتقف عند صفر، والمحذوفة بره الحساب */
  assert.equal(X.jarsEarmarkedMinor(jars, entries, TODAY), 30000);
});
t('jar monthly needed: ontrack/done/overdue/nodate', () => {
  const jar = { goalMinor: 600000, targetDate: '2027-06-11' };
  const need = X.jarMonthlyNeeded(jar, 0, TODAY);
  assert.equal(need.state, 'ontrack'); assert.equal(need.months, 6);
  assert.equal(need.monthlyMinor, 100000);
  assert.equal(X.jarMonthlyNeeded(jar, 600000, TODAY).state, 'done');
  assert.equal(X.jarMonthlyNeeded(jar, 100000, '2027-07-01').state, 'overdue');
  assert.equal(X.jarMonthlyNeeded({ goalMinor: 1000 }, 0, TODAY).state, 'nodate');
  assert.equal(X.jarMonthlyNeeded({ goalMinor: 0 }, 0, TODAY).state, 'nogoal');
});
t('parser حوشت للعربية / سحبت من حصالة', () => {
  const a = X.parseQuick('حوشت 500 للعربية', TODAY);
  assert.equal(a.kind, 'jar'); assert.equal(a.jarName, 'العربية');
  assert.equal(a.jarDir, 'in'); assert.equal(a.amountMinor, 50000);
  const b = X.parseQuick('حوشت خمسمية في حصالة السفر', TODAY);
  assert.equal(b.jarName, 'السفر'); assert.equal(b.amountMinor, 50000);
  const c = X.parseQuick('سحبت 200 من حصالة العربية', TODAY);
  assert.equal(c.kind, 'jar'); assert.equal(c.jarDir, 'out');
  assert.equal(c.jarName, 'العربية'); assert.equal(c.amountMinor, 20000);
  /* سحب عادي من غير حصالة مش تحويش */
  assert.notEqual((X.parseQuick('سحبت 200 من البنك', TODAY) || {}).kind, 'jar');
});

/* ---- Phase 2B: رسوم وألوان ---- */
t('donut segments sum + colors; six month bars', () => {
  const byCat = [{ category: 'أكل', minor: 75000 }, { category: 'مواصلات', minor: 25000 }];
  const segs = X.donutSegments(byCat, { 'أكل': { color: '#2f7d4f', icon: '☕' } });
  assert.equal(segs.length, 2);
  assert.equal(Math.round(segs[0].pct), 75);
  assert.equal(segs[0].color, '#2f7d4f'); assert.equal(segs[0].icon, '☕');
  assert.ok(Math.abs(segs[1].offset + 75) < 0.001);
  assert.equal(X.donutSegments([], {}).length, 0);
  const entries = [
    { kind: 'income', status: 'paid', date: '2026-12-01', amountMinor: 100000 },
    { kind: 'expense', status: 'paid', date: '2026-12-02', amountMinor: 50000, category: 'أكل' },
    { kind: 'income', status: 'paid', date: '2026-07-15', amountMinor: 200000 },
    { kind: 'expense', status: 'paid', date: '2026-12-20', amountMinor: 99900, category: 'أكل' }];
  const bars = X.sixMonthBars(entries, '2026-12', TODAY);
  assert.equal(bars.length, 6);
  assert.equal(bars[0].month, '2026-07'); assert.equal(bars[0].incomeMinor, 200000);
  assert.equal(bars[0].incomePct, 100);
  assert.equal(bars[5].expenseMinor, 50000); /* المستقبلي بره */
  assert.equal(bars[5].expensePct, 25);
});
t('catStyle defaults + clean styles drops junk', () => {
  assert.equal(X.catStyleFor({}, 'أكل').icon, '🍔');
  assert.equal(X.catStyleFor({}, 'تصنيف جديد').color,
    X.catStyleFor({}, 'تصنيف جديد').color);
  const cleaned = X.cleanCatStyles({
    'أكل': { color: 'red;evil', icon: '<script>' },
    'شغل': { color: '#2f7d4f', icon: '💼' }, 'x': 'nope' });
  assert.deepEqual(JSON.parse(JSON.stringify(cleaned)), { 'شغل': { color: '#2f7d4f', icon: '💼' } });
});

/* ---- Phase 2B: تقويم الشهر ---- */
t('calendar grid 42 cells, Saturday start, leap Feb', () => {
  const dec = X.calendarGrid(2026, 12, 6);
  assert.equal(dec.length, 42);
  assert.equal(dec[0].dow, 6); /* السبت أول عمود */
  const first = dec.find(c => c.inMonth && c.day === 1);
  assert.equal(first.iso, '2026-12-01');
  assert.equal(dec.filter(c => c.inMonth).length, 31);
  const feb28 = X.calendarGrid(2028, 2, 6);
  assert.equal(feb28.filter(c => c.inMonth).length, 29); /* سنة كبيسة */
  assert.ok(feb28.some(c => c.iso === '2028-02-29' && c.inMonth));
  const feb27 = X.calendarGrid(2027, 2, 6);
  assert.equal(feb27.filter(c => c.inMonth).length, 28);
  /* شهر بيبدأ سبت: مفيش خلايا من الشهر اللي فات قبله */
  const aug = X.calendarGrid(2026, 8, 6); /* 2026-08-01 سبت */
  assert.equal(aug[0].iso, '2026-08-01');
});

/* ---- Phase 2B: تحليلات المراجعة ---- */
t('analytics completion rate this vs last + small sample', () => {
  /* TODAY جمعة 2026-12-11، الأسبوع السبت 12-05 لحد الجمعة 12-11 */
  const tasks = [
    { id: 'a', status: 'done', dueDate: '2026-12-07',
      doneLog: [{ at: '2026-12-07T10:00:00', dueDate: '2026-12-07' }] },
    { id: 'b', status: 'open', dueDate: '2026-12-09' },
    { id: 'c', status: 'open', dueDate: '2026-12-14',
      doneLog: [{ at: '2026-12-10T10:00:00', dueDate: '2026-12-10' }] },
    { id: 'd', status: 'done', dueDate: '2026-12-01',
      doneLog: [{ at: '2026-12-01T10:00:00', dueDate: '2026-12-01' }] }];
  const an = X.reviewAnalytics({ tasks, habits: [], habitLogs: [],
    entries: [], focusSessions: [] }, TODAY);
  assert.equal(an.tasksCur.due, 3); assert.equal(an.tasksCur.done, 2);
  assert.equal(an.tasksCur.rate, 67); assert.equal(an.tasksCur.smallSample, false);
  assert.equal(an.tasksPrev.due, 1); assert.equal(an.tasksPrev.rate, 100);
  assert.equal(an.tasksPrev.smallSample, true);
});
t('analytics movers + no-spend + focus + habit heat', () => {
  const entries = [
    { kind: 'expense', status: 'paid', date: '2026-11-10', amountMinor: 100000, category: 'أكل' },
    { kind: 'expense', status: 'paid', date: '2026-12-10', amountMinor: 120000, category: 'أكل' },
    { kind: 'expense', status: 'paid', date: '2026-11-10', amountMinor: 50000, category: 'مواصلات' },
    { kind: 'expense', status: 'paid', date: '2026-12-09', amountMinor: 25000, category: 'مواصلات' }];
  const habits = [{ id: 'h1', name: 'قراءة' }, { id: 'h2', name: 'رياضة' }];
  const habitLogs = [];
  for (let i = 0; i < 20; i++) {
    habitLogs.push({ habitId: 'h1', date: X.addDaysISO(TODAY, -i), done: 'full' });
  }
  for (let i = 0; i < 4; i++) {
    habitLogs.push({ habitId: 'h2', date: X.addDaysISO(TODAY, -i * 3), done: 'minimal' });
  }
  const an = X.reviewAnalytics({ tasks: [], habits, habitLogs, entries,
    focusSessions: [{ date: TODAY, minutes: 50 }, { date: '2026-12-01', minutes: 25 }] }, TODAY);
  /* الترتيب بحجم الحركة: مواصلات قلت ٢٥٠، أكل زاد ٢٠٠ (+٢٠٪) */
  assert.equal(an.movers[0].category, 'مواصلات');
  assert.equal(an.movers[0].pct, -50);
  assert.equal(an.movers[1].category, 'أكل');
  assert.equal(an.movers[1].pct, 20);
  /* الأسبوع 12-05..12-11، مصروف يومين بس (9 و10) */
  assert.equal(an.noSpendDays, 5);
  assert.equal(an.focusCurMin, 50); assert.equal(an.focusPrevMin, 25);
  assert.equal(an.strongestHabit.habit.id, 'h1');
  assert.equal(an.weakestHabit.habit.id, 'h2');
  assert.equal(an.habits[0].cells.length, 28);
});

/* ---- Phase 2B: بومودورو + مشاركة + إشعارات محلية ---- */
t('pomodoro elapsed running/paused/done', () => {
  const t0 = 1000000000000;
  const st = { running: true, paused: false, phase: 'work',
    startedAt: t0, endsAt: t0 + 25 * 60000, plannedMin: 25, breakMin: 5 };
  let info = X.pomodoroElapsed(st, t0 + 10 * 60000);
  assert.equal(info.remainingMs, 15 * 60000);
  assert.equal(info.elapsedMs, 10 * 60000);
  assert.equal(info.done, false); assert.equal(info.progressPct, 40);
  info = X.pomodoroElapsed(st, t0 + 30 * 60000);
  assert.equal(info.done, true); assert.equal(info.remainingMs, 0);
  const paused = { running: false, paused: true, phase: 'work',
    pausedRemainingMs: 7 * 60000, plannedMin: 25, breakMin: 5 };
  info = X.pomodoroElapsed(paused, t0 + 999 * 60000);
  assert.equal(info.remainingMs, 7 * 60000); assert.equal(info.done, false);
  assert.equal(X.pomodoroElapsed(null, t0).remainingMs, 25 * 60000);
});
t('share params caps + url scheme guard + action whitelist', () => {
  const p = X.parseShareParams('?title=' + encodeURIComponent('عنوان') +
    '&text=' + encodeURIComponent('نص <b>مهم</b>') +
    '&url=' + encodeURIComponent('https://example.com/x'));
  assert.equal(p.title, 'عنوان');
  assert.ok(p.combined.includes('https://example.com/x'));
  const evil = X.parseShareParams('?text=hi&url=' +
    encodeURIComponent('javascript:alert(1)') + '&action=delete');
  assert.equal(evil.url, ''); assert.equal(evil.action, '');
  const long = X.parseShareParams('?text=' + 'x'.repeat(5000));
  assert.ok(long.text.length <= 2000);
  assert.equal(X.parseShareParams('?action=expense').action, 'expense');
  assert.equal(X.parseShareParams('').combined, '');
});
t('native notif plan: future 14d only, stable ids, dedup', () => {
  const now = 1000000000000;
  const items = [
    { key: 'task-1', title: 'مهمة', at: now + 3600000, tab: 'tasks', refTable: 'tasks', refId: '1' },
    { key: 'task-1', title: 'مكررة', at: now + 7200000 },
    { key: 'past', title: 'فاتت', at: now - 1000 },
    { key: 'far', title: 'بعيدة', at: now + 20 * 86400000 },
    { key: 'entry-2', title: 'التزام', at: now + 13 * 86400000, tab: 'money', refTable: 'entries', refId: '2' }];
  const plan = X.nativeNotifPlan(items, now, 14);
  assert.equal(plan.length, 2);
  assert.equal(plan[0].key, 'task-1');
  assert.equal(plan[0].id, X.stableNotifId('task-1'));
  assert.ok(plan[0].id > 0 && plan[0].id < 2000000000);
});
t('validateBackup Phase 2B prefs + jar entry; old payload ok', () => {
  const p = goodPayload();
  p.data.settings[0].value.jars = [{ id: 'j1', name: 'العربية',
    goalMinor: 100000, targetDate: '2027-06-01', accountId: 'a1' }];
  p.data.settings[0].value.catStyles = { 'أكل': { color: '#2f7d4f', icon: '🍔' } };
  p.data.settings[0].value.focusSessions = [{ id: 'f1', date: TODAY, minutes: 25 }];
  p.data.settings[0].value.focusState = { running: false, plannedMin: 25 };
  p.data.settings[0].value.currencyLabel = 'ر.س';
  p.data.settings[0].value.checklistDismissed = true;
  p.data.entries.push({ id: 'e9', kind: 'transfer', status: 'paid',
    amountMinor: 50000, date: TODAY, accountId: 'a1', toAccountId: 'a1',
    jarId: 'j1', jarDir: 'in', category: 'حصالة', note: 'تحويش' });
  assert.equal(X.validateBackupData(p), '');
  const bad = (mutate, label) => {
    const q = goodPayload(); mutate(q);
    assert.notEqual(X.validateBackupData(q), '', label);
  };
  bad(q => { q.data.settings[0].value.jars = 'nope'; }, 'jars type');
  bad(q => { q.data.settings[0].value.currencyLabel = 'x'.repeat(30); }, 'currency len');
  bad(q => { q.data.entries[0].jarId = 'j1'; q.data.entries[0].jarDir = 'side'; }, 'jarDir');
  /* تنقية الإعدادات بترمي البايظ بدل ما ترفض الملف كله */
  const cleaned = X.cleanSettingsRows([{ key: 'prefs', value: {
    jars: [{ id: 'j1', name: 'عربية', goalMinor: -5 }, { name: 'من غير id' }],
    catStyles: { 'أكل': { color: 'evil', icon: '🍔' } },
    focusSessions: [{ date: 'مش تاريخ', minutes: 25 }, { date: TODAY, minutes: 30 }],
    currencyLabel: '  ر.س  ' } }])[0];
  assert.equal(cleaned.value.jars.length, 1);
  assert.equal(cleaned.value.jars[0].goalMinor, 0);
  assert.deepEqual({ ...cleaned.value.catStyles['أكل'] }, { color: '', icon: '🍔' });
  assert.equal(cleaned.value.focusSessions.length, 1);
  assert.equal(cleaned.value.currencyLabel, 'ر.س');
});

/* ---- v2.2: فحص تحديث التطبيق ---- */
t('semver parse/compare', () => {
  assert.deepEqual([...X.parseSemver('2.2.0')], [2, 2, 0]);
  assert.deepEqual([...X.parseSemver('v10.0.3')], [10, 0, 3]);
  assert.equal(X.parseSemver('2.2'), null);
  assert.equal(X.parseSemver('2.2.0-beta'), null);
  assert.equal(X.parseSemver(''), null);
  assert.equal(X.compareSemver('2.2.0', '2.1.9'), 1);
  assert.equal(X.compareSemver('2.2.0', '2.2.0'), 0);
  assert.equal(X.compareSemver('2.2.0', '2.11.0'), -1); /* رقمي مش نصي */
  assert.equal(X.compareSemver('x', '2.2.0'), null);
  assert.equal(X.APP_VERSION, '2.37.0');});
t('cleanUpdateManifest accepts official, rejects tampered', () => {
  const good = { version: '2.3.0', notes: 'جديد',
    apkUrl: 'https://github.com/HossamAldeenHassan/Daftar/releases/download/v2.3.0/daftar-2.3.0.apk',
    minSupported: '2.0.0' };
  const m = X.cleanUpdateManifest(good);
  assert.equal(m.version, '2.3.0'); assert.equal(m.minSupported, '2.0.0');
  const bad = (mut, label) => {
    const q = { ...good }; mut(q);
    assert.equal(X.cleanUpdateManifest(q), null, label);
  };
  bad(q => { q.apkUrl = 'https://evil.example.com/daftar.apk'; }, 'foreign host');
  bad(q => { q.apkUrl = 'http://github.com/HossamAldeenHassan/Daftar/releases/download/v2.3.0/daftar-2.3.0.apk'; }, 'http');
  bad(q => { q.apkUrl = 'https://github.com/HossamAldeenHassan/Daftar/releases/download/v2.3.0/daftar.zip'; }, 'not apk');
  bad(q => { q.apkUrl = 'https://github.com/SomeoneElse/Daftar/releases/download/v2.3.0/daftar-2.3.0.apk'; }, 'other repo');
  bad(q => { q.version = 'latest'; }, 'bad version');
  bad(q => { q.minSupported = 'قديم'; }, 'bad minSupported');
  assert.equal(X.cleanUpdateManifest(null), null);
  assert.equal(X.cleanUpdateManifest('2.3.0'), null);
  /* ملاحظات طويلة بتتقص مش بتترفض */
  assert.equal(X.cleanUpdateManifest({ ...good, notes: 'x'.repeat(5000) }).notes.length, 1000);
});
t('updateCheckDue once a day + clock skew', () => {
  const now = Date.parse('2026-12-11T12:00:00Z');
  assert.equal(X.updateCheckDue('', now), true);
  assert.equal(X.updateCheckDue('مش تاريخ', now), true);
  assert.equal(X.updateCheckDue('2026-12-11T11:00:00Z', now), false);
  assert.equal(X.updateCheckDue('2026-12-10T12:00:00Z', now), true);
  assert.equal(X.updateCheckDue('2026-12-10T12:00:01Z', now), false);
  assert.equal(X.updateCheckDue('2027-06-01T00:00:00Z', now), true); /* ساعة غلط */
});
t('updateDecision available/snoozed/urgent', () => {
  const man = { version: '2.3.0', apkUrl: 'x', notes: '', minSupported: '' };
  assert.equal(X.updateDecision('2.2.0', man, '', TODAY).show, true);
  assert.equal(X.updateDecision('2.3.0', man, '', TODAY).available, false);
  assert.equal(X.updateDecision('2.4.0', man, '', TODAY).available, false);
  /* غفوة لحد ١٤: مخفي ١١ و١٣، بيظهر ١٤ */
  assert.equal(X.updateDecision('2.2.0', man, '2026-12-14', TODAY).show, false);
  assert.equal(X.updateDecision('2.2.0', man, '2026-12-14', '2026-12-13').show, false);
  assert.equal(X.updateDecision('2.2.0', man, '2026-12-14', '2026-12-14').show, true);
  /* عاجل: أقدم من أقل مدعوم — الغفوة ما بتخفيهوش */
  const urgent = { ...man, minSupported: '2.2.0' };
  const d = X.updateDecision('2.1.0', urgent, '2027-01-01', TODAY);
  assert.equal(d.urgent, true); assert.equal(d.show, true);
  assert.equal(X.updateDecision('2.2.0', urgent, '', TODAY).urgent, false);
  /* APK لسه ما اتنشرش (apkReady=false): على التطبيق pending من غير بانر
     ولا رابط ميت؛ على الويب (needsApk=false) التحديث متاح بتحديث الصفحة */
  const pend = { ...man, apkReady: false };
  const pd = X.updateDecision('2.2.0', pend, '', TODAY, true);
  assert.equal(pd.pending, true); assert.equal(pd.show, false); assert.equal(pd.available, false);
  assert.equal(X.updateDecision('2.2.0', pend, '', TODAY, false).available, true);
  assert.equal(X.cleanUpdateManifest({ ...pend, apkUrl: 'https://github.com/HossamAldeenHassan/Daftar/releases/download/v2.3.0/daftar-2.3.0.apk' }).apkReady, false);
  assert.equal(X.cleanUpdateManifest({ version: '2.3.0', apkUrl: 'https://github.com/HossamAldeenHassan/Daftar/releases/download/v2.3.0/daftar-2.3.0.apk' }).apkReady, true);
});

/* ---- v2.2: تذكير النسخة الاحتياطية ---- */
t('backupReminderState 30 days / never / snooze', () => {
  assert.equal(X.backupReminderState('2026-11-11T09:00:00Z', TODAY, '', true).due, true); /* ٣٠ يوم */
  assert.equal(X.backupReminderState('2026-11-12T09:00:00Z', TODAY, '', true).due, false); /* ٢٩ */
  assert.equal(X.backupReminderState('', TODAY, '', true).due, true);
  assert.equal(X.backupReminderState('', TODAY, '', false).due, false); /* لسه فاضي */
  assert.equal(X.backupReminderState('2026-10-01T09:00:00Z', TODAY, '2026-12-18', true).due, false);
  assert.equal(X.backupReminderState('2026-10-01T09:00:00Z', TODAY, '2026-12-11', true).due, true);
  assert.equal(X.backupReminderState('2026-12-11T09:00:00Z', TODAY, '', true).days, 0);
});

/* ---- v2.2: أعمار الديون ---- */
t('debt aging buckets by days overdue', () => {
  const mk = (id, dir, amt, due) => ({ id, kind: 'receivable', direction: dir,
    status: 'due', amountMinor: amt, personName: 'أحمد', dueDate: due });
  const entries = [
    mk('cur', 'in', 10000, '2026-12-20'),          /* لسه في معاده */
    mk('nodue', 'out', 5000, ''),                  /* من غير استحقاق */
    mk('b1', 'in', 20000, '2026-11-20'),           /* ٢١ يوم */
    mk('b2', 'in', 30000, '2026-10-25'),           /* ٤٧ يوم */
    mk('b3', 'out', 40000, '2026-09-25'),          /* ٧٧ يوم */
    mk('b4', 'in', 50000, '2026-08-01')];          /* ١٣٢ يوم */
  const sum = X.debtSummary(entries, {}, null, TODAY);
  assert.equal(sum.aging.currentInMinor, 10000);
  assert.equal(sum.aging.noDueOutMinor, 5000);
  const byKey = Object.fromEntries(sum.aging.buckets.map(b => [b.key, b]));
  assert.equal(byKey.d1_30.inMinor, 20000);
  assert.equal(byKey.d31_60.inMinor, 30000);
  assert.equal(byKey.d61_90.outMinor, 40000);
  assert.equal(byKey.d90p.inMinor, 50000);
  assert.equal(sum.groups[0].oldestOverdueDays, 132);
  const item = sum.groups[0].items.find(i => i.entry.id === 'b4');
  assert.equal(item.ageDays, 132); assert.equal(item.bucket, 'd90p');
  /* مجموع الأعمار = إجمالي الديون */
  const aged = sum.aging.currentInMinor + sum.aging.currentOutMinor +
    sum.aging.noDueInMinor + sum.aging.noDueOutMinor +
    sum.aging.buckets.reduce((n, b) => n + b.inMinor + b.outMinor, 0);
  assert.equal(aged, sum.inMinor + sum.outMinor);
});

/* ---- v2.2: توقع الالتزامات ---- */
t('forecast horizons: commitments, template future, debts, gam3eya, zakat', () => {
  const entries = [
    /* قالب إيجار شهري يوم ٥ + نسخة ديسمبر المتولدة (مستحقة ومتأخرة) */
    { id: 'tpl', kind: 'commitment', recurrence: 'monthly', status: 'due',
      amountMinor: 100000, dueDate: '2026-12-05', date: '2026-12-05' },
    { id: 'copy12', kind: 'commitment', recurrence: 'none', status: 'due',
      amountMinor: 100000, dueDate: '2026-12-05', date: '2026-12-05',
      templateId: 'tpl', genMonth: '2026-12' },
    /* التزام مرة واحدة بعد ٤٥ يوم */
    { id: 'once', kind: 'commitment', recurrence: 'none', status: 'due',
      amountMinor: 50000, dueDate: '2027-01-25', date: TODAY },
    /* دين عليّ متبقي ٣٠٠ بعد دفعة ٢٠٠، ودين ليّ ٨٠٠ جاي */
    { id: 'pay', kind: 'receivable', direction: 'out', status: 'due',
      amountMinor: 50000, dueDate: '2026-12-20', date: TODAY },
    { id: 'rec', kind: 'receivable', direction: 'in', status: 'due',
      amountMinor: 80000, dueDate: '2026-12-20', date: TODAY },
    { id: 'zak', kind: 'sadaqah', status: 'due', amountMinor: 10000,
      dueDate: TODAY, date: TODAY },
    /* ملغي/مدفوع بره */
    { id: 'void', kind: 'commitment', recurrence: 'none', status: 'void',
      amountMinor: 99900, dueDate: TODAY, date: TODAY }];
  const gam = [{ id: 'g1', amountMinor: 20000, members: 4,
    startMonth: '2026-12', myTurnMonth: '2027-02', paidMonths: ['2026-12'] }];
  const f = X.obligationsForecast(entries, gam, { pay: 20000 }, TODAY, 200000);
  const [h30, h60, h90] = f.horizons;
  /* ٣٠ يوم (لحد ١٠ يناير): نسخة ديسمبر ١٠٠٠ + إيجار ٥ يناير ١٠٠٠
     + دين عليّ ٣٠٠ + زكاة ١٠٠ + قسط جمعية يناير ٢٠٠ = ٢٦٠٠ */
  assert.equal(h30.commitmentsMinor, 200000);
  assert.equal(h30.payableMinor, 30000);
  assert.equal(h30.zakatMinor, 10000);
  assert.equal(h30.gam3eyaMinor, 20000);
  assert.equal(h30.obligationsMinor, 260000);
  assert.equal(h30.expectedInMinor, 80000);
  assert.equal(h30.remainingMinor, -60000);
  /* ٦٠ يوم: + إيجار ٥ فبراير + التزام ٢٥ يناير + جمعية فبراير */
  assert.equal(h60.obligationsMinor, 260000 + 100000 + 50000 + 20000);
  /* ٩٠ يوم: + إيجار ٥ مارس + جمعية مارس */
  assert.equal(h90.obligationsMinor, 430000 + 100000 + 20000);
  assert.equal(h90.remainingMinor, 200000 - 550000);
});
t('forecast: paid copy month not double-counted, cancelled template out', () => {
  const entries = [
    { id: 'tpl', kind: 'commitment', recurrence: 'monthly', status: 'due',
      amountMinor: 100000, dueDate: '2026-12-20', date: '2026-12-20' },
    { id: 'copy12', kind: 'commitment', recurrence: 'none', status: 'paid',
      amountMinor: 100000, dueDate: '2026-12-20', date: '2026-12-20',
      templateId: 'tpl', genMonth: '2026-12' },
    { id: 'dead', kind: 'commitment', recurrence: 'monthly', status: 'void',
      cancelledAt: '2026-12-01', amountMinor: 70000,
      dueDate: '2026-12-15', date: '2026-12-15' }];
  const f = X.obligationsForecast(entries, [], {}, TODAY, 0);
  /* ديسمبر مدفوع، فأول مرة جاية ٢٠ يناير جوه الـ٦٠ مش الـ٣٠ */
  assert.equal(f.horizons[0].obligationsMinor, 0);
  assert.equal(f.horizons[1].obligationsMinor, 100000);
  assert.equal(f.horizons[2].obligationsMinor, 200000); /* + ٢٠ فبراير */
});

/* ---- v2.2: صوت + إعدادات جديدة ---- */
t('mergeVoiceTranscript appends and caps', () => {
  assert.equal(X.mergeVoiceTranscript('', 'صرفت ٢٠٠ مواصلات'), 'صرفت ٢٠٠ مواصلات');
  assert.equal(X.mergeVoiceTranscript('مهمة', 'أتصل بأحمد بكرة'), 'مهمة أتصل بأحمد بكرة');
  assert.equal(X.mergeVoiceTranscript('مهمة', '  '), 'مهمة');
  assert.ok(X.mergeVoiceTranscript('', 'x'.repeat(2000)).length <= 500);
});
t('validateBackup v2.2 prefs + old payload ok; clean drops junk', () => {
  const p = goodPayload();
  p.data.settings[0].value.updateLastCheckAt = '2026-12-11T10:00:00Z';
  p.data.settings[0].value.updateSnoozeUntil = '2026-12-14';
  p.data.settings[0].value.backupRemindSnoozeUntil = '2026-12-18';
  assert.equal(X.validateBackupData(p), '');
  const bad = (mutate, label) => {
    const q = goodPayload(); mutate(q);
    assert.notEqual(X.validateBackupData(q), '', label);
  };
  bad(q => { q.data.settings[0].value.updateSnoozeUntil = '2026-02-30'; }, 'snooze date');
  bad(q => { q.data.settings[0].value.updateLastCheckAt = 'امبارح'; }, 'check stamp');
  const cleaned = X.cleanSettingsRows([{ key: 'prefs', value: {
    updateLastCheckAt: 'مش تاريخ', updateSnoozeUntil: '2026-13-01',
    backupRemindSnoozeUntil: '2026-12-18' } }])[0];
  assert.equal(cleaned.value.updateLastCheckAt, '');
  assert.equal(cleaned.value.updateSnoozeUntil, '');
  assert.equal(cleaned.value.backupRemindSnoozeUntil, '2026-12-18');
});


/* ---- v2.3: SMS ---- */
t('sms instapay in + balance + reference', () => {
  const p = X.parseSms('InstaPay: تم استلام مبلغ 1,250.50 جنيه من أحمد محمد. رقم العملية: IPN123456. رصيدك الحالي 5,000 جنيه', TODAY);
  assert.equal(p.ok, true); assert.equal(p.provider, 'instapay');
  assert.equal(p.direction, 'in'); assert.equal(p.amountMinor, 125050);
  assert.equal(p.balanceAfterMinor, 500000);
  assert.equal(p.reference, 'IPN123456');
  assert.ok(p.counterparty.includes('أحمد'));
});
t('sms vodafone cash out arabic digits, balance not amount', () => {
  const p = X.parseSms('فودافون كاش: تم خصم ٢٠٠ جنيه من محفظتك. رصيدك الحالي ٣٥٠٫٥٠ جنيه', TODAY);
  assert.equal(p.ok, true); assert.equal(p.provider, 'vodafone');
  assert.equal(p.direction, 'out'); assert.equal(p.amountMinor, 20000);
  assert.equal(p.balanceAfterMinor, 35050);
});
t('sms orange/etisalat/we/bank english', () => {
  const o = X.parseSms('Orange Cash: You received EGP 300 from 01001234567. Balance is EGP 900', TODAY);
  assert.equal(o.provider, 'orange'); assert.equal(o.amountMinor, 30000);
  assert.equal(o.direction, 'in'); assert.equal(o.balanceAfterMinor, 90000);
  const e = X.parseSms('اتصالات كاش: تم إرسال 150 جنيه إلى سارة. رسوم 2 جنيه. الرصيد 400 جنيه', TODAY);
  assert.equal(e.provider, 'etisalat'); assert.equal(e.direction, 'out');
  assert.equal(e.amountMinor, 15000); assert.equal(e.feeMinor, 200);
  const w = X.parseSms('WE Pay: تم دفع 99.99 جنيه. رصيدك 1000 جنيه', TODAY);
  assert.equal(w.provider, 'we'); assert.equal(w.amountMinor, 9999);
  const b = X.parseSms('بنك مصر: تم خصم 750 جنيه من حسابك بتاريخ 10/12/2026. المرجع: TXN9988', TODAY);
  assert.equal(b.provider, 'bank'); assert.equal(b.amountMinor, 75000);
  assert.equal(b.dateISO, '2026-12-10'); assert.equal(b.reference, 'TXN9988');
});
t('sms transfer phrasing direction fallback', () => {
  const out = X.parseSms('فودافون كاش: تم تحويل 200 جنيه لرقم 01001234567. رصيدك 300 جنيه', TODAY);
  assert.equal(out.ok, true); assert.equal(out.direction, 'out');
  assert.equal(out.counterparty, '01001234567');
  const inn = X.parseSms('تم تحويل مبلغ 700 جنيه إلى حسابك. الرصيد 2000 جنيه', TODAY);
  assert.equal(inn.direction, 'in'); assert.equal(inn.amountMinor, 70000);
});
t('sms unrecognized never ok', () => {
  assert.equal(X.parseSms('أهلًا بيك في عرضنا الجديد، خصومات لحد 50%', TODAY).ok, false);
  assert.equal(X.parseSms('تم استلام رسالتك، هنرد عليك قريب', TODAY).ok, false);
  assert.equal(X.parseSms('', TODAY).ok, false);
  assert.equal(X.parseSms('رصيدك الحالي 500 جنيه', TODAY).ok, false);
});
t('sms fingerprint + duplicate by ref and by same-day party', () => {
  const p = X.parseSms('InstaPay: تم استلام 500 جنيه من أحمد. رقم العملية: ABC123', TODAY);
  const fp = X.smsFingerprint(p, TODAY);
  const entries = [{ id: 'e1', kind: 'income', status: 'paid', date: TODAY,
    amountMinor: 50000, smsRef: 'ABC123', smsProvider: 'instapay',
    smsFingerprint: fp, personName: 'أحمد' }];
  assert.equal(X.smsDuplicate(entries, p, TODAY).id, 'e1');
  const p2 = { ok: true, provider: 'vodafone', amountMinor: 20000,
    direction: 'out', counterparty: 'سارة', reference: '', dateISO: TODAY };
  const entries2 = [{ id: 'e2', kind: 'expense', status: 'paid', date: TODAY,
    amountMinor: 20000, personName: 'سارة' }];
  assert.equal(X.smsDuplicate(entries2, p2, TODAY).id, 'e2');
  /* يوم تاني أو مبلغ تاني مش تكرار */
  assert.equal(X.smsDuplicate(entries2, p2, '2026-12-10'), null);
  assert.equal(X.smsDuplicate(entries2, { ...p2, amountMinor: 21000 }, TODAY), null);
});
t('sms learned category rule', () => {
  const rules = X.cleanSmsRules({ [X.normAr('أحمد')]: 'شغل', junk: 5 });
  assert.equal(X.smsCategoryFor(rules, 'أحمد'), 'شغل');
  assert.equal(X.smsCategoryFor(rules, 'سارة'), '');
});

/* ---- v2.3: مسموح يومي + مواسم ---- */
t('daily allowance math + components', () => {
  const a = X.dailyAllowance({ availableActuallyMinor: 210000,
    reservedMinor: 30000, today: TODAY }); /* 11 ديسمبر: 21 يوم باقيين */
  assert.equal(a.remainingDays, 21);
  assert.equal(a.spendableMinor, 180000);
  assert.equal(a.perDayMinor, Math.floor(180000 / 21));
  const neg = X.dailyAllowance({ availableActuallyMinor: -1000,
    reservedMinor: 0, today: '2026-12-31' });
  assert.equal(neg.remainingDays, 1); assert.equal(neg.perDayMinor, -1000);
});
t('hijri approx + next occurrence', () => {
  assert.equal(X.hijriApproxDate(1447, 1, 1), '2025-06-26');
  const ramadan = X.nextHijriApprox(9, 1, TODAY); /* 1 رمضان بعد ديسمبر 2026 */
  assert.ok(ramadan > TODAY && ramadan < '2027-04-01', ramadan);
  assert.equal(X.nextHijriApprox(13, 1, TODAY), X.nextHijriApprox(13, 1, TODAY));
  assert.equal(X.hijriApproxDate(1447, 13, 1), '');
});
t('seasonal monthly required + last-year suggestion', () => {
  const jar = { goalMinor: 120000, targetDate: '2027-02-18', type: 'seasonal' };
  const need = X.jarMonthlyNeeded(jar, 20000, TODAY);
  assert.equal(need.remainingMinor, 100000);
  assert.ok(need.monthlyMinor >= 33334 && need.monthlyMinor <= 50000);
  const entries = [
    { kind: 'expense', status: 'paid', date: '2026-02-10', amountMinor: 80000, category: 'أكل' },
    { kind: 'expense', status: 'paid', date: '2026-02-20', amountMinor: 20000, category: 'أكل' },
    { kind: 'expense', status: 'paid', date: '2026-02-15', amountMinor: 99900, category: 'مواصلات' },
    { kind: 'expense', status: 'paid', date: '2026-03-01', amountMinor: 50000, category: 'أكل' }];
  const s = X.seasonalSuggestion(entries, 'أكل', '2027-02-18', TODAY);
  assert.equal(s.suggestedMinor, 100000); assert.equal(s.count, 2);
  const cleaned = X.cleanSettingsRows([{ key: 'prefs', value: { jars: [
    { id: 'j1', name: 'رمضان', goalMinor: 100000, type: 'seasonal',
      calendar: 'hijri', hijriMonth: 9, hijriDay: 1, category: 'أكل',
      targetDate: '2027-02-18' }] } }])[0];
  assert.equal(cleaned.value.jars[0].type, 'seasonal');
  assert.equal(cleaned.value.jars[0].hijriMonth, 9);
});

/* ---- v2.3: عودة + MIT ---- */
t('return state >=7 days only', () => {
  assert.equal(X.returnState('2026-12-04T10:00:00Z', TODAY).show, true);
  assert.equal(X.returnState('2026-12-04T10:00:00Z', TODAY).days, 7);
  assert.equal(X.returnState('2026-12-10T10:00:00Z', TODAY).show, false);
  assert.equal(X.returnState('', TODAY).show, false);
});
t('MIT max 3, toggle off allowed', () => {
  const tasks = [1, 2, 3].map(i => ({ id: 't' + i, status: 'open', mitDate: TODAY }));
  assert.equal(X.mitTasksOf(tasks, TODAY).length, 3);
  assert.equal(X.canAddMit(tasks, TODAY, 't9').ok, false);
  assert.equal(X.canAddMit(tasks, TODAY, 't1').removing, true);
  assert.equal(X.canAddMit(tasks.slice(0, 2), TODAY, 't9').ok, true);
  const done = [{ id: 't1', status: 'done', mitDate: TODAY }];
  assert.equal(X.mitTasksOf(done, TODAY).length, 0);
});

/* ---- v2.3: تسوية + اختبار نسخة ---- */
t('reconciliation diff direction, zero needs no entry', () => {
  assert.deepEqual({ ...X.reconciliation(100000, 100000) },
    { bookMinor: 100000, actualMinor: 100000, diffMinor: 0,
      needsEntry: false, kind: '', amountMinor: 0 });
  const up = X.reconciliation(100000, 105000);
  assert.equal(up.kind, 'income'); assert.equal(up.amountMinor, 5000);
  const down = X.reconciliation(100000, 90000);
  assert.equal(down.kind, 'expense'); assert.equal(down.diffMinor, -10000);
  assert.equal(X.reconTrust({}, 'a1', TODAY).state, 'never');
  assert.equal(X.reconTrust({ a1: { lastAt: '2026-11-01', actualMinor: 0, diffMinor: 0 } }, 'a1', TODAY).stale, true);
  assert.equal(X.reconTrust({ a1: { lastAt: '2026-12-10', actualMinor: 0, diffMinor: 0 } }, 'a1', TODAY).state, 'fresh');
});
t('backup test summary without importing', () => {
  const s = X.backupTestSummary(goodPayload());
  assert.equal(s.ok, true); assert.equal(s.counts.entries, 1);
  assert.ok(s.total > 5);
  const bad = X.backupTestSummary({ app: 'life-os', schemaVersion: 2, data: {} });
  assert.equal(bad.ok, false); assert.ok(bad.error);
});

/* ---- v2.3: خزّان ومرتب ---- */
t('reservoir distribution sums exactly, pct validation data', () => {
  const rows = X.distributeMinor(100001,
    { commitments: 40, gam3eya: 15, smoothing: 20, zakat: 5, spending: 20 });
  assert.equal(rows.reduce((s, r) => s + r.minor, 0), 100001);
  assert.equal(rows.find(r => r.bucket === 'zakat').minor, 5000);
  const odd = X.distributeMinor(999, { commitments: 33, gam3eya: 33,
    smoothing: 33, zakat: 1, spending: 0 });
  assert.equal(odd.reduce((s, r) => s + r.minor, 0), 999);
  const r = X.cleanReservoir({ enabled: true, pct: { commitments: 50 } });
  assert.equal(r.enabled, true);
  assert.equal(X.cleanReservoir(null).enabled, false); /* مقفول افتراضيًا */
});
t('reservoir suggestion + coverage ladder', () => {
  const entries = [];
  for (const mk of ['2026-09', '2026-10', '2026-11']) {
    entries.push({ kind: 'income', status: 'paid', date: mk + '-05', amountMinor: 300000 });
    entries.push({ kind: 'expense', status: 'paid', date: mk + '-10', amountMinor: 200000 });
  }
  entries.push({ kind: 'income', status: 'paid', date: '2026-12-01', amountMinor: 999900 });
  const s = X.reservoirSuggestion(entries, TODAY);
  assert.equal(s.avgIncomeMinor, 300000);
  assert.equal(s.baselineMinor, 200000);
  assert.equal(s.suggestedMinor, 200000);
  const cov = X.reservoirCoverage(400000, 200000);
  assert.ok(cov.weeks > 8 && cov.weeks < 9);
  assert.equal(cov.ladder[0].done, true);
  assert.equal(cov.ladder[1].done, true);
  assert.equal(cov.ladder[2].done, false);
});

/* ---- v2.3: خط قبض العملاء ---- */
t('pipeline states due/held/received + milestones clean', () => {
  const due = X.pipelineState({ valueMinor: 100000, paymentDueDate: '2026-12-01' }, 40000, TODAY);
  assert.equal(due.state, 'due'); assert.equal(due.overdueDays, 10);
  assert.equal(due.remainingMinor, 60000);
  const held = X.pipelineState({ valueMinor: 100000, payState: 'held',
    payReleaseDate: '2026-12-25', depositMinor: 20000,
    milestones: [{ id: 'm1', title: 'دفعة', amountMinor: 50000, state: 'held' },
      { title: '' }] }, 0, TODAY);
  assert.equal(held.state, 'held'); assert.equal(held.releaseInDays, 14);
  assert.equal(held.depositMinor, 20000); assert.equal(held.milestones.length, 1);
  assert.equal(X.pipelineState({ valueMinor: 100000 }, 100000, TODAY).state, 'received');
});
t('follow-up ladder + Egyptian templates', () => {
  const ladder = X.followUpLadder('2026-12-04', TODAY);
  assert.equal(ladder.length, 5);
  assert.equal(ladder[0].date, '2026-12-01');
  assert.equal(ladder.filter(x => x.reached).length, 4); /* لحد +7 */
  const txt = X.followUpTemplate('plus7', { clientName: 'أحمد',
    projectName: 'هوية', amountText: '500 ج.م', dueLabel: '4 ديسمبر' });
  assert.ok(txt.includes('أحمد') && txt.includes('هوية') && txt.includes('500'));
  assert.ok(X.followUpTemplate('before', {}).length > 10);
});
t('concentration >30% warns; lateness + dormant', () => {
  const clients = [{ id: 'c1', name: 'كبير' }, { id: 'c2', name: 'صغير' },
    { id: 'c3', name: 'خامل', createdAt: '2026-01-01T00:00:00Z' }];
  const entries = [
    { kind: 'income', status: 'paid', date: '2026-11-01', amountMinor: 80000, clientId: 'c1' },
    { kind: 'income', status: 'paid', date: '2026-11-02', amountMinor: 20000, clientId: 'c2' },
    { id: 'r1', kind: 'receivable', status: 'paid', date: '2026-10-01',
      dueDate: '2026-10-10', amountMinor: 50000, clientId: 'c1', direction: 'in' },
    { id: 'pay1', kind: 'income', status: 'paid', date: '2026-10-20',
      amountMinor: 50000, clientId: 'c1', linkId: 'r1' }];
  const conc = X.clientConcentration(entries, clients, TODAY, 6);
  assert.equal(conc.top.clientId, 'c1'); assert.equal(conc.top.warn, true);
  assert.ok(conc.top.sharePct > 30);
  const late = X.clientLateness(entries, 'c1', TODAY);
  assert.equal(late.latePayments, 1); assert.equal(late.avgLateDays, 10);
  assert.ok(late.score < 85);
  assert.equal(X.clientLateness(entries, 'c2', TODAY).score, null);
  const dorm = X.dormantClients(clients, [], entries, TODAY, 90);
  assert.ok(dorm.some(r => r.client.id === 'c3'));
  assert.ok(!dorm.some(r => r.client.id === 'c1'));
});
t('validateBackup v2.3 fields + old payload still ok; clean prefs', () => {
  const p = goodPayload();
  p.data.entries[0].smsRef = 'ABC123';
  p.data.entries[0].smsProvider = 'instapay';
  p.data.entries[0].smsFingerprint = 'ref|instapay|abc123|50000';
  p.data.entries[0].smsBalanceAfterMinor = 90000;
  p.data.tasks[0].mitDate = TODAY;
  p.data.projects[0].payState = 'held';
  p.data.projects[0].payReleaseDate = '2026-12-25';
  p.data.projects[0].depositMinor = 20000;
  p.data.projects[0].milestones = [{ id: 'm1', title: 'دفعة',
    amountMinor: 50000, dueDate: TODAY, state: 'due' }];
  p.data.clients[0].nextStep = 'أبعت العرض';
  p.data.clients[0].nextStepDate = TODAY;
  Object.assign(p.data.settings[0].value, {
    lastOpenAt: '2026-12-11T09:00:00Z', hideOverdueUntil: '2026-12-18',
    smsRules: { 'أحمد': 'شغل' },
    dayClose: { '2026-12-11': { done: 'خلصت', carried: '', firstStep: 'أبدأ' } },
    reservoir: { enabled: true, accountId: 'a1', salaryMinor: 200000,
      pct: { commitments: 40, gam3eya: 15, smoothing: 20, zakat: 5, spending: 20 } },
    recon: { a1: { lastAt: TODAY, actualMinor: 1000, diffMinor: 0 } },
    returnPending: { days: 9, since: '2026-12-02' } });
  assert.equal(X.validateBackupData(p), '');
  const bad = (mutate, label) => {
    const q = goodPayload(); mutate(q);
    assert.notEqual(X.validateBackupData(q), '', label);
  };
  bad(q => { q.data.projects[0].payState = 'maybe'; }, 'payState');
  bad(q => { q.data.projects[0].milestones = [{ title: 'x', state: 'no' }]; }, 'milestone state');
  bad(q => { q.data.tasks[0].mitDate = '2026-02-30'; }, 'mitDate');
  bad(q => { q.data.settings[0].value.reservoir = 'yes'; }, 'reservoir type');
  const cleaned = X.cleanSettingsRows([{ key: 'prefs', value: {
    lastOpenAt: 'مش تاريخ', smsRules: { a: 'شغل', b: 3 },
    dayClose: { '2026-12-11': { done: 'x' }, 'bad': { done: 'y' } },
    reservoir: { enabled: 'yes' }, recon: { a1: { lastAt: 'bad' } },
    returnPending: { days: 2 } } }])[0];
  assert.equal(cleaned.value.lastOpenAt, '');
  assert.deepEqual({ ...cleaned.value.smsRules }, { a: 'شغل' });
  assert.ok(cleaned.value.dayClose['2026-12-11']);
  assert.equal(cleaned.value.reservoir.enabled, false);
  assert.deepEqual({ ...cleaned.value.recon }, {});
  assert.equal(cleaned.value.returnPending, null);
});



/* ---- v2.3 فجوات إضافية: BNPL + تحصيل + تجميد عادات ---- */
t('bnpl true cost + burden warning', () => {
  const r = X.bnplCalc({ cashMinor: 1000000, installmentMinor: 95000,
    count: 12, feesMinor: 0, monthlyIncomeMinor: 300000 });
  assert.equal(r.ok, true);
  assert.equal(r.totalMinor, 1140000);
  assert.equal(r.extraMinor, 140000);
  assert.equal(r.extraPct, 14);
  assert.equal(r.burdenWarn, true); /* 950/3000 > 30% */
  assert.equal(X.bnplCalc({ cashMinor: 0, installmentMinor: 1, count: 1 }).ok, false);
  assert.equal(X.commitmentsRatio(60000, 100000).warn, true);
  assert.equal(X.commitmentsRatio(10000, 0).pct, null);
});
t('collection queue overdue first, grouped by person', () => {
  const entries = [
    { id: 'r1', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 50000, dueDate: '2026-12-01', personName: 'أحمد' },
    { id: 'r2', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 90000, dueDate: '2026-12-20', personName: 'سارة' },
    { id: 'r3', kind: 'receivable', status: 'due', direction: 'out',
      amountMinor: 99900, dueDate: '2026-11-01', personName: 'عليّ' }];
  const q = X.collectionQueue(entries, { r1: 10000 },
    e => e.personName, TODAY);
  assert.equal(q.length, 2);
  assert.equal(q[0].person, 'أحمد');
  assert.equal(q[0].totalMinor, 40000);
  assert.equal(q[0].oldestOverdueDays, 10);
});
t('habit freeze preserves streak + month attendance', () => {
  const logs = [
    { date: '2026-12-01', done: 'full' }, { date: '2026-12-02', done: 'full' },
    { date: '2026-12-03', done: 'minimal' }];
  const frozen = X.computeStreak(logs, TODAY, 0,
    { from: '2026-12-04', until: '2026-12-10' });
  assert.equal(frozen.streak, 3); /* التجميد ما كسرش السلسلة */
  const unfrozen = X.computeStreak(logs, TODAY, 0);
  assert.equal(unfrozen.streak, 0);
  assert.equal(X.habitMonthAttendance(logs, '2026-12'), 3);
  assert.equal(X.habitMonthAttendance(logs, '2026-11'), 0);
});


/* ---- v2.4: zakat methods + gold pieces ---- */
t('zakat nisab both methods + edge', () => {
  assert.equal(X.nisabForMethod('ifta21').pureGrams, 74.375);
  assert.equal(X.nisabForMethod('pure24').pureGrams, 85);
  assert.equal(X.nisabForMethod('bogus').method, 'pure24');
  /* ٨٥ جرام عيار ٢١ بالظبط: فوق نصاب دار الإفتاء، تحت الخالص */
  const edge = X.goldZakatV2({ method: 'ifta21', legacyGrams: 85,
    legacyKarat: 21, pricePerGramMinor: 400000, priceKarat: 21,
    hawlStartDate: '2025-01-01', today: TODAY });
  assert.equal(edge.aboveNisab, true);
  assert.equal(edge.otherAboveNisab, false);
  assert.equal(edge.valueMinor, 85 * 400000);
  assert.equal(edge.zakatMinor, Math.round(85 * 400000 * 0.025));
  assert.equal(edge.otherZakatMinor, 0);
  const edgePure = X.goldZakatV2({ method: 'pure24', legacyGrams: 85,
    legacyKarat: 21, pricePerGramMinor: 400000, priceKarat: 21,
    hawlStartDate: '2025-01-01', today: TODAY });
  assert.equal(edgePure.aboveNisab, false);
  assert.equal(edgePure.zakatMinor, 0);
  /* تحت النصاب بجرام واحد في المنهجين */
  const under = X.goldZakatV2({ method: 'ifta21', legacyGrams: 84,
    legacyKarat: 21, pricePerGramMinor: 400000, priceKarat: 21,
    hawlStartDate: '2025-01-01', today: TODAY });
  assert.equal(under.aboveNisab, false);
  /* حول لسه ما كملش: مفيش زكاة حتى فوق النصاب */
  const hawl = X.goldZakatV2({ method: 'pure24', legacyGrams: 100,
    legacyKarat: 24, pricePerGramMinor: 400000, priceKarat: 24,
    hawlStartDate: '2026-12-01', today: TODAY });
  assert.equal(hawl.aboveNisab, true);
  assert.equal(hawl.hawlComplete, false);
  assert.equal(hawl.zakatMinor, 0);
  /* من غير سعر: needPrice ومفيش رقم وهمي */
  const noPrice = X.goldZakatV2({ method: 'pure24', legacyGrams: 100,
    legacyKarat: 24, pricePerGramMinor: 0, hawlStartDate: '2025-01-01',
    today: TODAY });
  assert.equal(noPrice.needPrice, true);
  assert.equal(noPrice.zakatMinor, 0);
});
t('gold piece break-even + gain/loss + pieces in zakat base', () => {
  const piece = { id: 'g1', name: 'سبيكة', grams: 10, karat: 21,
    purchaseMinor: 3000000, makingMinor: 200000, purchaseDate: '2026-01-01' };
  const c = X.goldPieceCalc(piece, 400000, 21);
  assert.equal(c.costMinor, 3200000);
  assert.equal(c.breakEvenPerGramMinor, 320000);
  assert.equal(c.valueMinor, 4000000);
  assert.equal(c.gainMinor, 800000);
  assert.equal(c.aboveBreakEven, true);
  const loss = X.goldPieceCalc(piece, 300000, 21);
  assert.equal(loss.gainMinor, -200000);
  assert.equal(loss.aboveBreakEven, false);
  /* سعر عيار مختلف بيتناسب مع النقاوة: جرام ٢١ من سعر ٢٤ */
  const conv = X.goldPieceCalc(piece, 480000, 24);
  assert.equal(conv.gramPriceMinor, 420000);
  /* القطع + المجمّع سطور منفصلة في الأساس */
  const z = X.goldZakatV2({ method: 'ifta21', pieces: [piece,
    { id: 'g2', name: 'محذوفة', grams: 100, karat: 24,
      deletedAt: '2026-01-01T00:00:00Z' }],
    legacyGrams: 80, legacyKarat: 21,
    pricePerGramMinor: 400000, priceKarat: 21,
    priceSource: 'صائغ الحي', priceDate: TODAY,
    hawlStartDate: '2025-01-01', today: TODAY });
  assert.equal(z.lines.length, 2);
  assert.equal(z.totalGrams, 90);
  assert.equal(z.pureGrams, 78.75);
  assert.equal(z.aboveNisab, true);
  assert.equal(z.priceSource, 'صائغ الحي');
  assert.equal(z.priceDate, TODAY);
  assert.equal(X.cleanGoldPieces([{ id: 'x', grams: -5, karat: 99 }])[0].grams, 0);
  assert.equal(X.cleanGoldPieces([{ id: 'x', grams: 1, karat: 99 }])[0].karat, 21);
});

/* ---- v2.4: task states ---- */
t('task states transitions + activity + review/follow-up due', () => {
  const base = { id: 't1', title: 'مهمة', status: 'open', dueDate: '2026-12-01' };
  const deferred = X.transitionTaskState(base, 'defer',
    { until: '2026-12-20' }, TODAY);
  assert.equal(X.isTaskDeferred(deferred, TODAY), true);
  assert.equal(X.isTaskActive(deferred, TODAY), false);
  assert.equal(X.isTaskActive(deferred, '2026-12-20'), true);
  assert.equal(base.deferUntil, undefined); /* الأصل ما اتلمسش */
  const waiting = X.transitionTaskState(base, 'waiting',
    { who: 'أحمد', followUpDate: '2026-12-11' }, TODAY);
  assert.equal(X.isTaskWaiting(waiting), true);
  assert.equal(X.isTaskActive(waiting, TODAY), false);
  assert.equal(waiting.waitingSince, TODAY);
  assert.equal(X.taskFollowUpDue(waiting, TODAY), true);
  assert.equal(X.taskWaitingDays(waiting, '2026-12-18'), 7);
  const onhold = X.transitionTaskState(waiting, 'onhold', {}, TODAY);
  assert.equal(X.isTaskOnHold(onhold), true);
  const resumed = X.transitionTaskState(onhold, 'resume', {}, TODAY);
  assert.equal(X.taskStateOf(resumed), '');
  assert.equal(resumed.waitingFor, '');
  assert.equal(X.isTaskActive(resumed, TODAY), true);
  const review = X.transitionTaskState(base, 'review',
    { date: '2026-12-10' }, TODAY);
  assert.equal(X.taskReviewDue(review, TODAY), true);
  assert.equal(X.taskReviewDue(
    X.transitionTaskState(review, 'clearReview', {}, TODAY), TODAY), false);
  /* مهمة قديمة من غير حقول: نشطة زي ما هي */
  assert.equal(X.isTaskActive(base, TODAY), true);
  assert.equal(X.taskStateOf(base), '');
});

/* ---- v2.4: Friday review wizard ---- */
t('review wizard state machine resumable + skippable', () => {
  let d = X.reviewWizardStep(null, 'start', { date: TODAY });
  assert.equal(d.step, 0); assert.equal(d.finished, false);
  d = X.reviewWizardStep(d, 'next');
  assert.equal(d.doneSteps.join(','), 'inbox');
  assert.equal(d.step, 1);
  d = X.reviewWizardStep(d, 'skip');
  assert.equal(d.skippedSteps.join(','), 'overdue');
  d = X.reviewWizardStep(d, 'back');
  assert.equal(d.step, 1);
  d = X.reviewWizardStep(d, 'goto', { step: 5 });
  assert.equal(d.step, 5);
  /* المسودة بتتنضف وترجع زي ما هي (استكمال) */
  const restored = X.cleanReviewDraft(JSON.parse(JSON.stringify(d)));
  assert.equal(restored.step, 5);
  assert.equal(restored.doneSteps.join(','), 'inbox');
  const prog = X.reviewWizardProgress(d);
  assert.equal(prog.done, 1); assert.equal(prog.skipped, 1);
  assert.equal(prog.total, 7);
  const fin = X.reviewWizardStep(
    Object.assign({}, d, { step: 6 }), 'finish');
  assert.equal(fin.finished, true);
  assert.ok(fin.doneSteps.includes('gratitude'));
  assert.equal(X.cleanReviewDraft({ date: 'مش تاريخ' }), null);
  assert.equal(X.cleanReviewDraft(null), null);
});

/* ---- v2.4: memory module ---- */
t('nuqut balance per person + reciprocity', () => {
  const s = X.nuqutSummary([
    { id: 'n1', person: 'أحمد', dir: 'given', amountMinor: 50000, date: '2026-01-01' },
    { id: 'n2', person: 'أحمد', dir: 'received', amountMinor: 30000, date: '2026-06-01' },
    { id: 'n3', person: 'سارة', dir: 'received', amountMinor: 20000, date: '2026-06-02' },
    { id: 'n4', person: 'أحمد', dir: 'given', amountMinor: 99900,
      deletedAt: '2026-06-03T00:00:00Z' }]);
  assert.equal(s.givenMinor, 50000);
  assert.equal(s.receivedMinor, 50000);
  assert.equal(s.netMinor, 0);
  const ahmed = s.people.find(p => p.person === 'أحمد');
  assert.equal(ahmed.netMinor, 20000); /* اديت أكتر */
  assert.equal(ahmed.count, 2);
});
t('documents + meds due dates', () => {
  const items = X.memoryDueItems({
    documents: [
      { id: 'd1', name: 'ضمان تلاجة', expiryDate: '2026-12-20', remindDays: 30 },
      { id: 'd2', name: 'رخصة', expiryDate: '2026-11-01', remindDays: 30 },
      { id: 'd3', name: 'بعيد', expiryDate: '2027-12-01', remindDays: 30 },
      { id: 'd4', name: 'محذوف', expiryDate: '2026-12-12', remindDays: 30,
        deletedAt: '2026-01-01T00:00:00Z' }],
    meds: [
      { id: 'm1', person: 'أمي', med: 'دواء ضغط', refillDate: '2026-12-11', remindDays: 3 },
      { id: 'm2', med: 'فيتامين', refillDate: '2027-01-01', remindDays: 3 }] }, TODAY);
  assert.equal(items.length, 3);
  assert.equal(items[0].id, 'd2'); assert.equal(items[0].state, 'overdue');
  assert.equal(items[0].daysLeft, -40);
  assert.equal(items[1].id, 'm1'); assert.equal(items[1].state, 'today');
  assert.equal(items[2].id, 'd1'); assert.equal(items[2].state, 'soon');
  assert.equal(items[2].daysLeft, 9);
});

/* ---- v2.4: tax register ---- */
t('tax register totals + CSV accountant-friendly', () => {
  const entries = [
    { id: 'e1', kind: 'income', status: 'paid', amountMinor: 1000000,
      date: '2026-03-05', taxFlag: true, taxCategory: 'إيراد خدمات',
      taxDocRef: 'INV-1', clientId: 'c1', note: 'مشروع' },
    { id: 'e2', kind: 'expense', status: 'paid', amountMinor: 200000,
      date: '2026-03-20', taxFlag: true, category: 'أدوات', note: '=SUM(A1)' },
    { id: 'e3', kind: 'income', status: 'paid', amountMinor: 500000,
      date: '2026-04-01', taxFlag: false },
    { id: 'e4', kind: 'income', status: 'due', amountMinor: 700000,
      date: '2026-04-02', taxFlag: true },
    { id: 'e5', kind: 'income', status: 'paid', amountMinor: 900000,
      date: '2025-12-01', taxFlag: true }];
  const s = X.taxRegisterSummary(entries, { year: '2026', estimateRatePct: 10 });
  assert.equal(s.count, 2);
  assert.equal(s.incomeMinor, 1000000);
  assert.equal(s.expenseMinor, 200000);
  assert.equal(s.netMinor, 800000);
  assert.equal(s.months.length, 1);
  assert.equal(s.months[0].month, '2026-03');
  assert.equal(s.estimateMinor, 80000);
  const noRate = X.taxRegisterSummary(entries, { year: '2026' });
  assert.equal(noRate.estimateMinor, 0); /* مفيش نسبة مفروضة */
  const csv = X.taxRegisterCSV(entries, { year: '2026' },
    id => id === 'c1' ? 'عميل أحمد' : '');
  const lines = csv.split('\r\n');
  assert.equal(lines.length, 3);
  assert.ok(lines[0].includes('مرجع المستند'));
  assert.ok(lines[1].includes('10000.00'));
  assert.ok(lines[1].includes('INV-1'));
  assert.ok(lines[2].includes('-2000.00'));
  assert.ok(lines[2].includes("'=SUM(A1)")); /* حارس حقن الصيغ */
});

/* ---- v2.4: PIN lock logic ---- */
await ta('PIN salted hash verify + throttle + lock timing', async () => {
  const salt = X.b64encodeForTest
    ? X.b64encodeForTest(new Uint8Array(16).fill(7))
    : Buffer.from(new Uint8Array(16).fill(7)).toString('base64');
  const hash = await X.pinHashB64('1234', salt, 10000);
  const cfg = { enabled: true, salt, hash, iterations: 10000,
    timeoutMin: 5, failCount: 0, lastFailAt: '' };
  assert.equal(await X.verifyPin('1234', cfg), true);
  assert.equal(await X.verifyPin('9999', cfg), false);
  assert.equal(await X.verifyPin('', cfg), false);
  /* نفس الـPIN بملح مختلف = بصمة مختلفة */
  const salt2 = Buffer.from(new Uint8Array(16).fill(9)).toString('base64');
  assert.notEqual(await X.pinHashB64('1234', salt2, 10000), hash);
  assert.equal(X.cleanLockConfig({ enabled: false, salt, hash }), null);
  assert.equal(X.cleanLockConfig(null), null);
  assert.equal(X.isValidPin('١٢٣٤'), true);
  assert.equal(X.normalizePin('١٢٣٤'), '1234');
  assert.equal(X.isValidPin('123'), false);
  assert.equal(X.isValidPin('123456789'), false);
  /* تهدئة: أول ٤ من غير انتظار، وبعدها تضاعف بسقف */
  assert.equal(X.pinThrottleDelaySec(4), 0);
  assert.equal(X.pinThrottleDelaySec(5), 30);
  assert.equal(X.pinThrottleDelaySec(6), 60);
  assert.equal(X.pinThrottleDelaySec(20), 900);
  const now = Date.parse('2026-12-11T12:00:00Z');
  const throttled = Object.assign({}, cfg, { failCount: 5,
    lastFailAt: new Date(now - 10000).toISOString() });
  assert.equal(X.pinThrottleState(throttled, now).waitSec, 20);
  assert.equal(X.pinThrottleState(cfg, now).waitSec, 0);
  /* خمول: صفر = عند الفتح بس، و٥ دقايق بتقفل بعدها */
  assert.equal(X.lockShouldEngage(
    Object.assign({}, cfg, { timeoutMin: 0 }), now - 3600000, now), false);
  assert.equal(X.lockShouldEngage(cfg, now - 4 * 60000, now), false);
  assert.equal(X.lockShouldEngage(cfg, now - 5 * 60000, now), true);
  assert.equal(X.constantTimeEqual('abc', 'abc'), true);
  assert.equal(X.constantTimeEqual('abc', 'abd'), false);
});

/* ---- v2.4: old backups still import; lock never travels ---- */
t('v2.0-era backup validates + lock row dropped on clean', () => {
  const p = goodPayload();
  /* نسخة قديمة: مفيش أي حقول v2.4 خالص */
  assert.equal(X.validateBackupData(p), '');
  const rows = X.cleanSettingsRows([
    { key: 'prefs', value: { zakatRate: 2.5 } },
    { key: 'lock', value: { enabled: true, salt: 'x', hash: 'y' } },
    { key: 'review:2026-12-11', value: { achievement: 'أ', mits: ['١', '٢'],
      gratitude: 'شكرًا', stepsDone: ['inbox', 'bogus'], cashMinor: 100 } }]);
  assert.equal(rows.length, 2); /* القفل اترمى */
  assert.equal(rows[0].value.zakatMethod, 'pure24'); /* الافتراضي القديم */
  assert.equal(rows[0].value.goldPieces.length, 0);
  assert.equal(rows[0].value.memoryEnabled, false);
  assert.equal(rows[1].value.mits.join(','), '١,٢');
  assert.equal(rows[1].value.stepsDone.join(','), 'inbox');
  /* حقول v2.4 السليمة بتعدي التحقق، والبايظة بتترفض */
  const q = goodPayload();
  q.data.tasks[0].state = 'waiting';
  q.data.tasks[0].waitingFor = 'أحمد';
  q.data.tasks[0].reviewDate = '2026-12-20';
  q.data.entries[0].taxFlag = true;
  q.data.entries[0].taxCategory = 'إيراد';
  q.data.entries[0].taxDocRef = 'INV-9';
  q.data.settings[0].value.zakatMethod = 'ifta21';
  q.data.settings[0].value.goldPieces = [{ id: 'g1', grams: 10, karat: 21 }];
  assert.equal(X.validateBackupData(q), '');
  const badState = goodPayload();
  badState.data.tasks[0].state = 'bogus';
  assert.notEqual(X.validateBackupData(badState), '');
  const badMethod = goodPayload();
  badMethod.data.settings[0].value.zakatMethod = 'bogus';
  assert.notEqual(X.validateBackupData(badMethod), '');
});


/* ---- v2.4 debt: templates + queue + ladder ---- */
t('reminder templates render placeholders, unknown stays visible', () => {
  const tpl = X.cleanReminderTemplates({ due: 'يا {name} ادفع {amount} يوم {due} {foo}' });
  assert.equal(X.renderReminderTemplate(tpl.due,
    { name: 'أحمد', amount: '500 ج.م', due: '١١ ديسمبر' }),
    'يا أحمد ادفع 500 ج.م يوم ١١ ديسمبر {foo}');
  /* قالب فاضي بيرجع للافتراضي */
  assert.ok(X.cleanReminderTemplates({ due: '  ' }).due.includes('{name}'));
  assert.ok(X.DEFAULT_REMINDER_TEMPLATES.confirm.includes('{balance}'));
});
t('reminder queue ladder steps + sent log + one per debt', () => {
  const entries = [
    { id: 'r1', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 50000, dueDate: '2026-12-14', personName: 'أحمد' },
    { id: 'r2', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 90000, dueDate: '2026-12-04', personName: 'سارة' },
    { id: 'r3', kind: 'receivable', status: 'due', direction: 'out',
      amountMinor: 90000, dueDate: '2026-12-04', personName: 'عليّ' },
    { id: 'r4', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 10000, dueDate: '2027-01-01', personName: 'بعيد' },
    { id: 'r5', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 10000, personName: 'من غير تاريخ' }];
  const q = X.debtReminderQueue(entries, {}, e => e.personName, TODAY, {});
  assert.equal(q.length, 2);
  /* سارة: الاستحقاق ٤ ديسمبر، النهاردة ١١ = خطوة +٧ */
  assert.equal(q[0].person, 'سارة'); assert.equal(q[0].step, 'plus7');
  assert.equal(q[0].overdueDays, 7);
  /* أحمد: الاستحقاق ١٤، خطوة قبل بـ٣ وصلت النهاردة */
  assert.equal(q[1].person, 'أحمد'); assert.equal(q[1].step, 'before');
  /* خطوة اتبعتت بتخرج من الطابور، واللي بعدها بتيجي في معادها */
  const q2 = X.debtReminderQueue(entries, {}, e => e.personName, TODAY,
    { 'r2:plus7': TODAY });
  assert.equal(q2.length, 1);
  const q3 = X.debtReminderQueue(entries, {}, e => e.personName,
    '2026-12-18', { 'r2:plus7': TODAY });
  assert.equal(q3.find(x => x.entryId === 'r2').step, 'plus14');
  /* مدفوع جزئيًا: المبلغ هو المتبقي */
  const q4 = X.debtReminderQueue(entries, { r1: 20000 },
    e => e.personName, TODAY, {});
  assert.equal(q4.find(x => x.entryId === 'r1').amountMinor, 30000);
});
t('person insights heuristics + insufficient data honest', () => {
  const mk = (id, due, payDate) => ([
    { id, kind: 'receivable', status: 'paid', direction: 'in',
      amountMinor: 10000, dueDate: due, personName: 'أحمد' },
    { id: id + 'p', kind: 'income', status: 'paid', amountMinor: 10000,
      date: payDate, linkId: id, personName: 'أحمد' }]);
  const entries = [].concat(
    mk('a', '2026-09-04', '2026-09-04'),   /* جمعة، في المعاد */
    mk('b', '2026-10-02', '2026-10-02'),   /* جمعة، في المعاد */
    mk('c', '2026-11-06', '2026-11-13'));  /* متأخر أسبوع */
  const applied = { a: 10000, b: 10000, c: 10000 };
  const i = X.personInsights(entries, applied, e => e.personName,
    'أحمد', TODAY);
  assert.equal(i.payments, 3);
  assert.equal(i.settled, 3);
  assert.equal(Math.round(i.onTimeRatio * 100), 67);
  assert.equal(i.avgDelayDays, 2.3);
  assert.equal(i.usualWeekday, 5); /* الجمعة */
  assert.equal(i.enoughData, true);
  assert.equal(i.risk, 'medium');
  const none = X.personInsights([], {}, e => e.personName, 'جديد', TODAY);
  assert.equal(none.risk, 'unknown');
  assert.equal(none.enoughData, false);
  assert.equal(none.onTimeRatio, null);
});
t('person tags filter', () => {
  const tags = { 'احمد': 'صاحب', 'سارة': 'عميل' };
  assert.equal(X.personTagOf(tags, 'أحمد'), 'صاحب');
  const groups = [{ person: 'أحمد' }, { person: 'سارة' }, { person: 'علي' }];
  assert.equal(X.filterGroupsByTag(groups, tags, 'عميل').length, 1);
  assert.equal(X.filterGroupsByTag(groups, tags, '').length, 3);
  assert.equal(X.cleanPersonTags({ x: 'مش وسم' }).x, undefined);
});
t('balance confirm text with movements', () => {
  const text = X.balanceConfirmText({
    person: 'أحمد', inMinor: 50000, outMinor: 10000, netMinor: 40000,
    movements: [{ date: '2026-12-01', label: 'ليّ: سلفة', amountMinor: 50000 }] },
    m => (m / 100) + ' ج.م', d => d);
  assert.ok(text.includes('أحمد'));
  assert.ok(text.includes('400 ج.م ليّ'));
  assert.ok(text.includes('ليّ: سلفة'));
  assert.ok(text.includes('أكّدلي'));
});
t('CSV parse + mapping guess + import plan dedup/errors', () => {
  const csv = 'الاسم,المبلغ,الاتجاه,تاريخ الاستحقاق,ملاحظة\r\n' +
    '"أحمد, الكبير","1,250",ليّ,20/12/2026,سلفة\r\n' +
    'سارة,٥٠٠,عليّ,2026-12-25,\r\n' +
    '"أحمد, الكبير",1250,ليّ,2026-12-20,مكرر جوه الملف\r\n' +
    ',100,ليّ,,\r\n' +
    'علي,مش رقم,ليّ,,\r\n';
  const rows = X.parseCsvText(csv);
  assert.equal(rows.length, 6);
  assert.equal(rows[1][0], 'أحمد, الكبير');
  const mapping = X.guessCsvMapping(rows[0]);
  assert.equal(mapping.name, 0); assert.equal(mapping.amount, 1);
  assert.equal(mapping.dueDate, 3);
  const existing = [{ id: 'x1', kind: 'receivable', status: 'due',
    direction: 'in', amountMinor: 50000, dueDate: '2026-12-25',
    personName: 'سارة' }];
  const plan = X.csvImportPlan(rows.slice(1), mapping, existing,
    e => e.personName);
  assert.equal(plan.rows[0].amountMinor, 125000);
  assert.equal(plan.rows[0].dueDate, '2026-12-20');
  assert.equal(plan.rows[0].include, true);
  assert.equal(plan.rows[1].direction, 'out');
  assert.equal(plan.rows[1].amountMinor, 50000);
  /* سارة عليّ في الملف والموجود ليّ: مش مكرر لاختلاف الاتجاه */
  assert.equal(plan.rows[1].duplicate, false);
  assert.equal(plan.rows[2].duplicate, true); /* مكرر جوه الملف */
  assert.equal(plan.rows[2].include, false);
  assert.ok(plan.rows[3].error); /* من غير اسم */
  assert.ok(plan.rows[4].error); /* مبلغ بايظ */
  assert.equal(plan.errors, 2);
  /* فاصلة منقوطة ونقطة عشرية */
  const semi = X.parseCsvText('name;amount\nAhmed;12.50');
  assert.equal(semi[1][1], '12.50');
  assert.equal(X.parseCsvDate('31/02/2026'), '');
});

/* ---- v2.5: واجهة أهدأ + حجم خط التطبيق ---- */
t('uiFont cleaned and clamped in settings', () => {
  const mk = v => X.cleanSettingsRows([{ key: 'prefs', value: { uiFont: v } }])[0].value.uiFont;
  assert.equal(mk(16), 16); assert.equal(mk(99), 20); assert.equal(mk(3), 14);
  assert.equal(mk('x'), 15); assert.equal(mk(undefined), 15);
});
t('v2.5 declutter markers present, money logic untouched surface', () => {
  const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
  assert.ok(html.includes('details class="fold"'));
  assert.ok(html.includes('تقارير وميزانيات'));
  assert.ok(html.includes('id="uiFontRange"'));
  assert.ok(html.includes('overflow-x:clip'));
  assert.ok(!html.includes('من رسالة موبايل 📩'));
});

/* ---- v2.6: ملخص الرئيسية + رقم رئيسي + قوالب متخصصة ---- */
t('homeSummary: tasks/money/due/habits from existing definitions', () => {
  const today = '2026-12-12';
  const entries = [
    { id: 'i1', kind: 'income', status: 'paid', amountMinor: 500000,
      date: '2026-12-01', category: 'مرتب' },
    { id: 'i2', kind: 'income', status: 'paid', amountMinor: 120000,
      date: '2026-12-05', category: 'شغل حر', clientId: 'c1' },
    { id: 'i3', kind: 'income', status: 'paid', amountMinor: 99900,
      date: '2026-12-20', category: 'مرتب' },          /* مستقبلي: برّه */
    { id: 'e1', kind: 'expense', status: 'paid', amountMinor: 200000,
      date: '2026-12-03', category: 'أكل' },
    { id: 'e2', kind: 'expense', status: 'paid', amountMinor: 30000,
      date: '2026-12-04', category: 'شغل', clientId: 'c1' },
    { id: 'r1', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 100000, dueDate: '2026-12-10', clientId: 'c1' },
    { id: 'p1', kind: 'income', status: 'paid', amountMinor: 40000,
      date: '2026-12-06', category: 'تحصيل', linkId: 'r1', clientId: 'c1' },
    { id: 'r2', kind: 'receivable', status: 'due', direction: 'out',
      amountMinor: 50000, dueDate: '2026-12-15' },
    { id: 'r3', kind: 'receivable', status: 'due', direction: 'in',
      amountMinor: 70000, dueDate: '2027-02-01' },     /* بعيد: برّه القريب */
    { id: 'x1', kind: 'expense', status: 'paid', amountMinor: 5000,
      date: '2026-12-02', category: 'أكل', deletedAt: '2026-12-03T00:00:00Z' }
  ];
  const tasks = [
    { id: 't1', status: 'open', dueDate: today,
      doneLog: [{ at: '2026-12-12T09:00:00', dueDate: today }] },
    { id: 't2', status: 'done', dueDate: '2026-12-11',
      completedAt: '2026-12-12T10:00:00', doneLog: [] },
    { id: 't3', status: 'open', dueDate: today, doneLog: [] },
    { id: 't4', status: 'done', dueDate: '2026-12-01',
      completedAt: '2026-12-01T10:00:00', doneLog: [] }
  ];
  const habits = [{ id: 'h1' }, { id: 'h2' }, { id: 'h3', deletedAt: 'x' }];
  const habitLogs = [
    { habitId: 'h1', date: today, done: 'minimal' },
    { habitId: 'h2', date: '2026-12-11', done: 'full' }
  ];
  const st = X.homeSummary({ entries, tasks, habits, habitLogs }, today);
  assert.equal(st.tasksDoneToday, 2);
  assert.equal(st.tasksOpenToday, 2);
  /* دخل الشهر = مرتب + إضافي + دفعة التحصيل المرتبطة (دخل مدفوع) */
  assert.equal(st.monthIncomeMinor, 500000 + 120000 + 40000);
  assert.equal(st.monthExpenseMinor, 230000);
  assert.equal(st.monthNetMinor, st.monthIncomeMinor - st.monthExpenseMinor);
  assert.equal(st.salaryMinor, 500000);
  assert.equal(st.sideMinor, 160000);
  assert.equal(st.salaryMinor + st.sideMinor, st.monthIncomeMinor);
  /* ربح محصّل: (1200 + 400 تحصيل) - 300 تكلفة، والآجل r1/r3 برّه */
  assert.equal(st.dealCollectedMinor, 160000);
  assert.equal(st.dealCostMinor, 30000);
  assert.equal(st.dealProfitMinor, 130000);
  assert.equal(st.dueSoonCount, 2);
  assert.equal(st.dueSoonInMinor, 60000);   /* 1000 - 400 مدفوع */
  assert.equal(st.dueSoonOutMinor, 50000);
  assert.equal(st.overdueCount, 1);
  assert.equal(st.habitsDoneToday, 1);
  assert.equal(st.habitsTotal, 2);
  /* نفس النتيجة بخريطة دفعات جاهزة من agg */
  const st2 = X.homeSummary({ entries, tasks, habits, habitLogs }, today,
    { r1: 40000 });
  assert.equal(st2.dueSoonInMinor, 60000);
});
t('incomeSplit matches monthTotals total; salary category matching', () => {
  assert.equal(X.isSalaryCategory('مرتب'), true);
  assert.equal(X.isSalaryCategory('المرتّب'), true);
  assert.equal(X.isSalaryCategory('راتب شهري'), true);
  assert.equal(X.isSalaryCategory('معاش'), true);
  assert.equal(X.isSalaryCategory('شغل حر'), false);
  assert.equal(X.isSalaryCategory(''), false);
  const entries = [
    { kind: 'income', status: 'paid', amountMinor: 100, date: '2026-12-01', category: 'راتب' },
    { kind: 'income', status: 'expected', amountMinor: 200, date: '2026-12-01', category: 'مرتب' },
    { kind: 'income', status: 'paid', amountMinor: 300, date: '2026-11-01', category: 'مرتب' }
  ];
  const split = X.incomeSplit(entries, '2026-12', '2026-12-12');
  assert.equal(split.totalMinor, 100);
  assert.equal(split.salaryMinor, 100);
  assert.equal(split.sideMinor, 0);
});
t('dealProfit excludes uncollected and personal entries', () => {
  const entries = [
    { kind: 'receivable', status: 'due', amountMinor: 900000,
      date: '2026-12-01', clientId: 'c1' },
    { kind: 'income', status: 'paid', amountMinor: 50000,
      date: '2026-12-02', category: 'هدية' },
    { kind: 'expense', status: 'paid', amountMinor: 20000,
      date: '2026-12-02', category: 'أكل' },
    { kind: 'income', status: 'paid', amountMinor: 80000,
      date: '2026-12-03', projectId: 'p1' }
  ];
  const d = X.dealProfit(entries, '2026-12', '2026-12-12');
  assert.equal(d.collectedMinor, 80000);
  assert.equal(d.costMinor, 0);
  assert.equal(d.profitMinor, 80000);
});
t('heroNumber modes + salary fallback + compactMinor', () => {
  const vals = { availableMinor: 111, monthNetMinor: 222,
    salaryMinor: 500000, monthExpenseMinor: 230000 };
  assert.equal(X.heroNumber('available', vals).minor, 111);
  assert.equal(X.heroNumber('monthNet', vals).minor, 222);
  assert.equal(X.heroNumber('salaryLeft', vals).minor, 270000);
  const fb = X.heroNumber('salaryLeft', { ...vals, salaryMinor: 0 });
  assert.equal(fb.minor, 111); assert.equal(fb.fallback, true);
  assert.equal(fb.mode, 'available');
  assert.equal(X.heroNumber('bogus', vals).mode, 'available');
  assert.equal(X.cleanHeroMode('salaryLeft'), 'salaryLeft');
  assert.equal(X.cleanHeroMode('x'), 'available');
  assert.deepEqual({ ...X.compactMinor(50000) }, { value: 500, unit: '' });
  assert.deepEqual({ ...X.compactMinor(1250000) }, { value: 12.5, unit: 'ألف' });
  assert.deepEqual({ ...X.compactMinor(-200000000) }, { value: -2, unit: 'مليون' });
  assert.deepEqual({ ...X.compactMinor(120000000) }, { value: 1.2, unit: 'مليون' });
  assert.deepEqual({ ...X.compactMinor(1250000000) }, { value: 13, unit: 'مليون' });
  assert.deepEqual({ ...X.compactMinor(250000000000) }, { value: 2.5, unit: 'مليار' });
  const cleaned = X.cleanSettingsRows([{ key: 'prefs',
    value: { heroMode: 'salaryLeft' } }])[0].value;
  assert.equal(cleaned.heroMode, 'salaryLeft');
  assert.equal(X.cleanSettingsRows([{ key: 'prefs', value: {} }])[0]
    .value.heroMode, 'available');
});
t('pro templates: plan adds only, preview, idempotent incl. deleted', () => {
  let n = 0;
  const ctx = { today: '2026-12-12', deviceId: 'dev',
    now: '2026-12-12T00:00:00.000Z', makeId: () => 'id' + (++n) };
  for (const kind of ['teacher', 'seller', 'freelancerPro']) {
    const plan = X.planProTemplate(kind, {}, ctx);
    assert.ok(plan.addCount > 8, kind);
    assert.equal(plan.preview.add.length, plan.addCount, kind);
    assert.equal(plan.preview.skip.length, 0, kind);
    assert.equal(plan.accounts[0].openingMinor, 0);
    assert.ok(plan.entries.every(e => e.status === 'void' &&
      e.recurrence === 'monthly'), kind + ' commitment is inert example');
    assert.ok(plan.goals.every(g => g.status === 'مؤرشف'), kind);
    assert.ok(plan.tasks.every(t => t.repeat && t.status === 'open'), kind);
    assert.ok(plan.clients.every(c => c.example && c.templateKey), kind);
    /* تطبيق تاني على نفس البيانات: صفر إضافة */
    const existing = { accounts: plan.accounts, budgets: plan.budgets,
      habits: plan.habits, clients: plan.clients, goals: plan.goals,
      tasks: plan.tasks, entries: plan.entries,
      catStyles: Object.fromEntries(plan.categories.map(c =>
        [c, { color: '#666666', icon: '🏷️' }])) };
    const again = X.planProTemplate(kind, existing, ctx);
    assert.equal(again.addCount, 0, kind + ' second apply adds nothing');
    assert.equal(again.preview.skip.length, plan.addCount, kind);
    /* حذف عنصر ما يرجّعوش */
    const deleted = { ...existing,
      clients: plan.clients.map(c => ({ ...c, deletedAt: '2026-12-13T00:00:00Z' })) };
    assert.equal(X.planProTemplate(kind, deleted, ctx).clients.length, 0,
      kind + ' deleted stays deleted');
  }
  assert.equal(X.planProTemplate('nope', {}, ctx), null);
});
t('pro template respects existing names/budgets/styles, never overwrites', () => {
  const existing = {
    accounts: [{ id: 'a1', name: 'حسابي', openingMinor: 777 }],
    budgets: [{ id: 'b1', category: 'مواصلات', limitMinor: 123 }],
    habits: [], clients: [{ id: 'c1', name: 'طالب (مثال)' }],
    goals: [], tasks: [], entries: [],
    catStyles: { 'دروس': { color: '#2f7d4f', icon: '📚' } }
  };
  const plan = X.planProTemplate('teacher', existing,
    { today: '2026-12-12', makeId: () => 'x' + Math.random() });
  assert.ok(!plan.budgets.some(b => b.category === 'مواصلات'));
  assert.ok(!plan.clients.some(c => c.name === 'طالب (مثال)'));
  assert.ok(!plan.categories.includes('دروس'));
  assert.ok(plan.preview.skip.some(x => x.includes('مواصلات')));
  /* الحساب الموجود ما اتلمسش والقالب ضاف حسابه المثال برصيد صفر */
  assert.equal(existing.accounts[0].openingMinor, 777);
  assert.equal(plan.accounts[0].openingMinor, 0);
});
t('v2.6 markers present, no cloud/serial/freemium surface', () => {
  const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
  assert.ok(html.includes('class="card homestats"'));
  assert.ok(html.includes('statcircles'));
  assert.ok(html.includes("previewProTemplate('teacher')"));
  assert.ok(html.includes("previewProTemplate('seller')"));
  assert.ok(html.includes("previewProTemplate('freelancerPro')"));
  assert.ok(html.includes('tplPreview'));
  assert.ok(html.includes('باقي المرتب'));
  assert.ok(html.includes('ربح صفقات محصّل'));
  assert.ok(!/serial|freemium|premium lock/i.test(html));
});

/* ---- v2.7: نظرة هادية + أدنى نقطة + سلامة بيانات ---- */
t('forecast low point: timeline clamps overdue to today, ignores receivable-in', () => {
  const entries = [
    { id: 'c1', kind: 'commitment', recurrence: 'none', status: 'due',
      amountMinor: 60000, dueDate: '2026-12-01', date: '2026-12-01' },
    { id: 'c2', kind: 'commitment', recurrence: 'none', status: 'due',
      amountMinor: 50000, dueDate: '2026-12-20', date: TODAY },
    { id: 'far', kind: 'commitment', recurrence: 'none', status: 'due',
      amountMinor: 90000, dueDate: '2027-03-01', date: TODAY },
    { id: 'rec', kind: 'receivable', direction: 'in', status: 'due',
      amountMinor: 99900, dueDate: '2026-12-15', date: TODAY }];
  const f = X.obligationsForecast(entries, [], {}, TODAY, 100000);
  assert.equal(f.timeline.length, 2);
  assert.equal(f.timeline[0].date, TODAY);
  assert.equal(f.timeline[0].balanceMinor, 40000);
  assert.equal(f.lowPoint.date, '2026-12-20');
  assert.equal(f.lowPoint.balanceMinor, -10000);
  assert.equal(f.lowPoint.obligationsMinor, 110000);
  const empty = X.obligationsForecast([], [], {}, TODAY, 5000);
  assert.equal(empty.timeline.length, 0);
  assert.equal(empty.lowPoint.balanceMinor, 5000);
  assert.equal(empty.lowPoint.obligationsMinor, 0);
});
t('budgetAlerts: over/near/pace, calm budgets stay out', () => {
  const mk = (id, category, amountMinor) => ({ id, kind: 'expense',
    status: 'paid', category, amountMinor, date: '2026-12-05' });
  const entries = [mk('e1', 'أكل', 120000), mk('e2', 'مواصلات', 85000),
    mk('e3', 'قهوة', 60000), mk('e4', 'كتب', 20000),
    { id: 'e5', kind: 'expense', status: 'paid', category: 'أكل',
      amountMinor: 99900, date: '2026-11-05' }];
  const budgets = [
    { id: 'b1', category: 'أكل', limitMinor: 100000 },
    { id: 'b2', category: 'مواصلات', limitMinor: 100000 },
    { id: 'b3', category: 'قهوة', limitMinor: 100000 },
    { id: 'b4', category: 'كتب', limitMinor: 100000 },
    { id: 'b5', category: 'محذوفة', limitMinor: 1, deletedAt: 'x' },
    { id: 'b6', category: 'صفر', limitMinor: 0 }];
  const a = X.budgetAlerts(budgets, entries, TODAY);
  assert.equal(a.map(x => x.category + ':' + x.status).join(','),
    'أكل:over,مواصلات:near,قهوة:pace');
  assert.equal(a[0].remainingMinor, -20000);
  assert.equal(a[1].pct, 85);
  assert.ok(a[2].pct - a[2].pacePct >= 25);
});
t('homeInsights: max 3, priority, dismissal snoozes a week', () => {
  const input = {
    lowPoint: { date: '2026-12-20', balanceMinor: -10000, obligationsMinor: 110000 },
    budgetAlerts: [
      { category: 'أكل', status: 'over', pct: 120, spentMinor: 120000, limitMinor: 100000, remainingMinor: -20000 },
      { category: 'مواصلات', status: 'near', pct: 85, spentMinor: 85000, limitMinor: 100000, remainingMinor: 15000 },
      { category: 'قهوة', status: 'pace', pct: 60, spentMinor: 60000, limitMinor: 100000, remainingMinor: 40000 }],
    backup: { never: true, days: null, hasData: true },
    dismissed: {} };
  const out = X.homeInsights(input, TODAY);
  assert.equal(out.length, 3);
  assert.equal(out[0].action, 'money');
  assert.equal(out[0].tone, 'bad');
  const snoozed = X.homeInsights({ ...input,
    dismissed: { [out[0].key]: '2026-12-18' } }, TODAY);
  assert.ok(!snoozed.some(x => x.key === out[0].key));
  const back = X.homeInsights({ ...input,
    dismissed: { [out[0].key]: '2026-12-11' } }, TODAY);
  assert.ok(back.some(x => x.key === out[0].key), 'returns when snooze ends');
  assert.equal(X.homeInsights({ lowPoint: null, budgetAlerts: [],
    backup: { never: false, days: 3, hasData: true } }, TODAY).length, 0);
  const okLow = X.homeInsights({ lowPoint: { date: '2026-12-20',
    balanceMinor: 5000, obligationsMinor: 95000 }, budgetAlerts: [],
    backup: {} }, TODAY);
  assert.equal(okLow.length, 1);
  assert.equal(okLow[0].tone, 'ok');
});
t('cleanInsightDismissals drops junk; validateBackup guards it', () => {
  assert.equal(X.cleanInsightDismissals({ a: '2026-12-18', b: 'nope', c: 5 }).a,
    '2026-12-18');
  assert.equal(Object.keys(X.cleanInsightDismissals(null)).length, 0);
  const p = goodPayload();
  p.data.settings[0].value.insightDismissals = { 'budget:أكل:2026-12': '2026-12-18' };
  assert.equal(X.validateBackupData(p), '');
  const q = goodPayload();
  q.data.settings[0].value.insightDismissals = { x: '2026-02-30' };
  assert.notEqual(X.validateBackupData(q), '');
  const rows = X.cleanSettingsRows([{ key: 'prefs', value: {
    insightDismissals: { a: '2026-12-18', b: 'junk' }, heroMode: 'available' } }]);
  assert.equal(rows[0].value.insightDismissals.a, '2026-12-18');
  assert.equal(rows[0].value.insightDismissals.b, undefined);
});
t('dataHealthCheck: read-only counts, deleted rows ignored', () => {
  const clean = X.dataHealthCheck({
    accounts: [{ id: 'a1' }], entries: [{ id: 'e1', accountId: 'a1',
      amountMinor: 100, date: '2026-12-01' }], tasks: [{ id: 't1' }] });
  assert.equal(clean.ok, true);
  assert.equal(clean.checked, 3);
  const dirty = X.dataHealthCheck({
    accounts: [{ id: 'a1' }, { id: 'a1' }],
    entries: [
      { id: 'e1', accountId: 'ghost', amountMinor: 100, date: '2026-12-01' },
      { id: 'e2', accountId: 'a1', amountMinor: -5, date: '2026-02-30' },
      { id: 'e3', accountId: 'ghost', amountMinor: 1.5, date: '2026-12-01',
        deletedAt: '2026-12-02' }] });
  assert.equal(dirty.ok, false);
  const byKey = Object.fromEntries(dirty.issues.map(i => [i.key, i.count]));
  assert.equal(byKey['dup:accounts'], 1);
  assert.equal(byKey['orphan-account'], 1);
  assert.equal(byKey['bad-amount'], 1);
  assert.equal(byKey['bad-date'], 1);
});
t('v2.7 markers present, version bumped, no cloud/serial surface', () => {
  const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
  assert.equal(X.APP_VERSION, '2.37.0');  assert.ok(html.includes('نظرة هادية'));
  assert.ok(html.includes('quickAction('));
  assert.ok(html.includes('runHealthCheck()'));
  assert.ok(html.includes('أدنى رصيد متوقع'));
  assert.ok(!/serial|freemium|premium lock/i.test(html));
});

/* ---- v2.8: تشغيل هادي (سجل/عرض/منسي/ربح/عمولات/وحدات/تدقيق) ---- */
t('timeline: clean drops junk, append caps, old rows synthesize display', () => {
  const cleaned = X.cleanTimeline([
    { id: 'a', at: '2026-12-01T10:00:00Z', kind: 'status', label: 'جديد ← شغال' },
    { id: 'b', at: 'junk', kind: 'status', label: 'بايظ' },
    { id: 'c', at: '2026-12-02', kind: 'weird', label: 'ملحوظة' },
    { id: 'a', at: '2026-12-03', kind: 'note', label: 'مكرر' }]);
  assert.equal(cleaned.length, 2);
  assert.equal(cleaned[1].kind, 'note');
  let list = [];
  for (let i = 0; i < 130; i++) {
    list = X.appendTimeline(list, { id: 'e' + i,
      at: '2026-12-01T00:00:00Z', kind: 'note', label: 'حدث ' + i });
  }
  assert.equal(list.length, 100);
  assert.equal(list[0].id, 'e30');
  const synth = X.timelineOf({ createdAt: '2026-11-01T09:00:00Z',
    updatedAt: '2026-12-01T09:00:00Z', status: 'شغال' },
    'اتعمل المشروع', 'الحالة الحالية: شغال');
  assert.equal(synth.length, 2);
  assert.equal(synth[0].synthetic, true);
  assert.equal(X.timelineOf({ statusHistory: cleaned }, 'x', 'y')[0].id, 'c');
});
t('forgotten: 7/15/30 tiers, snooze/next-step planned stay out, no double nag', () => {
  assert.equal(X.forgottenTier(6), 0);
  assert.equal(X.forgottenTier(7), 7);
  assert.equal(X.forgottenTier(15), 15);
  assert.equal(X.forgottenTier(30), 30);
  const clients = [
    { id: 'c1', name: 'محتمل منسي', clientState: 'محتمل',
      updatedAt: '2026-11-20T00:00:00Z' },
    { id: 'c2', name: 'عنده مشروع', clientState: 'مستني رد',
      updatedAt: '2026-11-01T00:00:00Z' },
    { id: 'c3', name: 'نشط', clientState: 'نشط',
      updatedAt: '2026-11-01T00:00:00Z' }];
  const projects = [
    { id: 'p1', clientId: 'c2', name: 'طلب قديم', status: 'شغال',
      updatedAt: '2026-11-10T00:00:00Z' },
    { id: 'p2', clientId: 'c3', name: 'مؤجل', status: 'شغال',
      updatedAt: '2026-11-01T00:00:00Z', followSnoozeUntil: '2026-12-20' },
    { id: 'p3', clientId: 'c3', name: 'خطوة مستقبلية', status: 'جديد',
      updatedAt: '2026-11-01T00:00:00Z', nextStepDate: '2026-12-20' },
    { id: 'p4', clientId: 'c3', name: 'خلص', status: 'خلص',
      updatedAt: '2026-11-01T00:00:00Z' },
    { id: 'p5', clientId: 'c3', name: 'لسه جديد', status: 'شغال',
      updatedAt: '2026-12-08T00:00:00Z' }];
  const out = X.forgottenItems(clients, projects, TODAY);
  assert.equal(out.map(x => x.id + ':' + x.tier).join(','), 'p1:30,c1:15');
  assert.ok(X.forgottenText('أحمد', 'هوية', 'أبعت النسخة').includes('هوية'));
});
t('quote: approval fixes value + starts work, expiry derived, text ready', () => {
  const p = { status: 'جديد', valueMinor: 100000, quoteState: 'sent',
    quoteAmountMinor: 120000, quoteSentDate: '2026-12-01',
    quoteValidUntil: '2026-12-10' };
  assert.equal(X.quoteStateOf(p, TODAY), 'expired');
  assert.equal(X.quoteAmountOf({ valueMinor: 50000 }), 50000);
  const approved = X.applyQuoteTransition(p, 'approved', TODAY, 0);
  assert.equal(approved.quoteState, 'approved');
  assert.equal(approved.valueMinor, 120000);
  assert.equal(approved.status, 'شغال');
  assert.equal(approved.quoteDecidedDate, TODAY);
  const sent = X.applyQuoteTransition({ status: 'جديد', valueMinor: 70000 },
    'sent', TODAY, 0);
  assert.equal(sent.quoteSentDate, TODAY);
  assert.equal(sent.quoteAmountMinor, 70000);
  const txt = X.quoteText({ clientName: 'أحمد', projectName: 'هوية',
    amountText: '1,200 ج.م', validLabel: '20 ديسمبر' });
  assert.ok(txt.includes('عرض سعر') && txt.includes('1,200'));
});
t('commission wallet: clean, summary by party, overdue, deleted out', () => {
  const list = [
    { id: 'm1', party: 'خمسات', direction: 'in', amountMinor: 40000,
      state: 'held', dueDate: '2026-12-20' },
    { id: 'm2', party: 'خمسات', direction: 'in', amountMinor: 10000,
      state: 'settled', settledDate: '2026-12-01' },
    { id: 'm3', party: 'وسيط', direction: 'out', amountMinor: 15000,
      state: 'pending', dueDate: '2026-12-01' },
    { id: 'm4', party: 'وسيط', direction: 'out', amountMinor: 99000,
      state: 'pending', deletedAt: '2026-12-02' },
    { id: 'm5', party: '', direction: 'weird', amountMinor: -5,
      state: 'weird' }];
  const sum = X.commissionSummary(list, TODAY);
  assert.equal(sum.pendingInMinor, 40000);
  assert.equal(sum.heldInMinor, 40000);
  assert.equal(sum.pendingOutMinor, 15000);
  assert.equal(sum.netPendingMinor, 25000);
  assert.equal(sum.settledInMinor, 10000);
  assert.equal(sum.overdueCount, 1);
  assert.equal(sum.byParty[0].party, 'خمسات');
  assert.equal(X.cleanCommissions(list)[4].direction, 'in');
  assert.equal(X.cleanCommissions(list)[4].amountMinor, 0);
});
t('true profit: collected only, costs once, commission entry not doubled', () => {
  const project = { id: 'p1', name: 'هوية', status: 'شغال',
    valueMinor: 200000, directCostMinor: 10000 };
  const entries = [
    { id: 'e1', kind: 'income', status: 'paid', amountMinor: 120000,
      date: '2026-12-05', projectId: 'p1' },
    { id: 'e2', kind: 'income', status: 'due', amountMinor: 80000,
      date: '2026-12-05', projectId: 'p1' },
    { id: 'e3', kind: 'expense', status: 'paid', amountMinor: 30000,
      date: '2026-12-06', projectId: 'p1' },
    { id: 'e4', kind: 'expense', status: 'paid', amountMinor: 5000,
      date: '2026-12-06', projectId: 'p1' },
    { id: 'e5', kind: 'expense', status: 'paid', amountMinor: 99900,
      date: '2026-12-06', projectId: 'other' }];
  const commissions = [
    { id: 'm1', party: 'وسيط', direction: 'out', amountMinor: 5000,
      state: 'settled', projectId: 'p1', entryId: 'e4' },
    { id: 'm2', party: 'منصة', direction: 'out', amountMinor: 7000,
      state: 'pending', projectId: 'p1' },
    { id: 'm3', party: 'منصة', direction: 'in', amountMinor: 3000,
      state: 'pending', projectId: 'p1' }];
  const r = X.projectProfit(project, entries, commissions, TODAY);
  assert.equal(r.collectedMinor, 120000);
  assert.equal(r.entryCostMinor, 35000);
  assert.equal(r.commissionOutMinor, 7000);
  assert.equal(r.totalCostMinor, 52000);
  assert.equal(r.profitCollectedMinor, 68000);
  assert.equal(r.profitExpectedMinor, 151000);
  assert.equal(r.remainingMinor, 80000);
  assert.equal(r.marginPct, 75.5);
  const all = X.trueProfitSummary([project,
    { id: 'p2', status: 'ملغي', valueMinor: 999000 }],
    entries, commissions, TODAY);
  assert.equal(all.count, 1);
  assert.equal(all.profitCollectedMinor, 68000);
});
t('catalog + modules + audit: defaults calm, junk dropped, caps hold', () => {
  const cat = X.cleanCatalog([
    { id: 'k1', name: 'بوست', priceMinor: 50000, costMinor: 10000 },
    { id: 'k2', name: '', priceMinor: 1 },
    { id: 'k1', name: 'مكرر', priceMinor: 1 }]);
  assert.equal(cat.length, 1);
  assert.equal(X.moduleOn(null, 'clients'), true);
  assert.equal(X.moduleOn({ clients: false }, 'clients'), false);
  assert.equal(X.moduleOn({ clients: 'no' }, 'clients'), true);
  assert.equal(X.cleanModules({ ghost: false }).ghost, undefined);
  assert.ok(X.MODULE_DEFS.every(m =>
    !['today', 'money', 'tasks', 'backup'].includes(m.key)));
  let log = [];
  for (let i = 0; i < 320; i++) {
    log = X.appendAuditLog(log, { id: 'a' + i,
      at: '2026-12-01T00:00:00Z', action: 'edit', label: 'حدث ' + i });
  }
  assert.equal(log.length, 300);
  assert.equal(log[0].id, 'a20');
  assert.equal(X.cleanAuditLog([{ at: 'junk', label: 'x' }]).length, 0);
});
t('v2.8 backup: new fields validate, junk rejected, prefs cleaned', () => {
  const p = goodPayload();
  p.data.clients[0].clientState = 'مستني رد';
  p.data.clients[0].lastFollowUpAt = '2026-12-10';
  p.data.clients[0].statusHistory = [{ id: 't1',
    at: '2026-12-01T10:00:00Z', kind: 'status', label: 'حالة' }];
  p.data.projects[0].quoteState = 'approved';
  p.data.projects[0].quoteAmountMinor = 120000;
  p.data.projects[0].quoteValidUntil = '2026-12-20';
  p.data.projects[0].directCostMinor = 5000;
  p.data.settings[0].value.modules = { clients: false };
  p.data.settings[0].value.commissions = [];
  p.data.settings[0].value.catalog = [];
  p.data.settings[0].value.auditLog = [];
  assert.equal(X.validateBackupData(p), '');
  const badQuote = goodPayload();
  badQuote.data.projects[0].quoteState = 'maybe';
  assert.notEqual(X.validateBackupData(badQuote), '');
  const badState = goodPayload();
  badState.data.clients[0].clientState = 'VIP';
  assert.notEqual(X.validateBackupData(badState), '');
  const badModules = goodPayload();
  badModules.data.settings[0].value.modules = [];
  assert.notEqual(X.validateBackupData(badModules), '');
  const rows = X.cleanSettingsRows([{ key: 'prefs', value: {
    modules: { clients: false, ghost: false },
    commissions: [{ id: 'm1', party: 'منصة', amountMinor: 100 }],
    catalog: [{ id: 'k1', name: 'بوست', priceMinor: 500 }],
    auditLog: [{ id: 'a1', at: '2026-12-01', label: 'حدث' },
      { id: 'a2', at: 'junk', label: 'بايظ' }] } }]);
  assert.equal(rows[0].value.modules.clients, false);
  assert.equal(rows[0].value.modules.agenda, true);
  assert.equal(rows[0].value.commissions.length, 1);
  assert.equal(rows[0].value.catalog.length, 1);
  assert.equal(rows[0].value.auditLog.length, 1);
  /* نسخة قديمة من غير الحقول الجديدة لسه سليمة */
  assert.equal(X.validateBackupData(goodPayload()), '');
});
t('homeInsights: forgotten 15/30 joins calm card, 7 stays in clients', () => {
  const base = { lowPoint: null, budgetAlerts: [], backup: {}, dismissed: {} };
  assert.equal(X.homeInsights({ ...base,
    forgotten: { count: 2, maxTier: 7, oldestDays: 9 } }, TODAY).length, 0);
  const out = X.homeInsights({ ...base,
    forgotten: { count: 2, maxTier: 30, oldestDays: 41 } }, TODAY);
  assert.equal(out.length, 1);
  assert.equal(out[0].action, 'clients');
  assert.equal(out[0].tone, 'bad');
  const snoozed = X.homeInsights({ ...base,
    forgotten: { count: 2, maxTier: 30, oldestDays: 41 },
    dismissed: { [out[0].key]: '2026-12-18' } }, TODAY);
  assert.equal(snoozed.length, 0);
});
t('v2.8 markers present, manual whatsapp only, no cloud/serial surface', () => {
  const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
  assert.equal(X.APP_VERSION, '2.37.0');  for (const marker of ['منسي ومحتاج متابعة', 'عرض السعر', 'الربح الحقيقي',
    'محفظة العمولات', 'قائمة أسعارك', 'وحدات دفتر', 'سجل التغييرات',
    'سجل الطلب', 'سجل العميل', 'touchForgotten(', 'setQuoteState(',
    'settleCommission(', 'toggleModule(', 'logAudit(']) {
    assert.ok(html.includes(marker), marker);
  }
  assert.ok(!/serial|freemium|premium lock/i.test(html));
});

t('safe inline math parser: valid expressions, Arabic digits, division by zero & injection safe', () => {
  assert.equal(X.evalMathExpr('150+75'), 225);
  assert.equal(X.evalMathExpr('١٥٠ + ٢٥ × ٢'), 200);
  assert.equal(X.evalMathExpr('(100-20)/4'), 20);
  assert.ok(Number.isNaN(X.evalMathExpr('10/0')));
  assert.ok(Number.isNaN(X.evalMathExpr('alert(1)')));
  assert.ok(Number.isNaN(X.evalMathExpr('constructor')));
  assert.ok(Number.isNaN(X.evalMathExpr('10++2')));
});

t('personal coupons tracker: clean, status badges, backup prefs roundtrip', () => {
  const rows = X.cleanCoupons([
    { id: 'c1', code: 'SAVE15', store: 'متجر', discount: '15%', expiresAt: '2026-12-20' },
    { id: 'c2', code: 'OLD', expiresAt: '2026-12-01' },
    { id: 'c3', code: '' },
  ]);
  assert.equal(rows.length, 2);
  assert.equal(X.couponStatus(rows[0], '2026-12-16').state, 'soon');
  assert.equal(X.couponStatus(rows[1], '2026-12-16').state, 'expired');
  const prefs = X.cleanSettingsRows([{ key: 'prefs', value: { coupons: rows } }])[0].value;
  assert.equal(prefs.coupons.length, 2);
});

t('security & UNSLOP: CSP present, zero CSS gradients, nested __proto__ rejected', () => {
  const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
  assert.ok(html.includes('Content-Security-Policy'));
  assert.ok(!/linear-gradient|radial-gradient/.test(html.slice(0, html.indexOf('</style>'))));
  assert.ok(!html.includes("'_blank', 'noopener')"));
  const bad = JSON.parse('{"schemaVersion":2,"data":{"clients":[],"projects":[],"tasks":[],"entries":[],"accounts":[],"events":[],"inbox":[],"goals":[],"learning":[],"settings":[],"dailyNotes":[],"habits":[],"habitLogs":[],"gam3eyas":[],"budgets":[],"__proto__":{"x":1}}}');
  assert.notEqual(X.validateBackupData(bad), '');
});

t('v2.10 subscription radar: increase from generated copies, honest total, unknown stays unknown', () => {
  const tpl = (id, note, amountMinor, extra) => Object.assign({ id, kind: 'commitment',
    status: 'due', subscription: true, recurrence: 'monthly', note, amountMinor,
    dueDate: '2026-12-05', date: '2026-11-05', deletedAt: null }, extra || {});
  const copy = (id, templateId, genMonth, amountMinor, status) => ({ id,
    kind: 'commitment', status: status || 'paid', subscription: false,
    recurrence: 'none', templateId, genMonth, amountMinor,
    dueDate: genMonth + '-05', date: genMonth + '-05', note: 'نسخة', deletedAt: null });
  const entries = [
    tpl('s1', 'نتفليكس', 25000),
    copy('c1', 's1', '2026-10', 20000), copy('c2', 's1', '2026-11', 20000),
    copy('c3', 's1', '2026-12', 25000, 'due'),
    tpl('s2', 'أدوات', 10000),
    tpl('s3', 'ملغي', 99000, { status: 'void', cancelledAt: '2026-11-01' }),
    tpl('s4', 'رخص', 8000, { priceHistory: [{ at: '2026-12-01', fromMinor: 10000, toMinor: 8000 }] }),
  ];
  const r = X.subscriptionRadar(entries, '2026-12-20');
  assert.equal(r.count, 3);
  assert.equal(r.monthlyMinor, 43000);          /* الملغي بره الإجمالي */
  assert.equal(r.yearlyMinor, 43000 * 12);
  assert.equal(r.increased.length, 1);
  assert.equal(r.increased[0].entry.id, 's1');
  assert.equal(r.increased[0].prevMinor, 20000);
  assert.equal(r.increased[0].deltaMinor, 5000);
  assert.equal(Math.round(r.increased[0].deltaPct), 25);
  assert.equal(r.totalIncreaseMinor, 5000);
  const s2 = r.items.find(x => x.entry.id === 's2');
  assert.equal(s2.prevMinor, null);             /* مفيش سعر قديم = مش معروف، مش صفر */
  assert.equal(s2.increased, false);
  assert.equal(r.unknownCount, 1);
  const s4 = r.items.find(x => x.entry.id === 's4');
  assert.equal(s4.decreased, true);
  assert.equal(s4.prevMinor, 10000);
  assert.equal(X.subscriptionRadar([], '2026-12-20').monthlyMinor, 0);
  assert.equal(X.subscriptionRadar(null, '2026-12-20').count, 0);
});

t('v2.10 price history: append only real changes, junk cleaned, cap kept', () => {
  assert.equal(JSON.stringify(X.appendPriceHistory([], '2026-12-20', 20000, 25000)),
    JSON.stringify([{ at: '2026-12-20', fromMinor: 20000, toMinor: 25000 }]));
  assert.equal(X.appendPriceHistory([], '2026-12-20', 20000, 20000).length, 0);
  assert.equal(X.appendPriceHistory([], 'مش تاريخ', 1, 2).length, 0);
  assert.equal(X.cleanPriceHistory([{ at: '2026-12-01', fromMinor: -5, toMinor: 10 },
    { at: '2026-12-02', fromMinor: 10, toMinor: 10 }, 'junk', null]).length, 0);
  const many = Array.from({ length: 40 }, (_, i) =>
    ({ at: '2026-01-' + String((i % 28) + 1).padStart(2, '0'), fromMinor: i, toMinor: i + 1 }));
  assert.ok(X.cleanPriceHistory(many).length <= 24);
});

t('v2.10 quick confirmation model: dialect rows + honest warnings, local rules only', () => {
  const exp = X.quickConfirmModel(X.parseQuick('صرفت ٢٠٠ مواصلات', '2026-12-20'), '2026-12-20');
  assert.equal(exp.kindLabel, 'مصروف اتدفع');
  assert.ok(exp.rows.some(r => r.label === 'المبلغ' && r.amountMinor === 20000));
  assert.ok(exp.rows.some(r => r.label === 'التصنيف' && r.value === 'مواصلات'));
  assert.ok(exp.warnings.some(w => w.includes('النهاردة')));
  const task = X.quickConfirmModel(X.parseQuick('مهمة أتصل بأحمد', '2026-12-20'), '2026-12-20');
  assert.equal(task.kindLabel, 'مهمة');
  assert.ok(task.warnings.some(w => w.includes('مفيش تاريخ')));
  const sub = X.quickConfirmModel(X.parseQuick('اشتراك نتفليكس ٢٠٠ كل شهر', '2026-12-20'), '2026-12-20');
  assert.equal(sub.kindLabel, 'اشتراك شهري');
  assert.ok(sub.warnings.some(w => w.includes('بيتكرر كل شهر')));
  const other = X.quickConfirmModel(X.parseQuick('صرفت ٥٠ حاجات', '2026-12-20'), '2026-12-20');
  assert.ok(other.warnings.some(w => w.includes('أخرى')));
  assert.equal(X.quickConfirmModel(null, '2026-12-20'), null);
  const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
  assert.ok(html.includes('فهمناها كده — صح؟ مش هيتسجل حاجة غير لما تأكد'));
  assert.ok(html.includes('احفظها في الوارد زي ما هي'));
  assert.ok(html.includes('quickEnter()'));
});

t('v2.10 all tasks unified by source: open only, overdue first, money untouched', () => {
  const src = {
    tasks: [
      { id: 't1', title: 'مهمة متأخرة', status: 'open', dueDate: '2026-12-10', deletedAt: null },
      { id: 't2', title: 'خلصت', status: 'done', dueDate: '2026-12-10', deletedAt: null },
      { id: 't3', title: 'من غير تاريخ', status: 'open', dueDate: '', deletedAt: null },
    ],
    entries: [
      { id: 'e1', kind: 'commitment', status: 'due', note: 'إيجار', amountMinor: 500000, dueDate: '2026-12-25', deletedAt: null },
      { id: 'e2', kind: 'commitment', status: 'paid', note: 'اتدفع', amountMinor: 100, dueDate: '2026-12-01', deletedAt: null },
      { id: 'e3', kind: 'commitment', status: 'due', subscription: true, recurrence: 'monthly', note: 'قالب اشتراك', amountMinor: 20000, dueDate: '2026-12-05', deletedAt: null },
      { id: 'e4', kind: 'receivable', status: 'due', direction: 'in', note: 'مستحق من عميل', amountMinor: 300000, dueDate: '2026-12-15', deletedAt: null },
      { id: 'e5', kind: 'income', status: 'paid', linkId: 'e4', amountMinor: 300000, date: '2026-12-16', deletedAt: null },
      { id: 'e6', kind: 'receivable', status: 'due', direction: 'out', personName: 'أحمد', note: '', amountMinor: 50000, dueDate: '2026-12-22', deletedAt: null },
    ],
    projects: [{ id: 'p1', name: 'مشروع تسليم', status: 'شغال', deadline: '2026-12-28', clientId: 'cl1', deletedAt: null },
               { id: 'p2', name: 'خلص', status: 'خلص', deadline: '2026-12-01', deletedAt: null }],
    clients: [{ id: 'cl1', name: 'عميل أ', nextStep: 'أكلم العميل', nextStepDate: '2026-12-21', deletedAt: null }],
    events: [{ id: 'ev1', title: 'موعد جاي', start: '2026-12-23T10:00', deletedAt: null },
             { id: 'ev2', title: 'موعد فات', start: '2026-12-01T10:00', deletedAt: null }],
    gam3eyas: [{ id: 'g1', name: 'جمعية الشغل', amountMinor: 100000, members: 10,
      startMonth: '2026-10', myTurnMonth: '2027-03', paidMonths: ['2026-10', '2026-11'], deletedAt: null }],
    goals: [{ id: 'go1', title: 'هدف', status: 'نشط', deadline: '2027-01-15', deletedAt: null }],
    learning: [{ id: 'l1', topic: 'صيني', state: 'شغال', targetDate: '2026-12-30', deletedAt: null }],
    inbox: [{ id: 'i1', text: 'فكرة في الوارد', createdAt: '2026-12-19T09:00:00Z', deletedAt: null }],
    settings: {
      documents: [{ id: 'd1', name: 'رخصة', expiryDate: '2027-01-05', remindDays: 30, deletedAt: null },
                  { id: 'd2', name: 'بطاقة بعيدة', expiryDate: '2027-12-01', remindDays: 30, deletedAt: null }],
      meds: [], coupons: [{ id: 'cp1', code: 'X1', store: 'متجر', expiresAt: '2026-12-24', deletedAt: null }],
      commissions: [{ id: 'cm1', title: 'عمولة منصة', direction: 'in', amountMinor: 70000, state: 'pending', dueDate: '2026-12-26', deletedAt: null },
                    { id: 'cm2', title: 'اتسوت', direction: 'in', amountMinor: 1, state: 'settled', dueDate: '2026-12-01', deletedAt: null }],
    },
  };
  const all = X.collectAllTasks(src, '2026-12-20');
  const titles = all.map(x => x.title);
  assert.ok(!titles.includes('خلصت'));                 /* المنتهي بره */
  assert.ok(!titles.includes('اتدفع'));
  assert.ok(!titles.includes('قالب اشتراك'));          /* القالب مش مهمة، نسخته هي المستحقة */
  assert.ok(!titles.includes('مستحق من عميل'));        /* اتسدد بالكامل */
  assert.ok(!titles.includes('موعد فات'));
  assert.ok(!titles.includes('بطاقة بعيدة'));           /* بره نافذة التنبيه */
  assert.ok(!titles.includes('اتسوت'));
  assert.equal(all[0].title, 'مهمة متأخرة');           /* المتأخر الأول */
  assert.equal(all[all.length - 1].title, 'من غير تاريخ');
  const byKey = Object.fromEntries(all.map(x => [x.key, x]));
  assert.equal(byKey['money-e1'].source, 'الفلوس');
  assert.equal(byKey['debts-e6'].source, 'ليّ وعليّ');
  assert.equal(byKey['debts-e6'].view, 'debts');
  assert.equal(byKey['clients-p1-deadline'].source, 'العملاء والمشاريع');
  assert.equal(byKey['agenda-ev1'].tab, 'agenda');
  assert.ok(byKey['gam3eya-g1-cur']);
  assert.ok(byKey['memory-doc-d1']);
  assert.ok(byKey['commissions-cm1']);
  assert.ok(byKey['inbox-i1']);
  assert.ok(all.every(x => x.source && x.tab));
  assert.equal(X.collectAllTasks(null, '2026-12-20').length, 0);
  assert.equal(X.collectAllTasks({}, '2026-12-20').length, 0);
});

t('v2.10 module map: core + hideable modules, every entry has inside + first step', () => {
  assert.ok(X.MODULE_MAP.length >= 7);
  for (const m of X.MODULE_MAP) {
    assert.ok(m.key && m.tab && m.label && m.inside && m.firstStep, m.key);
  }
  const keys = X.MODULE_MAP.map(m => m.key);
  for (const k of ['today', 'tasks', 'money', 'agenda', 'clients', 'growth', 'backup'])
    assert.ok(keys.includes(k), k);
  const html = readFileSync(join(here, '..', 'index.html'), 'utf8');
  assert.ok(html.includes('خريطة دفتر'));
  assert.ok(html.includes('شوف خريطة الوحدات الأول'));
  assert.ok(html.includes('افتح خريطة الوحدات'));
  assert.ok(html.includes('كل المهام من كل حتة'));
  assert.ok(html.includes('رادار الأسعار'));
  assert.ok(html.includes('الإجمالي الشهري الصادق'));
});


t('v2.13 shopping and invoice parsing',()=>{assert.equal(X.parseShoppingText('فينو ولانشون وجبنة و٢ كيلو رز').map(x=>x.name).join(','),'فينو,لانشون,جبنة,رز');assert.equal(X.parseInvoiceLines('رز 32\nجبنة 45').map(x=>x.product+':'+x.price).join(','),'رز:32,جبنة:45');});

t('v2.14 business summary cod inventory runway', () => {
  const b=X.cleanBusiness({orders:[{id:'1',customer:'أحمد',product:'رز',qty:2,price:100,shipping:20,state:'delivered',payment:'cod',courier:'شحن سريع',campaign:'عيد'}],inventory:[{id:'i1',name:'رز',qty:10,reserved:2,damaged:1,cost:50,reorder:8,lastSale:'2026-01-01'}],capital:{reserve:3000,salary:3000,monthlyNeed:3000},campaigns:[{id:'c1',name:'عيد',spend:200}]});
  const s=X.businessSummary(b,'2026-12-23');
  assert.equal(s.codExpected,180); assert.equal(s.inv[0].available,7); assert.equal(s.low.length,1); assert.equal(s.runwayDays,60); assert.equal(s.campaigns[0].cpa,200);
});
t('v2.14 whatsapp parse and pricing and capital split', () => {
  const p=X.parseWhatsAppOrder('الاسم: أحمد\nالموبايل 01012345678\nالعنوان: شارع 1 القاهرة\nالمنتج: رز\nالسعر 250 جنيه');
  assert.equal(p.customer,'أحمد'); assert.equal(p.phone,'01012345678'); assert.equal(p.governorate,'القاهرة'); assert.equal(p.price,250);
  const pr=X.pricingCalc({cost:100,packaging:10,shipping:20,ad:10,price:200,returnPct:10,targetPct:25});
  assert.equal(pr.expectedCost,142); assert.equal(pr.profit,58);
  const sp=X.splitCapital(1000,{capital:50,reserve:25}); assert.equal(sp.capital,500); assert.equal(sp.reserve,250); assert.equal(sp.salary,250);
});
t('v2.18 life wheel, wellness supplements, and year plan progress', () => {
  const lw = X.cleanLifeWheel({ spirit: 8, health: 99, work: 0, family: 7 });
  assert.equal(lw.spirit, 8); assert.equal(lw.health, 5); assert.equal(lw.work, 5); assert.equal(lw.family, 7);
  const pts = X.lifeWheelPoints(lw, 130, 130, 84);
  assert.equal(pts.axes.length, 6);
  assert.ok(pts.polygon.split(' ').length === 6);
  assert.ok(pts.avg > 5);
  const w = X.cleanWellness({ '2026-12-23': { water: 5, move: 20, sleep: 7, supplements: true, mood: 'هادي' } });
  assert.equal(w['2026-12-23'].supplements, true);
  const yp = X.cleanYearPlan({ goals: ['هدف 1', 'هدف 2'], goalProgress: [40, 150], wakeTime: '07:00', bedtime: '23:30' });
  assert.deepEqual(yp.goalProgress, [40, 100]);
  assert.equal(yp.wakeTime, '07:00'); assert.equal(yp.bedtime, '23:30');
});
t('v2.18 safety planner never counts expected income as cash', () => {
  const sp = X.safetyPlannerCalc({
    availableMinor: 1000000, obligations30Minor: 300000, obligations60Minor: 500000,
    reservedJarsMinor: 100000, zakatMinor: 50000, expectedMinor: 400000,
    monthlyNeedMinor: 550000, lowMonthIncomeMinor: 450000
  });
  assert.equal(sp.reserved30Minor, 450000);
  assert.equal(sp.reserved60Minor, 650000);
  assert.equal(sp.safeAvailableMinor, 550000);
  assert.equal(sp.outlook60Minor, 350000);
  assert.equal(sp.expectedMinor, 400000);
  assert.equal(sp.runwayDays, 30);
  assert.equal(sp.lowMonthGapMinor, -100000);
});
t('v2.18 quick reply templates, wa.me normalization, pricing discount/commission, overdue cod & couriers', () => {
  const msg = X.renderQuickReply(X.DEFAULT_BIZ_TEMPLATES.confirm, { customer: 'محمد', product: 'تيشيرت', qty: 2, price: 250, governorate: 'القاهرة' });
  assert.ok(msg.includes('محمد') && msg.includes('500') && msg.includes('القاهرة'));
  assert.equal(X.waMeUrl('01012345678', 'مرحبا').startsWith('https://wa.me/201012345678?text='), true);
  assert.equal(X.waMeUrl('123', 'x'), '');
  const pr = X.pricingCalc({ cost: 100, shipping: 20, ad: 10, price: 200, commissionPct: 10, discountPct: 10, returnPct: 10, targetPct: 20 });
  assert.equal(pr.commission, 20);
  assert.equal(pr.discountedPrice, 180);
  assert.ok(pr.profitAfterDiscount < pr.profit);
  assert.ok(pr.maxSafeDiscountPct > 0 && pr.maxSafeDiscountPct < 100);
  const b = X.cleanBusiness({
    orders: [
      { id: 'o1', customer: 'سارة', product: 'شنطة', qty: 1, price: 300, shipping: 30, governorate: 'الجيزة', state: 'delivered', payment: 'cod', courier: 'شركة أ', campaign: 'صيف', updatedAt: '2026-12-01' }
    ],
    inventory: [{ id: 'i1', name: 'شنطة', qty: 5, cost: 100 }],
    campaigns: [{ id: 'c1', name: 'صيف', spend: 50 }]
  });
  const s = X.businessSummary(b, '2026-12-23');
  assert.equal(s.overdueCod.length, 1);
  assert.equal(s.couriers[0].smallSample, true);
  assert.ok(s.couriers[0].areasSummary.includes('الجيزة(1)'));
  assert.equal(s.campaigns[0].realizedProfit, 120);
});
t('v2.19 water cups, week strip, life space & separated modes', () => {
  assert.equal(X.waterCupAction(0, 3, 8), 3);
  assert.equal(X.waterCupAction(3, 3, 8), 2);
  assert.equal(X.waterCupAction(5, 2, 8), 2);
  assert.equal(X.waterCupAction(0, 99, 8), 8);
  const wd = X.weekStripDays('2026-12-23');
  assert.equal(wd.length, 7);
  assert.equal(wd[0].label, 'س');
  assert.ok(wd.some(d => d.iso === '2026-12-23' && d.isToday));
  const ls = X.cleanLifeSpace({
    repairs: [{ title: 'حنفية المطبخ', area: 'مطبخ', urgent: true }],
    child: { savingTarget: 500, savingCurrent: 150, allowanceBalance: 40, games: [{ title: 'كورة' }] }
  });
  assert.equal(ls.repairs[0].urgent, true);
  assert.equal(ls.child.savingGoalName, 'لبس رمضان والعيد');
  assert.equal(ls.child.savingCurrent, 150);
  const byKey = Object.fromEntries(X.LIFE_MODES.map(m => [m.key, m]));
  assert.equal(byKey.home.work, false);
  assert.equal(byKey.home.modules.clients, false);
  assert.equal(byKey.out.work, false);
  assert.equal(byKey.out.modules.clients, false);
  assert.equal(byKey.kids.work, false);
  assert.equal(byKey.kids.modules.clients, false);
  assert.equal(byKey.work.work, true);
  assert.equal(byKey.work.modules.clients, true);
  assert.equal(byKey.employee.modules.clients, false);
});
t('v2.20 rising water glass, sleep dial, dotted rings, habit week dots, supps & home default', () => {
  assert.equal(X.cleanLifeMode(''), 'home');
  assert.equal(X.cleanLifeMode(undefined), 'home');
  assert.equal(X.modeModulesFor('home').clients, false);
  assert.equal(X.modeModulesFor('child').clients, false);
  assert.equal(X.modeModulesFor('seller').clients, true);
  assert.equal(X.waterGlassAdd(0, 1, 8), 1);
  assert.equal(X.waterGlassAdd(7, 3, 8), 8);
  assert.equal(X.waterGlassAdd(1, -2, 8), 0);
  const ws = X.waterGlassStats(3, 8);
  assert.equal(ws.ml, 750);
  assert.equal(ws.goalMl, 2000);
  assert.equal(ws.pct, 38);
  assert.equal(X.sleepDialArc(0, 4, 10).pct, 0);
  assert.equal(X.sleepDialArc(4, 4, 10).pct, 0);
  assert.equal(X.sleepDialArc(10, 4, 10).pct, 100);
  assert.equal(X.sleepDialArc(7, 4, 10).pct, 50);
  const dr0 = X.dottedRingDash(0, 32);
  const dr100 = X.dottedRingDash(100, 32);
  assert.equal(dr0.dashOffset, dr0.circumference);
  assert.equal(dr100.dashOffset, 0);
  const dots = X.habitWeekDots('h1', [{ habitId: 'h1', date: '2026-12-23', kind: 'full' }], '2026-12-23');
  assert.equal(dots.length, 7);
  assert.equal(dots.find(d => d.iso === '2026-12-23').state, 'full');
  const cw = X.cleanWellness({ '2026-12-23': { water: 2, supps: ['vitd', 'invalid', 'mag'] } });
  assert.deepEqual([...cw['2026-12-23'].supps], ['vitd', 'mag']);
  assert.equal(cw['2026-12-23'].supplements, true);
  assert.ok(!X.modePlaceholder('home', 'dump').includes('عميل'));
  assert.ok(!X.modePlaceholder('child', 'quick').includes('مورد'));
  assert.ok(X.DEFAULT_SUPPLEMENTS.length === 4);
});
t('v2.22 ten-mode router, aliases, feel, shared shopping/meds/outings/fair/study engines', () => {
  assert.equal(X.LIFE_MODES.length, 10);
  assert.equal(X.cleanLifeMode('seller'), 'work');
  assert.equal(X.cleanLifeMode('freelancer'), 'work');
  assert.equal(X.cleanLifeMode('outings'), 'out');
  assert.equal(X.cleanLifeMode('shopping'), 'needs');
  assert.equal(X.cleanLifeMode('student'), 'study');
  assert.equal(X.cleanLifeMode('teacher'), 'teach');
  assert.equal(X.cleanLifeMode('child'), 'kids');
  assert.equal(X.cleanLifeMode('all'), 'home');
  assert.equal(X.cleanFeel(null).haptic, true);
  assert.equal(X.cleanFeel({ haptic: false, sound: true }).haptic, false);
  const md = X.cleanModeData({
    feel: { haptic: false, sound: true },
    studyLessons: [{ id: 's1', subject: 'إنجليزي', source: 'درس خصوصي', teacher: 'أ. منى', dueDate: '2026-12-20', done: false }]
  });
  assert.equal(md.feel.haptic, false);
  assert.equal(X.overdueStudyLessons(md.studyLessons, '2026-12-23').length, 1);
  const groups = X.groupShoppingByShop([
    { id: '1', name: 'رز', shop: 'العطار', done: false },
    { id: '2', name: 'عدس', shop: 'العطار', done: true },
    { id: '3', name: 'لبن', shop: 'السوبر ماركت', done: false }
  ]);
  assert.equal(groups.length, 2);
  assert.equal(groups[0].openCount, 1);
  const sorted = X.sortNeedsByPriority([
    { id: 'a', name: 'شطرنج', priority: 'بعيد', done: false },
    { id: 'b', name: 'سكرينة', priority: 'مستعجل', done: false }
  ]);
  assert.equal(sorted[0].name, 'سكرينة');
  const meds = X.medsDueToday([
    { id: 'm1', med: 'ضغط', everyDays: 1, lastTakenDate: '' },
    { id: 'm2', med: 'ب12', everyDays: 3, lastTakenDate: '2026-12-22' }
  ], '2026-12-23');
  assert.equal(meds.length, 1);
  const outS = X.outingsMonthSummary(
    [{ id: 'o1', place: 'سينما', date: '2026-12-25', budget: 500, done: false }],
    [{ kind: 'expense', status: 'paid', date: '2026-12-19', amountMinor: 90000, mode: 'out' }],
    '2026-12', 1200, 900
  );
  assert.equal(outS.spent, 900);
  assert.equal(outS.left, 300);
  assert.equal(outS.touchesOtherEnvelope, true);
  assert.equal(outS.otherEnvelopeAfter, 700);
  const bf = X.bookFairSummary(
    [
      { id: 'b1', occasionId: 'occ-bookfair', name: 'مقدمة', price: 180 },
      { id: 'b2', occasionId: 'occ-bookfair', name: 'عادات', price: 220 },
      { id: 'b3', occasionId: 'occ-bookfair', name: 'أطلس', price: 120 },
      { id: 'b4', occasionId: 'occ-bookfair', name: 'فن', price: 150 }
    ],
    [],
    { id: 'occ-bookfair', budget: 800, transportSpent: 60 }
  );
  assert.equal(bf.booksTotal, 670);
  assert.equal(bf.transport, 60);
  assert.equal(bf.left, 70);
  assert.equal(X.occasionDaysLeft('2026-12-26', '2026-12-23'), 3);
  assert.equal(typeof X.DOCK_SHOW_MODE_BTN, 'boolean');
  assert.equal(X.vbarVisibleFor('home'), true);
});

t('v2.25 voice capture: molokhia shopping routing never vanishes',()=>{
  const r=X.routeVoiceCapture('عايز اجيب ملوخية وحاجات','home');
  assert.equal(r.kind,'shopping');
  assert.equal(r.items.map(x=>x.name).join(','),'ملوخية,حاجات');
  assert.equal(X.routeVoiceCapture('عايز أجيب ملوخية ولبن وفينو','home').items.map(x=>x.name).join(','),'ملوخية,لبن,فينو');
  assert.equal(X.routeVoiceCapture('فينو ولانشون وجبنة','home').items.map(x=>x.name).join(','),'فينو,لانشون,جبنة');
  assert.equal(X.routeVoiceCapture('أفكر في موضوع الشغل بكرة','home').kind,'inbox');
  assert.equal(X.VOICE_DRAFT_KEY,'daftar-voice-draft-v1');
});

t('v2.26 spoken shopping list splits at every quantity',()=>{
  const r=X.routeVoiceCapture('2 كيلو موز كيلو طماطم كيلو بطاطس كيلو نص كيلو خيار نص فراوله كيلو يوسفي كيلو برتقال بسمه ملوخيه كيس هو كيس بسله ساده بدون جزر وكيس باميه زيرو','home');
  assert.equal(r.kind,'shopping');
  assert.equal(r.items.map(x=>x.name+'|'+x.qty).join(','),'موز|2 كيلو,طماطم|كيلو,بطاطس|كيلو,خيار|نص كيلو,فراوله|نص,يوسفي|كيلو,برتقال|كيلو,بسمه ملوخيه|,بسله ساده بدون جزر|كيس,باميه زيرو|كيس');
});

t('v2.35 health measures clean + life spaces cover ten modes',()=>{
  const m=X.cleanHealthMeasures([
    {id:'a',kind:'weight',value:' 80.5 ',note:'صباحًا',date:'2026-12-25'},
    {id:'b',kind:'bogus',value:'1',date:'2026-12-25'},
    {id:'c',kind:'sugar',value:'',date:'2026-12-25'},
    {id:'d',kind:'pressure',value:'120/80',date:'not-a-date'},
    'junk', null]);
  assert.equal(m.length,1);
  assert.equal(m[0].value,'80.5');
  assert.equal(X.cleanHealthMeasures('nope').length,0);
  assert.equal(X.LIFE_SPACES.length,5);
  const covered=X.LIFE_SPACES.flatMap(sp=>sp.modes);
  for (const k of X.LIFE_MODES.map(m=>m.key)) assert.ok(covered.includes(k), k);
});
t('v2.36 shopping auto-classification: Hossam examples literally',()=>{
  assert.equal(X.classifyShopping('مكرونة').cat,'سوبرماركت');
  assert.equal(X.classifyShopping('مكرونه كيلو').cat,'سوبرماركت');
  assert.equal(X.classifyShopping('فراولة').cat,'فاكهة');
  assert.equal(X.classifyShopping('فراوله').cat,'فاكهة');
  assert.equal(X.classifyShopping('شريط بنادول').cat,'صيدلية');
  assert.equal(X.classifyShopping('دوا كحة').cat,'صيدلية');
  assert.equal(X.classifyShopping('علبة مناديل').cat,'صيدلية');
  assert.equal(X.classifyShopping('كاري').cat,'عطار');
  assert.equal(X.classifyShopping('كركم').cat,'عطار');
  assert.equal(X.classifyShopping('رز').cat,'سوبرماركت');
  assert.equal(X.classifyShopping('عصير').cat,'سوبرماركت');
  assert.equal(X.classifyShopping('بسكوت').cat,'سوبرماركت');
  assert.equal(X.classifyShopping('موز').cat,'فاكهة');
  assert.equal(X.classifyShopping('طماطم').cat,'خضار');
  assert.equal(X.classifyShopping('ملوخية').cat,'خضار');
  assert.equal(X.classifyShopping('لبن').cat,'ألبان وبيض');
  assert.equal(X.classifyShopping('فينو').cat,'مخبوزات');
  /* البنود القديمة «عام» بتتصنف من اسمها */
  const g=X.groupShoppingByShop([
    {id:'1',name:'رز',qty:'كيلو',done:false},{id:'2',name:'مكرونه',qty:'كيلو',done:false},
    {id:'3',name:'عصير',qty:'علبه',done:false},{id:'4',name:'بسكوت',qty:'2',done:false},
    {id:'5',name:'فراوله',qty:'كيلو',done:false},{id:'6',name:'موز',qty:'كيلو',done:false}]);
  assert.equal(g.map(x=>x.cat).sort().join(','),['سوبرماركت','فاكهة'].sort().join(','));
  /* السعر والمحل باينين على البند بعد الشراء */
  const sub=X.shoppingItemSub({name:'مكرونة',cat:'سوبرماركت',price:45,shop:'كارفور',done:true});
  assert.ok(sub.includes('سوبرماركت')&&sub.includes('45')&&sub.includes('كارفور'),sub);
  assert.equal(X.bizNum('50 جنيه'),50);
  assert.equal(X.bizNum('1,000'),1000);
  assert.equal(X.bizNum('١٢٫٥'.replace('٫',',')),12.5);
});
t('v2.36 twenty life spaces with sections, cleaned locally', () => {
  const SPACE20 = X.SPACE20;
  const cleanSpaces20 = X.cleanSpaces20;
  assert.equal(SPACE20.length, 20);
  assert.equal(SPACE20.map(x=>x.key).join(','),
    'personal,home,work,student,events,health,money,interests,family,learning,journal,travel,wishlist,worship,documents,digital,vehicle,pets,wardrobe,assets');
  for (const sp of SPACE20) assert.ok(sp.sections.length >= 3 && sp.label && sp.icon, sp.key);
  const c = cleanSpaces20({ personal:[{title:'هدف السنة',section:'أهدافي'}], evil:[{title:'x'}], home:[{title:'تنظيف',section:'قسم غلط'}] });
  assert.equal(c.personal[0].section, 'أهدافي');
  assert.equal(c.home[0].section, 'جدول التنظيف');
  assert.equal(c.evil, undefined);
  assert.equal(Object.keys(c).length, 20);
});

t('v2.36 prompt audit: space activation/pin/hide + dashboard customize prefs', () => {
  const c = X.cleanSpacePrefs({ pinned:['health','bogus','health'], hidden:['pets'], showPulse:false });
  assert.equal(c.pinned.join(','), 'health');
  assert.equal(c.hidden.join(','), 'pets');
  assert.equal(c.showPulse, false);
  assert.equal(c.showSpacesHome, true);
  assert.equal(X.cleanSpacePrefs(null).pinned.length, 0);
});
/* ---- v2.37: شيم حماية البيانات — round-trip لبيانات 2.36 + مستقبلي ---- */
const prefs236 = () => ({
  zakatRate: 2.5, colorTheme: 'copper', lifeMode: 'needs',
  modeData: {
    lastModePromptDate: '2026-12-20', feel: { haptic: false, sound: true },
    envelopes: { food: 2000, med: 800, other: 600, emergency: 900 },
    outingMonthlyBudget: 1500,
    personal: { steps: 7000, stepsDate: '2026-12-20',
      meals: [{ id: 'meal1', kind: 'غدا', text: 'رز وخضار',
        date: '2026-12-20', futureMealField: 'x' }],
      books: [{ id: 'book1', title: 'كتاب', pct: 40, rating: 5, note: 'حلو',
        done: false, focusMin: 30, futureBookField: 7 }],
      series: [{ id: 'ser1', title: 'مسلسل', episode: '٣', rating: 4, done: false }] },
    occasions: [{ id: 'occ1', title: 'عيد', kind: 'مناسبة', icon: '🎉',
      place: 'البيت', fromDate: '2026-12-25', toDate: '2026-12-26',
      budget: 1000, transportSpent: 100, reminder: true, jarName: 'حصالة العيد',
      prep: [{ id: 'p1', item: 'هدايا', done: true }],
      gifts: [{ id: 'g1', person: 'أمي', title: 'ورد', budget: 200, done: false }] }],
    studyLessons: [{ id: 'st1', subject: 'رياضة', source: 'مدرسة',
      teacher: 'أستاذ', required: 'واجب', dueDate: '2026-12-27',
      done: false, focusMin: 20 }],
    teachLessons: [{ id: 'te1', title: 'درس عربي', student: 'طالب',
      date: '2026-12-21', prepped: true, correctionsLeft: 2, note: '', done: false }],
    employee: { paydayDay: 28,
      hoursLog: [{ id: 'h1', date: '2026-12-20', hours: 8, note: '' }] },
    futureModeDataField: { nested: [1, 2, 3] } },
  healthMeasures: [{ id: 'hm1', kind: 'weight', value: '80', note: 'صباحًا',
    date: '2026-12-20', futureMeasure: 1 }],
  spaces20: { home: [{ id: 'sp1', title: 'تصليح حنفية', section: 'صيانة',
      done: false, createdAt: '2026-12-20T10:00:00.000Z', futureSpaceField: 'y' }],
    futureSpace: [{ id: 'fs1', title: 'مساحة مستقبلية' }] },
  spacePrefs: { pinned: ['home', 'health'], hidden: ['pets'],
    showPulse: false, showSpacesHome: true, futurePref: 1 },
  shoppingItems: [{ id: 'sh1', name: 'مكرونة', qty: '٢', shop: 'سوبرماركت',
    price: 45.5, priority: 'مستعجل', photo: 'data:image/png;base64,AAAA',
    occasionId: 'occ1', cat: 'سوبرماركت', corner: 'ركن المطبخ', done: false,
    createdAt: '2026-12-20T10:00:00.000Z', futureShopField: { a: 1 } }],
  meds: [{ id: 'med1', person: 'أنا', med: 'بنادول', schedule: 'بعد الأكل',
    time: '08:30', everyDays: 2, lastTakenDate: '2026-12-20', price: 60,
    refillDate: '2027-01-01', remindDays: 3, note: '', deletedAt: null,
    futureMedField: 'z' }],
  futurePrefsField: { deep: { list: ['أ', 'ب'], n: 3 }, flag: true },
  futureScalar: 'قيمة مستقبلية' });
t('v2.37 shim: 2.36 prefs + future fields survive clean round-trip', () => {
  assert.equal(X.SCHEMA_VERSION, 2); /* Dexie ما اتغيرش */
  assert.equal(X.EXPORT_SCHEMA_VERSION, 3);
  assert.equal(X.SPACE20.length, 20);
  for (const k of ['modeData', 'healthMeasures', 'spaces20', 'spacePrefs'])
    assert.ok(X.PREFS_KEYS.includes(k), k);
  const rows = X.cleanSettingsRows([
    { key: 'prefs', value: prefs236() },
    { key: 'lock', value: { enabled: true, salt: 'x', hash: 'y' } },
    { key: 'futureRow', value: { x: 1, list: [{ y: 2 }] } },
    { key: 'profile', value: { name: 'حسام', futureProfileField: 1 } }]);
  assert.ok(!rows.some(r => r.key === 'lock'), 'lock never travels');
  assert.deepEqual(JSON.parse(JSON.stringify(
    rows.find(r => r.key === 'futureRow').value)), { x: 1, list: [{ y: 2 }] });
  assert.equal(rows.find(r => r.key === 'profile').value.futureProfileField, 1);
  const v = rows.find(r => r.key === 'prefs').value;
  assert.equal(v.colorTheme, 'copper'); /* ما اتعادش كتابته */
  assert.equal(v.lifeMode, 'needs');
  assert.equal(v.modeData.envelopes.food, 2000);
  assert.equal(v.modeData.feel.haptic, false);
  assert.equal(v.modeData.personal.books[0].futureBookField, 7);
  assert.equal(v.modeData.personal.meals[0].futureMealField, 'x');
  assert.equal(v.modeData.occasions[0].gifts[0].title, 'ورد');
  assert.equal(v.modeData.studyLessons[0].subject, 'رياضة');
  assert.equal(v.modeData.teachLessons[0].prepped, true);
  assert.equal(v.modeData.employee.hoursLog[0].hours, 8);
  assert.deepEqual([...v.modeData.futureModeDataField.nested], [1, 2, 3]);
  assert.equal(v.healthMeasures[0].futureMeasure, 1);
  assert.equal(v.spaces20.home[0].section, 'صيانة');
  assert.equal(v.spaces20.home[0].futureSpaceField, 'y');
  assert.equal(v.spaces20.futureSpace[0].title, 'مساحة مستقبلية');
  assert.deepEqual([...v.spacePrefs.pinned], ['home', 'health']);
  assert.equal(v.spacePrefs.showPulse, false);
  assert.equal(v.spacePrefs.futurePref, 1);
  const sh = v.shoppingItems[0];
  assert.equal(sh.shop, 'سوبرماركت'); assert.equal(sh.price, 45.5);
  assert.equal(sh.priority, 'مستعجل'); assert.ok(sh.photo.startsWith('data:image/'));
  assert.equal(sh.occasionId, 'occ1'); assert.equal(sh.cat, 'سوبرماركت');
  assert.equal(sh.corner, 'ركن المطبخ'); assert.equal(sh.futureShopField.a, 1);
  const md = v.meds[0];
  assert.equal(md.time, '08:30'); assert.equal(md.everyDays, 2);
  assert.equal(md.lastTakenDate, '2026-12-20'); assert.equal(md.price, 60);
  assert.equal(md.futureMedField, 'z');
  assert.deepEqual(JSON.parse(JSON.stringify(v.futurePrefsField)),
    { deep: { list: ['أ', 'ب'], n: 3 }, flag: true });
  assert.equal(v.futureScalar, 'قيمة مستقبلية');
  /* دورة تانية كاملة (إقلاع + حفظ + تصدير) ثابتة */
  const again = X.cleanSettingsRows(rows).find(r => r.key === 'prefs').value;
  assert.equal(again.colorTheme, 'copper');
  assert.equal(again.lifeMode, 'needs');
  assert.equal(again.shoppingItems[0].futureShopField.a, 1);
  assert.equal(again.meds[0].futureMedField, 'z');
  assert.equal(again.modeData.personal.books[0].futureBookField, 7);
  assert.equal(again.futureScalar, 'قيمة مستقبلية');
});
t('v2.37 shim: lifeMode union preserved, bogus rejected/normalized', () => {
  /* بعد إعادة إدراج 2.22: الأسماء القديمة بتتحول لقانونية بالألياس من غير فقد،
     والجديدة بتتحفظ زي ما هي */
  const alias = { seller:'work', freelancer:'work', outings:'out', child:'kids',
    student:'study', teacher:'teach', shopping:'needs', all:'home' };
  for (const m of ['home', 'seller', 'outings', 'child', 'employee', 'student',
                   'teacher', 'freelancer', 'shopping', 'all',
                   'needs', 'personal', 'out', 'work', 'study', 'teach',
                   'kids', 'occ']) {
    const want = alias[m] || m;
    assert.equal(X.cleanLifeMode(m), want, m);
    const v = X.cleanSettingsRows([{ key: 'prefs',
      value: { lifeMode: m, colorTheme: 'copper' } }])[0].value;
    assert.equal(v.lifeMode, want, m);
    assert.equal(v.colorTheme, 'copper');
  }
  assert.equal(X.cleanLifeMode('bogus'), 'home');
  const p = goodPayload(); p.schemaVersion = 3;
  p.data.settings = [{ key: 'prefs', value: prefs236() },
    { key: 'futureRow', value: { x: 1 } }];
  assert.equal(X.validateBackupData(p), '', 'schema 3 + 2.36 prefs validate');
  p.schemaVersion = 2;
  assert.equal(X.validateBackupData(p), '', 'schema 2 still accepted');
  p.schemaVersion = 4;
  assert.notEqual(X.validateBackupData(p), '', 'schema 4 rejected');
  const q = goodPayload();
  q.data.settings = [{ key: 'prefs', value: { lifeMode: 'bogus' } }];
  assert.notEqual(X.validateBackupData(q), '', 'bogus lifeMode rejected');
  q.data.settings = [{ key: 'prefs', value: { colorTheme: 'pink' } }];
  assert.notEqual(X.validateBackupData(q), '', 'bogus colorTheme rejected');
  q.data.settings = [{ key: 'prefs', value: { modeData: [] } }];
  assert.notEqual(X.validateBackupData(q), '', 'modeData type rejected');
});
t('v2.37 shim: unknown preservation guards', () => {
  const raw = JSON.parse('{"zakatRate":2.5,"__proto__":{"polluted":1},' +
    '"constructor":{"x":1},"prototype":{"x":1},"apiToken":"sekret",' +
    '"_runtime":1,"futureOk":{"keep":1,"__proto__":{"polluted":2},"token":"s"},' +
    '"futureHuge":"' + 'x'.repeat(300000) + '"}');
  const v = X.cleanSettingsRows([{ key: 'prefs', value: raw }])[0].value;
  assert.ok(!Object.prototype.hasOwnProperty.call(v, '__proto__'));
  assert.ok(!('constructor' in v) || typeof v.constructor === 'function');
  assert.equal({}.polluted, undefined);
  assert.equal(v.apiToken, undefined);
  assert.equal(v._runtime, undefined);
  assert.equal(v.futureOk.keep, 1);
  assert.equal(v.futureOk.token, undefined);
  assert.equal(v.futureHuge, undefined); /* فوق سقف الحجم */
  const rows = X.cleanSettingsRows([
    { key: 'lock', value: { hash: 'y' } },
    { key: 'syncToken', value: 'sekret' },
    { key: 'futureRow', value: 'قيمة' }]);
  assert.deepEqual([...rows.map(r => r.key)], ['futureRow']);
  /* المجهول ما يزوّرش قيمة معروفة منقّاة */
  const merged = X.mergeUnknownPrefs(
    { lifeMode: 'home', shoppingItems: [{ id: 'a', price: 0 }] },
    { lifeMode: 'needs', shoppingItems: [{ id: 'a', price: 999, future: 1 }] });
  assert.equal(merged.lifeMode, 'home');
  assert.equal(merged.shoppingItems[0].price, 0);
  assert.equal(merged.shoppingItems[0].future, 1);
  /* منظّفات العناصر نفسها تحفظ المجهول */
  assert.equal(X.cleanShoppingItems(prefs236().shoppingItems)[0].futureShopField.a, 1);
  assert.equal(X.cleanMeds(prefs236().meds)[0].futureMedField, 'z');
  assert.equal(X.guardedUnknownCopy('x'.repeat(300000), { left: 1048576 }),
    X.UNKNOWN_DROP);
});

console.log(`\n${passed} tests passed`);

