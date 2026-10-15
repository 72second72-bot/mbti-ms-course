// ===== 연구실: 연애 연구실 (2026-10-15) — 둘 중 하나 12문항 → 연애 유형 8가지 (속도 G/S · 표현 W/A ·거리 T/I) =====
import {data,esc,SITE,log,bub,myType} from "/js/common.js";
import {shareBox} from "/js/card.js";
const L=await data("love"), $=s=>document.querySelector(s);
const AXN={A:["직진","신중"],B:["말로 표현","행동으로 표현"],C:["함께형","따로형"]};
let k=0, ans=[];
function q(){
  const Q=L.questions[k];
  $("#quiz").innerHTML=`<div class="lprog"><i style="width:${k/L.questions.length*100}%"></i></div>
    <p class="caption">연애 연구 ${k+1} / ${L.questions.length}</p><h2 class="lq">${esc(Q.q)}</h2>
    <div class="lopts">${Q.a.map((a,i)=>`<button class="lopt" data-i="${i}"><span class="lt">${"AB"[i]}</span>${esc(a)}</button>`).join("")}</div>
    ${k?`<button class="linkbtn" id="back">← 이전 문제</button>`:""}`;
  $("#quiz").querySelectorAll(".lopt").forEach(b=>b.onclick=()=>{ans[k]=+b.dataset.i; k++; k<L.questions.length?q():result();});
  const bk=$("#back"); if(bk) bk.onclick=()=>{k--; q();};
}
function result(code){
  if(!code){
    const sc={A:0,B:0,C:0}; L.questions.forEach((Q,i)=>{ if(ans[i]===0) sc[Q.x]++; });
    code=(sc.A>=2?"G":"S")+(sc.B>=2?"W":"A")+(sc.C>=2?"T":"I");   // 축마다 4문항 중 2개 이상이면 앞 글자
    var pct={A:sc.A/4,B:sc.B/4,C:sc.C/4};
  }
  const R=L.types[code], M=L.types[R.match];
  history.replaceState(null,"","#"+code);
  $("#quiz").innerHTML=`<section class="card lres">
    <p class="caption">나의 연애 유형</p>
    <h2 class="lname"><mark class="c hl-p">${esc(R.name)}</mark></h2>
    <p class="lone">${esc(R.one)}</p>
    <div class="ltags">${[["A",code[0]==="G"],["B",code[1]==="W"],["C",code[2]==="T"]].map(([x,f])=>`<span class="chip">${AXN[x][f?0:1]}</span>`).join("")}</div>
  </section>
  <h2><span class="n hl-p">1</span>연애 스타일</h2><p>${esc(R.style)}</p>
  <div class="grid2"><div class="card"><p class="caption">매력 포인트</p><b>${esc(R.charm)}</b></div><div class="card"><p class="caption">조심할 점</p>${esc(R.care)}</div></div>
  <h2><span class="n hl-m">2</span>찰떡 연애 상대</h2>
  <div class="card"><b>${esc(M.name)}</b><p class="muted small" style="margin:4px 0 0">${esc(M.one)}</p></div>
  <p class="small" style="margin-top:10px">이 연애 유형에 많은 MBTI: ${R.mbti.map(t=>`<a href="/types/${t}.html"><b>${t}</b></a>`).join(" · ")}${myType()?` · <a href="/match.html#${myType()}-${R.mbti[0]}-lover">내 유형(${myType()})과 ${R.mbti[0]} 궁합 보기 →</a>`:""}</p>
  <h2><span class="n hl-y">3</span>연구진의 연애 조언</h2><p><mark class="c hl-y">${esc(R.tip)}</mark></p>
  <div id="lshare" style="margin-top:20px"></div>
  <p style="margin-top:14px"><button class="btn sm ghost" id="again">다시 하기</button></p>`;
  shareBox($("#lshare"),{title:`내 연애 유형은 ${R.name}`,text:`내 연애 유형은 '${R.name}'! 너는 어떤 연애를 할까? 👉`,url:`${SITE.url}/love.html#${code}`,name:"MBTI_love",
    card:{hl:"#FFB8CC",eyebrow:"연애 연구실",big:R.short,nick:R.name,one:R.one,bars:null,stamp:["연애","연구"],foot:"나의 연애 유형"},
    extra:[["heart","궁합 보기","/match.html","p"],["refresh","나도 검사","/test.html","o"]]});
  $("#again").onclick=()=>{k=0;ans=[];history.replaceState(null,"",location.pathname);q();};
  log("game",{game:"love",result:code});
  $("#quiz").scrollIntoView({behavior:"smooth"});
}
const h=location.hash.slice(1); L.types[h]?result(h):q();
