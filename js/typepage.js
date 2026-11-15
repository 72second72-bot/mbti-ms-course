// ===== 유형 페이지(/types/XXXX.html): 검사 직후(#p=비율)면 '내 결과' 막대와 공유 버튼을 보여 줌 =====
import {AXES,SITE,myType,getHistory,esc} from "/js/common.js";
import {shareBox} from "/js/card.js";
import {reveal,maps} from "/js/viz2.js";
const type=document.body.dataset.type, nick=document.body.dataset.nick;
const box=document.getElementById("mine");
const m=location.hash.match(/p=(\d{1,3})-(\d{1,3})-(\d{1,3})-(\d{1,3})/);
const url=`${SITE.url}/types/${type}.html`;
const rid=(location.hash.match(/[&#]r=([a-z0-9]+)/)||[])[1], rec=rid?getHistory().find(r=>r.id===rid):null;   // 이 기기에 저장된 내 기록이면 이름·날짜 표시
if(m){
  const pct=m.slice(1,5).map(Number);
  const mineNow=myType()===type;
  const st0=document.querySelector(".cover .stamp"), dd=rec?new Date(rec.at):new Date(); if(st0){st0.removeAttribute("hidden"); st0.dataset.d=`${dd.getMonth()+1}.${dd.getDate()}`; st0.innerHTML=`심사 통과 · ${st0.dataset.d}`;}   // 테이프에 심사 날짜
  box.innerHTML=`<div class="card" style="margin-top:22px">
    <p class="caption">표 1. ${rec?`<b>${esc(rec.nick)}</b> 님의 성향 비율 · ${new Date(rec.at).toLocaleDateString("ko-KR")} ${rec.quick?"빠른":"정밀"} 검사`:mineNow?"나의 성향 비율 (심사 결과)":"공유받은 결과의 성향 비율"}</p>
    <div class="bars">${AXES.map(([a,b,an,bn],k)=>{const p=pct[k],w=p>=50;return `
      <div class="bar hl-${"ympb"[k]}"><div class="lbl"><span class="${w?"w":""}">${an} ${a} ${p}%</span><span class="${w?"":"w"}">${100-p}% ${b} ${bn}</span></div>
      <div class="track"><i style="width:${w?p:100-p}%" class="${w?"":"r"}"></i></div></div>`}).join("")}</div>
    ${maps(pct,type)}
    ${edge(pct)}</div>`;
  mixed(pct);
  // 검사를 막 끝내고 들어왔을 때만 발표 연출 (새로고침·공유 링크로는 안 나옴)
  let fresh=false; try{fresh=sessionStorage.getItem("mbti_reveal")===rid&&!!rid; if(fresh) sessionStorage.removeItem("mbti_reveal");}catch(e){}
  if(fresh) reveal(type,nick,pct,rec?.nick);
}
// 경계 축이 둘 이상이면 표지 맨 위부터 '고르게 나타났어요'로 (큰 유형명만 기억하지 않게, 2026-10-20)
function mixed(pct){
  const near=AXES.map((ax,k)=>Math.abs(pct[k]-50)<=5?k:-1).filter(k=>k>=0); if(near.length<2) return;
  const cov=document.querySelector(".cover"); cov.classList.add("mixed");
  const lead=near.length===4?"네 가지 성향이 모두 고르게 나타났어요":`${near.length}가지 성향이 거의 반반으로 나타났어요`;
  cov.querySelector(".ty").insertAdjacentHTML("beforebegin",`<div class="mixnote"><b>${lead}</b><span>아래는 그중 <b>가장 가까운 유형</b>이에요. 한 유형으로 딱 잘라 말하기 어려운 결과라, 함께 볼 유형도 꼭 읽어 보세요.</span></div>`);
  const st=cov.querySelector(".stamp"); if(st) st.innerHTML=`혼합 판정${st.dataset.d?" · "+st.dataset.d:""}`;
}
function edge(pct){
  // 45~55%인 축은 경계형: 그 글자를 뒤집은 유형도 함께 안내
  const near=AXES.map((ax,k)=>[ax,k,Math.abs(pct[k]-50)]).filter(x=>x[2]<=5).sort((x,y)=>x[2]-y[2]);
  if(!near.length) return `<p class="muted small" style="margin-top:12px">50%에 가까운 축일수록 상황에 따라 양쪽이 다 나올 수 있어요.</p>`;
  const flip=ks=>type.split("").map((c,k)=>ks.includes(k)?(c===AXES[k][0]?AXES[k][1]:AXES[k][0]):c).join("");
  const names=near.map(([ax,k])=>`${ax[2]}·${ax[3]}(${ax[0]}/${ax[1]}) ${pct[k]}:${100-pct[k]}`).join(", ");
  // 한 글자씩 뒤집은 유형 + (경계 축이 둘 이상이면) 모두 뒤집은 유형
  const alts=[...near.map(([ax,k])=>flip([k])),...(near.length>1?[flip(near.map(x=>x[1]))]:[])];
  return `<div style="margin-top:14px;padding:12px 14px;border:1.5px solid var(--ink);border-radius:4px;background:var(--bg)">
    <b><mark>경계형 판정</mark></b> ${names}로 거의 반반이에요. 이 축은 그날 기분이나 상황에 따라 결과가 바뀔 수 있어요.<br>
    함께 볼 연구 자료: ${alts.map(t=>`<a href="/types/${t}.html"><b>${t}</b></a>`).join(" · ")}</div>`;
}
const full=url+(m?"#p="+m.slice(1,5).join("-"):"");   // 공유 링크에는 기록 번호(r=)를 빼고 비율만
const pct=m?m.slice(1,5).map(Number):null;
shareBox(document.getElementById("share"),{
  title:`나는 ${type} ${nick}`, text:`내 MBTI는 ${type} ${nick}! 너는 뭐야? 무료 검사 👉`, url:full, name:`MBTI_${type}`,
  card:{hl:{NT:"#D3C2FF",NF:"#A6E8CC",SJ:"#AFD6FF",SP:"#FFCB94"}[document.querySelector("main").className.match(/g-(\w\w)/)[1]],eyebrow:document.querySelector(".cover .eyebrow")?.textContent.replace(SITE.name,"").trim(), big:type, nick,
    one:document.querySelector(".cover .one")?.textContent||"",
    bars:pct?AXES.map(([a,b,an,bn],k)=>[`${an} ${a}`,`${b} ${bn}`,pct[k]]):null,
    stamp:pct?["심사","통과"]:null, foot:pct?"나의 MBTI 심사 결과":"너는 어떤 유형이야?", char:type},
  extra:[...(m?[["diploma","학위증 받기",`/diploma.html#${type}`,"y"]]:[]),...(getHistory().length?[["clipboard","내 기록",`/records.html`,"b"]]:[]),["calendar","사주와 비교",`/saju.html?t=${type}`,"y"],["heart","궁합 보기",`/match.html#${type}-${myType()&&myType()!==type?myType():"ENFP"}`,"p"],["refresh",m?"다시 검사":"나도 검사","/test.html","o"]]
});
// 공감 포인트 체크 (2026-11-12): 눌러서 표시, 몇 개 해당하는지 판정
(()=>{const ul=document.querySelector(".checks"); if(!ul) return; const res=document.querySelector(".chk-res"), n=+ul.dataset.n, ty=document.body.dataset.type;
  ul.querySelectorAll("button").forEach(b=>b.onclick=()=>{ b.classList.toggle("on"); const k=ul.querySelectorAll("button.on").length, r=k/n;
    res.innerHTML=k?`<b>${k}/${n}</b> 해당 · ${r>=.8?`<mark class="c">빼박 ${ty}</mark> 판정!`:r>=.5?`<mark class="c">꽤 ${ty}</mark>스러운 편`:`살짝 ${ty} 맛 정도`}`:""; });})();
