// 쿠팡 파트너스 링크를 인앱 브라우저(카톡·인스타·페이스북·네이버 등)에서 누르면 바깥 브라우저나 쿠팡 앱으로 넘김 (2026-10-13)
// 링크 주소(link.coupang.com/a/…)는 그대로 써서 수수료 추적이 끊기지 않게 함. 일반 브라우저는 손대지 않음(쿠팡이 알아서 앱으로 넘김)
// 광고 클릭 세기 (2026-10-16, 내팔내본과 같은 화면): kind='ad', target=자리, result=물건 → 관리자 '광고 클릭' 탭
// 관리자로 등록된 기기(mbti_admin_dev)는 세지 않음. DB 업데이트(supabase/mbti_update_1.sql) 전에는 서버가 조용히 버림
import {log} from "/js/stats.js";
const AD_PLACE={"":"홈","types":"유형 페이지","today":"오늘의 세미나","rank":"순위·이유 페이지","lab.html":"연구실","career.html":"진로 연구실"};
function adLog(a){
  try{
    if(localStorage.getItem("mbti_admin_dev")==="1") return;
    const seg=location.pathname.split("/").filter(Boolean), key=seg[0]||"";
    const place=AD_PLACE[key]||(key.replace(/\.html$/,"")||"기타");
    const b=a.querySelector("b"), item=(b?b.textContent:a.textContent).replace(/[^\uAC00-\uD7A3a-zA-Z0-9 ]/g,"").trim().slice(0,20)||"?";
    log("ad",{target:place,result:item});
  }catch(e){}
}
document.addEventListener("click",function(e){
  var a=e.target.closest&&e.target.closest('a[href^="https://link.coupang.com/"]'); if(!a) return;
  adLog(a);
  var ua=navigator.userAgent, url=a.href, kakao=/KAKAOTALK/i.test(ua);
  var inapp=kakao||/Instagram|FBAN|FBAV|FB_IAB|Threads|NAVER\(inapp|Line\/|DaumApps|everytimeApp|BAND\//i.test(ua);
  if(!inapp) return;
  e.preventDefault();
  if(kakao){ location.href="kakaotalk://web/openExternal?url="+encodeURIComponent(url); return; }
  if(/Android/i.test(ua)){ location.href="intent://"+url.replace(/^https:\/\//,"")+"#Intent;scheme=https;S.browser_fallback_url="+encodeURIComponent(url)+";end"; return; }
  location.href=url;   // 아이폰 인스타 등은 바깥으로 넘기는 방법이 없어 같은 창에서 엶
},true);
