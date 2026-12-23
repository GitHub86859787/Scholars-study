// Scholar's Study — Service Worker
// 策略：全部网络优先，联网时总是拿到最新内容；断网时使用缓存。
// 新增页面或图片后，把文件名加进 PRECACHE_URLS，并把 CACHE_VERSION 的数字加一。

const CACHE_PREFIX = 'scholars-study-';
const CACHE_VERSION = CACHE_PREFIX + 'v7';
const PRECACHE_URLS = [
  './',
  'index.html',
  'cosmos.html',
  'life.html',
  'history.html',
  'manifest.json',
  'three.min.js',
  'gallery3d.js',
  'us.json',
  'es.json',
  'pt.json',
  'ir.json',
  'glossary.json',
  'G_arch.png',
  'G_bg.png',
  'G_bottle_bottom.png',
  'G_bottle_middle.png',
  'G_bottle_top.png',
  'G_cave_painting.png',
  'G_copper_coin.png',
  'G_corner_cabinet.png',
  'G_crown.png',
  'G_diorama_agriculture.png',
  'G_diorama_cambrian.png',
  'G_diorama_dinosaur.png',
  'G_diorama_oxygen.png',
  'G_double_cabinet.png',
  'G_flag.png',
  'G_flying_machine.png',
  'G_gold_coin.png',
  'G_knife_coin.png',
  'G_left_lamp.png',
  'G_long_display.png',
  'G_microscope.png',
  'G_mona_lisa.png',
  'G_paper_money.png',
  'G_shell.png',
  'G_telescope.png',
  'G_test_tube_shelf.png',
  'G_thinker.png',
  'G_top_lights.png',
  'G_warfare.png',
  'G_work_table.png',
  'L_bg.png',
  'L_bookshelf.png',
  'L_celestial.png',
  'L_chair.png',
  'L_chandelier.png',
  'L_desk.png',
  'L_papers.png',
  'L_philosophy_book.png',
  'L_psychology_book.png',
  'L_sociology_book.png',
  'L_wall_civilization.png',
  'L_wall_cosmos.png',
  'L_wall_earth.png',
  'L_wall_elements.png',
  'L_wall_evolution.png',
  'L_wall_human.png',
  'L_world_map.png',
  'board_map_0.png',
  'board_wall_0.png',
  'board_wall_1.png',
  'board_wall_10.png',
  'board_wall_2.png',
  'board_wall_3.png',
  'board_wall_4.png',
  'board_wall_5.png',
  'board_wall_6.png',
  'board_wall_7.png',
  'board_wall_8.png',
  'board_wall_9.png',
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
  'variant_flag_0.png',
  'variant_flag_1.png',
  'room3d.js',
  'room3d_config.js',
  'room/G_arch.png',
  'room/G_bottle_bottom.png',
  'room/G_bottle_middle.png',
  'room/G_bottle_top.png',
  'room/G_cave_painting.png',
  'room/G_copper_coin.png',
  'room/G_corner_cabinet.png',
  'room/G_crown.png',
  'room/G_diorama_agriculture.png',
  'room/G_diorama_cambrian.png',
  'room/G_diorama_dinosaur.png',
  'room/G_diorama_oxygen.png',
  'room/G_double_cabinet.png',
  'room/G_flag.png',
  'room/G_flag_1.png',
  'room/G_flying_machine.png',
  'room/G_gold_coin.png',
  'room/G_knife_coin.png',
  'room/G_left_lamp.png',
  'room/G_long_display.png',
  'room/G_microscope.png',
  'room/G_mona_lisa.png',
  'room/G_paper_money.png',
  'room/G_shell.png',
  'room/G_telescope.png',
  'room/G_test_tube_shelf.png',
  'room/G_thinker.png',
  'room/G_top_lights.png',
  'room/G_warfare.png',
  'room/G_work_table.png',
  'room/L_celestial.png',
  'room/L_chair.png',
  'room/L_chandelier.png',
  'room/L_desk_body.png',
  'room/L_desk_books.png',
  'room/L_desk_chair.png',
  'room/L_desk_cup.png',
  'room/L_desk_drawer.png',
  'room/L_desk_lamp.png',
  'room/L_desk_rug.png',
  'room/L_desk_table.png',
  'room/L_papers.png',
  'room/L_philosophy_book.png',
  'room/L_psychology_book.png',
  'room/L_sociology_book.png',
  'room/L_wall_civilization.png',
  'room/L_wall_cosmos.png',
  'room/L_wall_earth.png',
  'room/L_wall_elements.png',
  'room/L_wall_evolution.png',
  'room/L_wall_human.png',
  'room/L_world_map.png',
  'room/gallery.bin',
  'room/gallery.json',
  'room/gallery_base.png',
  'room/gallery_ring.jpg',
  'room/gallery_ropes.png',
  'room/study.bin',
  'room/study.json',
  'room/study_base.png',
  'room/study_ring.jpg',
  'room/study_sky.png',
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

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // let external requests (fonts, etc.) pass through normally

  event.respondWith(
    fetch(req)
      .then((networkRes) => {
        // Got a fresh copy — update the cache for offline use later (never cache error pages)
        if (networkRes.status === 200) {
          const clone = networkRes.clone();
          event.waitUntil(caches.open(CACHE_VERSION).then((cache) => cache.put(req, clone)));
        }
        return networkRes;
      })
      .catch(() => {
        // Offline or request failed — serve from cache
        return caches.match(req, { cacheName: CACHE_VERSION }).then((cached) => {
          if (cached) return cached;
          // Last resort for navigations: serve the app shell
          if (req.mode === 'navigate') return caches.match('index.html', { cacheName: CACHE_VERSION });
          return new Response('', { status: 504, statusText: 'Offline' });
        });
      })
  );
});
