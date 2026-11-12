// ===== 오늘의 토론 공유 (2026-11-12 운영자 '토론은 공유가 있어야 재밌지') =====
// today 페이지의 .debate에서 A/B를 고르면 그 아래에 공유 상자: 링크(내 선택이 담긴 문구)·이미지·인스타 스토리.
// 옛 날짜 페이지에도 붙도록 common.js가 .debate가 있을 때만 불러옴. 받은 사람은 /today/#debate 로 와서 직접 고름
import {SITE} from "/js/common.js";
import {shareBox} from "/js/card.js";
const N={E:"외향 E",I:"내향 I",S:"감각 S",N:"직관 N",T:"사고 T",F:"감정 F",J:"판단 J",P:"인식 P"};
const HL={E:"#FFE45A",I:"#AFD6FF",S:"#A6E8CC",N:"#D3C2FF",T:"#AFD6FF",F:"#FFB8CC",J:"#FFCB94",P:"#A6E8CC"};
document.querySelectorAll(".debate").forEach((d,i)=>{
  const ax=d.dataset.axis,a=d.dataset.a,b=ax.replace(a,"");
  const box=document.createElement("div"); box.className="dshare no-print"; box.hidden=true;
  d.nextElementSibling.after(box);
  const h=d.previousElementSibling, title=h?[...h.childNodes].map(n=>n.textContent.trim()).filter(Boolean).join(" "):"오늘의 토론";
  d.querySelectorAll("button").forEach(x=>x.addEventListener("click",()=>{
    const k=x.dataset.k, L=k.toUpperCase(), me=x.querySelector(".tx").textContent, other=d.querySelector(k==="a"?".dB .tx":".dA .tx").textContent, p=k==="a"?a:b;
    const url=`${SITE.url}/today/#debate`;
    box.hidden=false;
    shareBox(box,{title:`MBTI 토론: ${me} vs ${other}`,text:`[${title}] 나는 ${L}! "${me}" 골랐어 🙋 너는 A? B?\nA ${d.querySelector(".dA .tx").textContent} vs B ${d.querySelector(".dB .tx").textContent}\n👉`,url,name:`MBTI_debate_${L}`,
      card:{hl:HL[p],eyebrow:title,big:L,nick:N[p]+" 쪽 연구생",one:`“${me}”`,bars:null,stamp:["토론","참여"],foot:"너는 A? B? 오늘의 토론 참여하기"},
      extra:[["balance","밸런스 게임","/balance.html","m"]]});
  }));
});
