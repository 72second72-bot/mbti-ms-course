// ===== 관리자 통계 (manage.html): Supabase mbti.get_stats / get_records / purge_before + 인스타 현황 =====
import {rpc} from "/js/stats.js";
import {esc,TYPES,GROUPS,group,bub,ic,toast} from "/js/common.js";
const $=s=>document.querySelector(s), dash=$("#dash");
let pw=""; try{pw=sessionStorage.getItem("mbti_admin")||"";}catch(e){}
let period="7d";
const PERIODS=[["today","오늘"],["7d","7일"],["30d","한 달"],["365d","1년"],["all","전체"]];
const GAME={guess:"상황 퀴즈",dayquest:"하루 생존기",speed:"스피드 감별",balance:"밸런스 게임",match:"궁합",group:"우리 모임 연구",love:"연애 연구실",career:"진로 연구실",diploma:"학위 수여식",saju:"MBTI × 사주"};
const KIND={visit:"방문",test:"검사",game:"게임",share:"공유"};
const TARGET={share:"공유하기",copy:"링크 복사",image:"이미지 저장",story:"스토리 저장"};
const GC={NT:"var(--nt)",NF:"var(--nf)",SJ:"var(--sj)",SP:"var(--sp)"};
const n=x=>(x||0).toLocaleString("ko-KR");
const kst=t=>new Date(t).toLocaleString("ko-KR",{timeZone:"Asia/Seoul",month:"numeric",day:"numeric",hour:"2-digit",minute:"2-digit"});

async function call(fn,body){
  const r=await rpc(fn,body); const j=await r.json().catch(()=>null);
  if(!r.ok) throw new Error(j?.message||("오류 "+r.status));
  // 보안 보강 4차(supabase/mbti_update_3.sql, 2026-11-24): 틀리면 에러 대신 {error:"pw"|"locked"} (purge_before는 -1/-2)
  if(j&&j.error==="locked"||j===-2) throw new Error("비밀번호를 여러 번 틀려서 10분 동안 잠겼어요. 잠시 뒤에 다시 해 주세요.");
  if(j&&j.error==="pw"||j===-1) throw new Error("비밀번호가 맞지 않아요");
  return j;
}
$("#login").onsubmit=async e=>{
  e.preventDefault(); pw=$("#pw").value; $("#lmsg").textContent="확인 중…";
  try{ await load(); try{sessionStorage.setItem("mbti_admin",pw); localStorage.setItem("mbti_admin_dev","1");}catch(e){} }catch(err){ $("#lmsg").textContent=/잠겼/.test(err.message)?err.message:/비밀번호/.test(err.message)?"비밀번호가 맞지 않아요.":"연결 실패: "+err.message; }
};
if(pw) load().catch(()=>{});

async function load(){
  const S=await call("get_stats",{pw,period});
  $("#login").hidden=true; dash.hidden=false;
  let P=null; try{P=await (await fetch("/today/post.json?"+Date.now())).json();}catch(e){}
  let E=null; try{E=await (await fetch("/engage/today.json?"+Date.now())).json();}catch(e){}
  let A=null; try{A=await call("get_ads",{pw,period});}catch(e){A={err:e.message};}   // 광고 클릭 (supabase/mbti_update_1.sql 실행 뒤부터)
  let V=null; try{V=await call("get_visits",{pw,period});}catch(e){}   // 방문 세 가지 (supabase/mbti_update_2.sql 실행 뒤부터)
  let L=null; try{L=await call("get_log",{pw,period});}catch(e){L={err:e.message};}   // 이용 기록 (supabase/mbti_update_3.sql 실행 뒤부터)
  render(S,P,E,A,V,L);
}

// 오늘 들러 볼 게시물: 링크 열어 직접 댓글·팔로우 (자동으로 하지 않음 — 인스타 규칙)
function engage(E){
  const sec=(k,acc,lab)=>{const L=E.lists[k]||[]; return `<details class="eng" ${k==="mbti"?"open":""}><summary><b>${lab}</b> <span class="muted small">@${acc} 계정으로 · ${L.length}개</span></summary>
    ${L.map(x=>`<div class="eng-row"><div class="eng-meta"><span class="chip">#${esc(x.tag)}</span> ♥ ${n(x.likes)} · 💬 ${n(x.comments)} · ${x.hours}시간 전</div>
      <p class="eng-cap">${esc(x.cap)}</p>
      ${x.ideas.map(t=>`<div class="eng-idea"><span>${esc(t)}</span><button class="linkbtn" data-copy="${esc(t)}">복사</button></div>`).join("")}
      <a class="btn sm" href="${esc(x.url)}" target="_blank" rel="noopener">게시물 열기 →</a></div>`).join("")||`<p class="muted small">오늘은 고를 만한 게시물이 없어요.</p>`}</details>`;};
  return `<p class="muted small">링크를 열고 마음에 드는 게시물에 <b>직접</b> 댓글을 달고 팔로우해 주세요. 댓글 예시는 게시물을 보고 살짝 바꿔 쓰면 더 자연스러워요. 하루 10분, 10~15개면 충분해요.</p>
    ${sec("mbti","mbti_ms.course","MBTI 석사과정")}${sec("saju","naepalnaebon_official","내팔내본")}`;
}
document.addEventListener("click",e=>{const b=e.target.closest("[data-copy]"); if(!b) return; navigator.clipboard?.writeText(b.dataset.copy).then(()=>{b.textContent="복사됨 ✓";});});

// 통계 1~8 + 들러 볼 게시물을 탭으로 나눠 보기 (2026-10-14). 마지막으로 본 탭은 브라우저에 기억
function sectionTabs(){
  const hs=[...dash.querySelectorAll(":scope > h2")]; if(!hs.length) return;
  const bar=document.createElement("div"); bar.className="stabs";
  const secs=hs.map((h,i)=>{
    const box=document.createElement("section"); box.className="ssec"; h.before(box);
    let el=h; const nodes=[];
    while(el&&!(el!==h&&el.tagName==="H2")){ if(!el.querySelector?.("#logout")) nodes.push(el); el=el.nextElementSibling; }
    nodes.forEach(x=>box.append(x));
    const b=document.createElement("button"); b.innerHTML=h.innerHTML.replace(/<span class="muted small">.*<\/span>/,""); b.dataset.i=i; bar.append(b);
    return box;
  });
  secs[0].before(bar);
  let cur=0; try{cur=Math.min(secs.length-1,+localStorage.getItem("mbti_admin_tab")||0);}catch(e){}
  const show=i=>{secs.forEach((x,k)=>x.hidden=k!==i); bar.querySelectorAll("button").forEach((b,k)=>{b.classList.toggle("on",k===i); if(k===i) b.scrollIntoView({inline:"center",block:"nearest"});}); try{localStorage.setItem("mbti_admin_tab",i);}catch(e){}};
  bar.onclick=e=>{const b=e.target.closest("button"); if(b) show(+b.dataset.i);};
  show(cur);
}

// 막대그래프 (한 계열, 막대마다 마우스를 올리면 값)
function bars(rows,{h=150,label=r=>r.t,color="var(--ink)"}={}){
  if(!rows.length) return `<p class="muted small">기록이 아직 없어요.</p>`;
  const max=Math.max(1,...rows.map(r=>r.v)), W=Math.max(rows.length*14,300), bw=W/rows.length;
  return `<div class="chart"><svg viewBox="0 0 ${W} ${h+22}" preserveAspectRatio="none" style="width:100%;height:${h+22}px">
    <line x1="0" y1="${h}" x2="${W}" y2="${h}" stroke="var(--line)"/>
    ${rows.map((r,i)=>{const bh=r.v/max*(h-14); return `<g><rect class="hit" x="${i*bw}" y="0" width="${bw}" height="${h}" fill="transparent"><title>${esc(label(r))}: ${n(r.v)}</title></rect>
      <rect x="${i*bw+1}" y="${h-bh}" width="${Math.max(bw-2,1)}" height="${bh}" rx="${Math.min(4,bw/3)}" fill="${color}" pointer-events="none"/></g>`}).join("")}
  </svg><div class="axis"><span>${esc(label(rows[0]))}</span><span>최대 ${n(max)}</span><span>${esc(label(rows[rows.length-1]))}</span></div></div>`;
}
const hbars=(obj,names={},colorOf=()=>"var(--ink)")=>{
  const rows=Object.entries(obj||{}).sort((a,b)=>b[1]-a[1]); if(!rows.length) return `<p class="muted small">기록이 아직 없어요.</p>`;
  const max=Math.max(...rows.map(r=>r[1])), tot=rows.reduce((s,r)=>s+r[1],0);
  return `<table class="hb">${rows.map(([k,v])=>`<tr><th>${esc(names[k]||k)}</th><td><i style="width:${v/max*100}%;background:${colorOf(k)}"></i></td><td class="num">${n(v)} <span class="muted">${Math.round(v/tot*100)}%</span></td></tr>`).join("")}</table>`;
};

// 방문 세 가지 (2026-10-16): 모든 열람 / 같은 기기 하루 1번 / 같은 기기 누적 1번
function visitCards(V,T){
  const c=(l,v,sub,cl)=>`<div class="card vc hl-${cl}"><p class="caption">${l}</p><b>${n(v)}</b><small>${sub}</small></div>`;
  if(!V) return `<p class="muted small">'하루 1번' 숫자는 Supabase에 <b>supabase/mbti_update_2.sql</b>을 실행하면 보여요. 지금은 페이지 본 횟수 ${n(T.visit)} · 처음 온 기기 ${n(T.new_visit)}</p>`;
  const td=V.today||{};
  return `<div class="vcs">${c("① 페이지 본 횟수",V.pv,`새로고침·재접속 모두 · 오늘 ${n(td.pv)}`,"y")}${c("② 방문자 (하루 1번)",V.daily,`같은 기기는 하루 1번 · 오늘 ${n(td.daily)}`,"p")}${c("③ 처음 온 기기 (누적 1번)",V.first,`같은 기기는 처음 한 번만 · 오늘 ${n(td.first)}`,"m")}</div>
  ${V.daily_since?`<p class="muted small">② 하루 1번 기준은 ${kst(V.daily_since)}부터 세기 시작했어요. 휴대폰·PC, 브라우저가 다르면 다른 기기로 세요.</p>`:""}`;
}

// 광고(쿠팡) 버튼 클릭 (js/outlink.js가 kind='ad'로 기록, 2026-10-16)
function adSection(A,T,unitLab){
  const head=`<h2><span class="n hl-p">광고</span>광고(쿠팡) 버튼 클릭</h2>`;
  if(!A||A.err) return head+`<p class="muted small">아직 광고 통계를 볼 수 없어요. Supabase에 <b>supabase/mbti_update_1.sql</b>을 한 번 실행하면 그때부터 세기 시작해요.${A&&A.err?`<br><span class="bad">${esc(A.err)}</span>`:""}</p>`;
  const rate=A.visit?(A.total/A.visit*100).toFixed(1):"0";
  return head+`<div class="kpis">
    <div class="kpi hl-p">${bub("link","p")}<span>광고 클릭</span><b>${n(A.total)}</b><small>방문 ${n(A.visit)}번 중 ${rate}%</small></div>
    <div class="kpi hl-y">${bub("phone","y")}<span>휴대폰 / PC</span><b>${n(A.device.mobile||0)} / ${n(A.device.pc||0)}</b><small>관리자 등록 기기는 세지 않아요</small></div></div>
  ${A.total?`${bars(A.series.map(r=>({t:r.t,v:r.n})),{label:unitLab,h:90})}
  <div class="grid2"><div class="card"><p class="caption">어느 자리에서 눌렀나</p>${hbars(A.place)}</div>
  <div class="card"><p class="caption">어떤 물건을 눌렀나</p>${hbars(A.item)}</div></div>
  <div class="grid2" style="margin-top:12px"><div class="card"><p class="caption">누른 페이지</p>${hbars(A.page)}</div>
  <div class="card"><p class="caption">어디서 온 사람이 눌렀나</p>${hbars(A.src,{direct:"직접·북마크",app:"홈 화면 앱",instagram:"인스타그램",kakao:"카카오톡",naver:"네이버",google:"구글",other:"기타"})}</div></div>
  <p class="caption" style="margin-top:14px">최근 클릭</p><table class="tbl"><tr><th>시각</th><th>자리</th><th>물건</th><th>기기</th></tr>${A.recent.map(x=>`<tr><td class="num">${kst(x.at)}</td><td>${esc(x.place||"")}</td><td>${esc(x.item||"")}</td><td>${x.device==="mobile"?"휴대폰":x.device==="pc"?"PC":""}</td></tr>`).join("")}</table>`
  :`<p class="muted small">이 기간에는 아직 광고 클릭이 없어요.</p>`}
  <p class="muted small">실제 주문·수익은 쿠팡 파트너스 → 리포트에서 확인해요. 여기 숫자는 '버튼을 누른 횟수'예요.</p>`;
}

// 검사 완료율: 검사 페이지 열람(정밀 /test.html, 빠른 /test.html?quick) 대비 완료 (2026-10-20부터 빠른 검사 열람을 따로 셈)
function testRate(S,T){
  const pg=Object.fromEntries((S.pages||[]).map(p=>[p.page,p.n])), fv=pg["/test.html"]||0, qv=pg["/test.html?quick"]||0, fd=T.test-T.quick, pc=(a,b)=>b?Math.round(a/b*100)+"%":"-";
  return `정밀 ${n(fd)}/${n(fv)} 열람 (${pc(fd,fv)}) · 빠른 ${n(T.quick)}/${n(qv)} (${pc(T.quick,qv)})`;
}

// ===== 이용 기록 (2026-12-01 운영자 '검사·궁합·MBTI×사주 기록을 내팔내본처럼'): 개인정보 없이 결과만 한 건씩 + '결과 보기' =====
// '결과 보기'는 ?adm=1을 붙여 열어서 통계에 안 잡힘(stats.js statsOn). 링크에 넣는 값은 모두 형식 확인(유형 4글자·숫자)
const LCAT=[["all","전체"],["test","검사"],["match","궁합"],["saju","MBTI × 사주"],["group","모임"],["love","연애"],["career","진로"],["diploma","학위증"],["play","게임"]];
const REL={lover:"연인",friend:"친구",coworker:"동료"};
const SRC={direct:"직접",app:"앱",instagram:"인스타",kakao:"카톡",naver:"네이버",google:"구글",daum:"다음",facebook:"페이스북",youtube:"유튜브"};
const isT=t=>/^[EI][SN][TF][JP]$/.test(t||"");
const lcat=r=>r.kind==="test"?"test":["match","saju","group","love","career","diploma"].includes(r.game)?r.game:"play";
function logRow(r){
  const d=r.detail||{}, c=lcat(r); let what="", href="";
  if(c==="test"){ const p=Array.isArray(r.pct)&&r.pct.length===4&&r.pct.every(x=>Number.isInteger(x))?r.pct:null;
    what=`<b>${esc(r.type||"?")}</b> ${r.quick?"수시 20문항":"정규 60문항"}${p?` <span class="muted">E${p[0]}·S${p[1]}·T${p[2]}·J${p[3]}</span>`:""}`;
    if(isT(r.type)) href=`/types/${r.type}.html?adm=1${p?"#p="+p.join("-"):""}`; }
  else if(c==="match"){ const rel=REL[d.rel]?d.rel:"";
    what=`<b>${esc(r.type||"?")} × ${esc(r.result||"?")}</b>${rel?" · "+REL[rel]:""}${r.score!=null?` · <b>${n(r.score)}점</b>`:""}`;
    if(isT(r.type)&&isT(r.result)) href=`/match.html?adm=1#${r.type}-${r.result}${rel&&rel!=="lover"?"-"+rel:""}`; }
  else if(c==="saju"){ what=`<b>${esc(r.type||"?")} × ${esc(d.stem||"")}${d.kr?"("+esc(d.kr)+")":""}</b> · 싱크로율 ${r.score!=null?n(r.score)+"%":"?"} <span class="muted">${esc(r.result||"")}</span>`; }
  else if(c==="group"){ const ts=(Array.isArray(d.types)?d.types:[]).filter(isT).slice(0,10);
    what=`${ts.length?ts.length+"명 · ":""}<b>${esc(r.result||"")}</b>${r.score!=null?` · ${n(r.score)}점`:""}${ts.length?` <span class="muted">${ts.join("·")}</span>`:""}`;
    if(ts.length>=2) href=`/group.html?adm=1#g=${encodeURIComponent(ts.map(t=>"."+t).join("~"))}`; }
  else if(c==="love"){ what=`연애 유형 <b>${esc(r.result||"?")}</b>`; if(/^[A-Za-z0-9_-]{1,12}$/.test(r.result||"")) href=`/love.html?adm=1#${r.result}`; }
  else if(c==="career"||c==="diploma"){ what=`<b>${esc(r.type||"?")}</b>`; if(isT(r.type)) href=`/${c}.html?adm=1#${r.type}`; }
  else what=`${esc(GAME[r.game]||r.game||"게임")} ${r.type?"<b>"+esc(r.type)+"</b> ":""}${r.score!=null?n(r.score)+"점 ":""}<span class="muted">${esc(r.result||"")}</span>`;
  const lab=LCAT.find(x=>x[0]===c)?.[1]||"";
  return `<tr data-c="${c}"><td class="num">${kst(r.at)}</td><td>${lab}${r.via?' <span class="muted small">(공유 링크)</span>':""}</td><td>${what}</td>
    <td class="small">${r.device==="mobile"?"휴대폰":r.device==="pc"?"PC":""}${r.src?" · "+esc(SRC[r.src]||r.src):""}</td>
    <td>${href?`<a class="small" href="${href}" target="_blank" rel="noopener">결과 보기</a>`:""}</td></tr>`;
}
function logSection(L){
  const head=`<h2><span class="n hl-b">✎</span>이용 기록 <span class="muted small">(검사·궁합·사주·모임… 한 건씩, 이름·생년월일 없음)</span></h2>`;
  if(!L||L.err||!Array.isArray(L.rows)) return head+`<p class="muted small">아직 볼 수 없어요. Supabase에 <b>supabase/mbti_update_3.sql</b>을 실행하면 그때부터 쌓여요.${L&&L.err?`<br><span class="bad">${esc(L.err)}</span>`:""}</p>`;
  const R=L.rows, cnt={}; R.forEach(r=>{const c=lcat(r); cnt[c]=(cnt[c]||0)+1;});
  const top=(rows,key,k=5)=>{const m={}; rows.forEach(r=>{const x=key(r); if(x) m[x]=(m[x]||0)+1;}); return Object.entries(m).sort((a,b)=>b[1]-a[1]).slice(0,k);};
  const tm=top(R.filter(r=>lcat(r)==="match"),r=>isT(r.type)&&isT(r.result)?[r.type,r.result].sort().join(" × "):"");
  const ts=top(R.filter(r=>lcat(r)==="saju"),r=>isT(r.type)?r.type+" × "+((r.detail||{}).stem||"?"):"");
  const lst=(a,emp)=>a.length?`<ol class="small" style="margin:6px 0 0;padding-left:20px">${a.map(([k,v])=>`<li>${esc(k)} <span class="muted">${n(v)}번</span></li>`).join("")}</ol>`:`<p class="muted small">${emp}</p>`;
  return head+`<div class="kpis">${LCAT.slice(1).map(([c,l],i)=>`<div class="kpi hl-${"ypmbvoyp"[i]}"><span>${l}</span><b>${n(cnt[c]||0)}</b></div>`).join("")}</div>
  <div class="grid2" style="margin-top:12px"><div class="card"><p class="caption">많이 본 궁합 조합</p>${lst(tm,"아직 없어요")}</div>
    <div class="card"><p class="caption">많이 본 MBTI × 사주 조합</p>${lst(ts,"아직 없어요")}</div></div>
  <div class="lchips" style="display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 8px">${LCAT.map(([c,l],i)=>`<button class="btn sm ${i?"ghost":""}" data-lf="${c}">${l}${c==="all"?" "+n(R.length):cnt[c]?" "+n(cnt[c]):""}</button>`).join("")}</div>
  <div style="overflow-x:auto"><table class="tbl small" id="ltbl"><tr><th>시각</th><th>종류</th><th>결과</th><th>기기·유입</th><th></th></tr></table></div>
  <p style="margin-top:8px"><button class="btn sm ghost" id="lmore" style="display:none">더 보기</button> <span class="muted small">${R.length>=3000?"최근 3,000건까지만 보여요. 기간을 줄여 보세요.":""}</span></p>`;
}
function wireLog(L){
  const tb=$("#ltbl"); if(!tb||!L||!Array.isArray(L.rows)) return;
  let f="all", shown=100;
  const draw=()=>{ const rows=L.rows.filter(r=>f==="all"||lcat(r)===f);
    tb.innerHTML=`<tr><th>시각</th><th>종류</th><th>결과</th><th>기기·유입</th><th></th></tr>`+(rows.length?rows.slice(0,shown).map(logRow).join(""):`<tr><td colspan="5" class="muted">이 기간에는 기록이 없어요.</td></tr>`);
    $("#lmore").style.display=rows.length>shown?"":"none"; };
  dash.querySelectorAll("[data-lf]").forEach(b=>b.onclick=()=>{ f=b.dataset.lf; shown=100; dash.querySelectorAll("[data-lf]").forEach(x=>x.classList.toggle("ghost",x!==b)); draw(); });
  $("#lmore").onclick=()=>{ shown+=100; draw(); };
  draw();
}

// 홈 화면 앱 (2026-12-31): 앱으로 연 방문 = 유입 src 'app'. 설치 띠 버튼·설치 완료 기록(visit page 'pwa·…')은 페이지 목록에서 빼고 여기 모음
// (통계 서버가 페이지를 상위 20개만 돌려줘서, 'pwa·…' 기록은 그 안에 들 때만 숫자가 보임)
const isPwa=p=>/^pwa·/.test(p||"");
function appCard(S){
  const pw=(S.pages||[]).filter(p=>isPwa(p.page)), sum=re=>pw.filter(p=>re.test(p.page)).reduce((a,p)=>a+p.n,0);
  const cell=(t,v,c)=>`<div class="kpi ${c}"><span>${t}</span><b>${n(v)}</b></div>`;
  return `<div class="card" style="margin-top:12px"><p class="caption">홈 화면 앱</p><div class="kpis" style="margin:0">
    ${cell("앱으로 연 방문",(S.src||{}).app||0,"hl-m")}${cell("설치 버튼 누름",sum(/^pwa·버튼/),"hl-y")}${cell("설치 완료(안드로이드·PC)",sum(/^pwa·설치$/),"hl-b")}${cell("띠 닫기",sum(/^pwa·닫기/),"hl-p")}</div>
    <p class="muted small" style="margin:8px 0 0">아이폰은 설치 완료 신호가 없어 '앱으로 연 방문'으로 확인해요.</p></div>`;
}
function render(S,P,E,A,V,L){
  const T=S.totals, unitLab=S.unit==="hour"?r=>r.t.slice(11)+"시":S.unit==="month"?r=>r.t.slice(0,7):r=>r.t.slice(5,10).replace("-","/");
  const ser=k=>S.series.map(r=>({t:r.t,v:r[k]}));
  const rate=T.visit?Math.round(T.test/T.visit*100):0;
  const types=TYPES.map(t=>[t,S.types[t]||0]); const tmax=Math.max(1,...types.map(x=>x[1])), ttot=types.reduce((s,x)=>s+x[1],0);
  dash.innerHTML=`
  <div class="tabs">${PERIODS.map(([k,l])=>`<button data-p="${k}" class="${k===period?"on":""}">${l}</button>`).join("")}
    <span class="muted small" style="margin-left:auto">${S.from} ~ ${S.to} · 전체 기록 ${n(S.all.rows)}줄</span></div>
  <div class="kpis">
    <div class="kpi hl-y">${bub("search","y")}<span>방문자 (하루 1번)</span><b>${V?n(V.daily):"-"}</b><small>페이지 본 횟수 ${n(V?V.pv:T.visit)} · 처음 온 기기 ${n(V?V.first:T.new_visit)}</small></div>
    <div class="kpi hl-p">${bub("clipboard","p")}<span>자격시험 완료</span><b>${n(T.test)}</b><small>${testRate(S,T)}</small></div>
    <div class="kpi hl-m">${bub("balance","m")}<span>게임 플레이</span><b>${n(T.game)}</b><small>${Object.entries(S.games).map(([g,v])=>`${GAME[g]||g} ${n(v.plays)}`).join(" · ")||"아직 없음"}</small></div>
    <div class="kpi hl-b">${bub("share","b")}<span>공유</span><b>${n(T.share)}</b><small>${Object.entries(S.targets).map(([k,v])=>`${TARGET[k]||k} ${n(v)}`).join(" · ")||"아직 없음"}</small></div>
  </div>

  <h2><span class="n hl-y">1</span>방문 추이</h2>${visitCards(V,T)}
  ${V?`<p class="caption">하루 1번 기준 방문자</p>${bars(V.series.map(r=>({t:r.t,v:r.daily})),{label:unitLab,h:110})}<p class="caption">페이지 본 횟수 (새로고침·재접속 모두)</p>`:""}${bars(ser("visit"),{label:unitLab})}
  ${logSection(L)}

  <h2><span class="n hl-p">2</span>자격시험 완료 추이</h2>${bars(ser("test"),{label:unitLab,color:"var(--stamp)",h:110})}

  <h2><span class="n hl-m">3</span>결과 유형 분포 <span class="muted small">(자격시험 ${n(ttot)}건)</span></h2>
  <div class="tgrid">${types.map(([t,v])=>`<div class="tcell g-${group(t)}" title="${t}: ${v}건"><b>${t}</b><div class="tb"><i style="height:${v/tmax*100}%"></i></div><span class="num">${n(v)}</span><small>${ttot?Math.round(v/ttot*100):0}%</small></div>`).join("")}</div>
  <p class="muted small">색: ${Object.entries(GROUPS).map(([g,l])=>`<span class="dot" style="background:${GC[g]}"></span>${l}`).join(" ")}</p>
  ${S.axes&&S.axes[0]!=null?`<div class="card" style="margin-top:10px"><p class="caption" style="margin:0 0 8px">평균 성향 비율 (앞 글자 %)</p>${["E/I","S/N","T/F","J/P"].map((l,k)=>`<div class="bar hl-${"ympb"[k]}"><div class="lbl"><span>${l.split("/")[0]} ${S.axes[k]}%</span><span>${100-S.axes[k]}% ${l.split("/")[1]}</span></div><div class="track"><i style="width:${S.axes[k]}%"></i></div></div>`).join("")}</div>`:""}

  <h2><span class="n hl-b">4</span>게임</h2>
  <table class="tbl"><tr><th>게임</th><th>플레이</th><th>평균 점수</th></tr>${Object.entries(GAME).map(([g,l])=>{const v=S.games[g]||{};return `<tr><td>${l}</td><td class="num">${n(v.plays)}</td><td class="num">${g==="dayquest"||g==="balance"?"-":v.avg??"-"}</td></tr>`}).join("")}</table>

  <h2><span class="n hl-v">5</span>어디서 왔나</h2>
  <div class="grid2"><div class="card"><p class="caption">유입 경로</p>${hbars(S.src,{direct:"직접·북마크",app:"홈 화면 앱",instagram:"인스타그램",kakao:"카카오톡",naver:"네이버",google:"구글",other:"기타"})}</div>
  <div class="card"><p class="caption">기기 · 브라우저</p>${hbars(S.device,{mobile:"휴대폰",pc:"PC"})}<div style="height:10px"></div>${hbars(S.browser)}</div></div>
  ${appCard(S)}
  <div class="card" style="margin-top:12px"><p class="caption">많이 본 페이지</p>${hbars(Object.fromEntries((S.pages||[]).filter(p=>!isPwa(p.page)).map(p=>[p.page||"?",p.n])))}</div>

  ${adSection(A,T,unitLab)}

  <h2><span class="n hl-o">6</span>인스타그램</h2>
  ${P?`<div class="card"><p class="caption" style="margin:0">오늘 (${esc(P.date)}) 게시 예정·게시된 세미나</p><h3 style="margin:4px 0 10px">${esc(P.title)}</h3>
    <div class="thumbs">${[...P.images,...P.stories].map(f=>`<a href="/today/${f}" target="_blank"><img src="/today/${f}?${P.date}" loading="lazy" alt="${f}"></a>`).join("")}</div>
    ${P.balance?`<p class="small" style="margin:10px 0 0">토론 주제 No.${P.balance.no+1}: A ${esc(P.balance.a)} / B ${esc(P.balance.b)}</p>`:""}
    <details style="margin-top:10px"><summary class="small">캡션 보기</summary><pre class="cap">${esc(P.caption)}</pre></details></div>
    ${P.schedule?`<table class="tbl" style="margin-top:12px"><tr><th>날짜</th><th>앞으로 7일 주제</th></tr>${P.schedule.map(s=>`<tr><td class="num">${s.date.slice(5).replace("-","/")} (${s.week})</td><td>${esc(s.title)}</td></tr>`).join("")}</table>`:""}`:`<p class="muted small">오늘 게시물 정보를 불러오지 못했어요.</p>`}
  <p class="caption" style="margin-top:16px">최근 게시 기록 <span class="muted">(매일 08시 게시물·스토리, 여러 개 올리기)</span></p>
  ${S.insta.length?`<table class="tbl"><tr><th>시각</th><th>종류</th><th>결과</th><th>내용</th></tr>${S.insta.map(x=>{const d=x.d||{};return `<tr><td class="num">${kst(x.at)}</td><td>${{post:"게시물",story:"스토리",batch:"여러 개",intro:"개강 안내"}[d.what]||esc(d.what||"")}</td>
    <td>${d.status==="ok"?`<span class="ok">성공</span>`:`<span class="bad">실패</span>`}</td><td>${esc(d.title||"")}${d.error?`<br><span class="bad small">${esc(d.error)}</span>`:""}</td></tr>`}).join("")}</table>`:`<p class="muted small">아직 기록이 없어요. 다음 자동 게시부터 쌓여요.</p>`}
  <p class="muted small">실패가 보이면 GitHub 저장소 → Actions에서 해당 작업을 열어 빨간 X를 확인하거나, Claude에게 알려 주세요.</p>

  <h2><span class="n hl-m">+</span>오늘 들러 볼 게시물 <span class="muted small">${E?esc(E.date):"아직 없음"}</span></h2>
  ${E?engage(E):`<p class="muted small">매일 아침 만들어져요.</p>`}

  <h2><span class="n hl-y">7</span>최근 기록</h2>
  <div style="overflow-x:auto"><table class="tbl small"><tr><th>시각</th><th>종류</th><th>페이지</th><th>내용</th><th>기기</th><th>유입</th></tr>
  ${S.recent.map(r=>`<tr><td class="num">${kst(r.created_at)}</td><td>${KIND[r.kind]||r.kind}</td><td>${esc(r.page||"")}</td>
    <td>${r.kind==="test"?`<b>${r.type}</b> ${r.pct?r.pct.join("·"):""}${r.quick?" (빠른)":""}`:r.kind==="game"?`${GAME[r.game]||r.game} ${r.type||""} ${r.score??""} ${esc(r.result||"")}`:r.kind==="share"?TARGET[r.target]||"":""}</td>
    <td>${r.device==="mobile"?"휴대폰":r.device==="pc"?"PC":""}</td><td>${esc(r.src||"")}</td></tr>`).join("")}</table></div>

  <h2><span class="n hl-p">8</span>백업 · 정리</h2>
  <div class="card"><p class="caption" style="margin:0 0 8px">기간을 골라 CSV(엑셀용)로 내려받기</p>
    <input type="date" id="d1" value="${S.from}"> ~ <input type="date" id="d2" value="${S.to}"> <button class="btn sm" id="csv">${ic("share")} CSV 내려받기</button>
    <hr style="border:0;border-top:1px solid var(--line);margin:16px 0">
    <p class="caption" style="margin:0 0 8px">이 날짜 이전 기록 지우기 <span class="bad">(되돌릴 수 없어요. 먼저 CSV로 백업하세요)</span></p>
    <input type="date" id="d3"> <button class="btn sm ghost" id="purge">정리하기</button> <span class="small" id="pmsg"></span></div>
  <p style="margin-top:24px"><button class="linkbtn" id="logout">로그아웃</button> · <button class="linkbtn" id="undev">이 기기 등록 해제</button> <span class="small muted">(등록된 기기는 사이트 맨 아래에 “관리” 글자가 보여요)</span></p>`;

  dash.querySelectorAll(".tabs button").forEach(b=>b.onclick=()=>{period=b.dataset.p; load();});
  wireLog(L);
  sectionTabs();
  $("#logout").onclick=()=>{try{sessionStorage.removeItem("mbti_admin");}catch(e){} location.reload();};
  $("#undev").onclick=()=>{try{localStorage.removeItem("mbti_admin_dev");}catch(e){} toast("이 기기 등록을 해제했어요"); $("#undev").disabled=true;};
  $("#csv").onclick=async()=>{
    const rows=await call("get_records",{pw,d_from:$("#d1").value,d_to:$("#d2").value});
    if(!rows.length) return alert("그 기간에 기록이 없어요.");
    const cols=["created_at","kind","page","type","pct","quick","game","score","result","target","device","os","browser","screen","src","referrer","revisit","via_share","detail"];
    // 엑셀 수식 막기(2026-11-24): =·+·-·@로 시작하는 글자(숫자 제외)는 앞에 ' 를 붙여 글자로만 보이게 — 누구나 통계 기록을 보낼 수 있어서
    const cell=v=>{if(v==null)return""; if(typeof v==="object")v=JSON.stringify(v); v=String(v); if(/^[=+\-@\t\r]/.test(v)&&!/^-?\d+(\.\d+)?$/.test(v))v="'"+v; return /[",\n]/.test(v)?`"${v.replace(/"/g,'""')}"`:v;};
    const csv="﻿"+[cols.join(","),...rows.map(r=>cols.map(c=>cell(c==="created_at"?new Date(r[c]).toLocaleString("sv-SE",{timeZone:"Asia/Seoul"}):r[c])).join(","))].join("\n");
    const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"})); a.download=`mbti_기록_${$("#d1").value}_${$("#d2").value}.csv`; a.click();
  };
  $("#purge").onclick=async()=>{
    const d=$("#d3").value; if(!d) return alert("날짜를 골라 주세요.");
    if(!confirm(`${d} 이전 기록을 모두 지울까요? 되돌릴 수 없어요.`)) return;
    try{ const k=await call("purge_before",{pw,d}); $("#pmsg").textContent=`${n(k)}줄을 지웠어요.`; load(); }catch(err){ alert(err.message); }
  };
}
