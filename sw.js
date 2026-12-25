/* دفتر — service worker (v2.33.0)
   - التثبيت: بيخزّن الأساسيات، ولو حاجة فشلت بيطبع الخطأ في الكونسول
     وبيكمّل تفعيل عادي (مش بيبلع الخطأ في صمت، ومش بيوقف التطبيق).
   - التنقّل والصفحة الرئيسية: الشبكة الأول عشان التحديث يبان على طول،
     والكاش بديل لو مفيش نت.
   - باقي الملفات (أيقونات، manifest): الكاش الأول.
   - ما بيخزّنش غير الردود السليمة (r.ok) بس. */
const CACHE = 'life-os-v2.33.0';
const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon.svg',
  './icons/logo.webp',
  './icons/logo-dark.png'
];

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    // كل ملف لوحده: فشل ملف واحد ما يبوّظش الباقي، بس الفشل بيبان في الكونسول
    const results = await Promise.allSettled(ASSETS.map(url => cache.add(url)));
    results.forEach((r, i) => {
      if (r.status === 'rejected') {
        console.error('[daftar-sw] precache failed:', ASSETS[i], r.reason);
      }
    });
    const failed = results.filter(r => r.status === 'rejected').length;
    if (failed) {
      console.error(`[daftar-sw] ${failed}/${ASSETS.length} assets failed to precache; ` +
        'the app will still activate and fall back to the network/cache at runtime.');
    }
  })().catch(err => {
    // ما نرميش الخطأ: التفعيل يكمّل، والتطبيق يشتغل من الشبكة لحد ما الكاش يتصلّح
    console.error('[daftar-sw] install failed, activating anyway:', err);
  }));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// التطبيق بيبعت الرسالة دي لما المستخدم يوافق على التحديث
self.addEventListener('message', e => {
  if (e.data && e.data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  if (req.headers.has('range')) return; // طلبات جزئية: سيبها للمتصفح
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  const isNavigation = req.mode === 'navigate' ||
    url.pathname.endsWith('/') || url.pathname.endsWith('/index.html');

  if (isNavigation) {
    // الشبكة الأول للصفحة الرئيسية، والكاش بديل أوفلاين
    e.respondWith((async () => {
      try {
        const res = await fetch(req);
        if (res.ok) {
          const copy = res.clone();
          caches.open(CACHE)
            .then(c => c.put('./index.html', copy))
            .catch(err => console.error('[daftar-sw] cache put failed:', err));
        }
        return res;
      } catch (err) {
        const cached = (await caches.match(req, { ignoreSearch: true })) ||
          (await caches.match('./index.html')) ||
          (await caches.match('./'));
        if (cached) return cached;
        console.error('[daftar-sw] offline and nothing cached for navigation:', err);
        return new Response(
          '<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">' +
          '<title>دفتر</title><body style="font-family:sans-serif;background:#0b0a08;' +
          'color:#f6f1e7;text-align:center;padding:3rem 1rem">' +
          '<h1>دفتر</h1><p>مفيش نت، والنسخة المحفوظة لسه ما اتخزّنتش. ' +
          'وصّل نت مرة واحدة وافتح التطبيق، وبعدها هيشتغل أوفلاين.</p></body></html>',
          { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } }
        );
      }
    })());
    return;
  }

  // الكاش الأول لباقي الملفات، وتخزين الردود السليمة بس
  e.respondWith((async () => {
    const cached = await caches.match(req);
    if (cached) return cached;
    try {
      const res = await fetch(req);
      if (res.ok) {
        const copy = res.clone();
        caches.open(CACHE)
          .then(c => c.put(req, copy))
          .catch(err => console.error('[daftar-sw] cache put failed:', err));
      }
      return res;
    } catch (err) {
      console.error('[daftar-sw] fetch failed and not cached:', req.url, err);
      return new Response('', { status: 504, statusText: 'Offline' });
    }
  })());
});

/* نقر الإشعار: ركّز على نافذة دفتر المفتوحة وروّح لتاب النهاردة،
   أو افتح التطبيق لو مش مفتوح */
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const tab = (e.notification.data && e.notification.data.tab) || 'today';
  const hash = { today: 'today', agenda: 'agenda', money: 'money',
    tasks: 'tasks', clients: 'clients', growth: 'goals', backup: 'settings' }[tab] || 'today';
  e.waitUntil((async () => {
    const wins = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    for (const win of wins) {
      if ('focus' in win) {
        try { await win.navigate('./#' + hash); } catch (err) { /* نفس الأصل غالبًا */ }
        return win.focus();
      }
    }
    if (self.clients.openWindow) return self.clients.openWindow('./#' + hash);
  })());
});
