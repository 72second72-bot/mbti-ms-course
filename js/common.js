// ===== 모든 페이지 공통: 사이트 이름, 위쪽 메뉴, 아래쪽 안내·테마, 데이터 읽기 =====
import {log} from "/js/stats.js";
import "/js/outlink.js";
import {initPwa} from "/js/pwa.js";   // 홈 화면 앱(PWA): 서비스 워커 + 바닥글 '앱으로 설치' 링크 + 화면 아래 설치 띠(pwa_ui.js) (2026-12-31)
import {watchStamps} from "/js/stamp.js";
export {log};
// 사이트 이름·주소를 바꾸려면 여기 SITE와 tools/site.json 두 곳만 고치면 됨
export const SITE={name:"MBTI 석사과정",url:"https://mbti-ms-course.vercel.app",insta:"mbti_ms.course",blog:"https://mbti-ms.tistory.com",mail:""};

export const TYPES=["ISTJ","ISFJ","INFJ","INTJ","ISTP","ISFP","INFP","INTP","ESTP","ESFP","ENFP","ENTP","ESTJ","ESFJ","ENFJ","ENTJ"];
export const GROUPS={NT:"분석가형",NF:"외교관형",SJ:"관리자형",SP:"탐험가형"};
export const AXES=[["E","I","외향","내향"],["S","N","감각","직관"],["T","F","사고","감정"],["J","P","판단","인식"]];
export function group(t){return t[1]==="N"?(t[2]==="T"?"NT":"NF"):(t[3]==="J"?"SJ":"SP")}

const cache={};
export async function data(name){
  if(!cache[name]) cache[name]=fetch(`/data/${name}.json`).then(r=>r.json());
  return cache[name];
}
// 선 아이콘 (img/i/*.svg, 글자색을 따라감) / 형광펜 동그라미 안 아이콘
export const ic=n=>`<i class="ic" style="--i:url(/img/i/${n}.svg)" aria-hidden="true"></i>`;
export const bub=(n,c="y")=>`<span class="bub hl-${c}">${ic(n)}</span>`;
export const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
// 문장 속 강조 표시: **굵게** → 굵은 글씨, __밑줄__ → 형광펜 밑줄 (data/types.json)
export const md=t=>esc(t).replace(/\*\*(.+?)\*\*/g,'<b class="kb">$1</b>').replace(/__(.+?)__/g,'<u class="ul">$1</u>');
export const plain=t=>String(t).replace(/\*\*|__/g,"");
export const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a};

// 내 유형 기억 (이 브라우저에만 저장)
export function myType(){try{return localStorage.getItem("myType")||"";}catch(e){return ""}}
export function setMyType(t){try{localStorage.setItem("myType",t);}catch(e){}}
// 내 검사 기록 (2026-11-04): 이 기기 브라우저에만 저장, 서버로 보내지 않음. 최근 30개
const HKEY="mbti_history";
export function getHistory(){try{const h=JSON.parse(localStorage.getItem(HKEY)||"[]");return Array.isArray(h)?h:[];}catch(e){return [];}}
export function addHistory(r){const h=getHistory(); h.unshift(r); try{localStorage.setItem(HKEY,JSON.stringify(h.slice(0,30)));}catch(e){} return r;}
export function delHistory(id){const h=id?getHistory().filter(r=>r.id!==id):[]; try{localStorage.setItem(HKEY,JSON.stringify(h));}catch(e){}}
export function getNick(){try{return localStorage.getItem("mbti_nick")||"";}catch(e){return "";}}
export function setNick(n){try{n?localStorage.setItem("mbti_nick",n):localStorage.removeItem("mbti_nick");}catch(e){}}

// 상단 메뉴 (2026-11-11 정리, 내팔내본 B안처럼): 큰 메뉴 5개 + 아래 줄 작은 탭. 로고 = 로비(홈)
// 2026-11-11 운영자 요청 '대학원·석사과정에 어울리게': 입학시험·도서관·공동 연구·과방·학술지 + 작은 탭 앞에 건물 이름(DEPT)
const NAV=[
  ["입학시험","/test.html","pencil",[["/test.html","정규 시험 60문항"],["/test.html?quick=1","수시 시험 20문항"],["/records.html","내 성적 기록부"]]],
  ["공동 연구","/match.html","heart",[["/match.html","1:1 궁합 연구"],["/group.html","우리 모임 연구"],["/love.html","연애 연구실"],["/saju.html","사주학과 공동 연구"]]],
  ["연구실","/games.html","spark",[["/games.html","전체 연구실"],["/guess.html","상황 퀴즈"],["/dayquest.html","하루 생존기"],["/speed.html","스피드 감별"],["/balance.html","밸런스 토론"],["/career.html","진로 상담실"],["/diploma.html","학위 수여식"]],["/games.html","/lab.html"]],
  ["도서관","/types/","book",[["/types/","16유형 학위논문"],["/today/","오늘의 세미나"],["/today/#debate","오늘의 토론"],["/rank/","학회 발표 (순위·이유)"]],["/types/","/today/","/rank/"]],
  ["학술지","/notes/","clipboard",[["/notes/","전체 호"],["/notes/?s=seminar","오늘의 세미나"],["/notes/?s=rank","순위·이유"],["/notes/?s=life","생활 연구"],["/notes/?s=pair","궁합 관찰 기록"]],["/notes/"]],
];
const DEPT=["입학처","공동연구소","대학원 연구동","중앙도서관","학술지 편집실"];
// 건물마다 다른 분위기 (2026-11-12 운영자 '다 똑같아 단조로움'): body[data-sec]로 색·배경 무늬·머리 모양이 달라짐 (css 맨 끝)
const SEC=["exam","co","lab","lib","jnl"];
function navNow(path){
  const full=path+location.search+(location.hash==="#debate"?"#debate":"");
  const g=NAV.findIndex(([,,,sub,pre])=>sub.some(([h])=>h.split("?")[0]===path)||(pre||[]).some(p=>path.startsWith(p)));
  if(g<0) return [-1,-1];
  const sub=NAV[g][3]; let s=sub.findIndex(([h])=>h===full); if(s<0) s=sub.findIndex(([h])=>h.split("?")[0]===path&&!h.includes("?")); if(s<0&&g===3) s=sub.findIndex(([h])=>path.startsWith(h));
  return [g,s];
}
// 화면 바꿈을 부드럽게 (2026-11-21 운영자 '화면(탭) 전환 더 자연스럽게'): 페이지 사이는 css @view-transition(머리 메뉴는 제자리, 본문만 살짝 페이드),
// 링크에 손가락·마우스를 올리면 다음 페이지를 미리 받아 둠(prefetch는 HTML만 받고 실행 안 해서 통계에 안 잡힘), 같은 페이지 안 탭은 vt()·.vt-ready 애니메이션
export const vt=fn=>{ if(document.startViewTransition&&!matchMedia("(prefers-reduced-motion: reduce)").matches) document.startViewTransition(fn); else fn(); };
function prefetchLinks(){
  try{
    if(!(HTMLScriptElement.supports&&HTMLScriptElement.supports("speculationrules"))||document.querySelector('script[type="speculationrules"]')) return;
    const s=document.createElement("script"); s.type="speculationrules";
    s.textContent=JSON.stringify({prefetch:[{where:{and:[{href_matches:"/*"},{not:{href_matches:"/manage.html"}},{not:{href_matches:"/blogkit/*"}}]},eagerness:"moderate"}]});
    document.head.appendChild(s);
  }catch(e){}
}
// 휴대폰 작은 탭 줄 자리 지키기 (2026-11-21 운영자 '우리 모임 연구·연애 연구실·스피드 감별… 누르면 화면이 옆으로 밀린다'):
// 옆으로 밀어서 누른 탭이 새 페이지에서 맨 앞으로 되돌아가며 줄이 휙 밀리고, 지금 탭은 화면 밖에 숨었음.
// 같은 건물 안에서 옮기면 보던 자리 그대로, 처음 들어오면 지금 탭이 보이게 가운데로. 첫 화면 그리기 전에 정해서 움직임 없음
function keepSubnav(top,gi){
  const sw=top.querySelector(".subnav .wrap"); if(!sw) return;
  let x=null; try{ const s=JSON.parse(sessionStorage.getItem("mbti_snx")||"null"); if(s&&s.g===gi) x=s.x; }catch(e){}
  if(x!=null) sw.scrollLeft=x;
  const on=sw.querySelector('a[aria-current="page"]');
  if(on){ const r=on.getBoundingClientRect(), c=sw.getBoundingClientRect();
    if(r.left<c.left||r.right>c.right) sw.scrollLeft+=r.left-c.left-(c.width-r.width)/2; }
  const save=()=>{ try{ sessionStorage.setItem("mbti_snx",JSON.stringify({g:gi,x:Math.round(sw.scrollLeft)})); }catch(e){} };
  addEventListener("pagehide",save); sw.addEventListener("click",save);
}
export function chrome(){
  const path=location.pathname.replace(/index\.html$/,"");
  const top=document.createElement("header"); top.className="top";
  const [gi,si]=navNow(path);
  top.innerHTML=`<div class="wrap"><a class="logo" href="/">${ic("cap")}${SITE.name}<small>M.S. in Personality</small></a><nav class="menu">${
    NAV.map(([t,h,i],k)=>`<a href="${h}"${k===gi?' aria-current="page"':""}>${ic(i)}<span>${t}</span></a>`).join("")}</nav><div class="sns"><a class="igbtn blogbtn" href="${SITE.blog}/" target="_blank" rel="noopener" aria-label="블로그 · MBTI 석사과정 연구 노트" title="블로그 · MBTI 석사과정 연구 노트">${ic("blog")}</a><a class="igbtn" href="https://www.instagram.com/${SITE.insta}/" target="_blank" rel="noopener" aria-label="인스타그램 @${SITE.insta}" title="인스타그램 @${SITE.insta}">${ic("insta")}</a></div></div>${
    gi>=0?`<nav class="subnav"><div class="wrap"><span class="sn-dept">${DEPT[gi]}</span>${NAV[gi][3].map(([h,t],k)=>`<a href="${h}"${k===si?' aria-current="page"':""}>${t}</a>`).join("")}</div></nav>`:""}`;
  document.body.prepend(top);
  if(gi>=0) document.body.dataset.sec=SEC[gi];
  keepSubnav(top,gi);
  if(document.querySelector(".debate")) import("/js/debate.js");
  // 오늘의 세미나/토론: 위 작은 탭으로 바꿈 (페이지 안 탭 버튼은 숨김, #debate면 토론)
  const tt=document.querySelector(".ttabs");
  if(tt){ const sync=()=>{ const d=location.hash==="#debate"; tt.querySelector(`[data-t="${d?"deb":"sem"}"]`)?.click(); if(d) history.replaceState(null,"","#debate");
      top.querySelectorAll(".subnav a").forEach(a=>{ const on=a.getAttribute("href")===(d?"/today/#debate":"/today/"); on?a.setAttribute("aria-current","page"):a.removeAttribute("aria-current"); }); };
    addEventListener("hashchange",sync); if(location.hash==="#debate") setTimeout(sync,0);
    document.querySelectorAll("[data-go]").forEach(b=>b.addEventListener("click",()=>setTimeout(sync,0)));
    top.querySelectorAll('.subnav a[href="/today/"]').forEach(a=>a.onclick=e=>{ if(location.pathname.startsWith("/today/")){ e.preventDefault(); history.replaceState(null,"",location.pathname); sync(); } }); }
  const f=document.createElement("footer");
  f.innerHTML=`<div class="wrap">
    <div class="snscards"><a class="igcard" href="https://www.instagram.com/${SITE.insta}/" target="_blank" rel="noopener"><span class="igi">${ic("insta")}</span><span><b>@${SITE.insta}</b><small>매일 세미나 · 밸런스 토론 · 릴스</small></span><span class="igf">팔로우</span></a>
    <a class="igcard blogcard" href="${SITE.blog}/" target="_blank" rel="noopener"><span class="igi">${ic("blog")}</span><span><b>연구 노트 블로그</b><small>순위 · 16유형 · 궁합 · 생활 연구</small></span><span class="igf">구독</span></a></div>
    <div>${SITE.name}은 재미로 보는 성격 유형 검사 사이트예요. 공식 MBTI® 검사가 아니며, 결과는 참고용입니다. MBTI는 The Myers-Briggs Company의 등록상표입니다.</div>
    <div class="foot-links" style="margin-top:6px">답 하나하나는 서버로 보내지 않고, 결과 유형 같은 익명 통계만 남아요. <a href="/notes/">학술지</a> · <a href="/privacy.html">개인정보처리방침</a> · 인스타그램 <a href="https://www.instagram.com/${SITE.insta}/" target="_blank" rel="noopener">@${SITE.insta}</a> · <a href="${SITE.blog}/" target="_blank" rel="noopener">블로그</a></div>
    <div class="foot-theme"><span class="small">화면</span><div class="theme-seg" role="radiogroup" aria-label="화면 테마">${[["light","밝게"],["dark","어둡게"],["system","시스템"]].map(([v,t])=>`<label><input type="radio" name="theme" value="${v}"><span>${t}</span></label>`).join("")}</div></div>
  </div>`;
  document.body.append(f);
  initPwa();
  adminDoor(f.querySelector(".foot-theme > .small"),f.querySelector(".wrap"));
  let saved; try{saved=localStorage.getItem("theme");}catch(e){}
  const cur=saved==="dark"||saved==="system"?saved:"light";
  f.querySelector(`input[value=${cur}]`).checked=true;
  f.querySelectorAll("input[name=theme]").forEach(r=>r.onchange=()=>{
    if(r.value==="system") document.documentElement.removeAttribute("data-theme"); else document.documentElement.setAttribute("data-theme",r.value);
    try{localStorage.setItem("theme",r.value);}catch(e){}
  });
}

// 관리자 숨은 문 (2026-10-16, 내팔내본과 같은 방식): 맨 아래 '화면' 글자를 3초 안에 5번 누르면 관리자 페이지
// 들어가도 비밀번호가 있어야 하므로 보안 장치가 아니라 바로가기일 뿐. 관리자 로그인한 기기엔 바닥글에 '관리' 글자
function adminDoor(lab,foot){
  if(lab){ let n=0,t=0; lab.addEventListener("click",()=>{ const now=Date.now(); n=now-t<3000?n+1:1; if(n===1) t=now; if(n>=5){ n=0; location.href="/manage.html"; } }); }
  let dev=false; try{dev=localStorage.getItem("mbti_admin_dev")==="1";}catch(e){}
  if(dev) foot.insertAdjacentHTML("beforeend",`<p class="admin-door"><a href="/manage.html">관리</a></p>`);
}

export function toast(msg){
  let t=document.querySelector(".toast"); if(!t){t=document.createElement("div");t.className="toast";document.body.append(t);}
  t.textContent=msg; t.classList.add("on"); clearTimeout(t._h); t._h=setTimeout(()=>t.classList.remove("on"),1800);
}
// 공유: 휴대폰이면 공유 창, 아니면 링크 복사
export async function share(title,text,url){
  log("share",{target:"share"});
  if(navigator.share){try{await navigator.share({title,text,url});return;}catch(e){if(e.name==="AbortError")return;}}
  copy(url);
}
export async function copy(url){
  log("share",{target:"copy"});
  try{await navigator.clipboard.writeText(url);toast("링크를 복사했어요");}
  catch(e){prompt("아래 링크를 복사하세요",url);}
}

chrome(); prefetchLinks(); setTimeout(()=>document.documentElement.classList.add("vt-ready"),400);
// 방문 세 가지 (2026-10-16): 모든 열람 / 같은 기기 하루 첫 방문(new_today, 한국 날짜) / 처음 온 기기(revisit=false)
let firstToday=true;
try{ const d=new Date(Date.now()+9*3600000).toISOString().slice(0,10); firstToday=localStorage.getItem("mbti_lastVisit")!==d; localStorage.setItem("mbti_lastVisit",d); }catch(e){}
// 검사 페이지는 빠른/정밀을 나눠 기록 → 관리자에서 '검사 페이지 열람 대비 완료율' (2026-10-20)
log("visit",{new_today:firstToday,...(location.pathname==="/test.html"&&new URLSearchParams(location.search).has("quick")?{page:"/test.html?quick"}:{})});
// 스크롤하면 카드·제목이 살짝 떠오르며 나타남 (2026-11-12 운영자 '사이트 전반 단조로움'). 움직임 줄이기 설정이면 안 함
(()=>{ if(matchMedia("(prefers-reduced-motion: reduce)").matches||!("IntersectionObserver" in window)) return;   // 휴대폰 깜빡임(2026-11-12 제보) → 움직임 없이 투명도만 + 아이콘 레이어 분리로 고침
  const sel="main h2, main .card, main .game, main .tile, main .note-pin, main .bldg, main .jobc, main .bubbles p, main ul.checks li, main .icard, main .ncard, main .pt-row, main .idcard";
  const io=new IntersectionObserver(es=>es.forEach(e=>{ if(e.isIntersecting){ e.target.classList.add("in"); io.unobserve(e.target); } }),{rootMargin:"0px 0px -6% 0px"});
  const go=()=>{ const vh=innerHeight; document.querySelectorAll(sel).forEach((el,i)=>{ if(el.classList.contains("rv")) return; if(el.getBoundingClientRect().top<vh) return; el.classList.add("rv"); el.style.transitionDelay=(i%4)*60+"ms"; io.observe(el); }); };
  addEventListener("load",go); setTimeout(go,600); })();

// 사각 직인 도장 (2026-11-13): 예전 동그라미 .stamp를 바꾸고, 나중에 그려지는 결과 화면도 지켜봄
if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",watchStamps); else watchStamps();
