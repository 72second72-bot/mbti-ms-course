// ===== MBTI 석사과정 홈 화면 앱(PWA) 서비스 워커 (2026-12-31 운영자 'MBTI PWA 만들기') =====
// 하는 일: 한 번 본 화면·그림·글꼴을 휴대폰에 저장해 두고, 인터넷이 끊기면 저장해 둔 것을 보여 줌(없으면 offline.html)
// 원칙: 페이지·JS·CSS·데이터는 '인터넷 먼저'(늘 최신, 끊겼을 때만 저장본) → 사이트를 고치면 앱도 바로 바뀜
//       캐릭터·아이콘 그림·글꼴은 '저장본 먼저 + 뒤에서 새로 받기'(빠름)
// 손대지 않는 것: 통계(Supabase)·관리자(manage.html)·api·blogkit, GET이 아닌 요청
// 이 파일을 고치면 V를 올리기(예전 저장본을 지움)
const V = "mbti-v2";
const CORE = ["/", "/offline.html", "/css/style.css", "/js/common.js", "/js/stats.js", "/js/stamp.js", "/js/outlink.js", "/js/pwa.js", "/js/pwa_ui.js",
  "/manifest.webmanifest", "/icon-192.png", "/img/i/cap.svg"];
const SKIP = /^\/(manage\.html|api\/|blogkit\/|sw\.js)/;
const MAX = 160;   // 저장해 둘 파일 수 (넘으면 오래된 것부터 지움)

self.addEventListener("install", e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k))))
    .then(() => self.registration.navigationPreload && self.registration.navigationPreload.enable()).catch(() => {})
    .then(() => self.clients.claim()));
});

async function trim(c) {
  const ks = await c.keys();
  for (let i = 0; i < ks.length - MAX; i++) { if (!CORE.includes(new URL(ks[i].url).pathname)) await c.delete(ks[i]); }
}
async function netFirst(req, nav, pre) {
  const c = await caches.open(V);
  try {
    const res = (pre && await pre.catch(() => null)) || await fetch(req);
    if (res.ok && res.type === "basic") c.put(req, res.clone()).then(() => trim(c)).catch(() => {});
    return res;
  } catch (err) {
    const hit = await c.match(req, {ignoreSearch: nav});
    if (hit) return hit;
    if (nav) return (await c.match("/offline.html")) || Response.error();
    return Response.error();
  }
}
async function staleWhile(req) {
  const c = await caches.open(V), hit = await c.match(req);
  const fresh = fetch(req).then(res => { if (res.ok || res.type === "opaque") c.put(req, res.clone()).catch(() => {}); return res; }).catch(() => null);
  return hit || (await fresh) || Response.error();
}

self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) {
    if (u.hostname === "cdn.jsdelivr.net") e.respondWith(staleWhile(r));   // Pretendard 글꼴(버전 고정 주소)
    return;
  }
  if (SKIP.test(u.pathname)) return;
  if (r.mode === "navigate") { e.respondWith(netFirst(r, true, e.preloadResponse)); return; }
  if (/^\/img\/(char|i)\//.test(u.pathname) || /^\/icon-|\.(woff2?|ttf)$/.test(u.pathname)) { e.respondWith(staleWhile(r)); return; }
  e.respondWith(netFirst(r, false));
});
