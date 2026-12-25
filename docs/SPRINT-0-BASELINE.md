# Daftar — Sprint 0: Project Baseline

Status: IN PROGRESS  
Baseline target: v2.36.0  
Working branch: project/sprint-0-baseline  
Default branch: main

## Approved product decisions

- Goal: commercial product, with possible future SaaS evolution.
- Platforms: Android and PWA.
- Implementation: AI-assisted development with user review and acceptance.
- Current operating model: local-first; no accounts, backend, or cloud sync in this sprint.
- Strategy: preserve existing behavior and user data; no rewrite.

## Verified repository snapshot

- Repository: HossamAldeenHassan/Daftar
- Default branch: main
- Baseline commit observed on 2026-12-25: 5684b5fa4c9239506f7cfa04f741b770dc52eb38
- Commit message: v2.36.0 prompt audit: pin/hide life spaces and dashboard customize toggles
- package.json version: 2.36.0
- version.json version: 2.36.0
- version.json apkReady: false
- README.md still announces v2.11.0 (documentation mismatch).
- SPEC.md describes a single-user local-first app using one index.html, Dexie/IndexedDB database life_os, schemaVersion 2, and 16 tables.
- SPEC.md documents current full-table loading into memory and identifies partial/indexed loading as a future optimization when measured performance requires it.
- manifest.json identifies an installable Arabic RTL PWA.
- sw.js uses cache life-os-v2.36.0, network-first navigation, and cache-first same-origin assets.
- README.md states voice input is web-only and not available in the APK; this must be checked against current native Android source before treating it as final.
- README.md states there is no account, server, or sync; PWA and APK data are separate and transferred via backup.

These are repository observations, not proof of behavior on a physical device.

## Sprint 0 checklist

### A. Protect the baseline
- [ ] Confirm the exact v2.36.0 release tag and its commit SHA.
- [ ] Confirm main has not moved since the baseline snapshot.
- [ ] Preserve an immutable source archive outside the working branch.
- [ ] Record the baseline commit and archive checksum.
- [ ] Keep all experiments off main.

### B. Reproducible build and tests
- [ ] Inspect package scripts and lockfiles.
- [ ] Identify all existing test files and exact commands.
- [ ] Run the existing automated tests from a clean checkout.
- [ ] Record Node/npm/JDK/Android SDK versions used.
- [ ] Inspect GitHub Actions workflows and recent runs for the baseline commit.
- [ ] Verify whether CI runs the test suite or only builds the app.
- [ ] Record reproducible PWA and Android build steps.

### C. Inventory platform targets
- [ ] Confirm the user's installed Android experience: PWA, APK, or both.
- [ ] Inspect Capacitor configuration and Android project structure.
- [ ] Inspect AndroidManifest permissions, application ID, and backup flags.
- [ ] Inspect PWA manifest, service worker registration, cache lifecycle, and update flow.
- [ ] Record platform-specific features and limitations.

### D. Functional inventory
- [ ] Create a screen/module inventory from the current source.
- [ ] Create a feature-by-feature test matrix with Pass / Fail / Not tested.
- [ ] Separate code-inspection findings from device-tested findings.
- [ ] Prioritize data safety, finance, backup/restore, reminders, voice, and widgets.

### E. Sprint 0 exit criteria
- [ ] Baseline commit and v2.36.0 tag are unambiguous.
- [ ] Original source archive and checksum are recorded.
- [ ] Clean build and existing test results are recorded.
- [ ] CI workflow behavior is understood.
- [ ] Android/PWA target configuration is documented.
- [ ] Functional inventory and initial defect register exist.
- [ ] No production code or user data has been changed as part of baseline discovery.

## Working rules

1. Do not commit to main during reform work.
2. Do not delete or rewrite existing features without explicit approval.
3. Do not run destructive migrations or restore tests against real user data.
4. Every bug report must include reproduction steps, expected result, actual result, platform, and evidence.
5. Every code change must have a test or a documented reason why it cannot be automated.
6. A successful build is not proof of functional correctness.
7. No cloud/backend/account implementation in Sprint 0.
