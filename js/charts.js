// ===== 그래프 부품 (tools/viz.py와 같은 모양): 육각 레이더 =====
import {esc} from "/js/common.js";
export function radar(stats,{hl="var(--hl-y)",size=300,max=10}={}){
  const keys=Object.keys(stats), n=keys.length, c=size/2, R=size*0.34;
  const pt=(i,r)=>[c+r*Math.sin(2*Math.PI*i/n), c-r*Math.cos(2*Math.PI*i/n)];
  const poly=a=>a.map(([x,y])=>`${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
  const ring=k=>poly(keys.map((_,i)=>pt(i,R*k/5)));
  // 눈금 띠를 번갈아 칠하고 면은 반투명 → 눈금이 비쳐 보여 '능력치 그래프'로 읽힘 (tools/viz.py와 같은 모양)
  const bands=[5,4,3,2,1].map(k=>`<polygon points="${ring(k)}" fill="${k%2?"var(--band)":"var(--paper)"}"/>`).join("");
  const grid=bands+[1,2,3,4,5].map(k=>`<polygon points="${ring(k)}" fill="none" stroke="var(--grid)" stroke-width="${k==5?1.6:1}"/>`).join("");
  const spokes=keys.map((_,i)=>{const [x,y]=pt(i,R);return `<line x1="${c}" y1="${c}" x2="${x}" y2="${y}" stroke="var(--grid)"/>`}).join("");
  const vals=keys.map((k,i)=>pt(i,R*stats[k]/max));
  return `<svg class="radar" viewBox="0 0 ${size} ${size}" role="img" aria-label="그래프">${grid}${spokes}
    <polygon points="${poly(vals)}" fill="${hl}" fill-opacity=".6" stroke="var(--ink)" stroke-width="2.2" stroke-linejoin="round"/>
    ${vals.map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="4.5" fill="var(--paper)" stroke="var(--ink)" stroke-width="2"><title>${esc(keys[i])} ${stats[keys[i]]}</title></circle>`).join("")}
    ${keys.map((k,i)=>{const [x,y]=pt(i,R+30);return `<text x="${x}" y="${y+5}" text-anchor="middle" font-size="13.5" font-weight="800" fill="var(--ink)">${esc(k)} <tspan fill="var(--sub)" font-weight="700">${stats[k]}</tspan></text>`}).join("")}</svg>`;
}
export const heatClass=s=>s>=90?"h5":s>=80?"h4":s>=70?"h3":s>=60?"h2":"h1";
