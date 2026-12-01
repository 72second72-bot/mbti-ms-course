// ===== 연구실 05: MBTI × 사주 (2026-11-11 운영자 승인, 내팔내본 mbti.html과 연결) =====
// 생년월일 → 태어난 날의 천간(일간), 내 유형과 겹쳐 보기. 계산·문장은 js/mbti_saju.js(내팔내본과 같은 파일, 고치면 양쪽 다 복사)
// 생년월일은 서버로 보내지 않음(방문 기록만 common.js가 남김). 공유 #m=코드 [이름, 년, 월, 일, 양음, 윤달, 유형, 성별]
import {group,esc,myType,SITE,getNick,log} from "/js/common.js";
import {shareBox} from "/js/card.js";
import {STEMS,EL_HANJA,NOUN,mix,dayStem,lunarToSolar,encode,decode,SITES} from "/js/mbti_saju.js";
const $=s=>document.querySelector(s), AX=[["E","I"],["S","N"],["T","F"],["J","P"]];
const HL={NT:"v",NF:"m",SJ:"b",SP:"o"}, ELC={목:"m",화:"p",토:"o",금:"b",수:"v"};
let cur=myType()||"ENFP", data=null;
function picker(){
  $("#pick").innerHTML=`<div class="mp-ax">${AX.map((p,i)=>`<div class="seg">${p.map(l=>`<button type="button" data-i="${i}" data-l="${l}"${cur[i]===l?' class="on"':""}>${l}</button>`).join("")}</div>`).join("")}</div>`;
  $("#pick").querySelectorAll("button").forEach(b=>b.onclick=()=>{const a=cur.split("");a[+b.dataset.i]=b.dataset.l;cur=a.join("");picker();});
}
const val=n=>(document.querySelector(`input[name=${n}]:checked`)||{}).value;
document.querySelectorAll("input[name=sjCal]").forEach(r=>r.onchange=()=>{$("#sjLeapW").hidden=val("sjCal")!=="l";});
function read(){
  const dg=$("#sjBirth").value.replace(/\D/g,"");
  if(dg.length!==8) return {err:"생년월일을 20050314처럼 8자리로 넣어 주세요."};
  const y=+dg.slice(0,4),m=+dg.slice(4,6),d=+dg.slice(6,8);
  if(y<1900||y>2100||m<1||m>12||d<1||d>31) return {err:"생년월일을 다시 확인해 주세요."};
  const c=val("sjCal")||"s", lp=c==="l"&&$("#sjLeap").checked?1:0; let sol={y,m,d};
  if(c==="l"){ sol=lunarToSolar(y,m,d,!!lp); if(!sol) return {err:"음력 날짜를 양력으로 바꾸지 못했어요. 양력으로 넣어 주세요."}; }
  else if(new Date(Date.UTC(y,m-1,d)).getUTCMonth()!==m-1) return {err:"없는 날짜예요."};
  return {v:[getNick()||"",y,m,d,c,lp,cur,""],sol};
}
// 싱크로율 계산 노트 (2026-11-21 민수님 '왜 이 점수인지 마우스 올리거나 누르면', 내팔내본 mbti.html과 같은 내용): 글자마다 무게(뚜렷 2점·약함 1점·자유 칸 0점) → 일치한 글자 점수 ÷ 전체 점수
const DOTS=["","●","●●"];
function whyHTML(R){
  const s=R.stem, tot=R.axes.reduce((a,x)=>a+x.w,0), got=R.axes.reduce((a,x)=>a+(x.st==="same"?x.w:0),0), free=R.axes.some(a=>a.st==="free");
  const rows=R.axes.map(a=>a.st==="free"
    ?`<tr class="sj-free"><td>${a.name}</td><td class="c">· / ${a.mbti}</td><td>자유 칸</td><td class="r">–</td></tr>`
    :`<tr class="sj-${a.st}"><td>${a.name}</td><td class="c">${a.saju} / ${a.mbti}</td><td><span class="dt">${DOTS[a.w]}</span> ${a.w}점</td><td class="r">${a.st==="same"?`<mark class="c hl-y">+${a.w}</mark>`:"0"}</td></tr>`).join("");
  return `<div class="sj-why" id="sjWhy" role="tooltip"><p class="eyebrow">계산 노트</p><p class="sj-wt">왜 ${R.pct}%일까?</p>
    <p class="sj-wd">${s.kr}(${s.h}${EL_HANJA[s.el]})의 기운은 글자마다 무게가 달라요. 뚜렷한 성향은 <b>2점</b>, 약한 성향은 <b>1점</b>이에요.${free?" 어느 쪽도 괜찮은 자유 칸은 점수에 넣지 않아요.":""} 사주와 MBTI가 일치한 글자의 점수만 더해요.</p>
    <table class="sj-wl"><tr><th>축</th><th class="c">사주 / MBTI</th><th>무게</th><th class="r">점수</th></tr>${rows}</table>
    <p class="sj-wf">일치 <b>${got}점</b> ÷ 전체 <b>${tot}점</b> = <b>${R.pct}%</b></p></div>`;
}
const whyOpen=on=>{ const w=document.querySelector(".sj-qw"); if(!w) return; w.classList.toggle("open",on); w.querySelector(".sj-q")?.setAttribute("aria-expanded",on?"true":"false"); };
document.addEventListener("click",e=>{ const b=e.target.closest?.(".sj-q"), w=document.querySelector(".sj-qw");
  if(b){ whyOpen(!w.classList.contains("open")); return; } if(w&&!w.contains(e.target)) whyOpen(false); });
document.addEventListener("keydown",e=>{ if(e.key==="Escape") whyOpen(false); });
function report(r){
  const R=mix(dayStem(r.sol.y,r.sol.m,r.sol.d),cur), s=R.stem, g=group(cur), code=encode(r.v);
  history.replaceState(null,"","#m="+code);
  log("game",{game:"saju",type:cur,score:R.pct,result:R.name,detail:{stem:s.h,kr:s.kr}});   // 관리자 '이용 기록': 유형·일간·싱크로율만 (생년월일은 보내지 않음)
  const ax=R.axes.map(a=>`<tr class="sj-${a.st}"><td>${a.name}</td><td class="sj-c">${a.saju||"·"}</td><td class="sj-c">${a.mbti}</td><td><mark class="c hl-${a.st==="same"?"y":a.st==="diff"?"p":"b"}">${a.st==="same"?"일치":a.st==="diff"?"불일치":"자유"}</mark></td></tr>`).join("");
  $("#out").innerHTML=`<section class="cover sj-cover g-${g}"><span class="stamp">${R.pct>=60?"일치 판정":R.pct>=40?"반반 판정":"반전 판정"} · ${R.pct}%</span>
      <div class="eyebrow">공동 연구 보고서 · MBTI × 사주</div>
      <div class="sj-pair"><span class="sj-h hl-${ELC[s.el]}">${s.h}<small>${s.kr}</small></span><span class="sj-x">×</span><span class="sj-t hl-${HL[g]}">${cur}<small>${R.tempName}</small></span></div>
      <div class="nk">${esc(R.name)}</div>
      <p class="one">타고난 <b>${s.img}(${s.h}${EL_HANJA[s.el]})</b>의 기운에 <b>${cur}</b>의 방식으로 살고 있어요.</p>
      <div class="sj-sync"><span class="sj-lab">운명 싱크로율<span class="sj-qw"><button type="button" class="sj-q" aria-expanded="false" aria-controls="sjWhy">왜 ${R.pct}%?</button>${whyHTML(R)}</span></span><b>${R.pct}%</b><div class="sj-bar"><i style="width:${R.pct}%"></i></div><p>${R.level}</p></div></section>
    <h2><span class="n hl-y">1</span>네 글자 대조표</h2>
    <table class="tbl sj-tbl"><tr><th>축</th><th>사주 기운</th><th>내 유형</th><th>판정</th></tr>${ax}</table>
    <p class="small muted">사주로 본 기운은 <b>${R.sajuType.replace(/\?/g,"·")}</b> 쪽이에요.${R.sajuType.includes("?")?" (·은 어느 쪽도 괜찮은 자유 칸)":""}</p>
    <h2><span class="n hl-m">2</span>${R.same.length?"둘이 같은 말을 하는 곳":"두 기운이 만나는 곳"}: ${esc(R.mixTitle)}</h2><p>${esc(R.mixText)}</p>
    ${R.same.length?`<div class="chips">${R.same.map(x=>`<span class="chip">${esc(x)}</span>`).join("")}</div>`:""}
    <h2><span class="n hl-p">3</span>숨은 모습</h2>
    ${R.hidden.length?`<ol class="refs">${R.hidden.map(h=>`<li>${esc(h)}</li>`).join("")}</ol>`:`<p>네 글자 모두 같은 쪽을 가리켜요. 겉과 속이 같은 보기 드문 '그대로형'이에요.</p>`}
    <p class="small muted">${esc(R.levelText)}</p>
    <h2><span class="n hl-b">4</span>연구진의 한마디</h2><p><mark class="c hl-y">${esc(R.tip)}</mark></p>
    <div class="card sj-next"><p class="caption">더 깊은 연구</p>
      <p style="margin:6px 0 12px">MBTI가 '지금 쓰는 방식'이라면 사주는 '타고난 바탕'이에요. 자매 사이트 <b>내팔내본</b>에서 내 사주 캐릭터와 사주 전체 풀이를 무료로 볼 수 있어요.</p>
      <div class="share"><a class="btn sm" href="${SITES.saju}#m=${code}" target="_blank" rel="noopener">내팔내본에서 사주 캐릭터 보기</a><a class="btn sm ghost" href="/types/${cur}.html">${cur} 연구 자료</a></div></div>
    <div id="sjshare" style="margin-top:20px"></div>`;
  shareBox($("#sjshare"),{title:`${cur} × ${s.kr} = ${R.name}`,text:`내 MBTI와 사주의 운명 싱크로율 ${R.pct}% 👉`,url:`${SITE.url}/saju.html#m=${code}`,name:`MBTI_saju_${cur}`,
    card:{hl:{NT:"#D3C2FF",NF:"#A6E8CC",SJ:"#AFD6FF",SP:"#FFCB94"}[g],eyebrow:"MBTI × 사주 연구",big:cur,nick:R.name,one:`운명 싱크로율 ${R.pct}% · ${R.mixTitle}`,bars:null,stamp:["사주","연구"],foot:"내 MBTI × 사주 연구 보고서"},
    extra:[["clipboard","연구 자료",`/types/${cur}.html`,"m"],["refresh","나도 검사","/test.html","o"]]});
  $("#out").scrollIntoView({behavior:"smooth"});
}
$("#sjGo").onclick=()=>{const r=read(); $("#sjErr").textContent=r.err||""; if(!r.err) report(r);};
$("#sjBirth").addEventListener("keydown",e=>{if(e.key==="Enter") $("#sjGo").click();});
// 받은 링크 #m=…, 또는 ?t=유형
const h=location.hash.match(/m=([\w-]+)/), q=(new URLSearchParams(location.search).get("t")||"").toUpperCase(), v=h&&decode(h[1]);
if(/^[EI][SN][TF][JP]$/.test(q)) cur=q;
if(Array.isArray(v)&&v.length>=7){ const [,y,m,d,c,lp,t]=v; if(/^[EI][SN][TF][JP]$/.test(t)) cur=t;
  $("#sjBirth").value=`${y}${String(m).padStart(2,"0")}${String(d).padStart(2,"0")}`; const r=document.querySelector(`input[name=sjCal][value="${c==="l"?"l":"s"}"]`); if(r) r.checked=true; $("#sjLeap").checked=!!+lp; $("#sjLeapW").hidden=c!=="l";
  picker(); const rr=read(); if(!rr.err) report(rr); }
else picker();
