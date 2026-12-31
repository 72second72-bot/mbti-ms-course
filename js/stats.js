// ===== 익명 이용 기록 (Supabase mbti.log_event 함수 호출) =====
// 공개용(publishable) 키라 코드에 있어도 괜찮다 (내팔내본과 같은 프로젝트, 스키마만 mbti로 분리). 비밀 키는 절대 넣지 않는다.
// 이름·생년월일·IP는 보내지 않는다. 검사 답 하나하나도 보내지 않고 결과(유형·비율)만.
export const SUPABASE_URL="https://novxbimaerfjszsxejlt.supabase.co";
export const SUPABASE_KEY="sb_publishable_p82EsZl6VDU7vrWJe6o97g_GET-soPr";
export const statsOn=()=>!!(SUPABASE_URL&&SUPABASE_KEY)&&!/^\/manage/.test(location.pathname)&&location.hostname!=="localhost"&&!/[?&]adm=1/.test(location.search);   // ?adm=1 = 관리자 '결과 보기'로 연 페이지(통계 제외)

export function rpc(fn,body,{keepalive=false}={}){
  const h={"Content-Type":"application/json","apikey":SUPABASE_KEY,"Content-Profile":"mbti","Accept-Profile":"mbti"};
  if(SUPABASE_KEY.startsWith("eyJ")) h.Authorization="Bearer "+SUPABASE_KEY;
  return fetch(`${SUPABASE_URL}/rest/v1/rpc/${fn}`,{method:"POST",headers:h,body:JSON.stringify(body),keepalive});
}

const UA=navigator.userAgent;
let ctx=null;
function context(){
  if(ctx) return ctx;
  const os=/iPhone|iPad|iPod/.test(UA)?"iOS":/Android/.test(UA)?"Android":/Windows/.test(UA)?"Windows":/Mac OS X/.test(UA)?"Mac":/Linux/.test(UA)?"Linux":"기타";
  const browser=/KAKAOTALK/i.test(UA)?"카카오톡":/NAVER/.test(UA)?"네이버앱":/Instagram/.test(UA)?"인스타그램":/FBAN|FBAV/.test(UA)?"페이스북":
    /SamsungBrowser/.test(UA)?"삼성인터넷":/Edg\//.test(UA)?"Edge":/Whale/.test(UA)?"웨일":/CriOS|Chrome/.test(UA)?"Chrome":/Safari/.test(UA)?"Safari":/Firefox|FxiOS/.test(UA)?"Firefox":"기타";
  let ref="",src="direct";
  try{ if(document.referrer){ const h=new URL(document.referrer).hostname.replace(/^www\.|^m\./,""); if(h!==location.hostname) ref=h; } }catch(e){}
  const pick=h=>/kakao/.test(h)?"kakao":/naver/.test(h)?"naver":/google/.test(h)?"google":/daum/.test(h)?"daum":/instagram/.test(h)?"instagram":/facebook|fb\.com/.test(h)?"facebook":/youtube/.test(h)?"youtube":/t\.co|twitter|x\.com/.test(h)?"x":/bing/.test(h)?"bing":"other";
  const utm=new URLSearchParams(location.search).get("utm_source");
  if(utm) src=pick(utm.toLowerCase())==="other"?utm.toLowerCase().slice(0,20):pick(utm.toLowerCase());
  else if(ref) src=pick(ref);
  else if(browser==="인스타그램") src="instagram"; else if(browser==="카카오톡") src="kakao"; else if(browser==="네이버앱") src="naver";
  if(matchMedia("(display-mode: standalone)").matches||navigator.standalone===true) src="app";   // 홈 화면 앱으로 연 방문 (2026-12-31)
  const w=screen.width||innerWidth;
  let revisit=false; try{ revisit=!!localStorage.getItem("firstSeen"); if(!revisit) localStorage.setItem("firstSeen",new Date().toISOString().slice(0,10)); }catch(e){}
  ctx={device:matchMedia("(pointer:coarse)").matches||/Mobi|Android/i.test(UA)?"mobile":"pc",os,browser,
    screen:w<400?"~399":w<768?"400~767":w<1280?"768~1279":"1280~",src,referrer:ref||null,via_share:/#p=|#[EI][SN][TF][JP]-/.test(location.hash),revisit};
  return ctx;
}
// kind: visit / test / game / share,  data: {type, pct, quick, game, score, result, target, detail}
// detail(2026-12-01, 관리자 '이용 기록'): 결과만 담은 작은 객체(400자 이하) — 궁합 관계·사주 일간·모임 유형 목록. 이름·생년월일은 넣지 않음
export function log(kind,data={}){
  if(!statsOn()) return;
  try{ rpc("log_event",{p:{kind,page:location.pathname.replace(/index\.html$/,""),...context(),...data}},{keepalive:true}).catch(()=>{}); }catch(e){}
}
