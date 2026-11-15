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

// 손으로 그린 동그라미: 왼쪽 아래에서 시작해 한 바퀴 돌고 처음 자리를 살짝 지나 끝남. 글자 모서리가 안 잘리게 둥근 네모에 가깝게 (300×120 기준 점을 상자 크기에 맞춤)
const LOOP = [[30, 78], [18, 40, 40, 10, 150, 8], [250, 6, 292, 22, 290, 62], [288, 104, 250, 118, 150, 116], [60, 114, 14, 108, 16, 66], [14, 42, 34, 18, 70, 14]];
export function loopPath(w, h, ox = 0, oy = 0) {
  const X = v => (ox + v / 300 * w).toFixed(1), Y = v => (oy + v / 120 * h).toFixed(1);
  return LOOP.map((p, i) => i ? `C${X(p[0])},${Y(p[1])} ${X(p[2])},${Y(p[3])} ${X(p[4])},${Y(p[5])}` : `M${X(p[0])},${Y(p[1])}`).join(" ");
}
// 동그라미 여백 [가로, 위, 아래]: 납작하고 긴 글자일수록 모서리가 잘리지 않게 높이·너비를 함께 봄. 아래는 다음 줄과 겹치지 않게 조금만
export const penPad = (w, h) => { const py = Math.max(12, h * .3 + w * .03); return [Math.max(16, w * .06 + h * .25), py, py * .5]; };
const CHECK = `<svg class="pen-ck" viewBox="0 0 30 24" aria-hidden="true"><path d="M3 13l8 8L27 3"/></svg>`;

export function penHTML(text) {
  const L = lines(text).map(esc);
  return `<svg class="pen-o" aria-hidden="true"><path pathLength="1"/></svg><span class="pen-n">${L.join("<br>")}${CHECK}</span>`;
}
export const tapeHTML = text => `<span class="tp">${esc(stampText(text))}</span>`;

// 펜 동그라미는 대상 크기에 맞춰 그때그때 그림 (늘려 그리면 선 굵기가 달라져서)
function fit(el) {
  const svg = el.querySelector(".pen-o"), w = el.offsetWidth, h = el.offsetHeight;
  if (!svg || !w || !h) return;
  const [px, pt, pb] = penPad(w, h), W = w + px * 2, H = h + pt + pb;
  svg.setAttribute("viewBox", `0 0 ${W.toFixed(1)} ${H.toFixed(1)}`);
  svg.style.cssText = `left:${-px}px;top:${-pt}px;width:${W}px;height:${H}px`;
  el.style.setProperty("--px", px.toFixed(1) + "px");   // 메모는 동그라미 오른쪽 바깥에
  svg.firstChild.setAttribute("d", loopPath(W, H));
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
export function drawPen(x, box, note = "", {lw = 7, size = 44, pad = null, maxX = 1e9, noteDy = 0, color = RED, rot = -.035} = {}) {
  const [px, pt, pb = pt] = pad || penPad(box.w, box.h);
  const L = box.x - px, T = box.y - pt, W = box.w + px * 2, H = box.h + pt + pb;
  x.save();
  x.translate(L + W / 2, T + H / 2); x.rotate(rot); x.translate(-(L + W / 2), -(T + H / 2));
  x.strokeStyle = color; x.lineWidth = lw; x.lineCap = "round"; x.lineJoin = "round";
  x.stroke(new Path2D(loopPath(W, H, L, T)));
  x.restore();
  const N = Array.isArray(note) ? note : lines(note);
  if (N.length) {
    x.save(); x.font = `900 ${size}px ${FONT}`;
    const ck = size * .9, nw = Math.max(...N.map((t, i) => x.measureText(t).width + (i === N.length - 1 ? ck + 6 : 0)));
    const lh = size * 1.08, nh = lh * N.length;
    const nx = Math.min(L + W - size * .3, maxX - nw), ny = T - nh * .55 + noteDy;
    x.translate(nx, ny); x.rotate(-.16);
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
