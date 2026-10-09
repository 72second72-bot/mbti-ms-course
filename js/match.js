// ===== 두 유형 궁합: 축별 같음/다름 + 잘 맞는/삐걱대는 유형 목록으로 점수(52~98) =====
import {TYPES,AXES,group,data,esc,md,myType,SITE,log} from "/js/common.js";
import {shareBox} from "/js/card.js";
const [T,M]=await Promise.all([data("types"),data("match")]);
let pick=[myType()||"ENFP","INFJ"];
const h=location.hash.match(/([EI][SN][TF][JP])-([EI][SN][TF][JP])/);
if(h) pick=[h[1],h[2]];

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
  history.replaceState(null,"","#"+a+"-"+b);
  if(lastLogged!==a+b){ lastLogged=a+b; setTimeout(()=>{ if(lastLogged===a+b) log("game",{game:"match",type:a,score:s,result:b}); },4000); }   // 4초 이상 본 조합만
  const ax=AXES.map(([x,y,xn,yn],i)=>{
    const same=a[i]===b[i], L=M.axis[x+y][same?"same":"diff"];
    return `<div class="card" style="margin-top:10px"><p class="caption" style="margin:0 0 4px">${xn}·${yn} — ${a[i]} / ${b[i]} · ${same?"같음":"다름"}</p><p style="margin:0">${esc(L[hash(a+b+i)%L.length])}</p>${same?"":`<p class="muted small" style="margin:6px 0 0">※ ${esc(M.tips[x+y])}</p>`}</div>`;
  }).join("");
  const url=`${SITE.url}/match.html#${a}-${b}`;
  document.getElementById("out").innerHTML=`
    <div class="vs"><a href="/types/${a}.html">${a}</a><span>×</span><a href="/types/${b}.html">${b}</a></div>
    <div class="muted" style="text-align:center">${esc(T[a].nick)} × ${esc(T[b].nick)}</div>
    <div class="score"><div><b>${s}</b><small>점</small></div>${s>=85?'<div class="stamp">찰떡<br>인증</div>':""}</div>
    <div class="card" style="text-align:center"><p class="caption" style="margin-bottom:4px">공동 연구 적합도 판정</p><h3 style="margin:0 0 6px"><mark class="c hl-p">${esc(g.title)}</mark></h3><p style="margin:0">${esc(g.text)}</p></div>
    <h2><span class="n hl-y">1</span>네 가지 성향 비교</h2>${ax}
    <h2><span class="n hl-p">2</span>${a}의 연애·관계 스타일</h2><p>${md(T[a].love)}</p>
    <h2><span class="n hl-m">3</span>${b}의 연애·관계 스타일</h2><p>${md(T[b].love)}</p>
    <div id="sharebox"></div>
    <h2><span class="n hl-o">부록</span>${a}와(과) 잘 맞는 유형 순위</h2>
    <div class="chips">${TYPES.filter(t=>t!==a).map(t=>[t,score(a,t)]).sort((x,y)=>y[1]-x[1]).slice(0,5).map(([t,v],i)=>`<a class="chip" href="#${a}-${t}">${i+1}위 ${t} ${v}점</a>`).join("")}</div>`;
  shareBox(document.getElementById("sharebox"),{title:"MBTI 궁합",text:`${a} × ${b} 궁합은 ${s}점! 우리 궁합도 볼래? 👉`,url,name:`MBTI_${a}_${b}`,
    card:{hl:"#FFB8CC",eyebrow:"공동 연구 적합도",big:`${a} × ${b}`,nick:`${s}점 · ${g.title}`,one:g.text,stamp:s>=85?["찰떡","인증"]:null,foot:"우리 둘 궁합 심사 결과"},
    extra:[["clipboard","내 유형 검사","/test.html","o"],["book",`${a} 자료`,`/types/${a}.html`,"p"]]});
}
window.addEventListener("hashchange",()=>{const m=location.hash.match(/([EI][SN][TF][JP])-([EI][SN][TF][JP])/);if(m){pick=[m[1],m[2]];drawPick(0);drawPick(1);show();scrollTo({top:0,behavior:"smooth"});}});
drawPick(0);drawPick(1);show();
