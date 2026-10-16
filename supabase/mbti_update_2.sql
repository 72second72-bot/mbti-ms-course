-- =====================================================================
-- MBTI 석사과정 통계 2차 확장 (2026-10-16): 방문 세 가지
-- ① 페이지 본 횟수(새로고침·재접속 모두) ② 같은 기기 하루 1번(new_today) ③ 처음 온 기기(revisit=false, 누적 1번)
-- new_today 칸 추가 + log_event가 저장 + 관리자용 mbti.get_visits. mbti 스키마 안만 바꿈. 여러 번 실행해도 안전
-- =====================================================================
alter table mbti.events add column if not exists new_today boolean;

create or replace function mbti.log_event(p jsonb) returns void
language plpgsql security definer set search_path = '' as $$
declare
  k  text := p->>'kind';
  t  text := upper(p->>'type');
  pc int[];
begin
  if k is null or k not in ('visit','test','game','share','insta','ad') then return; end if;
  if length(p::text) > 3000 then return; end if;
  if t !~ '^[EI][SN][TF][JP]$' then t := null; end if;
  if jsonb_typeof(p->'pct') = 'array' and jsonb_array_length(p->'pct') = 4 then
    select array_agg(least(greatest(v::int,0),100)) into pc from jsonb_array_elements_text(p->'pct') v;
  end if;
  insert into mbti.events (kind, page, device, os, browser, screen, src, referrer, revisit, via_share,
                           type, pct, quick, game, score, result, target, detail, new_today)
  values (
    k, left(p->>'page', 60),
    case when p->>'device' in ('mobile','pc') then p->>'device' end,
    left(p->>'os', 12), left(p->>'browser', 12), left(p->>'screen', 12),
    left(p->>'src', 20), left(p->>'referrer', 60),
    (p->>'revisit')::boolean, (p->>'via_share')::boolean,
    t, pc, (p->>'quick')::boolean,
    case when p->>'game' in ('guess','dayquest','speed','balance','match','group','love','career','diploma') then p->>'game' end,
    (p->>'score')::int, left(p->>'result', 40),
    case when k = 'ad' then left(p->>'target', 30)
         when p->>'target' in ('share','copy','image','story') then p->>'target' end,
    case when k = 'insta' and jsonb_typeof(p->'detail') = 'object' then p->'detail' end,
    case when k = 'visit' then (p->>'new_today')::boolean end
  );
exception when others then
  return;
end $$;
grant execute on function mbti.log_event(jsonb) to anon, authenticated;

-- 방문 세 가지 + 기간별 막대: period = today / 7d / 30d / 365d / all (한국 시간 00시 기준)
create or replace function mbti.get_visits(pw text, period text default '7d') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  today date := (now() at time zone 'Asia/Seoul')::date;
  d0 date; unit text; r jsonb;
  since timestamptz := (select min(created_at) from mbti.events where kind = 'visit' and new_today is not null);
begin
  perform mbti._check(pw);
  d0 := case period when 'today' then today when '7d' then today-6 when '30d' then today-29 when '365d' then today-364
        else coalesce((select (min(created_at) at time zone 'Asia/Seoul')::date from mbti.events), today) end;
  unit := case when period = 'today' then 'hour' when today - d0 > 92 then 'month' else 'day' end;
  with v as (
    select e.*, date_trunc(unit, e.created_at at time zone 'Asia/Seoul') as t
    from mbti.events e where e.kind = 'visit' and e.created_at >= (d0::timestamp at time zone 'Asia/Seoul')
  )
  select jsonb_build_object(
    'unit', unit, 'daily_since', since,
    'pv',    (select count(*) from v),
    'daily', (select count(*) from v where new_today),
    'first', (select count(*) from v where not coalesce(revisit, false)),
    'today', (select jsonb_build_object('pv', count(*), 'daily', count(*) filter (where new_today), 'first', count(*) filter (where not coalesce(revisit,false)))
              from v where (created_at at time zone 'Asia/Seoul')::date = today),
    'series', (select coalesce(jsonb_agg(jsonb_build_object('t', to_char(t,'YYYY-MM-DD HH24'), 'pv', pv, 'daily', dl, 'first', fs) order by t), '[]') from (
               select t, count(*) pv, count(*) filter (where new_today) dl, count(*) filter (where not coalesce(revisit,false)) fs from v group by t) s)
  ) into r;
  return r;
end $$;
revoke all on function mbti.get_visits(text, text) from public;
grant execute on function mbti.get_visits(text, text) to anon, authenticated;
