// Scholar's Study — Service Worker
// 策略：
// - 网页、程序、文字（html/js/json）：网络优先，网太慢（3 秒没回应）或断网就先用存好的。
// - 图片和 three.min.js：先用存好的，马上显示，同时在后台取新的，下次打开就是新的。
// - 房间模型和贴图（网址带 ?v=）：存过就不再下载；换了就改 room3d_config.js 里的 ver。
// 新增页面后，把文件名加进 PRECACHE_URLS，并把 CACHE_VERSION 的数字加一。

const CACHE_PREFIX = 'scholars-study-';
const CACHE_VERSION = CACHE_PREFIX + 'v9';
const PRECACHE_URLS = [
  './',
  'index.html',
  'cosmos.html',
  'life.html',
  'history.html',
  'manifest.json',
  'three.min.js',
  'walk3d.js',
  'weather.js',
  'us.json',
  'es.json',
  'pt.json',
  'ir.json',
  'glossary.json',
  'detail_board_civilization.png',
  'detail_board_cosmos.png',
  'detail_board_earth.png',
  'detail_board_elements.png',
  'detail_board_human.png',
  'detail_board_life.png',
  'detail_board_planet.png',
  'detail_board_planet_detail.png',
  'detail_board_stars.png',
  'detail_board_world_map.png',
  'detail_bottles.png',
  'detail_cave_painting.png',
  'detail_celestial.png',
  'detail_copper_coin.png',
  'detail_country_iran.png',
  'detail_country_portugal.png',
  'detail_country_spain.png',
  'detail_country_us.png',
  'detail_crown.png',
  'detail_diorama_agriculture.png',
  'detail_diorama_cambrian.png',
  'detail_diorama_dinosaur.png',
  'detail_diorama_oxygen.png',
  'detail_flag.png',
  'detail_flying_machine.png',
  'detail_gold_coin.png',
  'detail_knife_coin.png',
  'detail_microscope.png',
  'detail_mona_lisa.png',
  'detail_paper_money.png',
  'detail_philosophy.png',
  'detail_psychology.png',
  'detail_shell.png',
  'detail_sociology.png',
  'detail_telescope.png',
  'detail_thinker.png',
  'detail_warfare.png',
  'icon-192.png',
  'icon-512.png',
  'room3d.js',
  'room3d_config.js',
  'images/map_1000ce.png',
  'images/map_1400ce.png',
  'images/map_1800ce.png',
  'images/map_200ce.png',
  'images/map_3000bce.png',
  'images/map_500bce.png',
  'images/map_modern.png',
  'images/map_prehistoric.png'
];

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_VERSION).then((cache) => {
      // Cache each individually so one missing file doesn't fail the whole install
      return Promise.all(
        PRECACHE_URLS.map((url) =>
          cache.add(url).catch((err) => console.log('[SW] Skip caching', url, err))
        )
      );
    })
  );
});

self.addEventListener('activate', (event) => {
  // 同一域名下的其他 app 共用缓存空间，所以只清理研究室自己的旧缓存
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((k) => k.startsWith(CACHE_PREFIX) && k !== CACHE_VERSION)
          .map((k) => caches.delete(k))
      )
    )
  );
  event.waitUntil(removeLegacyEntries());
  self.clients.claim();
});

// 旧版缓存叫 chronicle-v1，别的 app 也可能在用这个名字，所以只删属于研究室网址的条目
async function removeLegacyEntries() {
  if (!(await caches.has('chronicle-v1'))) return;
  const old = await caches.open('chronicle-v1');
  const mine = (await old.keys()).filter((r) => r.url.startsWith(self.registration.scope));
  await Promise.all(mine.map((r) => old.delete(r)));
}

const put = async (req, res) => {
  if (res.status !== 200) return;
  const cache = await caches.open(CACHE_VERSION), copy = res.clone();
  if (new URL(req.url).search.startsWith('?v=')) await cache.delete(req, { ignoreSearch: true });   // 同一个文件只留最新一版
  await cache.put(req, copy);
};
const stored = (req) => caches.match(req, { cacheName: CACHE_VERSION });

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET' || req.headers.has('range')) return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // 外部请求（字体等）照常
  const net = () => fetch(req).then((res) => { event.waitUntil(put(req, res.clone()).catch(() => {})); return res; });

  if (url.pathname.includes('/room/') && url.search.startsWith('?v=')) {
    event.respondWith(stored(req).then((hit) => hit || net()));
    return;
  }
  if (/\.(png|jpe?g|webp|svg)$/.test(url.pathname) || url.pathname.endsWith('/three.min.js')) {
    event.respondWith(stored(req).then((hit) => {
      if (!hit) return net();
      event.waitUntil(net().catch(() => {}));
      return hit;
    }));
    return;
  }
  event.respondWith((async () => {
    const fresh = net();
    fresh.catch(() => {});
    try {
      const slow = new Promise((ok) => setTimeout(ok, 3000, null));
      const first = await Promise.race([fresh, slow]);
      return first || (await stored(req)) || (await fresh);
    } catch (e) {
      const hit = await stored(req);
      if (hit) return hit;
      if (req.mode === 'navigate') { const home = await stored(new Request('index.html')); if (home) return home; }
      return new Response('', { status: 504, statusText: 'Offline' });
    }
  })());
});
