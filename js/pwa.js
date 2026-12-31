// ===== 홈 화면 앱(PWA) 바탕 (2026-12-31 운영자 'MBTI PWA 만들기' → '내팔내본처럼 홈 화면에 추가 반영') =====
// common.js가 불러옴(첫 화면과 같이 실행되므로 작게 유지): 서비스 워커(/sw.js) 등록 + 설치 신호(beforeinstallprompt) 잡아 두기
// + 바닥글 '앱으로 설치' 링크. 화면 아래 설치 띠·안내 창은 js/pwa_ui.js — 첫 화면이 다 뜬 뒤 쉬는 틈에 불러옴
// 홈 화면 앱으로 연 화면·관리자·시험 보는 중(test.html)·블로그 도구(blogkit)에서는 띠를 띄우지 않음(바닥글 링크는 시험 화면에도 있음)
import {log} from "/js/stats.js";

export const PWA = {prompt: null};
export const isApp = () => { try { return matchMedia("(display-mode: standalone)").matches || navigator.standalone === true; } catch (e) { return false; } };
addEventListener("beforeinstallprompt", e => { e.preventDefault(); PWA.prompt = e; document.dispatchEvent(new Event("mbti-installable")); });
addEventListener("appinstalled", () => { PWA.prompt = null; document.dispatchEvent(new Event("mbti-installed")); log("visit", {page: "pwa·설치", new_today: false}); });

const ui = () => import("/js/pwa_ui.js");
const later = f => ("requestIdleCallback" in window ? requestIdleCallback(f, {timeout: 2500}) : setTimeout(f, 1200));
const NOBAR = /^\/(manage\.html|test\.html|blogkit\/|offline\.html)/;

// common.js가 바닥글을 그린 뒤 부름
export function initPwa() {
  if ("serviceWorker" in navigator && window.isSecureContext) {
    const reg = () => navigator.serviceWorker.register("/sw.js").catch(() => {});
    document.readyState === "complete" ? reg() : addEventListener("load", reg, {once: true});
  }
  if (isApp() || /^\/manage\.html/.test(location.pathname)) return;
  const row = document.querySelector("footer .foot-links");
  if (row && !row.querySelector(".pwa-foot")) {
    row.insertAdjacentHTML("beforeend", ' · <a class="pwa-foot" href="#" role="button">앱으로 설치</a>');
    row.querySelector(".pwa-foot").onclick = e => { e.preventDefault(); ui().then(m => m.openInstall(PWA, "foot")).catch(() => {}); };
  }
  if (NOBAR.test(location.pathname)) return;
  const start = () => later(() => ui().then(m => m.initPwaUI(PWA)).catch(() => {}));
  document.readyState === "complete" ? start() : addEventListener("load", start, {once: true});
}
