# Phase 00 — v2.26 Baseline Audit

**Status:** Initial static inspection only. No application source files changed.
**Baseline commit:** `026c3aea587b40f4272a191b7dc1de45ee51e195`
**Branch:** `main`

## 1. Repository and version baseline

- `package.json`: 2.26.0.
- `package-lock.json`: 2.26.0.
- `version.json`: 2.26.0, `apkReady: false`.
- `index.html`: `APP_VERSION = '2.26.0'`.
- `README.md` still advertises v2.11.0.
- An HTML comment near the document header still says v2.21.0.
- The version mismatch is currently documentation drift; the build's version consistency check passed for v2.26.0.

## 2. Existing automated checks

- Test files present: `tests/logic.test.mjs`, `tests/design.test.mjs`, `tests/worst-day.test.mjs`.
- `package.json` has no test script.
- `.github/workflows/build-apk.yml` does not invoke any of the three test files.
- The recorded workflow run for the baseline commit completed successfully, but its steps show a **debug APK build**, not a test-suite run.
- Therefore, test-suite pass/fail is **not yet verified**. Do not treat the successful APK build as proof that application logic tests pass.

## 3. Initial mode inventory

The current `LIFE_MODES` registry contains 10 modes:

1. home — البيت
2. needs — الطلبات
3. personal — الشخصي
4. out — الخروجات
5. work — الشغل والبيع
6. employee — الموظف
7. study — الطالب
8. teach — المعلم
9. kids — ركن الأطفال
10. occ — المناسبات

A separate `MODULE_DEFS` registry contains seven optional modules: agenda, clients, growth, commissions, catalog, reservoir, and tax. These are a second configuration layer, not the same thing as the 10 life modes.

## 4. Initial structural observations — not yet confirmed defects

- Mode switching is centralized in `setLifeMode`: it updates `settings.lifeMode`, merges the selected mode's module flags, resets the mode sub-tab, optionally updates `lifeSub`, saves preferences, and routes to the mode's tab.
- The mobile dock is generated from the selected mode's `dock` configuration.
- The large `legacyTodayTools` section remains inside the Today page and is hidden only for kids mode at its outer wrapper. This is a high-priority area to inspect for content that may appear in modes where it does not belong. Its presence alone does not prove the reported visual mixing.
- The current mode registry, optional-module registry, Today page, and legacy tool groups need to be mapped together before any restructuring.

## 5. Next audit tasks

1. Execute all three existing test files against this exact baseline; record each result and any failure.
2. Map every mode to its visible cards, sub-tabs, dock actions, data collections, and navigation destinations.
3. Trace the legacy Today groups and determine which are intentionally shared versus mode-specific.
4. Audit mode switching, reload persistence, and back/hash navigation.
5. Only after the map is complete, begin a separate defect list. No mode redesign or feature additions during this audit.

## 6. Scope and evidence discipline

This document records static facts and the one observed build run. It does not certify real-device behavior, microphone operation, backup/restore, financial correctness, or end-to-end purchase deductions. Those require dedicated tests later.


## 7. Mode-to-view mapping — first pass

The mode-specific view blocks are embedded in the Today page, with visibility conditions on `settings.lifeMode`. First-pass registry-to-view mapping:

| Mode key | Mode label | Main data/view areas found |
|---|---|---|
| `home` | البيت | Shared shopping list, home envelopes, medications, repairs, emergency shortcut, home events |
| `needs` | الطلبات | Shared shopping items sorted by priority; add item, price, shop and photo |
| `personal` | الشخصي | Steps, meals, books, series, daily notes |
| `out` | الخروجات | Monthly outing budget/summary, outing records, outing gear |
| `work` | الشغل والبيع | Orders, clients/projects, work account and collected profit summary |
| `employee` | الموظف | Work-hours log and payday countdown |
| `study` | الطالب | Lessons, homework/requirements, due dates, focus time |
| `teach` | المعلم | Lesson preparation, student association, correction counts |
| `kids` | ركن الأطفال | Child-specific view and child savings/games |
| `occ` | المناسبات | Occasions, book-fair preparation, occasion-linked shopping |

This is a source-code inventory, not a statement that each workflow has passed functional tests.

## 8. High-priority structural lead: shared Today content

The outer `legacyTodayTools` details wrapper is hidden only when `settings.lifeMode === 'kids'`. Therefore, its contents are eligible to render in the other nine modes unless a nested condition hides them. The wrapper includes a large legacy set of controls, while mode-specific blocks also exist in the same Today page.

This is a plausible source of the user's reported cross-mode mixing, but the static inspection does not yet prove which individual controls are visible simultaneously. The next pass must inspect nested conditions and capture a complete mode visibility matrix before changing any wrapper or moving content.

## 9. Shared data and cross-mode relationships to verify

- The home and needs modes explicitly describe the same shopping list; they are related views, not independent shopping stores.
- Home and outing summaries both read shared household envelope/budget data.
- The work mode links into the shared work, clients, and money tabs.
- Student, teacher, and employee records are stored under `settings.modeData` subtrees.
- Occasion shopping items are linked through `occasionId` and share the shopping-items collection.

These relationships must be preserved during any later mode separation. Do not split or duplicate the underlying data merely to make the screens look independent.


## 10. Verified canonical-mode / legacy-condition mismatch

The mode registry canonicalizes older keys through `LIFE_MODE_ALIASES` (around lines 12016–12024):
- `shopping → needs`
- `outings → out`
- `seller/freelancer → work`
- `student → study`
- `teacher → teach`
- `child → kids`
- `all → home`

However, multiple UI visibility conditions still compare `settings.lifeMode` directly against the old alias values. Examples found in the same baseline:
- Around line 2683: `['home','shopping']` instead of including canonical `needs`.
- Around line 2697: compares to `outings` instead of canonical `out`.
- Around line 2711: compares to `child` instead of canonical `kids`.
- Around line 2725: compares to `seller/freelancer` instead of canonical `work`.
- Around line 2739: compares to `student/teacher/all` instead of canonical `study/teach/home`.
- Around line 2874: the shopping-dump action checks old keys `shopping/all/outings`.
- Around line 2887 and 2902: child/student exclusions use old keys.
- Around line 3602: the all-modes tab checks `all`, although `all` is normalized to `home`.
- Around lines 3714 and 3764: life-space visibility checks `outings/child` instead of `out/kids`.

Because `setLifeMode` stores the canonical key and `normalizeSettings` canonicalizes persisted values, these direct comparisons are inconsistent with the active mode keys. This is a **confirmed source-level defect pattern**. The exact user-visible impact of each condition still needs browser/device verification.

## 11. Confirmed source of cross-mode shared content

The Today page contains two layers:
1. Ten mutually-exclusive mode-specific content blocks, each gated by its canonical mode key.
2. A large `legacyTodayTools` section immediately after those blocks, whose only outer visibility condition is `settings.lifeMode !== 'kids'`.

The legacy section includes shared/general content such as the day planner, water tracker, sleep tracker, supplements, brain dump, money summary, quick entry, focus timer, zakat, tasks, events, habits, daily notes, and inbox. Many of these controls have data-driven conditions, but they are not generally restricted to a specific life mode.

This means the same Today screen intentionally combines the selected mode's dedicated block with a large shared legacy dashboard in nine modes. This is a stronger explanation for the reported feeling of mixed modes than the initial inventory alone. It is not yet a reason to delete or move the section: we must first classify each item as global, mode-specific, or optional.

## 12. Purchase / financial path identified for later testing

The home shopping flow has a dedicated purchase confirmation path:
- Tapping an unfinished shopping item opens a purchase prompt.
- `confirmBuyPrompt(saveExpense = true)` marks it done and, when a positive price is entered and expense saving is enabled, writes a paid `expense` entry to the first account, categorized as `أكل وبيت`, then reloads data.
- The emergency-expense path similarly writes a paid expense entry.

This is source evidence of the intended recording path, **not proof** that account balances, available cash, rollback behavior, or duplicate prevention are correct. These require end-to-end tests with a known opening balance, purchase, cancellation, and repeat-tap scenarios.

## 13. Voice capture — test boundary

The web path uses the browser SpeechRecognition API with Arabic-Egyptian locale. The code comments/text distinguish the APK keyboard microphone from browser speech recognition, while the voice sheet also contains a native-platform branch. We have not verified permissions, native bridge behavior, microphone input, transcription accuracy, save/recovery, or Android keyboard behavior on a physical device.

## 14. Repository state rechecked

- GitHub reports `main` as the default branch.
- Comparing `main` with tag `v2.26.0-debug` shows two commits ahead, with the only changed file being this audit document; application source remains at the v2.26 baseline.
- The branch `archive/main-v2.36-before-v2.26-reset` remains present. It is 13 commits ahead of `main` and 2 commits behind, preserving the separate v2.36 line.
- No application source code or user data was modified during this pass.

## 15. Execution status and next actions

The three Node test files have been inspected, but they have **not been executed** in this pass. The available execution environment could not reach GitHub to clone the repository, and the existing APK workflow does not run the tests. Do not report any test as passed or failed yet.

Next:
1. Set up a reproducible way to run `node tests/logic.test.mjs`, `node tests/design.test.mjs`, and `node tests/worst-day.test.mjs` on the exact baseline.
2. Build a complete mode visibility matrix, classifying each legacy Today item as global, mode-specific, or optional.
3. Inspect the navigation/hash/back behavior and voice routing.
4. Turn confirmed source mismatches into a small repair batch with tests before changing any UI structure.
