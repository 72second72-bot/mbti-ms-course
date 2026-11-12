// ===== 오늘의 토론 공유 (2026-11-12 운영자 '토론은 공유가 있어야 재밌지') =====
// today 페이지의 .debate에서 A/B를 고르면 그 아래에 공유 상자: 링크(내 선택이 담긴 문구)·이미지·인스타 스토리.
// 옛 날짜 페이지에도 붙도록 common.js가 .debate가 있을 때만 불러옴. 받은 사람은 /today/#debate 로 와서 직접 고름
import {SITE} from "/js/common.js";
import {shareBox} from "/js/card.js";
// 토론 카드 그림 (2026-11-12 운영자 '공유 이미지 단조로움'): A·B 두 선택지 + VS + 내 선택 도장 + 기울어진 저울
const C={paper:"#F6F3EA",card:"#FFFEF9",ink:"#191917",sub:"#625D51",line:"#DCD6C6",stamp:"#C8382B",A:"#FFE45A",B:"#FFB8CC"};
const F=(w,s)=>`${w} ${s}px "Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif`;
function wrap(x,t,mw){const o=[];let c="";for(const ch of t.split(" ")){const n=c?c+" "+ch:ch;if(x.measureText(n).width<=mw){c=n;continue}if(c)o.push(c);c=ch}if(c)o.push(c);return o}
async function drawDebate({title,a,b,pick,label,hl},story){
  try{await document.fonts.load(F(800,40));}catch(e){}
  const W=1080,H=story?1920:1350,cv=document.createElement("canvas");cv.width=W;cv.height=H;const x=cv.getContext("2d");
  x.fillStyle=C.paper;x.fillRect(0,0,W,H);
  x.strokeStyle="rgba(25,25,23,.06)";x.lineWidth=2;for(let yy=0;yy<H;yy+=44){x.beginPath();x.moveTo(0,yy);x.lineTo(W,yy);x.stroke()}   // 줄 노트
  const top=story?260:70;
  x.fillStyle=C.ink;x.font=F(800,34);x.textAlign="left";x.fillText("MBTI 석사과정",60,top+40);
  x.fillStyle=C.sub;x.font=F(700,28);x.textAlign="right";x.fillText(title,W-60,top+40);
  x.fillStyle=C.ink;x.fillRect(60,top+66,W-120,4);
  x.textAlign="center";x.font=F(900,64);x.fillText("너라면 어느 쪽?",W/2,top+170);
  const box=(k,txt,y)=>{const on=k===pick,bx=110,bw=W-220,bh=210;
    x.save(); if(!on) x.globalAlpha=.45;
    x.fillStyle=C.ink;if(on)x.fillRect(bx+12,y+12,bw,bh);
    x.fillStyle=on?C[k]:C.card;x.fillRect(bx,y,bw,bh);x.strokeStyle=C.ink;x.lineWidth=on?6:3;x.strokeRect(bx,y,bw,bh);
    x.fillStyle=C.ink;x.beginPath();x.arc(bx+90,y+bh/2,46,0,7);x.fill();x.fillStyle="#fff";x.font=F(900,52);x.textAlign="center";x.fillText(k,bx+90,y+bh/2+18);
    x.fillStyle=C.ink;x.font=F(800,48);x.textAlign="left";const ls=wrap(x,txt,bw-220).slice(0,2);ls.forEach((l,i)=>x.fillText(l,bx+170,y+bh/2+16+(i-(ls.length-1)/2)*60));
    x.restore();
    if(on){x.save();x.translate(bx+bw-70,y+20);x.rotate(.18);x.strokeStyle=C.stamp;x.fillStyle=C.stamp;x.lineWidth=6;x.strokeRect(-95,-34,190,68);x.font=F(900,40);x.textAlign="center";x.fillText("내 선택",0,14);x.restore();}};
  const y1=top+240,y2=y1+330;box("A",a,y1);box("B",b,y2);
  x.fillStyle=C.card;x.strokeStyle=C.stamp;x.lineWidth=6;x.beginPath();x.arc(W/2,y1+270,58,0,7);x.fill();x.stroke();x.fillStyle=C.stamp;x.font=F(900,50);x.textAlign="center";x.fillText("VS",W/2,y1+288);
  // 저울: 고른 쪽으로 기울기
  const sy=y2+330,tilt=pick==="A"?-.16:.16;x.save();x.translate(W/2,sy);x.strokeStyle=C.ink;x.lineWidth=6;x.lineCap="round";
  x.beginPath();x.moveTo(0,0);x.lineTo(0,110);x.moveTo(-60,110);x.lineTo(60,110);x.stroke();
  x.rotate(tilt);x.beginPath();x.moveTo(-200,0);x.lineTo(200,0);x.stroke();
  [[-200,"A"],[200,"B"]].forEach(([px,k])=>{x.save();x.translate(px,0);x.rotate(-tilt);x.beginPath();x.moveTo(0,0);x.lineTo(-40,70);x.moveTo(0,0);x.lineTo(40,70);x.stroke();x.fillStyle=k===pick?C[k]:C.card;x.beginPath();x.moveTo(-60,70);x.lineTo(60,70);x.lineTo(40,96);x.lineTo(-40,96);x.closePath();x.fill();x.stroke();x.fillStyle=C.ink;x.font=F(900,30);x.textAlign="center";x.fillText(k,0,92);x.restore();});
  x.fillStyle=C.ink;x.beginPath();x.arc(0,0,12,0,7);x.fill();x.restore();
  x.font=F(800,40);const tw=x.measureText(label).width;x.fillStyle=hl;x.fillRect(W/2-tw/2-10,sy+172,tw+20,26);x.fillStyle=C.ink;x.textAlign="center";x.fillText(label,W/2,sy+190);
  const fy=story?H-420:H-110;x.textAlign="left";x.fillStyle=C.ink;x.font=F(800,40);x.fillText("너는 A? B? 오늘의 토론 참여하기",60,fy);
  x.fillStyle=C.sub;x.font=F(700,28);x.fillText(SITE.url.replace("https://","")+"/today  ·  @"+SITE.insta,60,fy+48);
  if(story){const tag="@"+SITE.insta;x.font=F(900,54);const w=x.measureText(tag).width+110,px=(W-w)/2,py=H-250;
    x.fillStyle=C.sub;x.font=F(700,30);x.textAlign="center";x.fillText("태그하고 올리면 연구진이 스토리에서 소개해 드려요",W/2,py-34);
    x.fillStyle=C.ink;x.fillRect(px+8,py+8,w,104);x.fillStyle=C.A;x.fillRect(px,py,w,104);x.strokeStyle=C.ink;x.lineWidth=4;x.strokeRect(px,py,w,104);x.fillStyle=C.ink;x.font=F(900,54);x.fillText(tag,W/2,py+72);}
  return new Promise(r=>cv.toBlob(r,"image/png"));
}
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
      draw:st=>drawDebate({title,a:d.querySelector(".dA .tx").textContent,b:d.querySelector(".dB .tx").textContent,pick:L,label:N[p]+" 쪽 연구생",hl:HL[p]},st),
      card:{hl:HL[p],eyebrow:title,big:L,nick:N[p]+" 쪽 연구생",one:`“${me}”`,bars:null,stamp:["토론","참여"],foot:"너는 A? B? 오늘의 토론 참여하기"},
      extra:[["balance","밸런스 게임","/balance.html","m"]]});
  }));
});
