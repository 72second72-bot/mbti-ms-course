// ===== 연구실: 우리 모임 연구 (2026-10-15) — 3~10명의 유형으로 모임 케미·역할·짝·여행 시나리오 =====
import {TYPES,GROUPS,group,data,esc,myType,SITE,log,bub} from "/js/common.js";
import {shareBox} from "/js/card.js";
const T=await data("types");
const $=s=>document.querySelector(s);
const AX=[["E","I"],["S","N"],["T","F"],["J","P"]];
function hash(s){let x=7;for(const c of s)x=(x*31+c.charCodeAt(0))%9973;return x}
function score(a,b){   // js/match.js score()와 똑같이 (두 사람 궁합 52~98)
  const [x,y]=[a,b].sort(); let s=72;
  s+=x[1]===y[1]?9:-4; s+=x[0]!==y[0]?4:1; s+=x[2]!==y[2]?2:3; s+=x[3]!==y[3]?3:1;
  if(T[x].best.includes(y)||T[y].best.includes(x)) s+=12;
  if(T[x].worst.includes(y)||T[y].worst.includes(x)) s-=13;
  if(x===y) s-=2; s+=hash(x+y)%7-3;
  return Math.max(52,Math.min(98,s));
}
// 역할: [이름, 설명, 유형별 어울림 점수]
const ROLES=[
 ["분위기 메이커","어색한 공기를 3초 만에 녹여요",t=>(t[0]=="E")*3+(t[3]=="P")*2+(t[2]=="F")],
 ["총무·회계","N빵 계산과 회비는 이 사람에게",t=>(t[3]=="J")*3+(t[1]=="S")*2+(t[2]=="T")],
 ["약속 잡는 사람","날짜·장소 투표를 올리는 사람",t=>(t[3]=="J")*3+(t[0]=="E")*2+(t[1]=="N")],
 ["맛집 탐색가","실패 없는 메뉴를 귀신같이 골라요",t=>(t[1]=="S")*3+(t[3]=="P")*2+(t[0]=="E")],
 ["감성 사진사","모든 순간을 예쁘게 남겨 줘요",t=>(t[2]=="F")*2+(t[1]=="N")+(t[3]=="P")*2+(t[0]=="I")],
 ["팩트 체커","'그거 진짜야?' 검색 담당",t=>(t[2]=="T")*3+(t[1]=="N")*2],
 ["고민 상담소","속 얘기는 결국 이 사람한테 해요",t=>(t[2]=="F")*3+(t[1]=="N")*2+(t[0]=="I")],
 ["아이디어 뱅크","'우리 이거 해 볼래?'의 원천",t=>(t[1]=="N")*3+(t[3]=="P")*2+(t[0]=="E")],
 ["조용한 관찰자","말은 적어도 다 기억하고 있어요",t=>(t[0]=="I")*3+(t[3]=="J")+(t[1]=="N")],
 ["행동 대장","'일단 가자!' 실행 담당",t=>(t[1]=="S")*2+(t[3]=="P")*2+(t[0]=="E")*2+(t[2]=="T")],
 ["리액션 장인","모든 말에 웃어 주는 고마운 사람",t=>(t[0]=="E")*2+(t[2]=="F")*3],
 ["마감 지킴이","약속 시간엔 꼭 먼저 와 있어요",t=>(t[3]=="J")*3+(t[2]=="T")+(t[0]=="I")]];
const TEAM={NT:"전략 연구회",NF:"감성 연구회",SJ:"든든 운영위원회",SP:"현장 탐사대"};
const DIFF=[["E","I","노는 방식(에너지 충전법)"],["S","N","대화 주제(현실 vs 상상)"],["T","F","고민 들어주는 방식(해결 vs 공감)"],["J","P","약속 시간 감각(계획 vs 즉흥)"]];

let rows=[];
function init(){
  const h=location.hash.match(/g=([^&]+)/);
  if(h){ let raw=""; try{ raw=decodeURIComponent(h[1]); }catch(e){}   // 깨진 링크면 빈 칸으로 (2026-11-24)
    rows=raw.split("~").filter(Boolean).map(x=>{const [n,t]=x.split("."); return {n:(n||"").slice(0,8),t:TYPES.includes(t)?t:"ENFP"};}).slice(0,10); }
  if(rows.length<2) rows=[{n:"나",t:myType()||"ENFP"},{n:"",t:"INFJ"},{n:"",t:"ESTJ"}];
  draw(); if(h) analyze();
}
function draw(){
  $("#rows").innerHTML=rows.map((r,i)=>`<div class="grow"><span class="gno">${i+1}</span>
    <input class="gname" data-i="${i}" maxlength="8" placeholder="이름(선택)" value="${esc(r.n)}">
    <div class="gax">${AX.map((p,k)=>`<button class="gl${r.t[k]===p[0]?"":" flip"}" data-i="${i}" data-k="${k}" aria-label="${p.join("/")} 바꾸기">${r.t[k]}</button>`).join("")}</div>
    <span class="gnick">${esc(T[r.t].nick)}</span>
    ${rows.length>3?`<button class="gdel" data-i="${i}" aria-label="빼기">✕</button>`:""}</div>`).join("");
  $("#add").hidden=rows.length>=10;
  $("#rows").querySelectorAll(".gl").forEach(b=>b.onclick=()=>{const r=rows[+b.dataset.i],k=+b.dataset.k,a=r.t.split(""); a[k]=a[k]===AX[k][0]?AX[k][1]:AX[k][0]; r.t=a.join(""); draw();});
  $("#rows").querySelectorAll(".gname").forEach(x=>x.oninput=()=>{rows[+x.dataset.i].n=x.value.replace(/[.~]/g,"");});
  $("#rows").querySelectorAll(".gdel").forEach(b=>b.onclick=()=>{rows.splice(+b.dataset.i,1); draw();});
}
$("#add").onclick=()=>{ if(rows.length<10){ rows.push({n:"",t:TYPES[hash(String(rows.length)+rows.map(r=>r.t).join(""))%16]}); draw(); } };
$("#go").onclick=analyze;

function nm(r,i){ return r.n?esc(r.n):`${i+1}번`; }
function analyze(){
  const R=rows.map((r,i)=>({...r,i})), n=R.length, pairs=[];
  for(let a=0;a<n;a++) for(let b=a+1;b<n;b++) pairs.push({a,b,s:score(R[a].t,R[b].t)});
  const avg=Math.round(pairs.reduce((x,p)=>x+p.s,0)/pairs.length);
  // 모임 이름: 한 기질이 40% 넘으면 그 이름
  const gc={}; R.forEach(r=>gc[group(r.t)]=(gc[group(r.t)]||0)+1);
  const top=Object.entries(gc).sort((x,y)=>y[1]-x[1])[0];
  const team=top[1]/n>0.4?TEAM[top[0]]:"드림팀 연합 연구소";
  // 성향 분포
  const cnt=AX.map(([a])=>R.filter(r=>r.t.includes(a)).length);
  // 역할 배정 (어울림 높은 순으로 한 명에 하나씩)
  const cand=[]; R.forEach(r=>ROLES.forEach((ro,k)=>cand.push({i:r.i,k,v:ro[2](r.t)+hash(r.t+k+r.i)%10/20})));
  cand.sort((x,y)=>y.v-x.v); const role={}, used=new Set();
  for(const c of cand){ if(role[c.i]!=null||used.has(c.k)) continue; role[c.i]=c.k; used.add(c.k); }
  pairs.sort((x,y)=>y.s-x.s); const best=pairs[0], worst=pairs[pairs.length-1];
  const diffOf=(a,b)=>DIFF.filter((d,k)=>R[a].t[k]!==R[b].t[k]).map(d=>d[2]);
  // 단체 여행 시나리오
  const half=n/2, J=cnt[3], E=cnt[0], S=cnt[1], Tn=cnt[2], ev=[];
  if(J===0) ev.push("숙소 예약을 아무도 안 해서 출발 전날 밤 단톡방 대소동");
  else if(J>=Math.ceil(n*0.7)) ev.push("출발 일주일 전, 30분 단위 일정표가 공유됨");
  if(E>=Math.ceil(n*0.7)) ev.push("새벽 3시까지 끝나지 않는 수다 파티");
  else if(n-E>=Math.ceil(n*0.7)) ev.push("숙소 도착하자마자 각자 이어폰 끼고 조용히 충전 시간");
  if(n-Tn>half) ev.push("누가 서운한지 서로 챙기느라 단톡방이 따뜻함");
  else if(Tn>half) ev.push("저녁 메뉴 정하는 회의가 토론회로 변함");
  if(n-S>half) ev.push("여행 중에 갑자기 사업 아이템 세 개 탄생");
  else if(S>half) ev.push("사진 스폿과 맛집은 빈틈없이 완벽 정복");
  if(ev.length<3) ev.push("역할 분담이 저절로 되는 신기한 여행");
  if(ev.length<3) ev.push("다녀와서 사진 정리만 일주일 걸림");
  const diag=[
    E>=half?(E===n?"모두 외향형: 만나면 시끄럽고 즐거운 모임":"외향형이 많아 만나면 에너지가 넘쳐요"):"내향형이 많아 소수로 깊게 만나는 걸 좋아해요",
    J>=half?"계획형이 많아 약속이 잘 지켜지는 모임":"즉흥형이 많아 '오늘 볼까?'가 잘 통하는 모임"];
  const grade=avg>=85?"찰떡 연구팀":avg>=78?"손발이 척척":avg>=70?"티격태격 케미":"서로 배우는 사이";
  $("#out").innerHTML=`<section class="card gres">
    <p class="caption">공동 연구 결과 · ${n}명</p>
    <h2 class="gteam">${esc(team)}</h2>
    <div class="gscore"><b>${avg}</b><span>점 · ${grade}</span></div>
    <p class="muted">${diag.join(" · ")}</p>
    <div class="gbars">${AX.map(([a,b],k)=>`<div class="gbar"><span>${a} ${cnt[k]}</span><div class="track"><i style="width:${cnt[k]/n*100}%"></i></div><span>${n-cnt[k]} ${b}</span></div>`).join("")}</div>
  </section>
  <h2><span class="n hl-y">1</span>각자의 역할</h2>
  <div class="groles">${R.map(r=>`<div class="grole g-${group(r.t)}"><img class="gface" src="/img/char/face/${r.t}.webp" alt="" width="44" height="44"><div><b>${nm(r,r.i)}</b> <span class="muted small">${r.t}</span></div><div class="rn">${ROLES[role[r.i]][0]}</div><div class="muted small">${ROLES[role[r.i]][1]}</div></div>`).join("")}</div>
  <h2><span class="n hl-m">2</span>찰떡 짝 · 조심할 짝</h2>
  <div class="grid2">
    <div class="card"><p class="caption">찰떡 짝 ${best.s}점</p><b>${nm(R[best.a],best.a)} × ${nm(R[best.b],best.b)}</b><p class="muted small">${R[best.a].t} × ${R[best.b].t} · 둘이 붙어 있으면 모임이 편안해져요</p><a class="small" href="/match.html#${R[best.a].t}-${R[best.b].t}-friend">자세한 궁합 →</a></div>
    <div class="card"><p class="caption">조심할 짝 ${worst.s}점</p><b>${nm(R[worst.a],worst.a)} × ${nm(R[worst.b],worst.b)}</b><p class="muted small">${diffOf(worst.a,worst.b).length?"다른 점: "+diffOf(worst.a,worst.b).join(", "):"너무 닮아서 고집이 부딪힐 수 있어요"}</p><a class="small" href="/match.html#${R[worst.a].t}-${R[worst.b].t}-friend">잘 지내는 법 →</a></div>
  </div>
  <h2><span class="n hl-p">3</span>이 멤버로 단체 여행 가면</h2>
  <ol class="refs">${ev.slice(0,3).map(x=>`<li>${x}</li>`).join("")}</ol>
  <div id="gshare" style="margin-top:20px"></div>`;
  const code=rows.map(r=>(r.n||"")+"."+r.t).join("~"), url=`${SITE.url}/group.html#g=${encodeURIComponent(code)}`;
  history.replaceState(null,"","#g="+encodeURIComponent(code));
  shareBox($("#gshare"),{title:`우리 모임은 ${team} (${avg}점)`,text:`우리 모임 MBTI 케미 ${avg}점! 각자 역할까지 나왔어 👉`,url,name:"MBTI_group",
    card:{hl:"#FFE45A",eyebrow:"우리 모임 연구",big:avg+"점",nick:team,one:R.map(r=>r.t).join(" · "),
      bars:AX.map(([a,b],k)=>[a,b,Math.round(cnt[k]/n*100)]),stamp:["공동","연구"],foot:"우리 모임 MBTI 케미"},
    extra:[["heart","궁합 보기","/match.html","p"],["refresh","나도 검사","/test.html","o"]]});
  log("game",{game:"group",score:avg,result:team,detail:{types:R.map(r=>r.t)}});   // 이름은 빼고 유형만
  $("#out").scrollIntoView({behavior:"smooth"});
}
init();
