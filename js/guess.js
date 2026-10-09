// ===== 대사 보고 유형 맞히기: 10문제, 보기 4개 (정답 + 비슷한 유형 1개 + 무작위 2개) =====
import {TYPES,data,esc,shuffle,share,SITE} from "/js/common.js";
const Q=await data("quiz"), app=document.getElementById("app");
const N=10, RANK=[[10,"MBTI 박사 (조기 졸업)","대사만 들어도 유형이 보이는 경지! 논문 지도 부탁드려요."],[8,"석사 학위 취득","주변 사람 유형을 거의 다 맞히겠어요."],[6,"석사 수료","유형별 특징을 꽤 잘 알고 있어요. 논문만 쓰면 졸업!"],[4,"학부 연구생","조금만 더 공부하면 금방 늘어요."],[0,"청강생","유형보다 사람 자체를 보는 타입이네요."]];
let qs,k,right;
function start(){qs=shuffle(Q).slice(0,N);k=0;right=0;draw();}
function opts(t){
  // 한 글자만 다른 유형 하나를 섞어서 너무 쉽지 않게
  const near=TYPES.filter(x=>x!==t&&[...x].filter((c,i)=>c!==t[i]).length===1);
  const o=new Set([t,shuffle(near)[0]]); for(const x of shuffle(TYPES)){if(o.size>=4)break;o.add(x);}
  return shuffle([...o]);
}
function draw(){
  const q=qs[k];
  app.innerHTML=`<div class="progress"><i style="width:${k/N*100}%"></i></div>
    <div class="qno"><span>${k+1} / ${N}</span><span>맞힌 개수 ${right}</span></div>
    <div class="quote">${esc(q.line)}</div>
    <div id="o">${opts(q.type).map(t=>`<button class="opt" data-t="${t}">${t}</button>`).join("")}</div>
    <div class="feedback" id="fb"></div>`;
  app.querySelectorAll(".opt").forEach(b=>b.onclick=()=>{
    if(app.querySelector(".opt.right"))return;
    const ok=b.dataset.t===q.type; if(ok) right++;
    app.querySelectorAll(".opt").forEach(x=>{if(x.dataset.t===q.type)x.classList.add("right");});
    if(!ok) b.classList.add("wrong");
    document.getElementById("fb").innerHTML=`<b>${ok?"정답이에요.":"아쉬워요."}</b> 정답은 <a href="/types/${q.type}.html">${q.type}</a><br><span class="muted">${esc(q.why)}</span>
      <div style="margin-top:14px"><button class="btn sm" id="nx">${k<N-1?"다음 문제 →":"결과 보기"}</button></div>`;
    document.getElementById("nx").onclick=()=>{k++; k<N?draw():end();};
  });
}
function end(){
  const [_,title,desc]=RANK.find(r=>right>=r[0]);
  app.innerHTML=`<div class="result-big"><div class="eyebrow">학위 판정 결과 · ${N}문제 중 ${right}개 정답</div>
    <div class="ty" style="font-size:clamp(30px,7vw,42px);margin-top:12px"><mark>${title}</mark></div><p class="muted">${desc}</p>${right>=8?'<div class="stamp">학위<br>수여</div>':""}</div>
    <div class="share"><button class="btn sm" id="s1">친구에게 도전장</button><button class="btn sm ghost" id="re">다시 하기</button><a class="btn sm ghost" href="/test.html">내 유형 검사</a></div>`;
  document.getElementById("re").onclick=start;
  document.getElementById("s1").onclick=()=>share("MBTI 맞히기",`나는 MBTI 맞히기 ${N}문제 중 ${right}개! ${title} 판정 ㅋㅋ 너도 해 봐 👉`,`${SITE.url}/guess.html`);
}
start();
