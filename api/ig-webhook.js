// 인스타 댓글 실시간 처리 (2026-10-10): Meta 웹훅 → 대댓글 + DM(비공개 답장)
// Vercel 환경 변수: IG_ACCESS_TOKEN(페이지 토큰), IG_USER_ID, FB_PAGE_ID, META_APP_SECRET(앱 시크릿 코드), IG_VERIFY_TOKEN(웹훅 확인용 아무 문자열)
// 1시간마다 도는 tools/reply_comments.py는 빠진 댓글을 챙기는 예비용으로 그대로 둠 (이미 답한 댓글은 서로 건너뜀)
const crypto = require("crypto");
const API = "https://graph.facebook.com/v26.0";
const SITE = "https://mbti-ms-course.vercel.app";
const TOK = process.env.IG_ACCESS_TOKEN, UID = process.env.IG_USER_ID, PAGE = process.env.FB_PAGE_ID;

async function g(path, params = {}) {
  const r = await fetch(`${API}/${path}?` + new URLSearchParams({ ...params, access_token: TOK }));
  return r.json();
}
async function post(path, params) {
  const r = await fetch(`${API}/${path}`, { method: "POST", body: new URLSearchParams({ ...params, access_token: TOK }) });
  const j = await r.json(); if (j.error) throw new Error(JSON.stringify(j.error).slice(0, 300)); return j;
}
function rawBody(req) {
  return new Promise((ok, no) => { const c = []; req.on("data", d => c.push(d)); req.on("end", () => ok(Buffer.concat(c))); req.on("error", no); });
}
const KO = {"엔프피": "ENFP", "인프피": "INFP", "엔프제": "ENFJ", "인프제": "INFJ", "엔팁": "ENTP", "인팁": "INTP", "엔티제": "ENTJ", "인티제": "INTJ", "엣프피": "ESFP", "잇프피": "ISFP", "엣팁": "ESTP", "잇팁": "ISTP", "엣프제": "ESFJ", "잇프제": "ISFJ", "엣티제": "ESTJ", "잇티제": "ISTJ"};   // 한글로 쓴 유형 별명
const types = t => { for (const k in KO) t = t.split(k).join(" " + KO[k] + " "); return [...new Set((t.toUpperCase().match(/[EI][SN][TF][JP]/g) || []))]; };
// 반응하는 댓글: MBTI 유형이 있거나 아래 키워드가 있을 때만 (2026-10-10 운영자 결정: 그 밖 댓글은 아무것도 안 함)
const KEY = /mbti|엠비티아이|링크|검사|테스트|궁합|결과|사이트|주소|어디|알려|궁금|디엠|dm|보내|📩/i;
const wants = t => types(t).length > 0 || KEY.test(t);
function replyText(text, nick, cid, dm) {
  const f = types(text); let m;
  if (f.length >= 2) m = `${f[0]} × ${f[1]} 조합이네요! 공동 연구 적합도(궁합)는 여기서 → ${SITE.slice(8)}/match.html#${f[0]}-${f[1]}`;
  else if (f.length) m = `${f[0]} ${nick[f[0]] || ""} 연구생이시군요! ${f[0]} 연구 자료(성격·연애·궁합) → ${SITE.slice(8)}/types/${f[0]}.html`;
  else m = dm ? "요청하신 링크 보내 드렸어요!" : `무료 검사·퀴즈·궁합은 프로필 링크 ${SITE.slice(8)} 에서 바로 볼 수 있어요 🙌`;
  return m + (dm ? " 📩 DM으로도 링크 보내 드렸어요!" : "");
}
function dmText(text, nick) {
  const f = types(text); let body = "";
  if (f.length >= 2) body = `${f[0]} × ${f[1]} 궁합(케미 그래프·싸움 TOP3) → ${SITE}/match.html#${f[0]}-${f[1]}\n`;
  else if (f.length) body = `${f[0]} ${nick[f[0]] || ""} 연구 자료(성격·연애·궁합) → ${SITE}/types/${f[0]}.html\n`;
  return `안녕하세요! MBTI 석사과정 🎓 댓글 고마워요.\n${body}무료 검사·상황 퀴즈·밸런스 게임 → ${SITE}/\n매일 아침 8시 세미나도 놓치지 마세요 📅`;
}

module.exports = async (req, res) => {
  // 1) 웹훅 등록할 때 Meta가 보내는 확인 요청
  if (req.method === "GET") {
    const q = req.query || {};
    if (q["hub.mode"] === "subscribe" && q["hub.verify_token"] === process.env.IG_VERIFY_TOKEN) return res.status(200).send(q["hub.challenge"]);
    return res.status(403).send("forbidden");
  }
  if (req.method !== "POST") return res.status(405).end();
  // 2) 진짜 Meta에서 온 알림인지 서명 확인
  const raw = await rawBody(req);
  const sig = req.headers["x-hub-signature-256"] || "";
  const want = "sha256=" + crypto.createHmac("sha256", process.env.META_APP_SECRET || "").update(raw).digest("hex");
  if (!process.env.META_APP_SECRET || sig.length !== want.length || !crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(want))) return res.status(401).send("bad signature");
  let body; try { body = JSON.parse(raw.toString("utf8")); } catch (e) { return res.status(400).end(); }
  let nick = {};
  try { const T = await (await fetch(`${SITE}/data/types.json`)).json(); for (const k in T) nick[k] = T[k].nick; } catch (e) {}
  const me = (await g(UID, { fields: "username" })).username;
  for (const entry of body.entry || []) {
    if (String(entry.id) !== String(UID)) continue;                       // 우리 계정(MBTI 석사과정) 알림만
    for (const ch of entry.changes || []) {
      if (ch.field !== "comments") continue;
      const v = ch.value || {}, cid = v.id, text = v.text || "", who = (v.from || {}).username || "";
      if (!cid || who === me || !wants(text)) continue;                    // 내 대댓글, 유형·키워드 없는 댓글은 건너뜀
      try {
        const c = await g(cid, { fields: "replies{username}" });          // 이미 답했으면 건너뜀(1시간 봇과 겹치지 않게)
        if ((c.replies?.data || []).some(r => r.username === me)) continue;
        let dm = false;
        if (PAGE) { try { await post(`${PAGE}/messages`, { recipient: JSON.stringify({ comment_id: cid }), message: JSON.stringify({ text: dmText(text, nick) }) }); dm = true; } catch (e) { console.log("DM 실패", e.message); } }
        await post(`${cid}/replies`, { message: `@${who} ` + replyText(text, nick, cid, dm) });
        console.log("처리", cid, who, text.slice(0, 30), "DM", dm);
      } catch (e) { console.log("답글 실패", cid, e.message); }
    }
  }
  res.status(200).send("ok");
};
