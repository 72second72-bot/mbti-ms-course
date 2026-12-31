// ===== 홈 화면 앱(PWA) (2026-12-31 운영자 'MBTI PWA 만들기') =====
// ① 서비스 워커(/sw.js) 등록 → 한 번 본 화면은 인터넷 없이도 열림
// ② 바닥글 '앱으로 설치' 카드: 안드로이드·PC 크롬/엣지는 바로 설치 창, 아이폰은 '공유 → 홈 화면에 추가' 안내,
//    카톡·인스타 안 브라우저는 '바깥 브라우저로 열기' 안내. 앱으로 연 화면에서는 카드를 숨김
// ③ 통계: 앱으로 연 방문은 stats.js가 유입 'app'으로 남김 → 관리자 '유입 경로'의 '홈 화면 앱'

const UA = navigator.userAgent;
export const isApp = () => matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
const isIOS = () => /iPhone|iPad|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1);
const inApp = () => /KAKAOTALK|Instagram|FBAN|FBAV|FB_IAB|Threads|NAVER\(inapp|Line\/|DaumApps|everytimeApp|BAND\//i.test(UA);
let deferred = null, card = null;

addEventListener("beforeinstallprompt", e => { e.preventDefault(); deferred = e; });
addEventListener("appinstalled", () => { deferred = null; card?.remove(); });

function openOutside() {
  const url = location.href;
  if (/KAKAOTALK/i.test(UA)) { location.href = "kakaotalk://web/openExternal?url=" + encodeURIComponent(url); return; }
  if (/Android/i.test(UA)) { location.href = "intent://" + url.replace(/^https:\/\//, "") + "#Intent;scheme=https;S.browser_fallback_url=" + encodeURIComponent(url) + ";end"; return; }
}
function guide() {
  document.querySelector(".sguide")?.remove();
  const d = document.createElement("div"); d.className = "sguide appguide"; d.setAttribute("role", "dialog"); d.setAttribute("aria-label", "앱으로 설치하는 법");
  let body;
  if (inApp()) body = `<b class="sg-h">이 화면에서는 설치가 안 돼요</b>
    <p class="sg-note">카카오톡·인스타그램 안에서 열린 화면은 앱 설치를 막아 둬요. 바깥 브라우저(사파리·크롬)로 연 다음 '앱으로 설치'를 다시 눌러 주세요.</p>
    <ol><li>오른쪽 위(또는 아래) <b>⋯</b> 메뉴</li><li><b>다른 브라우저로 열기</b> · <b>Safari로 열기</b> · <b>Chrome으로 열기</b></li></ol>
    ${/KAKAOTALK/i.test(UA) || /Android/i.test(UA) ? `<div class="sg-act"><button class="btn sm" data-go>바깥 브라우저로 열기</button></div>` : ""}`;
  else if (isIOS()) body = `<b class="sg-h">아이폰 홈 화면에 추가하는 법</b>
    <ol><li>화면 아래(크롬은 주소창 오른쪽)의 <b>공유 버튼</b> <span class="sg-ic" aria-hidden="true">□↑</span> 누르기</li>
    <li>목록을 내려 <b>홈 화면에 추가</b> 누르기</li><li>오른쪽 위 <b>추가</b> → 홈 화면의 학사모 아이콘으로 바로 열려요</li></ol>
    <p class="sg-note">앱스토어 설치·가입·결제 없이 무료예요.</p>`;
  else body = `<b class="sg-h">앱으로 설치하는 법</b>
    <ol><li>${/Android/i.test(UA) ? "크롬 오른쪽 위 <b>⋮</b> 메뉴" : "주소창 오른쪽의 <b>설치 아이콘</b>(⊕) 또는 <b>⋮</b> 메뉴"}</li>
    <li><b>앱 설치</b> 또는 <b>홈 화면에 추가</b> 누르기</li></ol>
    <p class="sg-note">이미 설치했다면 홈 화면(또는 앱 목록)의 학사모 아이콘으로 열어 보세요.</p>`;
  d.innerHTML = `<div class="sg-box">${body}<button class="sg-x" aria-label="닫기">닫기</button></div>`;
  document.body.append(d);
  d.querySelector("[data-go]")?.addEventListener("click", openOutside);
  d.querySelector(".sg-x").onclick = () => d.remove();
  d.onclick = e => { if (e.target === d) d.remove(); };
}
async function install() {
  if (!deferred) return guide();
  const e = deferred; deferred = null;
  try { await e.prompt(); const r = await e.userChoice; if (r.outcome !== "accepted") deferred = null; } catch (err) { guide(); }
}
// common.js가 바닥글을 그린 뒤 부름. icon = common.js ic("phone") 같은 아이콘 HTML
export function initPwa(icon = "") {
  if ("serviceWorker" in navigator) { const reg = () => navigator.serviceWorker.register("/sw.js").catch(() => {});
    document.readyState === "complete" ? reg() : addEventListener("load", reg, {once: true}); }
  if (isApp()) return;
  const box = document.querySelector("footer .snscards"); if (!box) return;
  card = document.createElement("button"); card.type = "button"; card.className = "igcard appcard";
  card.innerHTML = `<span class="igi">${icon}</span><span><b>앱으로 설치</b><small>홈 화면에서 바로 · 무료 · 가입 없음</small></span><span class="igf">설치</span>`;
  card.onclick = install;
  box.append(card);
}
