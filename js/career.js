// ===== 연구실: 진로 연구실 (2026-10-15) — 유형을 고르면 진로 보고서 (일 스타일·직무·환경·공부법·면접·시간 관리) =====
import {TYPES,GROUPS,group,data,esc,md,myType,SITE,log,bub} from "/js/common.js";
import {shareBox} from "/js/card.js";
const [T,P,C]=await Promise.all([data("types"),data("types_plus"),data("career")]);
const $=s=>document.querySelector(s), AX=[["E","I"],["S","N"],["T","F"],["J","P"]];
let cur=(location.hash.slice(1).toUpperCase().match(/^[EI][SN][TF][JP]$/)||[myType()||"ENFJ"])[0];
function picker(){
  $("#pick").innerHTML=`<div class="mp-ax">${AX.map((p,i)=>`<div class="seg">${p.map(l=>`<button data-i="${i}" data-l="${l}"${cur[i]===l?' class="on"':""}>${l}</button>`).join("")}</div>`).join("")}</div>`;
  $("#pick").querySelectorAll("button").forEach(b=>b.onclick=()=>{const a=cur.split("");a[+b.dataset.i]=b.dataset.l;cur=a.join("");picker();report();});
}
function report(){
  const t=cur, X=T[t], W=P[t].work_detail, g=group(t), G=C.group[g];
  history.replaceState(null,"","#"+t);
  $("#out").innerHTML=`<section class="card g-${g}" style="margin-top:16px">
    <p class="caption">진로 연구 보고서</p><h2 style="margin:4px 0"><mark class="c">${t} ${esc(X.nick)}</mark></h2>
    <p style="margin:6px 0 0"><b>${esc(G.title)}</b> ${esc(G.rx)}</p></section>
  <h2><span class="n hl-y">1</span>일하는 방식</h2><p>${md(W.style)}</p><p>${md(W.role)}</p>
  <h2><span class="n hl-m">2</span>잘 맞는 직무</h2><div class="chips">${X.jobs.map(j=>`<span class="chip">${esc(j)}</span>`).join("")}</div>
  <div class="grid2" style="margin-top:12px"><div class="card"><p class="caption">신입일 때</p>${md(W.junior)}</div><div class="card"><p class="caption">상사가 되면</p>${md(W.boss)}</div></div>
  <h2><span class="n hl-b">3</span>나에게 맞는 일터</h2><p>${esc(C.env[t[0]])}</p>
  <h2><span class="n hl-v">4</span>공부·자격증 전략</h2><p>${esc(C.learn[t[1]])}</p>
  <h2><span class="n hl-p">5</span>면접 어필 포인트</h2><p>${esc(C.pitch[t[2]])}</p>
  <h2><span class="n hl-o">6</span>시간 관리 처방</h2><p>${esc(C.time[t[3]])}</p>
  <h2><span class="n hl-y">7</span>함께 일하면 좋은 동료</h2>
  <div class="pairs">${X.best.map(u=>`<a href="/match.html#${t}-${u}-coworker">${u} <span class="muted small">${esc(T[u].nick)}</span></a>`).join("")}</div>
  <div id="cshare" style="margin-top:20px"></div>`;
  shareBox($("#cshare"),{title:`${t} 진로 연구 보고서`,text:`${t} ${X.nick}에게 맞는 일과 면접 어필 포인트 👉`,url:`${SITE.url}/career.html#${t}`,name:`MBTI_career_${t}`,
    card:{hl:{NT:"#D3C2FF",NF:"#A6E8CC",SJ:"#AFD6FF",SP:"#FFCB94"}[g],eyebrow:"진로 연구실",big:t,nick:X.nick,one:"잘 맞는 직무: "+X.jobs.slice(0,3).join(" · "),bars:null,stamp:["진로","연구"],foot:"나의 진로 연구 보고서"},
    extra:[["clipboard","연구 자료",`/types/${t}.html`,"m"],["refresh","나도 검사","/test.html","o"]]});
  log("game",{game:"career",type:t});
}
picker(); report();
