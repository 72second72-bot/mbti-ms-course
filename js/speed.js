// ===== 스피드 감별: 검사 문항을 보고 어느 글자 쪽인지 5초 안에 고르기 (15문제, 빨리 맞힐수록 점수 ↑) =====
import {data,esc,shuffle,share,SITE,AXES,bub,log} from "/js/common.js";
const Q=await data("questions"), app=document.getElementById("app");
const N=15, LIMIT=5000, HLC={EI:"y",SN:"m",TF:"p",JP:"b"};
const RANK=[[1300,"감별 교수님","문장만 봐도 성향이 번쩍 보이는 경지!"],[1000,"수석 연구원","빠르고 정확해요. 사람 보는 눈이 남달라요."],
  [700,"성실한 조교","정확도는 좋아요. 속도만 붙이면 완벽!"],[400,"신입 연구생","감이 오기 시작했어요. 한 판 더?"],[0,"오리엔테이션 중","괜찮아요, 다들 처음엔 그래요."]];
let qs,k,score,right,timer,t0;
function start(){qs=shuffle(Q).slice(0,N);k=0;score=0;right=0;draw();}
function draw(){
  const q=qs[k], ax=AXES.find(a=>a[0]+a[1]===q.axis), c=HLC[q.axis];
  app.innerHTML=`<div class="exam-head"><span class="chip hl-${c}" style="background:var(--hl)">${ax[2]} vs ${ax[3]}</span><span class="num"><b>${k+1}</b> / ${N} · ${score}점</span></div>
    <div class="timer"><i id="tb"></i></div>
    <div class="qcard hl-${c}"><div class="qlabel">${bub("spark",c)}<span>이 말을 한 사람은?</span></div><div class="qtext">“${esc(q.q)}”</div>
    <div class="pick2">${[0,1].map(j=>`<button class="opt2 hl-${c}" data-p="${ax[j]}"><b>${ax[j]}</b><span>${ax[j+2]}</span></button>`).join("")}</div></div>
    <div class="feedback" id="fb"></div>`;
  t0=performance.now(); const tb=document.getElementById("tb");
  timer=setInterval(()=>{const r=Math.max(0,1-(performance.now()-t0)/LIMIT); tb.style.width=r*100+"%"; if(r<=0){clearInterval(timer); pick(null);} },50);
  app.querySelectorAll(".opt2").forEach(b=>b.onclick=()=>pick(b.dataset.p));
}
function pick(p){
  clearInterval(timer); const q=qs[k]; if(app.querySelector(".opt2.right"))return;
  const ok=p===q.pole, ms=performance.now()-t0, gain=ok?Math.round(50+50*Math.max(0,1-ms/LIMIT)):0;
  if(ok){score+=gain;right++;}
  app.querySelectorAll(".opt2").forEach(b=>{b.disabled=true; if(b.dataset.p===q.pole)b.classList.add("right"); else if(b.dataset.p===p)b.classList.add("wrong");});
  document.getElementById("fb").innerHTML=p===null?`<b>시간 초과!</b> 정답은 <b>${q.pole}</b>`:ok?`<b>정답 +${gain}점</b> <span class="muted">(${(ms/1000).toFixed(1)}초)</span>`:`<b>아쉬워요.</b> 정답은 <b>${q.pole}</b>`;
  setTimeout(()=>{k++; k<N?draw():end();},ok?700:1300);
}
function end(){
  const [_,title,desc]=RANK.find(r=>score>=r[0]);
  log("game",{game:"speed",score,result:title});
  app.innerHTML=`<div class="breaktime hl-o">${bub("spark","o")}<div class="eyebrow" style="margin-top:12px">${N}문제 중 ${right}개 · ${score}점</div>
    <h2 style="border:0;margin:${score>=1000?"34px 0 14px":"8px 0"}"><span class="pw"><mark class="c hl-o">${title}</mark>${score>=1000?'<span class="stamp">감별 인증</span>':""}</span></h2><p class="muted">${desc}</p>
    <div class="share"><button class="btn sm" id="s1">친구에게 도전장</button><button class="btn sm ghost" id="re">다시 하기</button><a class="btn sm ghost" href="/games.html">다른 게임</a></div></div>`;
  document.getElementById("re").onclick=start;
  document.getElementById("s1").onclick=()=>share("MBTI 스피드 감별",`MBTI 스피드 감별 ${score}점! ${title} 등급 ㅋㅋ 너는 몇 점? 👉`,`${SITE.url}/speed.html`);
}
app.innerHTML=`<div class="breaktime hl-o">${bub("spark","o")}<h2 style="border:0;margin:14px 0 6px">준비됐나요?</h2><p class="muted">문제마다 <b>5초</b>! 시간 바가 줄어들기 전에 고르세요.</p><button class="btn" id="go" style="margin-top:12px">시작</button></div>`;
document.getElementById("go").onclick=start;
