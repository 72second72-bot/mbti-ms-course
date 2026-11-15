// ===== 도장 = 마스킹 테이프 (2026-11-15 운영자: 동그라미 도장·사각 직인·라벨 스티커·빨간 펜 모두 별로 → '테이프로 가되 똑같지 않게, 세로 간격은 줄이는 쪽으로') =====
// 결과 표시(심사 통과·찰떡 인증·학위 수여…)와 정보 꼬리표(무료 응시…) 모두 상자 테두리에 걸쳐 붙인 마스킹 테이프. 테두리에 걸치니 세로 공간을 더 쓰지 않음.
// 똑같아 보이지 않게: 씨앗 글자(테이프 글 + 붙은 상자 글)마다 색·끝 모양(톱니/한쪽 찢김/비스듬히 자름/물결)·무늬(민무늬/사선/물방울/모눈)·기울기·붙는 자리(왼쪽/가운데/오른쪽)·조금 밀림이 달라짐.
// 같은 결과는 다시 열어도 같은 모양. 화면: .stamp → 테이프 (common.js watchStamps) · 저장 이미지(캔버스): drawTape · 인스타 그림(PIL): tools/build_daily.py tape()
const FONT = '"Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif';
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));

// <br>·줄바꿈 기준 줄 나누기 / 한 줄로 잇기
const lines = t => String(t).split(/<br\s*\/?>|\n/i).map(s => s.replace(/<[^>]+>/g, "").trim()).filter(Boolean);
export const stampText = t => lines(t).join(" ");

function rng(str) {
  let h = 1779033703 ^ str.length;
  for (const c of str) { h = Math.imul(h ^ c.charCodeAt(0), 3432918353); h = h << 13 | h >>> 19; }
  return () => { h = Math.imul(h ^ h >>> 16, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
}
// 형광펜 6색 (사이트와 같음)
export const TAPE = {y: "#FFE45A", p: "#FFB8CC", m: "#A6E8CC", b: "#AFD6FF", v: "#D3C2FF", o: "#FFCB94"};
const ENDS = ["zig", "tear", "cut", "wave"], PATS = ["none", "none", "stripe", "dot", "grid"];
// 테이프 생김새 (씨앗마다 다름). c = 색 이름(y·p·m·b·v·o)이나 #색, 없으면 씨앗으로
export function tapeLook(seed, c) {
  const R = rng(String(seed)), pick = a => a[Math.floor(R() * a.length)], keys = Object.keys(TAPE);
  const col = TAPE[c] || (c && c[0] === "#" ? c : TAPE[pick(keys)]);
  const sgn = R() < .5 ? -1 : 1;
  return {col, end: pick(ENDS), pat: pick(PATS), rot: sgn * (2 + R() * 5), side: pick(["l", "c", "r", "r"]), dx: Math.round((R() - .5) * 24)};
}
export const tapeHTML = (text, L) => `<span class="tp e-${L.end} p-${L.pat}" style="--tc:${L.col}">${esc(stampText(text))}</span>`;

export function upgradeStamps(root = document) {
  root.querySelectorAll(".stamp").forEach(el => {
    if (el.querySelector(".tp")) { el.classList.add("sv"); return; }
    const t = el.innerHTML; if (!t.trim()) return;
    const seed = stampText(t) + "|" + (el.parentElement?.textContent || "").replace(el.textContent, "").trim().slice(0, 40);
    const L = tapeLook(seed, el.dataset.c);
    el.setAttribute("aria-label", stampText(t)); el.setAttribute("role", "img");
    el.classList.add("sv", "tape"); el.classList.remove("s-l", "s-c", "s-r"); el.classList.add("s-" + (el.dataset.side || L.side));
    el.style.setProperty("--tr", L.rot.toFixed(1) + "deg"); el.style.setProperty("--tx", L.dx + "px");
    el.innerHTML = tapeHTML(t, L);
  });
}
export function watchStamps() {
  upgradeStamps();
  new MutationObserver(ms => {
    if (ms.some(m => [...m.addedNodes].some(n => n.nodeType === 1 && (n.matches?.(".stamp") || n.querySelector?.(".stamp"))) || (m.target.classList?.contains("stamp") && !m.target.querySelector(".tp")))) upgradeStamps();
  }).observe(document.body, {childList: true, subtree: true});
}

// ---------- 캔버스 (저장 이미지) ----------
// 가운데 (cx,cy), 글자 크기 size. seed로 끝 모양·무늬·기울기가 정해지고 rot(라디안)·color·end·pat로 직접 줄 수도 있음. 돌려준 값 = {w,h}
export function drawTape(x, cx, cy, text, {size = 34, seed = "", rot = null, color = null, end = null, pat = null, ink = "#191917"} = {}) {
  const t = stampText(text), L = tapeLook(seed + t, color);
  const E = end || L.end, P = pat || L.pat, r = rot ?? L.rot * Math.PI / 180;
  x.save(); x.font = `900 ${size}px ${FONT}`;
  const tw = x.measureText(t).width, w = Math.max(tw + size * 1.5, size * 3.4), h = size * 1.8, z = size * .22;
  x.translate(cx, cy); x.rotate(r);
  const Lx = -w / 2, Rx = w / 2, T = -h / 2, B = h / 2;
  const edge = (X, dir, kind) => {   // 한쪽 끝 (dir: 1=오른쪽, -1=왼쪽), 위→아래 순서로 점
    const pts = [];
    if (kind === "zig") for (let i = 0; i <= 6; i++) pts.push([X - dir * (i % 2 ? z : 0), T + h * i / 6]);
    else if (kind === "tear") for (let i = 0; i <= 9; i++) pts.push([X - dir * z * (.2 + .8 * Math.abs(Math.sin(i * 2.3 + X))), T + h * i / 9]);
    else if (kind === "cut") pts.push([X, T], [X - dir * z * 1.6, B]);
    else for (let i = 0; i <= 12; i++) pts.push([X - dir * z * .55 * (1 + Math.sin(i / 12 * Math.PI * 2)), T + h * i / 12]);
    return pts;
  };
  const right = edge(Rx, 1, E), left = edge(Lx, -1, E === "tear" ? "cut" : E).reverse();   // 찢김은 한쪽만
  x.beginPath(); x.moveTo(left[left.length - 1][0], T);
  right.forEach(([a, b]) => x.lineTo(a, b)); left.forEach(([a, b]) => x.lineTo(a, b)); x.closePath();
  x.shadowColor = "rgba(0,0,0,.14)"; x.shadowBlur = size * .16; x.shadowOffsetY = size * .05;
  x.globalAlpha = .9; x.fillStyle = L.col; x.fill(); x.shadowColor = "transparent";
  if (P !== "none") {   // 무늬 (흰색 반투명)
    x.save(); x.clip(); x.globalAlpha = .38; x.fillStyle = "#fff"; x.strokeStyle = "#fff";
    if (P === "stripe") { x.lineWidth = size * .16; for (let k = -w; k < w; k += size * .5) { x.beginPath(); x.moveTo(k, B); x.lineTo(k + h, T); x.stroke(); } }
    else if (P === "dot") { let row = 0; for (let yy = T + size * .3; yy < B; yy += size * .5, row++) for (let xx = Lx + (row % 2 ? size * .25 : 0); xx < Rx; xx += size * .5) { x.beginPath(); x.arc(xx, yy, size * .07, 0, 7); x.fill(); } }
    else { x.lineWidth = size * .04; for (let k = Lx; k < Rx; k += size * .38) { x.beginPath(); x.moveTo(k, T); x.lineTo(k, B); x.stroke(); } for (let k = T; k < B; k += size * .38) { x.beginPath(); x.moveTo(Lx, k); x.lineTo(Rx, k); x.stroke(); } }
    x.restore();
  }
  x.globalAlpha = 1; x.fillStyle = ink; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(t, 0, size * .06);
  x.restore();
  return {w, h};
}
