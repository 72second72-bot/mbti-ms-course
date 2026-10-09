// ===== 밸런스 게임: 축마다 4문제씩 16문제 → 고른 쪽 글자를 세어 유형 추정 =====
import {AXES,data,esc,shuffle,share,SITE,log} from "/js/common.js";
const B=await data("balance"), T=await data("types"), app=document.getElementById("app");
const PER=4;
let qs,k,cnt;
function start(){
  qs=shuffle(AXES.flatMap(([a,b])=>shuffle(B.filter(q=>q.axis===a+b)).slice(0,PER)));
  k=0; cnt={}; draw();
}
function draw(){
  const q=qs[k];
  app.innerHTML=`<div class="progress"><i style="width:${k/qs.length*100}%"></i></div>
    <div class="qno"><span>${k+1} / ${qs.length}</span><span></span></div>
    <div class="bal"><button data-s="a"><b>A</b>${esc(q.a)}</button><div class="or">VS</div><button data-s="b"><b>B</b>${esc(q.b)}</button></div>`;
  app.querySelectorAll(".bal button").forEach(b=>b.onclick=()=>{
    const ax=q.axis, pole=b.dataset.s==="a"?q.a_pole:(ax[0]===q.a_pole?ax[1]:ax[0]);
    cnt[pole]=(cnt[pole]||0)+1;
    k++; k<qs.length?draw():end();
  });
}
function end(){
  const type=AXES.map(([a,b])=>(cnt[a]||0)>=(cnt[b]||0)?a:b).join(""), t=T[type];
  log("game",{game:"balance",type});
  const tie=AXES.filter(([a,b])=>(cnt[a]||0)===(cnt[b]||0)).map(([a,b])=>a+"/"+b);
  app.innerHTML=`<div class="result-big"><div class="eyebrow">밸런스 게임으로 본 나는</div>
    <div class="ty">${type}</div><div class="nk"><mark>${esc(t.nick)}</mark></div><p class="muted">${esc(t.one)}</p></div>
    <div class="card small">${AXES.map(([a,b,an,bn])=>`${an} ${a} <b>${cnt[a]||0}</b> : <b>${cnt[b]||0}</b> ${b} ${bn}`).join("<br>")}
    ${tie.length?`<br><span class="muted">${tie.join(", ")}는 반반이라 앞 글자로 정했어요.</span>`:""}</div>
    <p class="muted small" style="margin-top:12px">16문제짜리 재미용 결과예요. 정확한 유형은 60문항 검사로 확인해 보세요!</p>
    <div class="share"><a class="btn sm" href="/test.html">60문항 검사 하기</a><a class="btn sm ghost" href="/types/${type}.html">${type} 자세히</a><button class="btn sm ghost" id="re">다시 하기</button><button class="btn sm ghost" id="s1">공유</button></div>`;
  document.getElementById("re").onclick=start;
  document.getElementById("s1").onclick=()=>share("MBTI 밸런스 게임",`밸런스 게임으로 본 나는 ${type} ${t.nick}! 너도 골라 봐 👉`,`${SITE.url}/balance.html`);
}
start();
