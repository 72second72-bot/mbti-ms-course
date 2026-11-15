// ===== 도장 = 빨간 펜 + 마스킹 테이프 (2026-11-15 운영자 '추천 조합으로') =====
// 결과를 인증하는 순간(검사 결과·궁합 찰떡·학위증·게임 결과)만 빨간 펜: 대상을 손으로 그린 동그라미로 감싸고 오른쪽 위에 빨간 메모.
// 정보를 알려 주는 꼬리표(첫 화면 '무료 응시' 등)는 마스킹 테이프. 나머지 장식 도장은 없앰.
// 화면: .stamp → 펜(기본) / .stamp.tape → 테이프 (common.js watchStamps). 펜은 대상(부모, position:relative) 위에 겹쳐 그림.
// 저장 이미지(캔버스): drawPen · drawTape. 인스타 그림(PIL)은 tools/build_daily.py tape()
const FONT = '"Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif';
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
export const RED = "#D2382B";

// <br>·줄바꿈 기준 줄 나누기 / 한 줄로 잇기
const lines = t => String(t).split(/<br\s*\/?>|\n/i).map(s => s.replace(/<[^>]+>/g, "").trim()).filter(Boolean);
export const stampText = t => lines(t).join(" ");

// 손으로 그린 동그라미 (2026-11-15 운영자 '다 똑같이 생겨서 별로, 손으로 그린 다른 형태로'):
// 씨앗 글자(대상 글자 + 메모)마다 시작점·도는 방향·기울기·찌그러짐·둥근 정도·끝이 지나가는 길이·가끔 두 바퀴가 달라짐.
// 펜 압력: 시작은 또렷, 끝으로 갈수록 가늘게 빠짐. 돌려준 값 = 점 [x, y, 굵기] 목록 (W×H 상자 안, 가운데 기준)
function rng(str) {
  let h = 1779033703 ^ str.length;
  for (const c of str) { h = Math.imul(h ^ c.charCodeAt(0), 3432918353); h = h << 13 | h >>> 19; }
  return () => { h = Math.imul(h ^ h >>> 16, 2246822507); h = Math.imul(h ^ h >>> 13, 3266489909); h ^= h >>> 16; return (h >>> 0) / 4294967296; };
}
export function penStroke(W, H, seed = "", lw = 4) {
  const R = rng(String(seed)), u = (a, b) => a + (b - a) * R();
  const dbl = R() < .25;                                   // 네 번에 한 번쯤은 두 바퀴 (강조)
  const dir = R() < .5 ? 1 : -1, th0 = u(-2.9, -.25);       // 시작은 위쪽 어딘가
  const turns = dbl ? u(1.5, 1.8) : u(1.08, 1.32);          // 처음 자리를 지나는 길이
  const drift = dbl ? u(-.03, .07) : u(-.02, .08);         // 끝날수록 바깥(+)/안쪽(-)으로
  const lead = u(-.05, .12);                               // 첫머리가 살짝 바깥/안쪽에서 들어옴
  const asp = W / H, n = u(2, 2.35) + Math.min(.45, Math.max(0, asp - 2.2) * .12);   // 긴 글자일수록 덜 둥글게
  const eggX = u(-.06, .06), eggY = u(-.05, .05), tilt = u(-.14, .12) * Math.min(1, 1.7 / asp);
  const w1 = u(.012, .035), w2 = u(.006, .02), f1 = R() * 6.28, f2 = R() * 6.28, f3 = R() * 6.28;
  const cx = W / 2 + u(-.02, .02) * W, cy = H / 2 + u(-.03, .015) * H, a = W / 2, b = H / 2;
  const ct = Math.cos(tilt), st = Math.sin(tilt), N = Math.round(120 * turns), tail = u(.55, .8), out = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N, th = th0 + dir * 2 * Math.PI * turns * t, c = Math.cos(th), sn = Math.sin(th);
    let x = a * Math.sign(c) * Math.abs(c) ** (2 / n), y = b * Math.sign(sn) * Math.abs(sn) ** (2 / n);
    const r = 1 + drift * t + lead * Math.max(0, 1 - t / .07) + w1 * Math.sin(2 * th + f1) + w2 * Math.sin(3 * th + f2);
    x *= r * (x > 0 ? 1 + eggX : 1 - eggX); y *= r * (y > 0 ? 1 + eggY : 1 - eggY);
    const p = Math.min(1, t / .04) ** .45 * (t > tail ? 1 - .78 * ((t - tail) / (1 - tail)) ** 1.25 : 1) * (1 + .14 * Math.sin(t * 9 + f3));
    out.push([cx + x * ct - y * st, cy + x * st + y * ct, lw * Math.max(.22, p)]);
  }
  return out;
}
// SVG: 굵기가 다른 짧은 조각 여러 개(둥근 끝) — 조각마다 차례로 그려지는 움직임
const SEG = 26;
function penSegs(pts) {
  const per = Math.ceil((pts.length - 1) / SEG), out = [];
  for (let i = 0; i < pts.length - 1; i += per) {
    const ch = pts.slice(i, Math.min(pts.length, i + per + 1));
    out.push([(ch.reduce((s, q) => s + q[2], 0) / ch.length).toFixed(2), "M" + ch.map(q => q[0].toFixed(1) + "," + q[1].toFixed(1)).join("L")]);
  }
  return out;
}
// 동그라미 여백 [가로, 위, 아래]: 납작하고 긴 글자일수록 모서리가 잘리지 않게 높이·너비를 함께 봄. 아래는 다음 줄과 겹치지 않게 조금만
export const penPad = (w, h) => { const py = Math.max(12, h * .32 + w * .03); return [Math.max(16, w * .1 + h * .25), py, py * .55]; };
const sitePad = (w, h) => [Math.max(14, w * .12 + h * .12), Math.max(7, h * .22), Math.max(6, h * .18)];
// 메모 자리: 그려진 동그라미의 2시 방향 끝(오른쪽 위로 가장 멀리 나간 점) 바로 바깥
function noteSpot(pts) {
  let best = -1e9, at = pts[0];
  for (const q of pts) { const v = q[0] * .84 - q[1] * .54; if (v > best) { best = v; at = q; } }
  return [at[0], at[1]];
}
const CHECK = `<svg class="pen-ck" viewBox="0 0 30 24" aria-hidden="true"><path d="M3 13l8 8L27 3"/></svg>`;

export function penHTML(text) {
  const L = lines(text).map(esc);
  return `<svg class="pen-o" aria-hidden="true"></svg><span class="pen-n">${L.join("<br>")}${CHECK}</span>`;
}
export const tapeHTML = text => `<span class="tp">${esc(stampText(text))}</span>`;

// 펜 동그라미는 대상 크기에 맞춰 그때그때 그림 (늘려 그리면 선 굵기가 달라져서)
function fit(el) {
  const svg = el.querySelector(".pen-o"), w = el.offsetWidth, h = el.offsetHeight;
  if (!svg || !w || !h) return;
  const [px, pt, pb] = sitePad(w, h), W = w + px * 2, H = h + pt + pb;
  const seed = (el.parentElement?.textContent || "").replace(el.textContent, "") + el.textContent;
  const pts = penStroke(W, H, seed, 4.6), [mx, sy] = noteSpot(pts);
  svg.setAttribute("viewBox", `0 0 ${W.toFixed(1)} ${H.toFixed(1)}`);
  svg.style.cssText = `left:${-px}px;top:${-pt}px;width:${W}px;height:${H}px`;
  el.style.setProperty("--nx", (mx - px - w + 3).toFixed(1) + "px");   // 메모는 동그라미 오른쪽 끝 바깥에
  el.style.setProperty("--ny", (h - (sy - pt) + 1).toFixed(1) + "px");
  const R = rng(seed + "n"); el.style.setProperty("--nr", (-5 - R() * 8).toFixed(1) + "deg");   // 메모 기울기도 자리마다
  const sg = penSegs(pts), ps = svg.children;
  if (ps.length === sg.length) sg.forEach(([w, d], k) => { ps[k].setAttribute("stroke-width", w); ps[k].setAttribute("d", d); });   // 크기만 바뀌면 다시 그리는 움직임 없이 모양만
  else svg.innerHTML = sg.map(([w, d], k) => `<path pathLength="1" style="--i:${k}" stroke-width="${w}" d="${d}"/>`).join("");
}
const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(es => es.forEach(e => fit(e.target))) : null;
const done = el => el.querySelector(".pen-n,.tp");

export function upgradeStamps(root = document) {
  root.querySelectorAll(".stamp").forEach(el => {
    if (done(el)) { el.classList.add("sv"); return; }
    const t = el.innerHTML; if (!t.trim()) return;
    const tape = el.classList.contains("tape");
    el.setAttribute("aria-label", stampText(t)); el.setAttribute("role", "img");
    el.classList.add("sv", tape ? "tape" : "pen");
    el.innerHTML = tape ? tapeHTML(t) : penHTML(t);
    if (!tape) { fit(el); ro?.observe(el); }
  });
}
export function watchStamps() {
  upgradeStamps();
  new MutationObserver(ms => {
    if (ms.some(m => [...m.addedNodes].some(n => n.nodeType === 1 && (n.matches?.(".stamp") || n.querySelector?.(".stamp"))) || (m.target.classList?.contains("stamp") && !done(m.target)))) upgradeStamps();
  }).observe(document.body, {childList: true, subtree: true});
}

// ---------- 캔버스 (저장 이미지) ----------
// 빨간 펜: 대상 상자 {x,y,w,h}(글자 자리)를 감싸는 동그라미 + 오른쪽 위 메모(줄 배열 또는 <br> 글).
// note.maxX = 메모가 넘지 말아야 할 오른쪽 끝. 돌려준 값 = 동그라미 바깥 상자
// pad = [가로, 세로] 여백(px)을 직접 줄 때, noteDy = 메모를 위아래로 옮김
export function drawPen(x, box, note = "", {lw = 7, size = 44, pad = null, maxX = 1e9, noteDy = 0, color = RED, seed = ""} = {}) {
  const [px, pt, pb = pt] = pad || penPad(box.w, box.h);
  const L = box.x - px, T = box.y - pt, W = box.w + px * 2, H = box.h + pt + pb;
  const pts = penStroke(W, H, seed + stampText(Array.isArray(note) ? note.join(" ") : note), lw);
  x.save(); x.strokeStyle = color; x.lineCap = "round"; x.lineJoin = "round";
  for (let i = 1; i < pts.length; i++) { x.lineWidth = pts[i][2]; x.beginPath(); x.moveTo(L + pts[i - 1][0], T + pts[i - 1][1]); x.lineTo(L + pts[i][0], T + pts[i][1]); x.stroke(); }
  x.restore();
  const [mx, sy] = noteSpot(pts);
  const N = Array.isArray(note) ? note : lines(note);
  if (N.length) {
    x.save(); x.font = `900 ${size}px ${FONT}`;
    const ck = size * .9, nw = Math.max(...N.map((t, i) => x.measureText(t).width + (i === N.length - 1 ? ck + 6 : 0)));
    const lh = size * 1.08, nh = lh * N.length;
    const nx = Math.min(L + mx + size * .1, maxX - nw), ny = T + sy - nh + noteDy;
    x.translate(nx, ny); x.rotate(-(.09 + rng(seed + "n")() * .12));   // 메모 기울기도 그림마다
    x.fillStyle = color; x.textAlign = "left"; x.textBaseline = "alphabetic";
    N.forEach((t, i) => {
      x.fillText(t, 0, lh * (i + 1) - size * .2);
      if (i === N.length - 1) {   // 마지막 줄 끝 체크
        const cx = x.measureText(t).width + 8, cy = lh * (i + 1) - size * .55;
        x.strokeStyle = color; x.lineWidth = size * .14; x.lineCap = "round"; x.lineJoin = "round";
        x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + ck * .3, cy + ck * .3); x.lineTo(cx + ck * .85, cy - ck * .42); x.stroke();
      }
    });
    x.restore();
  }
  return {x: L, y: T, w: W, h: H};
}

// 마스킹 테이프: 가운데 (cx,cy), 글자 크기 size, 반투명 노랑 + 양 끝 톱니
export function drawTape(x, cx, cy, text, {size = 34, rot = .06, color = "rgba(255,228,90,.82)", ink = "#191917"} = {}) {
  const t = stampText(text);
  x.save(); x.font = `900 ${size}px ${FONT}`;
  const tw = x.measureText(t).width, w = tw + size * 1.4, h = size * 1.75, z = size * .22;
  x.translate(cx, cy); x.rotate(rot);
  const L = -w / 2, R = w / 2, T = -h / 2, B = h / 2;
  x.beginPath(); x.moveTo(L, T); x.lineTo(R, T);
  for (let i = 1; i <= 6; i++) x.lineTo(R - (i % 2 ? z : 0), T + h * i / 6);   // 오른쪽 톱니
  x.lineTo(L, B);
  for (let i = 5; i >= 0; i--) x.lineTo(L + (i % 2 ? z : 0), T + h * i / 6);   // 왼쪽 톱니
  x.closePath();
  x.shadowColor = "rgba(0,0,0,.12)"; x.shadowBlur = size * .15; x.shadowOffsetY = size * .05;
  x.fillStyle = color; x.fill();
  x.shadowColor = "transparent";
  x.fillStyle = ink; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(t, 0, size * .06);
  x.restore();
  return {w, h};
}
