// ===== 성격유형 검사: 한 문항씩 7단계로 답하면 네 축 비율을 계산해 유형 페이지로 이동 =====
import {data,esc,setMyType,AXES} from "/js/common.js";
const quick=new URLSearchParams(location.search).has("quick");
const ALL=await data("questions");
// 빠른 검사: 축마다 앞에서 5문항씩 (늘 같은 문항이라 결과가 일정함)
const Q=quick?ALL.filter((q,i)=>ALL.slice(0,i).filter(x=>x.axis===q.axis).length<5):ALL;
const KEY="answers_"+(quick?"q":"f");
let ans; try{ans=JSON.parse(sessionStorage.getItem(KEY))||[];}catch(e){ans=[];}
let i=Math.min(ans.filter(a=>a).length,Q.length-1);
const app=document.getElementById("app");
const SIZES=[48,40,32,24,32,40,48];

function draw(){
  const q=Q[i];
  app.innerHTML=`
    <div class="progress"><i style="width:${i/Q.length*100}%"></i></div>
    <div class="qno"><span>${i+1} / ${Q.length}</span><span>${quick?"빠른 검사":"자격시험"}</span></div>
    <div class="qtext">${esc(q.q)}</div>
    <div class="scale">
      ${SIZES.map((s,k)=>`<button style="width:${s}px;height:${s}px" class="${ans[i]===k+1?"on":""}" data-v="${k+1}" aria-label="${["전혀 아니다","아니다","약간 아니다","보통","약간 그렇다","그렇다","매우 그렇다"][k]}"></button>`).join("")}
    </div>
    <div class="scalelab"><span>아니다</span><span>그렇다</span></div>
    <div class="qnav">
      <button class="linkbtn" id="prev" ${i===0?"disabled":""}>← 이전</button>
      ${ans[i]&&i<Q.length-1?`<button class="linkbtn" id="next">다음 →</button>`:"<span></span>"}
    </div>`;
  app.querySelectorAll(".scale button").forEach(b=>b.onclick=()=>{
    ans[i]=+b.dataset.v; try{sessionStorage.setItem(KEY,JSON.stringify(ans));}catch(e){}
    b.classList.add("on");
    setTimeout(()=>{ if(i<Q.length-1){i++;draw();} else finish(); },180);
  });
  app.querySelector("#prev").onclick=()=>{if(i>0){i--;draw();}};
  const n=app.querySelector("#next"); if(n) n.onclick=()=>{i++;draw();};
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
  try{sessionStorage.removeItem(KEY);}catch(e){}
  app.innerHTML=`<div style="text-align:center;margin:90px 0"><div class="stamp">채점 중</div><p style="margin-top:22px;font-weight:800">답안지를 채점하고 있어요…</p></div>`;
  setTimeout(()=>location.href=`/types/${type}.html#p=${pct.join("-")}`,900);
}
draw();
document.addEventListener("keydown",e=>{
  if(e.key>="1"&&e.key<="7") app.querySelector(`.scale button[data-v="${e.key}"]`)?.click();
  if(e.key==="ArrowLeft") app.querySelector("#prev")?.click();
});
