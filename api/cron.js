// 정시 알람 (2026-10-12): GitHub 예약 실행이 몇 시간씩 밀려서, Vercel Cron이 정해진 시각에 GitHub 작업을 바로 실행시킴
// vercel.json crons → /api/cron?job=… (Vercel이 Authorization: Bearer CRON_SECRET 을 붙여 부름)
// Vercel 환경 변수: GH_DISPATCH_TOKEN(이 저장소 Actions 실행 권한만 있는 GitHub 토큰), CRON_SECRET
const REPO = "72second72-bot/mbti-ms-course";
const JOBS = {
  daily:      { wf: "daily.yml" },                                          // 00:05 오늘 콘텐츠 만들기
  post:       { wf: "instagram.yml" },                                      // 08:00 인스타 게시물·스토리
  threads_am: { wf: "threads.yml", inputs: { mode: "morning", dry: "false" } }, // 09:00 쓰레드 토론
  reel:       { wf: "reel.yml" },                                           // 19:00 릴스
  threads_pm: { wf: "threads.yml", inputs: { mode: "evening", dry: "false" } }, // 19:00 쓰레드 세미나
  rank:       { wf: "rank.yml" },                                             // 20:30 저녁 한 장 카드 (순위 TOP5 ↔ 유형별 이유)
  threads_card: { wf: "threads.yml", inputs: { mode: "card", dry: "false" } }, // 20:35 쓰레드 저녁 카드
  engage:     { wf: "engage.yml", inputs: { mode: "build", commit: "true" } },  // 07:10 오늘 들러 볼 게시물 목록
  life:       { wf: "life_post.yml" },                                        // 화·금 21:00 생활 연구 넘겨 보기
  pair:       { wf: "pair_post.yml" },                                        // 수·일 21:00 궁합 관찰 기록
};
module.exports = async (req, res) => {
  const want = Buffer.from(`Bearer ${process.env.CRON_SECRET || ""}`), got = Buffer.from(String(req.headers.authorization || ""));
  if (!process.env.CRON_SECRET || got.length !== want.length || !require("crypto").timingSafeEqual(got, want)) return res.status(401).send("unauthorized");
  const j = JOBS[(req.query || {}).job];
  if (!j) return res.status(400).send("unknown job");
  const r = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/${j.wf}/dispatches`, {
    method: "POST",
    headers: { Authorization: `Bearer ${process.env.GH_DISPATCH_TOKEN}`, Accept: "application/vnd.github+json", "User-Agent": "mbti-cron" },
    body: JSON.stringify({ ref: "main", ...(j.inputs ? { inputs: j.inputs } : {}) }),
  });
  console.log("cron", req.query.job, r.status);
  res.status(r.status === 204 ? 200 : 502).send(r.status === 204 ? "ok" : "github " + r.status);
};
