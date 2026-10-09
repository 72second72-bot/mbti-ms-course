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
    <p class="muted small" style="margin-top:12px">50%에 가까운 축은 상황에 따라 양쪽이 다 나올 수 있다는 뜻이에요.</p></div>`;
}
const full=url+(m?location.hash:"");
document.getElementById("share").innerHTML=`
  <button class="btn sm" id="s1">결과 공유하기</button>
  <button class="btn sm ghost" id="s2">링크 복사</button>
  <a class="btn sm ghost" href="/match.html#${type}-${myType()&&myType()!==type?myType():"ENFP"}">궁합 보기</a>
  <a class="btn sm ghost" href="/test.html">${m?"다시 검사":"나도 검사하기"}</a>`;
document.getElementById("s1").onclick=()=>share(`나는 ${type} ${nick}`,`내 MBTI는 ${type} ${nick}! 너는 뭐야? 무료 검사 👉`,full);
document.getElementById("s2").onclick=()=>copy(full);
