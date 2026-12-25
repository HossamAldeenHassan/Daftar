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
