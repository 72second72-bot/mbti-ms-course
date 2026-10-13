// 쿠팡 파트너스 추천템 (tools/common.py GEAR와 같은 링크, 2026-10-13). 홈 화면용
import {GROUPS,group,myType} from "/js/common.js";
const GEAR={NT:["전략 보드게임","머리 쓰는 주말을 위한 연구 장비","https://link.coupang.com/a/hOo5FJB7Aq","v"],
  NF:["감성 다이어리","생각과 마음을 적어 두는 연구 노트","https://link.coupang.com/a/hOo6D2tYoS","m"],
  SJ:["데일리 플래너","계획을 지키는 연구 일정표","https://link.coupang.com/a/hOo7eoyCjc","b"],
  SP:["여행 필수템","바로 떠나는 현장 조사 장비","https://link.coupang.com/a/hOo7LYCloq","o"]};
export function gearHTML(){
  const m=myType(), gs=Object.keys(GEAR), g=m?group(m):gs[Math.floor(Date.now()/864e5)%4], [name,why,url,c]=GEAR[g];
  return `<div class="gear"><p class="caption">${m?`내 유형 ${m}, ${GROUPS[g]} 연구생의 필수 장비`:`오늘의 연구 장비 추천 · ${GROUPS[g]}`}</p>
  <a class="gearbtn hl-${c}" href="${url}" target="_blank" rel="sponsored noopener"><span class="gl hl-${c}">${g}</span><span><b>${name}</b><small>${why} · 쿠팡에서 보기 →</small></span></a>
  <p class="gearnote">이 링크로 구매하시면 쿠팡 파트너스 활동에 따라 일정액의 수수료를 받을 수 있어요.</p></div>`;
}
