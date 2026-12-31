// ===== 홈 화면 앱(PWA) 설치 띠·안내 창 (2026-12-31 운영자 '내팔내본처럼 홈 화면에 추가, 앱 추가 반영') =====
// js/pwa.js가 첫 화면이 다 뜬 뒤 불러옴. 내팔내본 js/pwa.js와 같은 흐름, 모양만 MBTI 석사과정(종이·검은 테두리·형광펜, 이모지 대신 선 그림)
// - 설치 띠(.pwa-bar): 웹 브라우저로 열면 화면 맨 아래에 떠 있는 띠가 올라옴. 공유 안내·결과 발표가 떠 있을 땐 잠깐 숨김.
//   띠가 있는 동안 페이지 맨 아래에 그만큼 빈칸(html.pwa-bar-on). × 누르면 21일 동안 숨김(localStorage mbti_pwa_x). 바닥글 '앱으로 설치' 링크는 늘 있음
//   PC 파이어폭스·사파리처럼 설치가 안 되는 곳은 띠 없이 바닥글 링크만 (PC 크롬·엣지는 설치 신호가 늦게 오면 그때 띠)
// - 누르면: 설치 신호가 온 기기(안드로이드·PC 크롬·엣지·삼성 인터넷) → 바로 설치 창 / 아이폰·아이패드 → 홈 화면에 추가 안내 창
//   앱 안 브라우저 → 바깥 브라우저로(카톡·안드로이드는 바로, 아이폰 iOS 17+는 Safari 바로 열기 시도, 인스타·페이스북·스레드는 ⋯ 짚어 주기)
//   바깥 브라우저로 넘길 땐 주소에 ?pwa=1을 붙여, 사파리에서 열리자마자 '홈 화면에 추가' 안내를 띄우고 주소에서 지움
// - 통계: visit page 'pwa·버튼·{종류}·{자리}', 'pwa·선택·accepted|dismissed', 'pwa·닫기', 'pwa·넘어옴·…' (new_today=false라 하루 방문자 수엔 안 섞임)
import {log as track} from "/js/stats.js";

const UA = navigator.userAgent;
const IOS = /iPhone|iPad|iPod/.test(UA) || (/Macintosh/.test(UA) && navigator.maxTouchPoints > 1);
const AND = /Android/.test(UA);
const KAKAO = /KAKAOTALK/i.test(UA);
const INAPP = KAKAO || /Instagram|FBAN|FBAV|FB_IAB|Threads|NAVER\(inapp|Line\/|DaumApps|everytimeApp|BAND\//i.test(UA);
const SAMSUNG = /SamsungBrowser/.test(UA);
const IOSV = +((UA.match(/OS (\d+)_/) || [])[1] || 0);
const META = /Instagram|FBAN|FBAV|FB_IAB|Threads/i.test(UA);   // 메타 앱은 x-safari 주소를 막아 둠(내팔내본에서 확인) → ⋯ 짚어 주기
const IOS_INAPP = IOS && INAPP && !KAKAO;
const SAFARI_JUMP = IOS_INAPP && !META && IOSV >= 17;
const SAFV = +((UA.match(/Version\/(\d+)/) || [])[1] || 0);   // iOS 26 사파리는 OS 숫자를 18_6에 묶고 Version/26으로만 알려 줌
const CRIOS = /CriOS|FxiOS|EdgiOS/.test(UA);
const FLAG = "pwa", LS = "mbti_pwa_x", HIDE_DAYS = 21, ICON = "/icon-192.png", NAME = "MBTI 석사과정";
const outUrl = () => { const u = new URL(location.href); u.searchParams.set(FLAG, "1"); return u.href; };

const svg = (d, extra = "") => `<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"${extra}>${d}</svg>`;
const SHARE = svg('<path d="M12 3v12M7.5 7.5 12 3l4.5 4.5"/><path d="M8 10H6a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7a2 2 0 0 0-2-2h-2"/>');
const ADD = svg('<rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M12 8v8M8 12h8"/>');
const MENU = svg('<path d="M5 7h14M5 12h14M5 17h9"/>');   // 사파리 26 메뉴 버튼처럼 세 번째 줄이 짧음 (2026-12-31 운영자)
const MORE = svg('<circle cx="12" cy="12" r="9"/><path d="M8 10.5l4 4 4-4"/>');
const CHECK = svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', ' stroke-width="2.6"');
const COMPASS = svg('<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>');
const PHONE = svg('<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18h2"/>');
const LINK = svg('<path d="M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1"/><path d="M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1"/>');
const DOTS = `<b class="pwa-g">⋯</b>`, VDOTS = `<b class="pwa-g">⋮</b>`, BARS = `<b class="pwa-g">☰</b>`;

let P = null;   // pwa.js의 PWA {prompt}
const kind = () => INAPP ? "inapp" : P && P.prompt ? "prompt" : IOS ? "ios" : AND ? "android" : "pc";
const hidden = () => { try { const t = +localStorage.getItem(LS) || 0; return Date.now() - t < HIDE_DAYS * 864e5; } catch (e) { return false; } };
const log = page => { try { if (localStorage.getItem("mbti_admin_dev") === "1") return; } catch (e) {} track("visit", {page: page.slice(0, 40), new_today: false}); };
const barOK = () => !hidden() && kind() !== "pc";
const label = () => kind() === "inapp" ? (IOS_INAPP ? "Safari로 열기" : "브라우저로 열기") : kind() === "prompt" ? "설치" : "방법 보기";

function barHTML() {
  const sub = kind() === "inapp" ? (IOS ? "사파리로 열면 홈 화면에 둘 수 있어요" : "크롬으로 열면 앱으로 설치돼요") : "앱처럼 바로 열고, 매일 세미나를 한 번에";
  return `<div class="pwa-bar" role="region" aria-label="홈 화면에 ${NAME} 추가">
    <img src="${ICON}" alt="" width="40" height="40">
    <div class="pwa-tx"><b>홈 화면에 ${NAME} 추가</b><span>${sub}</span></div>
    <button type="button" class="pwa-go">${label()}</button>
    <button type="button" class="pwa-x" aria-label="닫기" title="3주 동안 안 보기">×</button></div>`;
}
const removeBar = () => { document.querySelector(".pwa-bar")?.remove(); document.documentElement.classList.remove("pwa-bar-on"); };
function showBar() {
  if (!barOK() || document.querySelector(".pwa-bar")) return;
  document.body.insertAdjacentHTML("beforeend", barHTML());
  const el = document.querySelector(".pwa-bar");
  document.documentElement.classList.add("pwa-bar-on");
  el.querySelector(".pwa-go").onclick = () => openInstall(P, "bar");
  el.querySelector(".pwa-x").onclick = () => { try { localStorage.setItem(LS, String(Date.now())); } catch (e) {} removeBar(); log("pwa·닫기"); };
  requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add("in")));
}
function refresh() {   // 설치 신호가 늦게 오면 버튼 글자를 '설치'로 (PC는 그때 띠를 새로 띄움)
  const b = document.querySelector(".pwa-bar .pwa-go");
  if (b) b.textContent = label(); else showBar();
}

let started = false;
export function initPwaUI(pwa) {
  P = pwa; if (started) return; started = true;
  showBar();
  const q = new URL(location.href);
  if (q.searchParams.get(FLAG) === "1") {   // 앱 안에서 'Safari로 열기'로 넘어온 화면 → 주소에서 표시를 지우고, 아이폰이면 안내 창 바로
    q.searchParams.delete(FLAG); history.replaceState(history.state, "", q.pathname + q.search + q.hash);
    if (IOS && !INAPP) setTimeout(() => guide("ios"), 400);
    log("pwa·넘어옴·" + (IOS ? "ios" : AND ? "android" : "pc"));
  }
  document.addEventListener("mbti-installable", refresh);
  document.addEventListener("mbti-installed", removeBar);
}

// ----- 아이폰 인스타·페이스북: 오른쪽 위 ⋯ 를 화살표로 짚어 주는 안내 -----
function setFlag(on) {
  try { const u = new URL(location.href); on ? u.searchParams.set(FLAG, "1") : u.searchParams.delete(FLAG); history.replaceState(history.state, "", u.pathname + u.search + u.hash); } catch (e) {}
}
const stepsHTML = list => `<ol class="pwa-steps">${list.map(([ic, t, s]) => `<li><span class="pwa-ic">${ic}</span><div><b class="pwa-t">${t}</b>${s ? `<small>${s}</small>` : ""}</div></li>`).join("")}</ol>`;
function pointGuide() {
  document.querySelector(".pwa-point")?.remove();
  setFlag(true); log("pwa·인스타안내");
  const d = document.createElement("div");
  d.className = "pwa-point"; d.setAttribute("role", "dialog"); d.setAttribute("aria-modal", "true"); d.setAttribute("aria-label", "Safari로 여는 법");
  d.innerHTML = `<svg class="pp-arrow" viewBox="0 0 64 64" width="64" height="64" aria-hidden="true"><path d="M14 54 C26 40 36 28 48 14" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M32 12 L50 10 L48 28" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>
    <div class="pp-box">
      <b class="pp-h">Safari로 여는 법</b>
      ${stepsHTML([[DOTS, "오른쪽 위 <b>⋯</b> 버튼을 눌러요", "화살표가 가리키는 곳이에요"],
        [COMPASS, "<b>외부 브라우저에서 열기</b>를 눌러요", "사파리가 열리면 '홈 화면에 추가' 방법이 바로 떠요"]])}
      <button type="button" class="pwa-close sub pwa-copy">${LINK} 주소 복사 (메뉴에 없을 때)</button>
      <button type="button" class="pwa-close pwa-ok">닫기</button>
    </div>`;
  document.body.appendChild(d);
  const close = () => { d.remove(); setFlag(false); removeEventListener("keydown", esc); };
  const esc = e => { if (e.key === "Escape") close(); };
  d.querySelector(".pwa-ok").onclick = close;
  d.addEventListener("click", e => { if (e.target === d) close(); });
  addEventListener("keydown", esc);
  const cp = d.querySelector(".pwa-copy");
  cp.onclick = async () => { try { await navigator.clipboard.writeText(location.href); cp.textContent = "주소를 복사했어요 · 사파리에 붙여 넣어 주세요"; } catch (e) { cp.textContent = location.href; } };
}

// ----- 바깥 브라우저로 열기 -----
function openOutside() {
  const out = outUrl(), u = new URL(out);
  if (KAKAO) { location.href = "kakaotalk://web/openExternal?url=" + encodeURIComponent(out); return true; }
  if (AND) { location.href = `intent://${u.host}${u.pathname}${u.search}${u.hash}#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=${encodeURIComponent(out)};end`; return true; }
  if (SAFARI_JUMP) { log("pwa·사파리열기"); location.href = "x-safari-" + out; return true; }
  return false;
}
function tryOutside() {   // 넘어갔으면(화면이 가려지면) 그대로, 1.6초 안에 안 넘어가면 손으로 여는 안내 창
  if (!openOutside()) return false;
  let gone = false; const h = () => { if (document.visibilityState === "hidden") gone = true; };
  document.addEventListener("visibilitychange", h);
  setTimeout(() => { document.removeEventListener("visibilitychange", h); if (!gone) guide("inapp", true); }, 1600);
  return true;
}

// ----- 기기별 단계 (내팔내본과 같은 순서: 아이폰 iOS 26 사파리는 ☰ → 공유 → 더 보기 → 홈 화면에 추가) -----
const DONE = "홈 화면에 학사모 아이콘이 생겨요";
function steps(k) {
  if (k === "ios" && CRIOS) return [
    [SHARE, "주소창 오른쪽 <b>공유</b> 버튼을 눌러요", "네모에서 화살표가 위로 나온 모양이에요"],
    [ADD, "목록에서 <b>홈 화면에 추가</b>를 눌러요", "안 보이면 목록을 위로 밀거나 '더 보기'를 눌러요"],
    [CHECK, "오른쪽 위 <b>추가</b>를 누르면 끝", DONE]];
  if (k === "ios" && SAFV >= 26) return [
    [MENU, "아래 주소창 왼쪽 <b>줄 세 개 버튼</b>을 눌러요", "왼쪽 그림 모양이에요. 주소창이 위에 있으면 주소창 옆에 있어요"],
    [SHARE, "메뉴에서 <b>공유</b>를 눌러요", ""],
    [MORE, "아래 줄 맨 오른쪽 <b>더 보기</b>를 눌러요", "복사·북마크에 추가 옆, 왼쪽 그림 모양이에요"],
    [ADD, "<b>홈 화면에 추가</b> → 오른쪽 위 <b>추가</b>", "'웹 앱으로 열기'가 보이면 켜 두세요. " + DONE]];
  if (k === "ios") return [
    [SHARE, "화면 아래 <b>공유</b> 버튼을 눌러요", "네모에서 화살표가 위로 나온 모양이에요(아이패드는 위쪽)"],
    [ADD, "목록을 위로 밀어 <b>홈 화면에 추가</b>를 눌러요", ""],
    [CHECK, "오른쪽 위 <b>추가</b>를 누르면 끝", DONE]];
  if (k === "inapp") return IOS ? [
    [DOTS, "오른쪽 위(또는 아래) <b>⋯</b> 메뉴를 눌러요", SAFARI_JUMP ? "'Safari로 열기'를 눌러도 안 열리면 이렇게 해 주세요" : "인스타·네이버·밴드 같은 앱 안에서는 바로 추가가 안 돼요"],
    [COMPASS, "<b>Safari로 열기</b>·<b>외부 브라우저로 열기</b>를 골라요", "메뉴에 없으면 아래 '주소 복사'를 눌러 사파리에 붙여 넣어 주세요"],
    [SHARE, "사파리가 열리면 <b>홈 화면에 추가</b> 방법이 떠요", "다음부터는 아이콘으로 바로 열려요"]] : [
    [VDOTS, "오른쪽 위 <b>⋮</b> 메뉴를 눌러요", "앱 안 브라우저에서는 바로 추가가 안 돼요"],
    [COMPASS, "<b>다른 브라우저로 열기</b>(크롬)를 골라요", "메뉴에 없으면 아래 '주소 복사'를 눌러 크롬에 붙여 넣어 주세요"],
    [ADD, "크롬에서 <b>앱 설치</b>", "다음부터는 아이콘으로 바로 열려요"]];
  if (k === "android" && SAMSUNG) return [
    [BARS, "화면 아래 <b>☰</b> 메뉴를 눌러요", ""],
    [ADD, "<b>현재 페이지 추가</b> → <b>홈 화면</b>을 골라요", "주소창에 설치 아이콘이 보이면 그걸 눌러도 돼요"],
    [CHECK, "<b>추가</b>를 누르면 끝", DONE]];
  if (k === "android") return [
    [VDOTS, "오른쪽 위 <b>⋮</b> 메뉴를 눌러요", ""],
    [ADD, "<b>앱 설치</b> 또는 <b>홈 화면에 추가</b>를 골라요", ""],
    [CHECK, "<b>설치</b>를 누르면 끝", DONE]];
  return [
    [ADD, "주소창 오른쪽 <b>설치 아이콘</b>을 눌러요", `크롬·엣지에서 돼요. 없으면 메뉴(⋮) → <b>${NAME} 설치</b>(또는 '앱 → 이 사이트를 앱으로 설치')`],
    [PHONE, "휴대폰에선 더 편해요", "휴대폰으로 이 사이트를 열고 화면 아래 '홈 화면에 추가'를 눌러 보세요"]];
}

function guide(k, failed = false) {
  document.querySelector(".pwa-dlg")?.remove();
  const title = k === "inapp" ? "브라우저로 열어 주세요" : k === "ios" ? "홈 화면에 추가하는 법" : "앱으로 설치하는 법";
  const jump = k === "inapp" && SAFARI_JUMP && !failed;
  const d = document.createElement("div");
  d.className = "pwa-dlg"; d.setAttribute("role", "dialog"); d.setAttribute("aria-modal", "true"); d.setAttribute("aria-label", title);
  d.innerHTML = `<div class="pwa-box">
    <div class="pwa-h"><img src="${ICON}" alt="" width="40" height="40"><div><b>${title}</b><span>${NAME}을 앱처럼 쓰는 방법이에요</span></div></div>
    ${stepsHTML(steps(k))}
    ${jump ? `<button type="button" class="pwa-close pwa-safari">${COMPASS} Safari로 바로 열기</button>` : ""}
    ${k === "inapp" ? `<button type="button" class="pwa-close sub pwa-copy">${LINK} 주소 복사</button>` : ""}
    <button type="button" class="pwa-close pwa-ok${jump ? " sub" : ""}">${jump ? "닫기" : "확인"}</button></div>`;
  document.body.appendChild(d);
  const close = () => { d.remove(); removeEventListener("keydown", esc); };
  const esc = e => { if (e.key === "Escape") close(); };
  d.addEventListener("click", e => { if (e.target === d) close(); });
  d.querySelector(".pwa-ok").onclick = close;
  addEventListener("keydown", esc);
  const sf = d.querySelector(".pwa-safari");
  if (sf) sf.onclick = () => { close(); tryOutside(); };
  const cp = d.querySelector(".pwa-copy");
  if (cp) cp.onclick = async () => { const u = location.href.split("#")[0]; try { await navigator.clipboard.writeText(u); cp.textContent = "주소를 복사했어요"; } catch (e) { cp.textContent = u; } };
  d.querySelector(".pwa-ok").focus();
}

export async function openInstall(pwa, where = "foot") {
  P = pwa || P;
  const k = kind();
  log(`pwa·버튼·${k}·${where}`);
  if (k === "prompt") {
    const ev = P.prompt; P.prompt = null;
    try { ev.prompt(); const r = await ev.userChoice; log("pwa·선택·" + (r && r.outcome || "?")); if (r && r.outcome === "accepted") removeBar(); else refresh(); }
    catch (e) { guide(AND ? "android" : "pc"); }
    return;
  }
  if (k === "inapp" && IOS && META) { pointGuide(); return; }   // 아이폰 인스타·페이스북: 오른쪽 위 ⋯ 짚어 주기
  if (k === "inapp" && tryOutside()) return;   // 카톡·안드로이드·아이폰 iOS 17+ 그 밖의 앱 안 → 바로 바깥 브라우저로, 안 넘어가면 안내 창
  guide(k);
}
