// ===== 결과 이미지 만들기 (캔버스) + 공유 박스 =====
// 논문 종이 스타일 카드: 게시물용 1080×1350 / 스토리용 1080×1920
import {SITE,share,copy,toast,bub,log} from "/js/common.js";
import {drawTape} from "/js/stamp.js";
const C={paper:"#F6F3EA",card:"#FFFEF9",ink:"#191917",sub:"#625D51",line:"#DCD6C6",mark:"#FFE45A",stamp:"#C8382B"};
const F=(w,s)=>`${w} ${s}px "Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif`;

function wrapText(x,text,maxw){
  const out=[];let cur="";
  for(const w of text.split(" ")){const t=cur?cur+" "+w:w; if(x.measureText(t).width<=maxw){cur=t;continue;} if(cur)out.push(cur); cur=w;}
  if(cur)out.push(cur); return out;
}
function marked(x,text,cx,y,size,hl){
  x.font=F(800,size); const w=x.measureText(text).width;
  x.fillStyle=hl||C.mark; x.fillRect(cx-w/2-8,y+size*0.55,w+16,size*0.5);
  x.fillStyle=C.ink; x.textAlign="center"; x.fillText(text,cx,y+size*0.9);
}
const loadImg=src=>new Promise(r=>{const i=new Image(); i.onload=()=>r(i); i.onerror=()=>r(null); i.src=src;});
export const charImg=t=>/^[EI][SN][TF][JP]$/.test(t||"")?loadImg(`/img/char/${t}.webp`):Promise.resolve(null);   // 낙서 캐릭터 (2026-11-13)
// d = {eyebrow, big, nick, one, bars:[[왼쪽글,오른쪽글,왼쪽%]], stamp:["심사","통과"], foot, char:"ENFP"(낙서 캐릭터, 표지 왼쪽 위)}
export async function drawCard(d,story=false){
  try{await document.fonts.load(F(800,40)); await document.fonts.load(F(400,40));}catch(e){}
  const W=1080,H=story?1920:1350, cv=document.createElement("canvas"); cv.width=W; cv.height=H;
  const x=cv.getContext("2d"); x.fillStyle=C.paper; x.fillRect(0,0,W,H);
  const bh=d.bars?900:700, top=Math.round((H-(120+bh+150))/2);   // 세로 가운데
  x.fillStyle=C.ink; x.font=F(800,34); x.textAlign="left"; x.fillText(SITE.name,60,top+40);
  x.fillStyle=C.sub; x.font=F(700,26); x.textAlign="right"; x.fillText(d.eyebrow||"",W-60,top+40);
  x.fillStyle=C.ink; x.fillRect(60,top+70,W-120,4);
  // 표지 상자
  const bx=60,by=top+110,bw=W-120;
  x.fillStyle=C.card; x.fillRect(bx,by,bw,bh); x.strokeStyle=C.ink; x.lineWidth=3; x.strokeRect(bx,by,bw,bh); x.lineWidth=1.5; x.strokeRect(bx+14,by+14,bw-28,bh-28);
  const ch=await charImg(d.char); let oneY=by+440, barY=by+580;
  if(ch){   // 캐릭터를 왼쪽 위에 크게, 유형 이름·별명은 그 오른쪽에 조금 아래로 (2026-11-16 운영자 작업판 답 '키우기')
    const cw=300; x.drawImage(ch,bx+34,by+24,cw,cw*680/600);
    const rx=bx+34+cw+12, rw=bx+bw-36-rx, cx2=rx+rw/2;
    let fs=190; x.font=F(900,fs); while(x.measureText(d.big).width>rw-16&&fs>110){fs-=10; x.font=F(900,fs);}
    x.textAlign="center"; x.fillStyle=C.ink; x.fillText(d.big,cx2,by+238);
    if(d.nick){ let ns=60; x.font=F(800,ns); while(x.measureText(d.nick).width>rw-24&&ns>40){ns-=4; x.font=F(800,ns);} marked(x,d.nick,cx2,by+268,ns,d.hl); }
    oneY=by+432; barY=by+566;
  } else {
    x.textAlign="center"; x.fillStyle=C.ink; x.font=F(900,d.big.length>6?120:190); x.fillText(d.big,W/2,by+(d.big.length>6?230:260));
    if(d.nick) marked(x,d.nick,W/2,by+300,62,d.hl);
  }
  x.fillStyle=C.sub; x.font=F(400,36); x.textAlign="center";
  wrapText(x,d.one||"",bw-140).slice(0,2).forEach((l,i)=>x.fillText(l,W/2,oneY+i*52));
  if(d.bars){
    let y=barY;
    const AXC=["#FFE45A","#A6E8CC","#FFB8CC","#AFD6FF"];   // 축별 형광펜 색 (사이트와 같음)
    d.bars.forEach(([l,r,p],k)=>{
      x.font=F(700,30); x.fillStyle=C.ink; x.textAlign="left"; x.fillText(`${l} ${p}%`,bx+60,y);
      x.textAlign="right"; x.fillText(`${100-p}% ${r}`,bx+bw-60,y);
      x.fillStyle=C.card; x.fillRect(bx+60,y+16,bw-120,20);
      const w=(bw-120)*(p>=50?p:100-p)/100, x0=p>=50?bx+60:bx+bw-60-w;
      x.fillStyle=AXC[k]; x.fillRect(x0,y+16,w,20);
      x.strokeStyle=C.ink; x.lineWidth=2.5; x.strokeRect(bx+60,y+16,bw-120,20);
      x.beginPath(); x.moveTo(p>=50?x0+w:x0,y+16); x.lineTo(p>=50?x0+w:x0,y+36); x.stroke(); y+=78;
    });
  }
  if(d.stamp){   // 표지 위 테두리에 마스킹 테이프 (2026-11-15 운영자 '테이프로, 똑같지 않게'): 자리·끝 모양·무늬·기울기는 큰 글자마다 다름. 캐릭터가 왼쪽 위에 있으면 왼쪽은 피함
    const sd=d.big+(d.nick||""), k=[...sd].reduce((a,c)=>a+c.charCodeAt(0),0)%(d.char?2:3);
    drawTape(x,[bx+bw-190,W/2+120,bx+230][k],by+2,d.stamp.join(" "),{size:36,seed:sd,color:d.hl});
  }
  // 아래
  const fy=by+bh+50;
  x.textAlign="left"; x.fillStyle=C.ink; x.font=F(800,40); x.fillText(d.foot||"너도 심사받아 볼래?",60,fy+20);
  x.fillStyle=C.sub; x.font=F(700,30); x.fillText(SITE.url.replace("https://","")+"  ·  @"+SITE.insta,60,fy+74);
  x.fillStyle=C.ink; x.fillRect(60,fy+110,W-120,2);
  if(story){   // 스토리: 계정 태그 스티커 (태그해서 올리면 연구진이 소개)
    const tag="@"+SITE.insta; x.font=F(900,54); const tw=x.measureText(tag).width, pw=tw+110, px=(W-pw)/2, py=H-250;
    x.fillStyle=C.sub; x.font=F(700,30); x.textAlign="center"; x.fillText("태그하고 올리면 연구진이 스토리에서 소개해 드려요",W/2,py-34);
    x.fillStyle=C.ink; x.fillRect(px+8,py+8,pw,104);
    x.fillStyle=C.mark; x.fillRect(px,py,pw,104); x.strokeStyle=C.ink; x.lineWidth=4; x.strokeRect(px,py,pw,104);
    x.fillStyle=C.ink; x.font=F(900,54); x.fillText(tag,W/2,py+72);
  }
  return new Promise(r=>cv.toBlob(r,"image/png"));
}
export async function saveBlob(blob,name){
  const file=new File([blob],name,{type:"image/png"});
  // 휴대폰: 공유 창에서 '이미지 저장' / PC: 바로 내려받기
  if(navigator.canShare&&navigator.canShare({files:[file]})){try{await navigator.share({files:[file]});return;}catch(e){if(e.name==="AbortError")return;}}
  const a=document.createElement("a"); a.href=URL.createObjectURL(blob); a.download=name; document.body.append(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),4000); toast("이미지를 저장했어요");
}
// 공유 박스: el 안에 그려 넣음. o={title,text,url,card(카드 데이터),name(파일명),extra:[[아이콘,글,링크]]}
export function shareBox(el,o){
  const items=[["share","공유하기","s","p"],["link","링크 복사","c","b"],["image","이미지 저장","i","m"],["phone","인스타 스토리","st","v"],...(o.extra||[])];
  el.innerHTML=`<div class="sharebox">
    <div class="sharehead">${bub("mail","y")}<b>결과 제출함</b><span>친구에게 자랑하고 같이 심사받기</span></div>
    <div class="sharegrid">${items.map(([icn,t,k,c])=>k.startsWith("/")||k.startsWith("#")
      ?`<a class="sbtn" href="${k}">${bub(icn,c)}${t}</a>`
      :`<button class="sbtn" data-k="${k}">${bub(icn,c)}${t}</button>`).join("")}</div></div>`;
  const on=(k,f)=>{const b=el.querySelector(`[data-k="${k}"]`); if(b) b.onclick=f;};
  on("s",()=>share(o.title,o.text,o.url));
  on("c",()=>copy(o.url));
  const img=story=>async e=>{const b=e.currentTarget; b.disabled=true; const t=b.innerHTML; b.innerHTML=`${bub("pencil","y")}만드는 중…`;
    log("share",{target:story?"story":"image"});
    try{await saveBlob(await (o.draw?o.draw(story):drawCard(o.card,story)),`${o.name}${story?"_story":""}.png`); if(story) storyGuide(o.url);}finally{b.disabled=false;b.innerHTML=t;}};
  on("i",img(false)); on("st",img(true));
}

// 스토리 이미지 저장 뒤: 인스타에 올리는 법 + 계정·링크 복사 (2026-10-14)
function storyGuide(url){
  document.querySelector(".sguide")?.remove();
  const d=document.createElement("div"); d.className="sguide"; d.setAttribute("role","dialog");
  d.innerHTML=`<div class="sg-box"><b class="sg-h">인스타 스토리에 올리는 법</b>
    <ol><li>인스타 앱 → 왼쪽 위 <b>내 스토리 +</b> → 방금 저장한 결과 이미지 고르기</li>
    <li>스티커 → <b>언급(@)</b> → <b>${SITE.insta}</b> 태그</li>
    <li>스티커 → <b>링크</b> → 아래 '링크 복사'한 주소 붙여넣기</li></ol>
    <p class="sg-note">태그해서 올려 주시면 연구진이 스토리에서 소개해 드려요.</p>
    <div class="sg-act"><button class="btn sm" data-c="h">@${SITE.insta} 복사</button><button class="btn sm ghost" data-c="u">링크 복사</button></div>
    <button class="sg-x" aria-label="닫기">닫기</button></div>`;
  document.body.append(d);
  d.querySelector('[data-c="h"]').onclick=()=>copy("@"+SITE.insta);
  d.querySelector('[data-c="u"]').onclick=()=>copy(url);
  d.querySelector(".sg-x").onclick=()=>d.remove();
  d.onclick=e=>{if(e.target===d) d.remove();};
}
