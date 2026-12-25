# Daftar — Navigation Investigation (Static Audit)

Date: 2026-12-25
Scope: compare v2.26.0-debug, the preserved v2.33.0 Antigravity merge branch, the v2.34.0 rescue, and the current v2.36.0 source.

## References
- v2.26.0-debug tag: `026c3aea587b40f4272a191b7dc1de45ee51e195`
- v2.33.0 preserved branch: `rescue/daftar-2.33-antigravity-review`
- v2.34.0 rescue commit: `ed7de2bcf5ed910239edda10385239f5143a509d`
- v2.35.0 commit: `8a379f47df5e914e93d95cec29ba98fff36dda31`
- v2.36.0 commit: `6a85f3cf0fcb06d22133367d475d2962c3894e15`
- v2.36.0 current audited commit: `5684b5fa4c9239506f7cfa04f741b770dc52eb38`

## Verified history
1. The v2.33.0 merge commit explicitly states that the v2.32 source package was merged over the v2.26.0 main code.
2. The v2.34.0 rescue commit explicitly states that the v2.33 merge was reverted and the v2.26.0 code restored; the v2.33 source was preserved on a separate rescue branch.
3. v2.35.0 and v2.36.0 were then added on top of the restored v2.26 code. The v2.36.0 commit adds the in-app back-stack behavior.

## Structural comparison (static counts in index.html)
| Ref | x-data roots | go(tab) methods | Settings panels | Main tab nav | Duplicate literal HTML IDs |
|---|---:|---:|---:|---:|---|
| v2.26.0-debug | 1 | 1 | 1 | 1 | none detected |
| preserved v2.33 branch | 1 | 1 | 1 | 1 | no meaningful duplicate detected (regex matched a template expression only) |
| v2.36.0 | 1 | 1 | 1 | 1 | none detected |

This does **not** support the idea that the current v2.36.0 file contains two complete application roots or two separate top-level routers. It does not rule out smaller duplicated components or state/route bugs.

## Settings navigation found in v2.36.0
- The visible settings tab calls `go('backup')`.
- The gear and backup shortcut also call `go('backup')`.
- The router maps `backup` to hash `#settings`.
- The settings panel is rendered when `tab === 'backup'`.
- `tabFromHash()` maps both `#settings` and `#backup` to `backup`.

So the static route mapping itself is internally consistent.

## Specific redirect condition
The current `go(tab)` method intentionally redirects every non-`today` tab to `today` when `settings.lifeMode === 'kids'`. The same condition is applied when reading the URL hash and when restoring the back stack. The UI also hides the main tabs, gear, backup chip, and rail in kids mode. This is an intentional restriction in the code, not evidence of an accidental duplicate router.

If the user's active mode is `kids`, this condition can explain why an attempted settings navigation ends at the main/today screen. However, the settings entry points are also hidden in kids mode, so the exact interaction path must be confirmed before calling this the root cause.

## v2.36 navigation delta
The v2.36.0 commit adds:
- `_navStack`, `navSnapshot()`, `pushNav()`, `closeTopSheet()`, `initBackStack()`
- a `popstate` listener and calls to `pushNav()` in `go()` and mode-subtab navigation.

This is a meaningful navigation change and requires runtime testing on Android WebView. The static source review alone cannot establish whether it causes the reported settings behavior.

## Test coverage gap
- `tests/design.test.mjs` checks that settings entry points exist, are hidden in kids mode, and that the kids-mode redirect guard exists.
- It does not behaviorally test that clicking Settings results in `tab === 'backup'`, nor does it exercise Android WebView history/hash behavior.
- The current Build APK workflow checks version consistency and builds the APK; it does not run the repository's Node test files.

## Boot-order risk to test (not confirmed as a defect)
`boot()` calls `initHash()` before loading persisted preferences from IndexedDB. The stored `lifeMode` is loaded and normalized afterward. This ordering deserves a targeted test for direct-link startup and kids-mode restrictions, but it is not yet proven to cause the reported redirect.

## Current conclusion
No code has been changed. Do not patch the settings button or revert the project to v2.26.0 yet. The next diagnostic step is to confirm the user's active life mode and reproduce the exact tap path, then add behavioral tests for:
1. `go('backup')` in normal modes;
2. `go('backup')` in kids mode;
3. direct startup at `#settings` with persisted normal/kids mode;
4. switching modes and navigating between tabs;
5. Android back button behavior with hash navigation.

Only after those tests identify the failing condition should a minimal fix be made on an isolated branch.
