// ===== 상황 퀴즈: 구체적인 상황 + 한 사람의 반응을 보고 유형 맞히기 (10문제, 보기 4개 = 정답 + 헷갈리는 유형 3개)
// 답을 고르면 글자마다(E/I·S/N·T/F·J/P) 반응 속 어떤 단서였는지 해설 → 틀려도 납득되게
import {AXES,data,esc,shuffle,share,SITE,bub,ic,log} from "/js/common.js";
const Q=await data("situations"), T=await data("types"), app=document.getElementById("app");
const N=10, HLC=["y","m","p","b"];
const RANK=[[10,"MBTI 박사 (조기 졸업)","상황만 봐도 유형이 보이는 경지! 논문 지도 부탁드려요."],[8,"석사 학위 취득","사람 보는 눈이 정확해요."],[6,"석사 수료","유형별 특징을 꽤 잘 알고 있어요. 논문만 쓰면 졸업!"],[4,"학부 연구생","글자별 해설을 읽다 보면 금방 늘어요."],[0,"청강생","유형보다 사람 자체를 보는 타입이네요."]];
let qs,k,right,near,res,opts,timer=null,view=null;   // res[j]=고른 답, view=다시 보는 문제 번호(null이면 지금 문제)
const AUTO=7;   // 답을 고르고 7초 뒤 자동으로 다음 문제 (2026-10-21)
function start(){qs=shuffle(Q).slice(0,N);opts=qs.map(q=>shuffle([q.type,...q.decoys.slice(0,3)]));res=[];k=0;right=0;near=0;view=null;draw();}
function stopAuto(){clearInterval(timer);timer=null;}
function draw(){
  stopAuto();
  const j=view??k, q=qs[j], c=HLC[j%4], done=res[j]!==undefined;
  app.innerHTML=`<div class="exam-head"><span class="chip hl-${c}" style="background:var(--hl)">문제 ${j+1}${view!==null?" 다시 보기":""}</span><span class="num"><b>${right}</b>개 정답 · ${k+1} / ${N}</span></div>
    <div class="segbar" style="grid-template-columns:repeat(${N},1fr)">${qs.map((_,i)=>`<div class="seg hl-${HLC[i%4]}"><i style="width:${i<k||res[i]!==undefined?100:0}%"></i></div>`).join("")}</div>
    <div class="qcard hl-${c}">
      <div class="qtop">${j>0?`<button class="qnavbtn" id="pv">← 이전 문제</button>`:"<span></span>"}<span id="nxtop"></span></div>
      <div class="qlabel">${bub("calendar",c)}<span>상황</span></div><p class="sit">${esc(q.situation)}</p>
      <div class="qlabel" style="margin-top:12px">${bub("chat",c)}<span>이 사람의 반응</span></div><p class="react">${esc(q.reaction)}</p>
    </div>
    <p class="caption" style="margin:18px 0 4px">이 사람의 MBTI는?</p>
    <div class="grid2" id="o">${opts[j].map(t=>`<button class="opt" data-t="${t}"><b>${t}</b> <span class="muted small">${esc(T[t].nick)}</span></button>`).join("")}</div>
    <div id="fb"></div>`;
  const pv=app.querySelector("#pv"); if(pv) pv.onclick=()=>{view=j-1;draw();};
  if(done) feedback(j,res[j],false); else app.querySelectorAll(".opt").forEach(b=>b.onclick=()=>answer(b.dataset.t));
}
function answer(t){
  const q=qs[k]; if(res[k]!==undefined)return;
  res[k]=t; const ok=t===q.type, diff=[...q.type].filter((ch,i)=>ch!==t[i]).length; if(ok)right++; else if(diff===1)near++;
  app.querySelector(".exam-head .num").innerHTML=`<b>${right}</b>개 정답 · ${k+1} / ${N}`;
  feedback(k,t,true);
}
// 해설 + 다음 버튼(박스 오른쪽 위 + 해설 아래). live=방금 푼 문제면 7초 뒤 자동으로 넘어감
function feedback(j,t,live){
  const q=qs[j], ok=t===q.type, diff=[...q.type].filter((ch,i)=>ch!==t[i]).length;
  app.querySelectorAll(".opt").forEach(b=>{b.disabled=true; if(b.dataset.t===q.type)b.classList.add("right"); else if(b.dataset.t===t)b.classList.add("wrong");});
  const rows=AXES.map(([a,b,an,bn],i)=>{const L=q.type[i], mine=t[i]===L;
    return `<li class="hl-${HLC[i]}"><span class="lt">${L}</span><div><b>${L===a?an:bn}</b>${mine?"":` <span class="miss">내 답: ${t[i]}</span>`}<br>${esc(q.letters[a+b])}</div></li>`}).join("");
  const back=view!==null, lab=back?(view+1<k?"다음 →":"지금 문제로 →"):k<N-1?"다음 문제 →":"학위 판정 받기";
  document.getElementById("fb").innerHTML=`<div class="explain"><div class="eh">${ok?`<b class="ok">정답!</b>`:diff===1?`<b>아깝다! 한 글자 차이</b>`:`<b>아쉬워요</b>`} 정답은 <a href="/types/${q.type}.html"><b>${q.type}</b></a> ${esc(T[q.type].nick)}</div>
    <p class="caption" style="margin:10px 0 6px">글자별 해설</p><ul class="letters">${rows}</ul>
    <button class="btn sm" id="nx" style="margin-top:12px">${lab}</button></div>`;
  document.getElementById("nxtop").innerHTML=`<button class="qnavbtn go" id="nx2">${lab}${live?` <small id="cd">${AUTO}</small>`:""}</button>${live?`<button class="qnavbtn stop" id="st">멈춤</button>`:""}`;
  const go=()=>{stopAuto(); if(back){view=(view+1<=k&&res[view+1]!==undefined&&view+1<k)?view+1:null;return draw();} k++; k<N?(draw(),scrollTo({top:0,behavior:"smooth"})):end();};
  document.getElementById("nx").onclick=go; document.getElementById("nx2").onclick=go;
  if(live){
    let s=AUTO; timer=setInterval(()=>{s--; const cd=document.getElementById("cd"); if(cd) cd.textContent=s; if(s<=0) go();},1000);
    document.getElementById("st").onclick=e=>{stopAuto(); e.target.remove(); document.getElementById("cd")?.remove();};
  }
  if(live) document.getElementById("fb").scrollIntoView({behavior:"smooth",block:"nearest"});
}
function end(){
  const [_,title,desc]=RANK.find(r=>right>=r[0]);
  log("game",{game:"guess",score:right,result:title});
  app.innerHTML=`<div class="breaktime hl-b">${bub("diploma","b")}<div class="eyebrow" style="margin-top:12px">학위 판정 · ${N}문제 중 ${right}개 정답${near?` · 한 글자 차이 ${near}개`:""}</div>
    <h2 style="border:0;margin:${right>=8?"34px 0 14px":"8px 0"}"><span class="pw"><mark class="c hl-b">${title}</mark>${right>=8?'<span class="stamp">학위 수여</span>':""}</span></h2><p class="muted">${desc}</p>
    <div class="share"><button class="btn sm" id="s1">친구에게 도전장</button><button class="btn sm ghost" id="re">다시 하기</button><a class="btn sm ghost" href="/games.html">다른 게임</a></div></div>`;
  document.getElementById("re").onclick=start;
  document.getElementById("s1").onclick=()=>share("MBTI 상황 퀴즈",`MBTI 상황 퀴즈 ${N}문제 중 ${right}개! ${title} 판정 ㅋㅋ 너도 해 봐 👉`,`${SITE.url}/guess.html`);
}
start();
