// ===== 석사과정 하루 생존기: 12장면 선택 → 고른 글자로 유형 + 생존 칭호 + 가짜 논문 제목 =====
import {data,esc,share,SITE,AXES,bub,ic,group,log} from "/js/common.js";
const D=await data("dayquest"), T=await data("types"), app=document.getElementById("app");
const HLC=["y","p","m","b","v","o"];
let k,cnt;
function start(){k=0;cnt={};draw();}
function draw(){
  const s=D.scenes[k], c=HLC[k%6];
  app.innerHTML=`<div class="exam-head"><span class="chip hl-${c}" style="background:var(--hl)">${ic("calendar")} ${esc(s.time)}</span><span class="num"><b>${k+1}</b> / ${D.scenes.length}</span></div>
    <div class="segbar" style="grid-template-columns:repeat(${D.scenes.length},1fr)">${D.scenes.map((_,j)=>`<div class="seg hl-${HLC[j%6]}"><i style="width:${j<k?100:0}%"></i></div>`).join("")}</div>
    <div class="qcard hl-${c}"><div class="qlabel">${bub("cap",c)}<span>장면 ${k+1}</span></div>
      <h2 style="border:0;margin:14px 0 6px;padding:0">${esc(s.title)}</h2><p style="margin:0 0 16px">${esc(s.text)}</p>
      ${s.choices.map((ch,j)=>`<button class="opt" data-j="${j}"><span class="chip hl-${HLC[(k+j+1)%6]}" style="background:var(--hl);margin-right:8px">${"ABC"[j]}</span>${esc(ch.t)}</button>`).join("")}</div>`;
  app.querySelectorAll(".opt").forEach(b=>b.onclick=()=>{
    const p=s.choices[+b.dataset.j].p; for(const l in p) cnt[l]=(cnt[l]||0)+p[l];
    b.classList.add("right"); setTimeout(()=>{k++; k<D.scenes.length?draw():end();},260);
  });
}
function end(){
  const type=AXES.map(([a,b])=>(cnt[a]||0)>=(cnt[b]||0)?a:b).join(""), r=D.results[type], g=group(type);
  log("game",{game:"dayquest",type,result:r.title});
  app.innerHTML=`<div class="cover g-${g}" style="margin-top:20px"><span class="stamp" data-c="${{NT:"v",NF:"m",SJ:"b",SP:"o"}[g]}">생존 완료</span>
    <div class="eyebrow">오늘의 생존 결과</div><div class="gbar"></div>
    <div class="ty">${type}</div><div class="nk"><mark class="c">${esc(r.title)}</mark></div>
    <p class="one">${esc(r.text)}</p>
    <div class="thesis">${ic("book")} 오늘 쓴 논문<br><b>${esc(r.thesis)}</b></div>
    <div class="axcount">${AXES.map(([a,b],i)=>`<span class="hl-${"ympb"[i]}">${a} ${cnt[a]||0} : ${cnt[b]||0} ${b}</span>`).join("")}</div></div>
    <p class="muted small" style="margin-top:12px">12장면으로 본 재미용 결과예요. 정확한 유형은 60문항 자격시험으로!</p>
    <div class="share"><button class="btn sm" id="s1">결과 공유</button><a class="btn sm ghost" href="/types/${type}.html">${type} 연구 자료</a><button class="btn sm ghost" id="re">다시 살아 보기</button><a class="btn sm ghost" href="/test.html">자격시험</a></div>`;
  document.getElementById("re").onclick=start;
  document.getElementById("s1").onclick=()=>share("석사과정 하루 생존기",`나의 대학원 하루 생존 결과: ${type} '${r.title}' ㅋㅋ 오늘 쓴 논문 ${r.thesis} 너도 해 봐 👉`,`${SITE.url}/dayquest.html`);
}
start();
