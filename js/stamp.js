// ===== 도장 (2026-11-13 운영자 '동그라미 도장이 도장 같지 않다' → B·C 섞기) =====
// 화면 속 도장 = B 사각 직인(양각: 붉은 테두리 + 붉은 글자), 저장 이미지(공유 카드) = C 고무 도장(두 줄 테두리 · 위 학교 이름 · 아래 날짜)
// 학위증은 원장 이름 위에 찍는 큰 사각 직인(B). 진짜 인주처럼 잉크가 군데군데 빠진 점 + 살짝 기울임. tools/stamp.py와 같은 모양
let N = 0;
const FONT = '"Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif';
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));

// 글자 줄 나누기: <br>·줄바꿈 기준, 한 줄이 3글자 이상이면 띄어쓰기(없으면 반)로 두 줄
export function stampLines(text) {
  let L = String(text).split(/<br\s*\/?>|\n/i).map(s => s.replace(/<[^>]+>/g, "").trim()).filter(Boolean);
  if (L.length === 1 && L[0].replace(/\s/g, "").length >= 3) {
    const t = L[0];
    L = t.includes(" ") ? [t.slice(0, t.indexOf(" ")), t.slice(t.indexOf(" ") + 1)] : [t.slice(0, Math.ceil(t.length / 2)), t.slice(Math.ceil(t.length / 2))];
  }
  return L.map(s => s.replace(/\s/g, ""));
}

const ink = (id, seed) => `<filter id="ink${id}" x="-8%" y="-8%" width="116%" height="116%">
<feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="${seed}" result="n"/>
<feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -11 7.6" result="h"/>
<feComposite in="SourceGraphic" in2="h" operator="in" result="s"/>
<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="${seed + 5}" result="b"/>
<feColorMatrix in="b" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .9 .5" result="bl"/>
<feComposite in="s" in2="bl" operator="in" result="s2"/>
<feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="${seed + 9}" result="w"/>
<feDisplacementMap in="s2" in2="w" scale="2.6" xChannelSelector="R" yChannelSelector="G"/></filter>`;

// B 사각 직인 (화면용 SVG, 색은 currentColor = CSS의 var(--stamp))
export function sealSVG(text, {rot, seed} = {}) {
  const id = ++N, L = stampLines(text), n = L.length, mx = Math.max(...L.map(s => s.length)), A = 16, S = 88;
  const rh = S / n, fs = Math.min(rh * .9, S / mx * .92);
  rot = rot ?? (N % 2 ? -6 : 5); seed = seed ?? (3 + N * 7 % 23);
  const txt = L.map((s, r) => [...s].map((ch, i) => `<text x="${(A + (i + .5) * S / s.length).toFixed(1)}" y="${(A + (r + .5) * rh + fs * .36).toFixed(1)}">${esc(ch)}</text>`).join("")).join("");
  return `<svg class="stamp-svg" viewBox="0 0 120 120" aria-hidden="true"><defs>${ink(id, seed)}</defs><g transform="rotate(${rot} 60 60)" filter="url(#ink${id})" fill="currentColor">
<rect x="9" y="9" width="102" height="102" rx="8" fill="none" stroke="currentColor" stroke-width="7"/>
<g font-family='${FONT}' font-weight="900" font-size="${fs.toFixed(1)}" text-anchor="middle">${txt}</g></g></svg>`;
}

// 페이지 안 .stamp(예전 동그라미 도장)를 사각 직인으로 바꿈 — 나중에 그려지는 결과 화면도 지켜봄
export function upgradeStamps(root = document) {
  root.querySelectorAll(".stamp").forEach(el => {
    if (el.querySelector("svg")) { el.classList.add("sv"); return; }
    const t = el.innerHTML; if (!t.trim()) return;
    el.setAttribute("aria-label", t.replace(/<br\s*\/?>/gi, " ").replace(/<[^>]+>/g, ""));
    el.classList.add("sv"); el.innerHTML = sealSVG(t);
  });
}
export function watchStamps() {
  upgradeStamps();
  new MutationObserver(ms => {
    if (ms.some(m => [...m.addedNodes].some(n => n.nodeType === 1 && (n.matches?.(".stamp") || n.querySelector?.(".stamp"))) || (m.target.classList?.contains("stamp") && !m.target.querySelector("svg")))) upgradeStamps();
  }).observe(document.body, {childList: true, subtree: true});
}

// ---------- 캔버스 (저장 이미지) ----------
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function texture(c, seed) {   // 인주가 덜 묻은 점·자국
  const g = c.getContext("2d"), R = rng(seed), W = c.width, H = c.height;
  g.globalCompositeOperation = "destination-out";
  for (let i = 0; i < W * H / 55; i++) { g.globalAlpha = .25 + R() * .75; g.beginPath(); g.arc(R() * W, R() * H, .5 + R() * R() * 2.4, 0, 7); g.fill(); }
  for (let i = 0; i < 5; i++) { const x = R() * W, y = R() * H, r = 18 + R() * 40, gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, "rgba(0,0,0,.42)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.globalAlpha = 1; g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
  g.globalCompositeOperation = "source-over"; g.globalAlpha = 1;
}
const today = () => { const d = new Date(); return `${d.getFullYear()}. ${d.getMonth() + 1}. ${d.getDate()}.`; };

// C 고무 도장: 가운데 (cx,cy), 폭 w
export function drawRubber(x, cx, cy, w, main, {top = "MBTI 석사과정", bottom = today(), rot = -.14, color = "#C8382B", seed = 7} = {}) {
  const k = w / 200, h = Math.round(104 * k), c = document.createElement("canvas"); c.width = Math.round(w) + 8; c.height = h + 8;
  const g = c.getContext("2d"); g.translate(4, 4); g.scale(k, k); g.strokeStyle = g.fillStyle = color; g.textAlign = "center";
  g.lineWidth = 5; g.strokeRect(6, 6, 188, 92); g.lineWidth = 1.8; g.strokeRect(13, 13, 174, 78);
  g.lineWidth = 1.6; g.beginPath(); g.moveTo(26, 40); g.lineTo(174, 40); g.moveTo(26, 72); g.lineTo(174, 72); g.stroke();
  const sp = (t, px) => { g.font = `800 ${px}px ${FONT}`; return [...t].join(String.fromCharCode(8202)); };
  g.font = `800 14px ${FONT}`; g.fillText(sp(top, 14), 100, 33);
  const m = String(main).replace(/<br\s*\/?>/gi, " "); let fs = 40; g.font = `900 ${fs}px ${FONT}`; while (g.measureText(m).width > 158 && fs > 20) { fs -= 2; g.font = `900 ${fs}px ${FONT}`; }
  g.fillText(m, 100, 56 + fs * .36);
  g.font = `800 11.5px ${FONT}`; g.fillText(bottom, 100, 86);
  texture(c, seed);
  x.save(); x.translate(cx, cy); x.rotate(rot); x.globalAlpha = .93; x.drawImage(c, -c.width / 2, -c.height / 2); x.restore();
}
// B 사각 직인 (학위증 원장 직인 등)
export function drawSeal(x, cx, cy, size, text, {rot = -.09, color = "#C8382B", seed = 11} = {}) {
  const k = size / 120, c = document.createElement("canvas"); c.width = c.height = Math.round(size) + 8;
  const g = c.getContext("2d"); g.translate(4, 4); g.scale(k, k); g.strokeStyle = g.fillStyle = color; g.textAlign = "center";
  g.lineWidth = 7; g.beginPath(); g.roundRect ? g.roundRect(9, 9, 102, 102, 8) : g.rect(9, 9, 102, 102); g.stroke();
  const L = stampLines(text), n = L.length, mx = Math.max(...L.map(s => s.length)), A = 16, S = 88, rh = S / n, fs = Math.min(rh * .9, S / mx * .92);
  g.font = `900 ${fs}px ${FONT}`;
  L.forEach((s, r) => [...s].forEach((ch, i) => g.fillText(ch, A + (i + .5) * S / s.length, A + (r + .5) * rh + fs * .36)));
  texture(c, seed);
  x.save(); x.translate(cx, cy); x.rotate(rot); x.globalAlpha = .93; x.drawImage(c, -c.width / 2, -c.height / 2); x.restore();
}
