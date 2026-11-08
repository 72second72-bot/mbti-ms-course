// ===== 내 연구 기록: 이 기기에 저장된 검사 결과 목록 (2026-11-04). 서버로 보내지 않음 =====
import {AXES,getHistory,delHistory,esc,data,group} from "/js/common.js";
import {trend} from "/js/viz2.js";
const T=await data("types"), box=document.getElementById("list");
const fmt=s=>{const d=new Date(s);return `${d.getFullYear()}.${d.getMonth()+1}.${d.getDate()} ${String(d.getHours()).padStart(2,"0")}:${String(d.getMinutes()).padStart(2,"0")}`;};
function draw(){
  const h=getHistory();
  document.getElementById("cnt").textContent=h.length;
  document.getElementById("clear").hidden=!h.length;
  if(!h.length){box.innerHTML=`<div class="card rec-empty"><p><b>아직 이 기기에 저장된 결과가 없어요.</b></p><p class="muted small">검사를 마치면 결과가 여기에 차곡차곡 쌓여요.</p></div>`;return;}
  box.innerHTML=trend(h)+h.map((r,i)=>`<article class="rec g-${group(r.type)}">
    <div class="rec-h"><span class="rec-no">기록 ${h.length-i}</span><b>${esc(r.nick)}</b><span class="muted small">${fmt(r.at)} · ${r.quick?"빠른 검사":"정밀 검사"}</span></div>
    <div class="rec-ty"><span class="ty">${r.type}</span><span class="nk">${esc(T[r.type]?.nick||"")}</span></div>
    <div class="bars">${AXES.map(([a,b,an,bn],k)=>{const p=r.pct[k],w=p>=50;return `
      <div class="bar hl-${"ympb"[k]}"><div class="lbl"><span class="${w?"w":""}">${an} ${a} ${p}%</span><span class="${w?"":"w"}">${100-p}% ${b} ${bn}</span></div>
      <div class="track"><i style="width:${w?p:100-p}%" class="${w?"":"r"}"></i></div></div>`}).join("")}</div>
    <div class="rec-act"><a class="btn sm" href="/types/${r.type}.html#p=${r.pct.join("-")}&r=${r.id}">결과 자세히 보기</a><button class="linkbtn" data-del="${r.id}">이 기록 지우기</button></div>
  </article>`).join("");
  box.querySelectorAll("[data-del]").forEach(b=>b.onclick=()=>{if(confirm("이 기록을 지울까요?")){delHistory(b.dataset.del);draw();}});
}
document.getElementById("clear").onclick=()=>{if(confirm("이 기기에 저장된 기록을 모두 지울까요?")){delHistory();draw();}};
draw();
