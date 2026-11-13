// ===== 연구실: 학위 수여식 (2026-10-15) — 이름·유형으로 'MBTI 석사 학위증' 이미지(1080×1350) =====
import {TYPES,group,data,esc,myType,SITE,log,toast} from "/js/common.js";
import {saveBlob,charImg} from "/js/card.js";
const T=await data("types"), P=await data("types_plus"), $=s=>document.querySelector(s), AX=[["E","I"],["S","N"],["T","F"],["J","P"]];
const C={paper:"#F6F3EA",card:"#FFFEF9",ink:"#191917",sub:"#625D51",line:"#DCD6C6",stamp:"#C8382B"};
const HL={NT:"#D3C2FF",NF:"#A6E8CC",SJ:"#AFD6FF",SP:"#FFCB94"};
const F=(w,s)=>`${w} ${s}px "Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif`;
let cur=(location.hash.slice(1).toUpperCase().match(/^[EI][SN][TF][JP]$/)||[myType()||"ENFP"])[0];
const LW={E:"외향",I:"내향",S:"감각",N:"직관",T:"사고",F:"감정",J:"판단",P:"인식"};
// 글자 폭이 maxw를 넘으면 글씨를 줄여 맞춤
function fit(x,w,size,text,maxw){let s=size; do{x.font=F(w,s);}while(x.measureText(text).width>maxw&&(s-=2)>20);}
// 능력치 육각 레이더 (사이트 charts.js radar와 같은 모양)
function radar(x,st,cx,cy,R,hl){const k=Object.keys(st),n=k.length,pt=(i,r)=>[cx+r*Math.sin(2*Math.PI*i/n),cy-r*Math.cos(2*Math.PI*i/n)];
  const poly=(f)=>{x.beginPath();k.forEach((_,i)=>{const [a,b]=f(i);i?x.lineTo(a,b):x.moveTo(a,b);});x.closePath();};
  for(let r=5;r>=1;r--){poly(i=>pt(i,R*r/5)); x.fillStyle=r%2?"#EFEADC":C.card; x.fill(); x.strokeStyle=C.line; x.lineWidth=r==5?2.4:1.4; x.stroke();}
  k.forEach((_,i)=>{const [a,b]=pt(i,R);x.beginPath();x.moveTo(cx,cy);x.lineTo(a,b);x.stroke();});
  poly(i=>pt(i,R*st[k[i]]/10)); x.globalAlpha=.75; x.fillStyle=hl; x.fill(); x.globalAlpha=1; x.strokeStyle=C.ink; x.lineWidth=3.5; x.lineJoin="round"; x.stroke();
  k.forEach((_,i)=>{const [a,b]=pt(i,R*st[k[i]]/10);x.beginPath();x.arc(a,b,6,0,7);x.fillStyle=C.card;x.fill();x.lineWidth=3;x.stroke();});
  x.textAlign="center"; k.forEach((n2,i)=>{const [a,b]=pt(i,R+38); x.font=F(800,22); x.fillStyle=C.ink; const t1=n2+" ", w1=x.measureText(t1).width; x.font=F(800,22); const w2=x.measureText(String(st[n2])).width; x.textAlign="left"; x.fillText(t1,a-(w1+w2)/2,b+8); x.fillStyle=C.stamp; x.fillText(String(st[n2]),a-(w1+w2)/2+w1,b+8);});
  x.textAlign="center";}
const jong=w=>{const c=w.charCodeAt(w.length-1)-0xAC00; return c>=0&&c<=11171&&c%28!==0;};
function thesis(t){const k=T[t].keywords; return `「${T[t].nick}의 ${k[0]}${jong(k[0])?"과":"와"} ${k[1]}에 관한 연구」`;}
function picker(){
  $("#pick").innerHTML=`<div class="mp-ax">${AX.map((p,i)=>`<div class="seg">${p.map(l=>`<button data-i="${i}" data-l="${l}"${cur[i]===l?' class="on"':""}>${l}</button>`).join("")}</div>`).join("")}</div><div class="mp-now"><b>${cur}</b> ${esc(T[cur].nick)}</div>`;
  $("#pick").querySelectorAll("button").forEach(b=>b.onclick=()=>{const a=cur.split("");a[+b.dataset.i]=b.dataset.l;cur=a.join("");picker();});
}
function wrap(x,text,maxw){const out=[];let line="";for(const w of text.split(" ")){const t=line?line+" "+w:w; if(x.measureText(t).width>maxw&&line){out.push(line);line=w;}else line=t;} if(line)out.push(line); return out;}
async function draw(name,t){
  try{await document.fonts.load(F(800,40));}catch(e){}
  const W=1080,H=1350,cv=document.createElement("canvas"); cv.width=W; cv.height=H; const x=cv.getContext("2d");
  x.fillStyle=C.paper; x.fillRect(0,0,W,H);
  x.fillStyle=C.card; x.fillRect(60,60,W-120,H-120);
  x.strokeStyle=C.ink; x.lineWidth=6; x.strokeRect(60,60,W-120,H-120); x.lineWidth=2; x.strokeRect(84,84,W-168,H-168);
  // 모서리 장식
  x.fillStyle=HL[group(t)]; [[84,84],[W-84,84],[84,H-84],[W-84,H-84]].forEach(([a,b])=>{x.beginPath();x.arc(a,b,18,0,7);x.fill();x.stroke();});
  x.textAlign="center"; x.fillStyle=C.sub; x.font=F(700,30); x.fillText(`제 ${new Date().getFullYear()}-${t}-${String(1000+([...name+t].reduce((s,c)=>s+c.charCodeAt(0),0)%9000)).padStart(4,"0")} 호`,W/2,180);
  x.fillStyle=C.ink; x.font=F(900,104); x.fillText("학 위 증",W/2,320);
  x.font=F(700,30); x.fillStyle=C.sub; x.fillText("Master of Personality",W/2,372);
  x.fillStyle=C.ink; x.fillRect(W/2-180,410,360,3);
  // 성명·전공 (왼쪽) + 능력치 그래프 (오른쪽)
  const hl=HL[group(t)];
  x.textAlign="left"; x.font=F(700,32); x.fillStyle=C.sub; x.fillText("성 명",160,490); x.fillText("전 공",160,560);
  fit(x,900,46,name,300); x.fillStyle=C.ink; x.fillText(name,300,492);
  const mj=`${t} ${T[t].nick}`; fit(x,800,38,mj,320); const mw=x.measureText(mj).width;
  x.fillStyle=hl; x.fillRect(292,536,mw+16,30); x.fillStyle=C.ink; x.fillText(mj,300,560);
  // 성향 네 글자 타일
  x.font=F(700,24); x.fillStyle=C.sub; x.fillText("성 향",160,632);
  [...t].forEach((l,i)=>{const bx=160+i*112, by=652; x.fillStyle=C.card; x.fillRect(bx,by,96,92); x.fillStyle=hl; x.fillRect(bx,by,96,54);
    x.strokeStyle=C.ink; x.lineWidth=3; x.strokeRect(bx,by,96,92); x.beginPath(); x.moveTo(bx,by+54); x.lineTo(bx+96,by+54); x.lineWidth=2; x.stroke();
    x.textAlign="center"; x.fillStyle=C.ink; x.font=F(900,42); x.fillText(l,bx+48,by+44); x.font=F(700,22); x.fillText(LW[l],bx+48,by+82); x.textAlign="left";});
  x.font=F(700,24); x.fillStyle=C.sub; x.textAlign="center"; x.fillText("연구생 능력치",818,436);
  radar(x,P[t].stats,818,622,96,hl);
  // 본문
  x.textAlign="center"; x.font=F(500,32); x.fillStyle=C.ink;
  const body=`위 사람은 MBTI 석사과정 자격시험을 성실히 치르고 아래 논문으로 성격학 석사 과정을 마쳤으므로 이 학위를 수여합니다.`;
  wrap(x,body,W-220).forEach((l,i)=>x.fillText(l,W/2,822+i*46));
  x.font=F(700,28); x.fillStyle=C.sub; x.fillText("학위 논문",W/2,940);
  x.font=F(800,38); x.fillStyle=C.ink; wrap(x,thesis(t),W-260).forEach((l,i)=>x.fillText(l,W/2,990+i*50));
  const d=new Date(); x.font=F(700,34); x.fillStyle=C.ink; x.fillText(`${d.getFullYear()}년 ${d.getMonth()+1}월 ${d.getDate()}일`,W/2,1120);
  x.font=F(900,44); x.fillText("MBTI 석사과정 원장",W/2-40,1186);
  // 도장
  const sx=W/2+250, sy=1150; x.save(); x.translate(sx,sy); x.rotate(-0.22); x.strokeStyle=C.stamp; x.fillStyle=C.stamp; x.globalAlpha=.88;
  x.lineWidth=7; x.beginPath(); x.arc(0,0,76,0,7); x.stroke(); x.lineWidth=2; x.beginPath(); x.arc(0,0,62,0,7); x.stroke();
  x.font=F(900,32); x.fillText("석사",0,-6); x.fillText("인증",0,32); x.restore();
  const ch=await charImg(t); if(ch) x.drawImage(ch,112,1032,186,211);   // 왼쪽 아래 낙서 캐릭터 (도장과 짝, 2026-11-13)
  x.font=F(700,24); x.fillStyle=C.sub; x.fillText(`${SITE.url.replace("https://","")} · @${SITE.insta}`,W/2,H-100);
  return new Promise(r=>cv.toBlob(r,"image/png"));
}
let blob=null;
$("#make").onclick=async()=>{
  const name=($("#name").value.trim()||"익명의 연구생").slice(0,10);
  blob=await draw(name,cur); $("#prev").src=URL.createObjectURL(blob); $("#res").hidden=false;
  history.replaceState(null,"","#"+cur); log("game",{game:"diploma",type:cur});
  $("#res").scrollIntoView({behavior:"smooth"});
};
$("#save").onclick=()=>blob&&saveBlob(blob,`MBTI_학위증_${cur}.png`);
$("#copy").onclick=async()=>{try{await navigator.clipboard.writeText("@"+SITE.insta); toast("계정 이름을 복사했어요");}catch(e){}};
picker();
