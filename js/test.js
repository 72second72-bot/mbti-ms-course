// ===== 성격유형 검사: 한 문항씩 7단계로 답하면 네 축 비율을 계산해 유형 페이지로 이동 =====
import {data,esc,setMyType,AXES,bub,ic,log,getHistory,addHistory,getNick,setNick} from "/js/common.js";
const quick=new URLSearchParams(location.search).has("quick");
if(quick) document.title="빠른 MBTI 검사 (20문항, 약 3분) - MBTI 석사과정";   // 빠른 검사인데 탭 제목이 60문항으로 보이던 것 (2026-10-20)
const ALL=await data("questions");
// 빠른 검사: 축마다 앞에서 5문항씩 (늘 같은 문항이라 결과가 일정함)
const Q=quick?ALL.filter((q,i)=>ALL.slice(0,i).filter(x=>x.axis===q.axis).length<5):ALL;
const KEY="answers_"+(quick?"q":"f");
let ans; try{ans=JSON.parse(sessionStorage.getItem(KEY))||[];}catch(e){ans=[];}
let i=Math.min(ans.filter(a=>a).length,Q.length-1);
const app=document.getElementById("app");
const SIZES=[48,40,32,24,32,40,48];

// 60문항을 4교시로 (15문항씩), 교시마다 형광펜 색
const PER=Math.ceil(Q.length/4), HLC=["y","p","m","b"], LAB=["전혀 아니다","아니다","약간 아니다","보통","약간 그렇다","그렇다","매우 그렇다"];
const period=k=>Math.floor(k/PER);
let started=ans.some(a=>a);

function intro(){
  app.innerHTML=`<div class="exam-cover">
    <div class="stamp">응시<br>가능</div>
    <div class="eyebrow">${ic("cap")} MBTI 석사과정 ${quick?"빠른 검사":"입학 자격시험"}</div>
    <h1 style="margin:8px 0 14px"><mark class="c hl-y">${quick?"20":"60"}문항</mark>, ${quick?"약 3분":"약 7분"}</h1>
    <table class="tbl exam-info">
      <tr><th>시험 방식</th><td>문장을 읽고 나와 얼마나 비슷한지 7단계로 표시</td></tr>
      <tr><th>구성</th><td>${[0,1,2,3].map(k=>`<span class="chip hl-${HLC[k]}" style="background:var(--hl)">${k+1}교시</span>`).join(" ")} 각 ${PER}문항</td></tr>
      <tr><th>채점</th><td>네 가지 성향 비율 + 결과 논문 표지 발급</td></tr>
    </table>
    <label class="nickfield"><span>응시자 이름 <small>(닉네임 가능 · 이 기기에만 저장)</small></span>
      <input id="nick" maxlength="12" placeholder="예: 민수, 야행성 연구생" value="${esc(getNick())}" autocomplete="nickname"></label>
    <p class="muted small" style="margin:14px 0 18px">정답은 없어요. 되고 싶은 모습보다 <b>평소의 나</b>에 가깝게, 애매하면 가운데를 고르세요.</p>
    <button class="btn" id="go">${ic("pencil")} 시험 시작</button>
    ${getHistory().length?`<p class="small" style="margin:16px 0 0">이 기기에 남은 내 기록 <b>${getHistory().length}개</b> → <a href="/records.html">지난 결과 보기</a></p>`:""}
  </div>`;
  app.querySelector("#go").onclick=()=>{setNick(app.querySelector("#nick").value.trim().slice(0,12));started=true;draw();};
}

function draw(){
  const q=Q[i], pd=period(i), inP=i-pd*PER;
  app.innerHTML=`
    <div class="exam-head"><span class="chip hl-${HLC[pd]}" style="background:var(--hl)">${pd+1}교시</span>
      <span class="num"><b>${i+1}</b> / ${Q.length}</span></div>
    <div class="segbar">${[0,1,2,3].map(k=>`<div class="seg hl-${HLC[k]}"><i style="width:${k<pd?100:k>pd?0:inP/PER*100}%"></i></div>`).join("")}</div>
    <div class="qcard hl-${HLC[pd]}">
      <div class="qlabel">${bub("pencil",HLC[pd])}<span>문항 ${String(i+1).padStart(2,"0")}</span></div>
      <div class="qtext">${esc(q.q)}</div>
      <div class="scale">
        ${[48,40,32,26,32,40,48].map((s,k)=>`<button style="width:${s}px;height:${s}px" class="v${k} ${ans[i]===k+1?"on":""}" data-v="${k+1}" aria-label="${LAB[k]}" title="${LAB[k]}"></button>`).join("")}
      </div>
      <div class="scalelab"><span class="no">전혀 아니다</span><span class="mid">보통</span><span class="yes">매우 그렇다</span></div>
      <div class="scalepick" id="pick" aria-live="polite">${ans[i]?LAB[ans[i]-1]:"&nbsp;"}</div>
    </div>
    <div class="qnav">
      <button class="linkbtn" id="prev" ${i===0?"disabled":""}>← 이전</button>
      ${ans[i]&&i<Q.length-1?`<button class="linkbtn" id="next">다음 →</button>`:"<span></span>"}
    </div>`;
  app.querySelectorAll(".scale button").forEach(b=>b.onclick=()=>{
    ans[i]=+b.dataset.v; try{sessionStorage.setItem(KEY,JSON.stringify(ans));}catch(e){}
    app.querySelectorAll(".scale button").forEach(x=>x.classList.remove("on")); b.classList.add("on");
    const pk=app.querySelector("#pick"); pk.textContent=LAB[+b.dataset.v-1]; pk.className="scalepick on v"+(+b.dataset.v-1);   // 고른 강도를 글자로 잠깐 보여 줌
    setTimeout(()=>{
      if(i>=Q.length-1) return finish();
      i++;
      if(i%PER===0) breakTime(); else draw();
    },380);
  });
  app.querySelector("#prev").onclick=()=>{if(i>0){i--;draw();}};
  const n=app.querySelector("#next"); if(n) n.onclick=()=>{i++;draw();};
}
// 교시가 끝날 때마다 잠깐 쉬는 시간 화면
function breakTime(){
  const done=period(i)-1, left=4-period(i);
  app.innerHTML=`<div class="breaktime hl-${HLC[done]}">
    ${bub(["spark","bell","calendar","cap"][done],HLC[done])}
    <h2 style="border:0;margin:14px 0 6px">${done+1}교시 끝!</h2>
    <p class="muted" style="margin:0">${["벌써 4분의 1이에요. 좋아요!","절반 왔어요. 물 한 모금 마시고 갈까요?","마지막 교시만 남았어요. 조금만 더!"][done]||""}</p>
    <div class="segbar" style="max-width:260px;margin:18px auto 0">${[0,1,2,3].map(k=>`<div class="seg hl-${HLC[k]}"><i style="width:${k<=done?100:0}%"></i></div>`).join("")}</div>
    <button class="btn" id="cont" style="margin-top:20px">${period(i)+1}교시 시작 →</button></div>`;
  app.querySelector("#cont").onclick=draw;
}

function finish(){
  // 축마다 앞 글자 문항의 평균 동의도 − 뒤 글자 문항의 평균 동의도 (−1~1) → 앞 글자 비율(%)
  // 평균끼리 빼서 문항 수 차이나 '다 그렇다'로 답하는 습관이 한쪽으로 쏠리지 않게 함
  const pct=AXES.map(([a,b])=>{
    const m=pole=>{const v=Q.map((q,k)=>[q,ans[k]]).filter(([q,x])=>q.axis===a+b&&q.pole===pole&&x).map(([q,x])=>(x-4)/3);return v.length?v.reduce((s,x)=>s+x,0)/v.length:0};
    return Math.max(0,Math.min(100,Math.round(50+25*(m(a)-m(b)))));
  });
  const type=AXES.map(([a,b],k)=>pct[k]>=50?a:b).join("");
  setMyType(type);
  log("test",{type,pct,quick});   // 서버에는 이름 없이 유형·비율만
  const rec=addHistory({id:Date.now().toString(36),at:new Date().toISOString(),nick:getNick()||"익명의 연구생",type,pct,quick});   // 이 기기에만 저장
  try{sessionStorage.removeItem(KEY);}catch(e){}
  app.innerHTML=`<div class="breaktime hl-p"><div class="stamp">채점 중</div><h2 style="border:0;margin:18px 0 6px">답안지 제출 완료</h2><p class="muted">교수님이 채점하고 계세요…</p></div>`;
  try{sessionStorage.setItem("mbti_reveal",rec.id);}catch(e){}   // 결과 페이지에서 발표 연출 한 번
  setTimeout(()=>location.href=`/types/${type}.html#p=${pct.join("-")}&r=${rec.id}`,900);
}
started?draw():intro();
document.addEventListener("keydown",e=>{
  if(e.key>="1"&&e.key<="7") app.querySelector(`.scale button[data-v="${e.key}"]`)?.click();
  if(e.key==="ArrowLeft") app.querySelector("#prev")?.click();
});
