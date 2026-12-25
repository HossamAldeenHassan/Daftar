#!/usr/bin/env node
// بيجهّز فولدر www/ اللي Capacitor بيبني منه الـAPK:
// بينسخ ملفات الويب زي ما هي (index.html, sw.js, manifest.json, icons/).
// بيشتغل من أي مكان، وبيفشل بصوت عالي لو ملف ناقص.
import { cpSync, existsSync, mkdirSync, readdirSync, rmSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const www = join(root, 'www');
const FILES = ['index.html', 'landing.html', 'sw.js', 'manifest.json'];
const DIRS = ['icons'];

for (const name of [...FILES, ...DIRS]) {
  if (!existsSync(join(root, name))) {
    console.error(`prepare:www: missing ${name} in ${root} — cannot build www/`);
    process.exit(1);
  }
}

rmSync(www, { recursive: true, force: true });
mkdirSync(www, { recursive: true });

for (const name of FILES) cpSync(join(root, name), join(www, name));
for (const name of DIRS) cpSync(join(root, name), join(www, name), { recursive: true });

const list = (dir, prefix = '') =>
  readdirSync(dir).flatMap(entry => {
    const p = join(dir, entry);
    return statSync(p).isDirectory()
      ? list(p, `${prefix}${entry}/`)
      : [`${prefix}${entry} (${statSync(p).size} bytes)`];
  });

console.log('prepare:www: www/ ready with:');
for (const line of list(www)) console.log('  ' + line);
