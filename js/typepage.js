// ===== 유형 페이지(/types/XXXX.html): 검사 직후(#p=비율)면 '내 결과' 막대와 공유 버튼을 보여 줌 =====
import {AXES,SITE,share,copy,myType,esc} from "/js/common.js";
const type=document.body.dataset.type, nick=document.body.dataset.nick;
const box=document.getElementById("mine");
const m=location.hash.match(/p=(\d{1,3})-(\d{1,3})-(\d{1,3})-(\d{1,3})/);
const url=`${SITE.url}/types/${type}.html`;
if(m){
  const pct=m.slice(1,5).map(Number);
  const mineNow=myType()===type;
  document.querySelector(".cover .stamp")?.removeAttribute("hidden");
  box.innerHTML=`<div class="card" style="margin-top:22px">
    <p class="caption">표 1. ${mineNow?"나의 성향 비율 (심사 결과)":"공유받은 결과의 성향 비율"}</p>
    <div class="bars">${AXES.map(([a,b,an,bn],k)=>{const p=pct[k],w=p>=50;return `
      <div class="bar"><div class="lbl"><span class="${w?"w":""}">${an} ${a} ${p}%</span><span class="${w?"":"w"}">${100-p}% ${b} ${bn}</span></div>
      <div class="track"><i style="width:${w?p:100-p}%" class="${w?"":"r"}"></i></div></div>`}).join("")}</div>
    ${edge(pct)}</div>`;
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
const full=url+(m?location.hash:"");
document.getElementById("share").innerHTML=`
  <button class="btn sm" id="s1">결과 공유하기</button>
  <button class="btn sm ghost" id="s2">링크 복사</button>
  <a class="btn sm ghost" href="/match.html#${type}-${myType()&&myType()!==type?myType():"ENFP"}">궁합 보기</a>
  <a class="btn sm ghost" href="/test.html">${m?"다시 검사":"나도 검사하기"}</a>`;
document.getElementById("s1").onclick=()=>share(`나는 ${type} ${nick}`,`내 MBTI는 ${type} ${nick}! 너는 뭐야? 무료 검사 👉`,full);
document.getElementById("s2").onclick=()=>copy(full);
