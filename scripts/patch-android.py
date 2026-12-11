#!/usr/bin/env python3
"""بيظبط ملفات أندرويد اللي Capacitor بيولّدها في CI:

- versionCode / versionName من أرقام الـworkflow (run_number).
- صلاحيات الإشعارات المحلية في AndroidManifest.xml
  (POST_NOTIFICATIONS + SCHEDULE_EXACT_ALARM) — بتتضاف مرة واحدة
  بس، وإعادة التشغيل ما بتكررهاش.
- لو --signing: بيضيف signingConfigs.release بيقرأ من متغيرات بيئة
  (KEYSTORE_PATH, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD) —
  كلمات السر ما بتتكتبش في الملف أبدًا، وبيوصّلها بـbuildTypes.release.

أي anchor مش موجود = فشل بصوت عالي وexit 1، مش تخطّي في صمت.
الاستخدام:
  python3 scripts/patch-android.py --version-code 42 --version-name 2.2.0 [--signing]
"""
import argparse
import re
import sys
from pathlib import Path

SIGNING_BLOCK = """    signingConfigs {
        release {
            storeFile file(System.getenv("KEYSTORE_PATH"))
            storePassword System.getenv("KEYSTORE_PASSWORD")
            keyAlias System.getenv("KEY_ALIAS")
            keyPassword System.getenv("KEY_PASSWORD")
        }
    }
"""


def fail(msg):
    print(f"::error::patch-android: {msg}", file=sys.stderr)
    sys.exit(1)


def replace_once(text, pattern, repl, what):
    new, n = re.subn(pattern, repl, text, count=1)
    if n != 1:
        fail(f"anchor not found for {what} (pattern: {pattern!r}). "
             "The Capacitor android template may have changed — fix scripts/patch-android.py.")
    return new


NOTIFICATION_PERMISSIONS = [
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.SCHEDULE_EXACT_ALARM",
]


def patch_manifest(mpath):
    """يضمن صلاحيات الإشعارات المحلية في الـmanifest المولّد.

    idempotent: الصلاحية الموجودة ما بتتكررش. أي anchor مفقود
    (ملف مش موجود أو مفيش وسم <manifest) = فشل بصوت عالي.
    """
    if not mpath.is_file():
        fail(f"{mpath} does not exist — did `npx cap add android` run? "
             "Notification permissions cannot be added without it.")
    mtext = mpath.read_text(encoding="utf-8")
    missing = [perm for perm in NOTIFICATION_PERMISSIONS
               if f'android:name="{perm}"' not in mtext
               and f"android:name='{perm}'" not in mtext]
    if not missing:
        print(f"patch-android: {mpath} already has notification permissions")
        return
    # حط الصلاحيات بعد وسم فتح <manifest ...> على طول
    m = re.search(r"<manifest\b[^>]*>", mtext)
    if not m:
        fail(f"anchor not found for <manifest ...> in {mpath} — "
             "cannot insert notification permissions. "
             "The Capacitor android template may have changed — "
             "fix scripts/patch-android.py.")
    block = "".join(
        f'\n    <uses-permission android:name="{perm}" />'
        for perm in missing)
    mtext = mtext[:m.end()] + block + mtext[m.end():]
    mpath.write_text(mtext, encoding="utf-8")
    print(f"patch-android: {mpath} patched "
          f"(added {', '.join(missing)})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version-code", required=True, type=int)
    ap.add_argument("--version-name", required=True)
    ap.add_argument("--signing", action="store_true",
                    help="inject release signing config (env vars read at Gradle time)")
    ap.add_argument("--gradle", default="android/app/build.gradle")
    ap.add_argument("--manifest",
                    default="android/app/src/main/AndroidManifest.xml")
    args = ap.parse_args()

    path = Path(args.gradle)
    if not path.is_file():
        fail(f"{path} does not exist — did `npx cap add android` run?")
    text = path.read_text(encoding="utf-8")
    original = text

    # --- الإصدار: versionCode 1 / versionCode = 1 / versionName "1.0" / '1.0' ---
    text = replace_once(
        text, r"(?m)^(\s*versionCode\s*=?\s*)\d+",
        rf"\g<1>{args.version_code}", "versionCode")
    text = replace_once(
        text, r"""(?m)^(\s*versionName\s*=?\s*)("[^"]*"|'[^']*')""",
        rf'\g<1>"{args.version_name}"', "versionName")

    if args.signing:
        if "signingConfigs" in text:
            fail("signingConfigs already present in build.gradle — refusing to patch twice.")
        # حط بلوك التوقيع قبل buildTypes على طول (جوه android { })
        m = re.search(r"(?m)^(\s*)buildTypes\s*\{", text)
        if not m:
            fail("anchor not found for buildTypes { — cannot insert signingConfigs. "
                 "The Capacitor android template may have changed — fix scripts/patch-android.py.")
        text = text[:m.start()] + SIGNING_BLOCK + text[m.start():]
        # وصّل التوقيع بنوع البناء release
        text = replace_once(
            text, r"(buildTypes\s*\{\s*release\s*\{)",
            r"\1\n            signingConfig signingConfigs.release",
            "buildTypes.release")

    if text == original:
        fail("patch produced no changes — something is wrong.")

    path.write_text(text, encoding="utf-8")
    patch_manifest(Path(args.manifest))
    print(f"patch-android: {path} patched "
          f"(versionCode={args.version_code}, versionName={args.version_name}, "
          f"signing={'release' if args.signing else 'none/debug'})")


if __name__ == "__main__":
    main()
