# CODEMAP (EXTRACTED only, generated locally)

## index.html (17622 lines)
- functions: s:4980, uid:5067, todayISO:5071, daysInMonth:5075, isoOf:5092, clampDay:5093, addDaysISO:5094, daysBetween:5101, isThousandsTail:5131, addMonthsKey:5171, planCommitments:5182, anchorDay:5197, commitmentSkippedMonths:5219, recs:5249, zakatBaseMinor:5258, settlementRemaining:5269, settlementStatus:5272, receivableOutstandingMinor:5290, appliedPaymentsMinor:5295, debtSummary:5305, nextTaskOccurrence:5374, firstTaskOccurrence:5409, isSnoozed:5437, nextMonthlyRenewal:5447, cancelledSavingsMinor:5460, subscriptionSummary:5466, renewalDay:5473, byRenewal:5487, fmtNum:5499, parseQuick:5521, nextWeekday:5541, diff:5542, addMonthsClamped:5546, debtOutAt:5736, debtOut:5754, jarOutI:5763, computeStreak:5980, target:6014, monthDiff:6024, monthTotals:6035, monthlyReport:6059, budgetSpentMinor:6072, budgetProgress:6083, gam3eyaInfo:6094, goldZakat:6124, zakatMinor:6140, buildStarterRows:6177, incomeSplit:6220, dealProfit:6237, homeSummary:6256, entries:6260, habits:6301, pounds:6332, heroNumber:6341, proTemplateKey:6433, planProTemplate:6440, hasKey:6452, hasName:6453, note:6458, catStyleFor:6596
- storage keys EXTRACTED: daftar-persist-warned, daftar-ping, daftar-theme

## scripts/prepare-www.mjs (36 lines)
- functions: list:27
- storage keys EXTRACTED: -

## sw.js (129 lines)
- functions: cached:74, tab:116
- storage keys EXTRACTED: -

## tests/logic.test.mjs (2101 lines)
- functions: t:71, ta:72, zak:153, inc:156, goodPayload:241, bad:270, tpl:415, bad:456, bad:663, bad:702, mk:763, bad:861, bad:1113, mk:1495, mk:1796
- storage keys EXTRACTED: -

## tests/worst-day.test.mjs (188 lines)
- functions: t:29, ta:30, amountMinor:121
- storage keys EXTRACTED: -

## v2.9.0 design layer (manual note)
- «خزنة الليل» override layer at the end of the `<style>` block in `index.html`: spacing tokens `--sp-page/--sp-block/--sp-card/--sp-list`, night tokens under `:root[data-theme="dark"]`, hero `.card.homestats`, floating `.mobilebar` capsule. Default theme is night; only an explicit stored `light` preference renders light. Guarded by `tests/design.test.mjs`.
