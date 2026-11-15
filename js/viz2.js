// ===== 시각 연출 (2026-11-08): 결과 발표 연출 · 성향 지도 · 기록 변화 그래프 =====
import {AXES,esc} from "/js/common.js";
const HL=["var(--hl-y)","var(--hl-m)","var(--hl-p)","var(--hl-b)"];

// ① 결과 발표: 네 글자가 한 글자씩 형광펜으로 드러나고, 막대가 차오르고, 도장 쾅 + 종이 조각
export function reveal(type,nick,pct,who){
  if(matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const ov=document.createElement("div"); ov.className="reveal";
  ov.innerHTML=`<div class="rv-in"><span class="stamp" data-c="${{NT:"v",NF:"m",SJ:"b",SP:"o"}[(type[1]==="N"?"N"+type[2]:"S"+type[3])]}">심사 통과</span>
    <div class="rv-eye">MBTI 석사과정 · 심사 결과 발표${who?` · <b>${esc(who)}</b> 님`:""}</div>
    <div class="rv-ty"><span class="rv-tyw">${[...type].map((c,i)=>`<span class="rv-l" style="--d:${.25+i*.32}s;--h:${HL[i]}">${c}</span>`).join("")}</span></div>
    <div class="rv-nk" style="--d:1.6s">${esc(nick)}</div>
    <div class="rv-bars">${AXES.map(([a,b],k)=>{const p=pct[k],w=p>=50;return `<div class="rv-bar"><b>${w?a:b}</b><div class="rv-tr"><i style="--w:${w?p:100-p}%;--d:${1.75+k*.12}s;background:${HL[k]}"></i></div><small>${w?p:100-p}%</small></div>`}).join("")}</div>
    <img class="rv-ch" style="--d:2.1s" src="/img/char/${type}.webp" alt="" width="300" height="340">
    <button class="rv-skip">결과 보기 →</button></div>
    ${Array.from({length:26},(_,i)=>`<i class="rv-cf" style="--x:${Math.random()*100}vw;--r:${Math.random()*360}deg;--d:${2.5+Math.random()*.4}s;--c:${HL[i%4]}"></i>`).join("")}`;
  document.body.append(ov); document.body.style.overflow="hidden";
  const close=()=>{ov.classList.add("out"); document.body.style.overflow=""; setTimeout(()=>ov.remove(),400);};
  ov.querySelector(".rv-skip").onclick=close; ov.onclick=e=>{if(e.target===ov)close();};
  setTimeout(close,4300);
}

// ② 성향 지도: 두 축씩 짝지어 2장 (E/I×S/N, T/F×J/P). 가운데 선 = 50%, 점 = 나
export function maps(pct,type){
  const one=(ix,iy,title)=>{
    const [a,b,an,bn]=AXES[ix],[c,d,cn,dn]=AXES[iy], x=10+(100-pct[ix])*.8, y=10+(100-pct[iy])*.8;   // 왼쪽=앞 글자(E), 위=앞 글자(S)
    const q=(t,px,py,on)=>`<text x="${px}" y="${py}" text-anchor="middle" class="mq${on?" on":""}">${t}</text>`;
    const me=type[ix]+type[iy];
    return `<figure class="pmap"><figcaption>${title}</figcaption><svg viewBox="0 0 100 100" role="img" aria-label="${title}">
      <rect x="10" y="10" width="80" height="80" class="mbg"/>
      <rect x="${type[ix]===a?10:50}" y="${type[iy]===c?10:50}" width="40" height="40" class="mme" style="fill:${HL[ix]}"/>
      <line x1="50" y1="10" x2="50" y2="90" class="mln"/><line x1="10" y1="50" x2="90" y2="50" class="mln"/>
      ${q(a+c,20,22,me===a+c)}${q(b+c,80,22,me===b+c)}${q(a+d,20,86,me===a+d)}${q(b+d,80,86,me===b+d)}
      <text x="10" y="7" class="max">${an} ${a}</text><text x="90" y="7" class="max" text-anchor="end">${bn} ${b}</text>
      <text x="7" y="12" class="max" transform="rotate(-90 7 12)" text-anchor="end">${cn} ${c}</text><text x="7" y="88" class="max" transform="rotate(-90 7 88)">${dn} ${d}</text>
      <circle cx="${x}" cy="${y}" r="4.2" class="mdot"/><circle cx="${x}" cy="${y}" r="7" class="mring"/>
    </svg></figure>`;
  };
  return `<p class="caption" style="margin:18px 0 6px">그림 A. 나의 성향 지도 <span class="muted">(가운데에 가까울수록 반반, 빨간 점이 나)</span></p>
    <div class="pmaps">${one(0,1,"에너지 · 인식")}${one(2,3,"판단 · 생활")}</div>`;
}

// ③ 기록 변화 그래프: 오래된 기록 → 최근 기록, 네 축의 앞 글자 % 꺾은선
export function trend(hist){
  const h=[...hist].reverse().slice(-10); if(h.length<2) return "";
  const W=320,H=150,L=28,R=10,T=12,B=26, X=i=>L+(W-L-R)*(h.length===1?0:i/(h.length-1)), Y=v=>T+(H-T-B)*(1-v/100);
  const lines=AXES.map(([a],k)=>`<polyline points="${h.map((r,i)=>`${X(i).toFixed(1)},${Y(r.pct[k]).toFixed(1)}`).join(" ")}" class="tl" style="stroke:${HL[k]}"/>
    ${h.map((r,i)=>`<circle cx="${X(i).toFixed(1)}" cy="${Y(r.pct[k]).toFixed(1)}" r="3.2" class="tp" style="fill:${HL[k]}"><title>${a} ${r.pct[k]}%</title></circle>`).join("")}`).join("");
  return `<div class="card trend"><p class="caption" style="margin:0 0 4px">그림 1. 회차별 성향 변화 <span class="muted">(최근 ${h.length}회 · 50% 위면 앞 글자 쪽)</span></p>
    <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="회차별 성향 변화">
      ${[0,50,100].map(v=>`<line x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}" class="${v===50?"tmid":"tgrid"}"/><text x="${L-5}" y="${Y(v)+3}" text-anchor="end" class="tax">${v}</text>`).join("")}
      ${h.map((r,i)=>`<text x="${X(i)}" y="${H-8}" text-anchor="${i===0?"start":i===h.length-1?"end":"middle"}" class="tax">${i+1}회 ${r.type}</text>`).join("")}
      ${lines}</svg>
    <div class="tleg">${AXES.map(([a,b],k)=>`<span><i style="background:${HL[k]}"></i>${a} ↔ ${b}</span>`).join("")}</div></div>`;
}
