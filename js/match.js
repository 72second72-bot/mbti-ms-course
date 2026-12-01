// ===== 두 유형 궁합: 축별 같음/다름 + 잘 맞는/삐걱대는 유형 목록으로 점수(52~98) =====
import {TYPES,AXES,group,data,esc,md,myType,SITE,log,bub} from "/js/common.js";
import {shareBox} from "/js/card.js";
import {radar,heatClass} from "/js/charts.js";
const [T,M,MP]=await Promise.all([data("types"),data("match"),data("match_plus")]);
let pick=[myType()||"ENFP","INFJ"], rel="lover";
const REL={lover:["연인","heart","p"],friend:["친구","chat","m"],coworker:["직장 동료","clipboard","b"]};
const HASH=/([EI][SN][TF][JP])-([EI][SN][TF][JP])(?:-(lover|friend|coworker))?/;
const h=location.hash.match(HASH);
if(h){ pick=[h[1],h[2]]; if(h[3]) rel=h[3]; }

function hash(s){let x=7;for(const c of s)x=(x*31+c.charCodeAt(0))%9973;return x}
export function score(a,b){
  const [x,y]=[a,b].sort();               // 순서 바꿔도 같은 점수
  let s=72;
  s+=x[1]===y[1]?9:-4;                     // 감각/직관이 같으면 대화가 잘 통함
  s+=x[0]!==y[0]?4:1;                      // 외향/내향은 서로 채워 줌
  s+=x[2]!==y[2]?2:3;
  s+=x[3]!==y[3]?3:1;
  if(T[x].best.includes(y)||T[y].best.includes(x)) s+=12;
  if(T[x].worst.includes(y)||T[y].worst.includes(x)) s-=13;
  if(x===y) s-=2;
  s+=hash(x+y)%7-3;
  return Math.max(52,Math.min(98,s));
}
// 케미 6축 (35~97): 글자 조합 규칙 + 잘 맞는/삐걱대는 유형 + 조합마다 조금씩 다르게
function chem(a,b){
  const same=i=>a[i]===b[i], cnt=c=>(a.split(c).length-1)+(b.split(c).length-1), j=k=>hash(a+b+k)%9-4;
  const best=T[a].best.includes(b)||T[b].best.includes(a)?8:0, worst=T[a].worst.includes(b)||T[b].worst.includes(a)?-8:0;
  const diff=[0,1,2,3].filter(i=>!same(i)).length, cl=v=>Math.max(35,Math.min(97,Math.round(v)));
  return {"대화":cl(62+(same(1)?20:-6)+(same(0)?2:6)+best/2+worst/2+j(1)),
    "감정 교류":cl(48+cnt("F")*9+(same(2)?8:0)+best/2+j(2)),
    "생활 리듬":cl(56+(same(3)?18:-6)+(same(0)?8:-2)+j(3)),
    "갈등 해결":cl(56+(same(2)?10:3)+(cnt("J")?5:0)+best+worst+j(4)),
    "함께 성장":cl(54+diff*8+best/2+j(5)),
    "재미":cl(48+cnt("E")*7+cnt("P")*6+cnt("N")*2+j(6))};
}
// 케미 6칸의 모양(어디가 강하고 약한지)은 chem() 그대로, 평균만 궁합 점수 근처로 맞춤 (2026-10-10: 98점인데 그래프가 작아 보이던 문제)
function chemFit(a,b){
  const raw=chem(a,b), v=Object.values(raw), avg=v.reduce((x,y)=>x+y,0)/v.length, off=(score(a,b)-6)-avg;
  return Object.fromEntries(Object.entries(raw).map(([k,x])=>[k,Math.max(30,Math.min(97,Math.round(x+off)))]));
}
const gkey=(a,b)=>[group(a),group(b)].sort().join("-");
function grade(s){return s>=90?"95":s>=80?"85":s>=70?"75":s>=60?"65":"55"}

function drawPick(k){
  const el=document.getElementById("p"+k), t=pick[k];
  // 위 줄 E S T J, 아래 줄 I N F P (세로로 한 쌍)
  el.innerHTML=[0,1].map(r=>AXES.map((ax,i)=>{const c=ax[r];return `<button data-i="${i}" data-c="${c}" class="hl-${"ympb"[i]} ${t[i]===c?"on":""}">${c}</button>`}).join("")).join("")
;
  el.querySelectorAll("button").forEach(b=>b.onclick=()=>{
    const arr=pick[k].split(""); arr[+b.dataset.i]=b.dataset.c; pick[k]=arr.join(""); drawPick(k); show();
  });
}
let lastLogged="";
function show(){
  const [a,b]=pick, s=score(a,b), g=M.grade[grade(s)][hash(a+b)%M.grade[grade(s)].length];
  const G=MP.groups[gkey(a,b)], C=chemFit(a,b), [rl,ri,rc]=REL[rel];
  history.replaceState(null,"","#"+a+"-"+b+(rel==="lover"?"":"-"+rel));
  const lk=a+b+rel; if(lastLogged!==lk){ lastLogged=lk; setTimeout(()=>{ if(lastLogged===lk) log("game",{game:"match",type:a,score:s,result:b,detail:{rel}}); },4000); }   // 4초 이상 본 조합만, 관계(연인·친구·동료)도 남김
  const ax=AXES.map(([x,y,xn,yn],i)=>{
    const same=a[i]===b[i], L=M.axis[x+y][same?"same":"diff"];
    return `<div class="card" style="margin-top:10px"><p class="caption" style="margin:0 0 4px">${xn}·${yn} — ${a[i]} / ${b[i]} · ${same?"같음":"다름"}</p><p style="margin:0">${esc(L[hash(a+b+i)%L.length])}</p>${same?"":`<p class="muted small" style="margin:6px 0 0">※ ${esc(M.tips[x+y])}</p>`}</div>`;
  }).join("");
  const lv=v=>v>=75?"hi":v>=55?"mid":"lo";
  const row=TYPES.map(t=>[t,score(a,t)]);
  const url=`${SITE.url}/match.html#${a}-${b}${rel==="lover"?"":"-"+rel}`;
  document.getElementById("out").innerHTML=`
    <div class="relpick" role="radiogroup" aria-label="공동 연구 유형"><span class="lab">공동 연구 유형</span>${Object.entries(REL).map(([k,[l]])=>`<button type="button" role="radio" aria-checked="${k===rel}" data-r="${k}" class="${k===rel?"on":""}"><i aria-hidden="true"></i>${l}</button>`).join("")}</div>
    <div class="vs-ch"><a href="/types/${a}.html"><img src="/img/char/${a}.webp" alt="${a} 캐릭터" width="300" height="340"></a><span class="vs-h">${s>=70?`<svg viewBox="0 0 40 36" aria-hidden="true"><path d="M20 33C8 24 2 17 2 10.5 2 5.6 5.9 2 10.6 2c3.9 0 6.9 2.2 9.4 5.6C22.5 4.2 25.5 2 29.4 2 34.1 2 38 5.6 38 10.5 38 17 32 24 20 33Z" fill="${s>=85?"var(--stamp)":"none"}" stroke="var(--stamp)" stroke-width="3.2" stroke-linejoin="round"/></svg>`:"?"}</span><a href="/types/${b}.html"><img class="flip" src="/img/char/${b}.webp" alt="${b} 캐릭터" width="300" height="340"></a>${s>=85?'<span class="stamp" data-c="p" data-side="c">찰떡 인증</span>':""}</div>
    <div class="vs"><a href="/types/${a}.html">${a}</a><span>×</span><a href="/types/${b}.html">${b}</a></div>
    <div class="muted" style="text-align:center">${esc(T[a].nick)} × ${esc(T[b].nick)}</div>
    <div class="pairname"><mark class="c hl-${rc}">${esc(G.name)}</mark></div>
    <div class="score"><div><b>${s}</b><small>점</small></div></div>
    <div class="card" style="text-align:center"><p class="caption" style="margin-bottom:4px">${rl} 공동 연구 적합도 판정</p><h3 style="margin:0 0 6px"><mark class="c hl-p">${esc(g.title)}</mark></h3><p style="margin:0">${esc(g.text)}</p></div>

    <h2><span class="n hl-y">1</span>케미 그래프</h2>
    <div class="vizrow"><div>${radar(C,{max:100,hl:"var(--hl-"+rc+")"})}</div>
      <div class="fstack">${Object.entries(C).map(([k,v])=>`<div><b>${k} <span class="num">${v}</span></b><br><span class="muted small">${esc(MP.radar[k][lv(v)])}</span></div>`).join("")}</div></div>

    <h2><span class="n hl-p">2</span>${rl}일 때 우리는</h2>
    <div class="icard hl-${rc}"><div class="h">${bub(ri,rc)}${rl} 사이</div><p>${md(G.rel[rel])}</p></div>
    <div class="cards4" style="margin-top:10px">
      <div class="icard hl-b"><div class="h">${bub("search","b")}첫인상</div><p>${md(G.first)}</p></div>
      <div class="icard hl-m"><div class="h">${bub("heart","m")}잘 맞는 점</div><p>${md(G.good)}</p></div>
      <div class="icard hl-o"><div class="h">${bub("spark","o")}부딪히는 점</div><p>${md(G.clash)}</p></div>
      <div class="icard hl-v"><div class="h">${bub("calendar","v")}같이 하면 좋은 것</div><div class="tags3">${G.activities.map(x=>`<span class="hl-v">${esc(x)}</span>`).join("")}</div></div>
      <div class="icard hl-p"><div class="h">${bub("balance","p")}자주 싸우는 주제 TOP3</div><ol class="top3 ilist">${G.fights.map(x=>`<li>${esc(x)}</li>`).join("")}</ol></div>
      <div class="icard hl-y"><div class="h">${bub("quote","y")}서로에게 하면 좋은 말</div><ul class="says ilist">${G.words.map(x=>`<li>“${esc(x)}”</li>`).join("")}</ul></div>
    </div>

    <h2><span class="n hl-m">3</span>네 가지 성향 비교</h2>${ax}
    <h2><span class="n hl-b">4</span>${a}의 연애·관계 스타일</h2><p>${md(T[a].love)}</p>
    <h2><span class="n hl-v">5</span>${b}의 연애·관계 스타일</h2><p>${md(T[b].love)}</p>
    <div id="sharebox"></div>
    <h2><span class="n hl-o">부록</span>${a}의 16유형 궁합 지도</h2>
    <div class="heat">${row.map(([t,v])=>`<a class="${heatClass(v)} ${t===b?"me":""}" href="#${a}-${t}${rel==="lover"?"":"-"+rel}" title="${a} × ${t}: ${v}점">${t}<b>${v}</b></a>`).join("")}</div>
    <div class="heatlegend">낮음 <i class="h1"></i><i class="h2"></i><i class="h3"></i><i class="h4"></i><i class="h5"></i> 높음 · 칸을 누르면 그 궁합으로</div>
    <details style="margin-top:14px"><summary><b>16 × 16 전체 궁합표 보기</b></summary>
      <div class="matrix"><table><tr><th></th>${TYPES.map(t=>`<th class="${t===b?"me":""}">${t}</th>`).join("")}</tr>
      ${TYPES.map(r=>`<tr><th class="${r===a?"me":""}">${r}</th>${TYPES.map(c=>{const v=score(r,c);return `<td class="${heatClass(v)} ${r===a&&c===b?"me":""}" title="${r} × ${c}: ${v}점">${v}</td>`}).join("")}</tr>`).join("")}</table></div></details>`;
  document.querySelectorAll(".relpick button").forEach(x=>x.onclick=()=>{rel=x.dataset.r;show();});
  shareBox(document.getElementById("sharebox"),{title:"MBTI 궁합",text:`${a} × ${b} ${rl} 궁합은 ${s}점! '${G.name}' ㅋㅋ 우리 궁합도 볼래? 👉`,url,name:`MBTI_${a}_${b}`,
    card:{hl:"#FFB8CC",eyebrow:`${rl} 공동 연구 적합도`,big:`${a} × ${b}`,nick:`${s}점 · ${G.name}`,one:g.text,stamp:s>=85?["찰떡","인증"]:null,foot:"우리 둘 궁합 심사 결과"},
    extra:[["clipboard","내 유형 검사","/test.html","o"],["book",`${a} 자료`,`/types/${a}.html`,"p"]]});
}
window.addEventListener("hashchange",()=>{const m=location.hash.match(HASH);if(m){pick=[m[1],m[2]];rel=m[3]||"lover";drawPick(0);drawPick(1);show();scrollTo({top:0,behavior:"smooth"});}});
drawPick(0);drawPick(1);show();
