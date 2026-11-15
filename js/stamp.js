// ===== 도장 = 라벨 스티커 (2026-11-15 운영자 'C안': 사이트 디자인과 같은 노란 형광펜 + 검은 테두리 + 그림자 + 빨간 체크) =====
// 예전 동그라미·사각 직인 대신. 글자 길이에 맞춰 상자 폭이 늘고 줄며, 체크와 글자는 겹치지 않음.
// 화면: .stamp(예전 도장 자리)를 stickerHTML로 바꿈(common.js watchStamps) · 저장 이미지(캔버스): drawSticker · 인스타 그림(PIL)·og 카드는 tools 쪽에 같은 모양
const FONT = '"Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif';
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
const C = {ink: "#191917", yel: "#FFE45A", red: "#C8382B"};

// <br>·줄바꿈을 띄어쓰기로 이어 한 줄로
export const stampText = t => String(t).split(/<br\s*\/?>|\n/i).map(s => s.replace(/<[^>]+>/g, "").trim()).filter(Boolean).join(" ");
const busy = t => /중$/.test(t);   // '채점 중'처럼 진행 중이면 체크 대신 점 세 개

const ICON = t => busy(t)
  ? `<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="${C.red}"/><circle cx="5.5" cy="10" r="1.7" fill="#fff"/><circle cx="10" cy="10" r="1.7" fill="#fff"/><circle cx="14.5" cy="10" r="1.7" fill="#fff"/></svg>`
  : `<svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" fill="${C.red}"/><path d="M5.6 10.2l3 3 5.8-6.3" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;

export function stickerHTML(text) {
  const t = stampText(text);
  return `<span class="stk">${ICON(t)}<b>${esc(t)}</b></span>`;
}

// 페이지 안 .stamp를 스티커로 바꿈 — 나중에 그려지는 결과 화면도 지켜봄
export function upgradeStamps(root = document) {
  root.querySelectorAll(".stamp").forEach(el => {
    if (el.querySelector(".stk")) { el.classList.add("sv"); return; }
    const t = el.innerHTML; if (!t.trim()) return;
    el.setAttribute("aria-label", stampText(t));
    el.classList.add("sv"); el.innerHTML = stickerHTML(t);
  });
}
export function watchStamps() {
  upgradeStamps();
  new MutationObserver(ms => {
    if (ms.some(m => [...m.addedNodes].some(n => n.nodeType === 1 && (n.matches?.(".stamp") || n.querySelector?.(".stamp"))) || (m.target.classList?.contains("stamp") && !m.target.querySelector(".stk")))) upgradeStamps();
  }).observe(document.body, {childList: true, subtree: true});
}

// ---------- 캔버스 (저장 이미지) ----------
// 가운데 (cx,cy), 글자 크기 size. 상자 폭은 글자에 맞춤. 돌려준 값 = {w,h}
export function drawSticker(x, cx, cy, text, {size = 40, rot = -.07, anchor = "center"} = {}) {
  const t = stampText(text), s = size / 40;
  x.save(); x.font = `900 ${size}px ${FONT}`;
  const tw = x.measureText(t).width, ic = 40 * s, padL = 14 * s, gap = 12 * s, padR = 22 * s, h = 72 * s;
  const w = padL + ic + gap + tw + padR, sh = 6 * s, r = 9 * s;
  x.translate(anchor === "right" ? cx - w / 2 : cx, cy); x.rotate(rot);   // anchor right: cx가 오른쪽 끝
  const L = -w / 2, T = -h / 2;
  const rr = (X, Y, W, H) => { x.beginPath(); x.roundRect ? x.roundRect(X, Y, W, H, r) : x.rect(X, Y, W, H); };
  x.fillStyle = C.ink; rr(L + sh, T + sh, w, h); x.fill();
  x.fillStyle = C.yel; rr(L, T, w, h); x.fill(); x.lineWidth = 3.5 * s; x.strokeStyle = C.ink; rr(L, T, w, h); x.stroke();
  const icx = L + padL + ic / 2;
  x.fillStyle = C.red; x.beginPath(); x.arc(icx, 0, ic / 2, 0, 7); x.fill();
  x.strokeStyle = "#fff"; x.fillStyle = "#fff"; x.lineWidth = 4.8 * s; x.lineCap = "round"; x.lineJoin = "round";
  if (busy(t)) { [-1, 0, 1].forEach(k => { x.beginPath(); x.arc(icx + k * 9 * s, 0, 3.4 * s, 0, 7); x.fill(); }); }
  else { x.beginPath(); x.moveTo(icx - 8.8 * s, 0.4 * s); x.lineTo(icx - 2.8 * s, 6.4 * s); x.lineTo(icx + 8.8 * s, -6.2 * s); x.stroke(); }
  x.fillStyle = C.ink; x.textAlign = "left"; x.textBaseline = "middle"; x.fillText(t, L + padL + ic + gap, 2 * s);
  x.restore();
  return {w, h};
}
