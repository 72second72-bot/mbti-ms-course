-- =====================================================================
-- MBTI 석사과정 통계 1차 확장 (2026-10-16)
-- ① 광고(쿠팡) 버튼 클릭 기록: kind='ad' (page=누른 페이지, target=자리, result=물건)
-- ② 연구실 실습 이름(group·love·career·diploma)도 게임 기록에 남기기 (전에는 이름이 빠짐)
-- ③ 관리자용 광고 통계 함수 mbti.get_ads
-- mbti 스키마 안만 바꿈. public·saju·HMS 쪽은 건드리지 않음. 여러 번 실행해도 안전
-- =====================================================================
do $$ declare c text; begin   -- 이름이 달라도 kind 검사 규칙을 찾아 지움
  for c in select conname from pg_constraint where conrelid = 'mbti.events'::regclass and contype = 'c' and pg_get_constraintdef(oid) like '%kind%' loop
    execute format('alter table mbti.events drop constraint %I', c);
  end loop;
end $$;
alter table mbti.events add constraint events_kind_check check (kind in ('visit','test','game','share','insta','ad'));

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
                           type, pct, quick, game, score, result, target, detail)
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
    case when k = 'insta' and jsonb_typeof(p->'detail') = 'object' then p->'detail' end
  );
exception when others then
  return;
end $$;
grant execute on function mbti.log_event(jsonb) to anon, authenticated;

-- 광고 클릭 통계: period = today / 7d / 30d / 365d / all (한국 시간 00시 기준)
create or replace function mbti.get_ads(pw text, period text default '7d') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  today date := (now() at time zone 'Asia/Seoul')::date;
  d0 date; unit text; r jsonb;
begin
  perform mbti._check(pw);
  d0 := case period when 'today' then today when '7d' then today-6 when '30d' then today-29 when '365d' then today-364
        else coalesce((select (min(created_at) at time zone 'Asia/Seoul')::date from mbti.events), today) end;
  unit := case when period = 'today' then 'hour' when today - d0 > 92 then 'month' else 'day' end;
  with ev as (
    select e.*, date_trunc(unit, e.created_at at time zone 'Asia/Seoul') as t
    from mbti.events e where e.kind in ('ad','visit') and e.created_at >= (d0::timestamp at time zone 'Asia/Seoul')
  ), ad as (select * from ev where kind = 'ad')
  select jsonb_build_object(
    'from', d0, 'to', today, 'unit', unit,
    'total', (select count(*) from ad),
    'visit', (select count(*) from ev where kind = 'visit'),
    'series', (select coalesce(jsonb_agg(jsonb_build_object('t', to_char(t,'YYYY-MM-DD HH24'), 'n', n) order by t), '[]')
               from (select t, count(*) n from ad group by t) s),
    'place',  (select coalesce(jsonb_object_agg(coalesce(target,'?'), n), '{}') from (select target, count(*) n from ad group by target) s),
    'item',   (select coalesce(jsonb_object_agg(coalesce(result,'?'), n), '{}') from (select result, count(*) n from ad group by result) s),
    'page',   (select coalesce(jsonb_object_agg(coalesce(page,'?'), n), '{}') from (select page, count(*) n from ad group by page order by n desc limit 20) s),
    'device', (select coalesce(jsonb_object_agg(coalesce(device,'?'), n), '{}') from (select device, count(*) n from ad group by device) s),
    'src',    (select coalesce(jsonb_object_agg(coalesce(src,'?'), n), '{}') from (select src, count(*) n from ad group by src) s),
    'recent', (select coalesce(jsonb_agg(jsonb_build_object('at', created_at, 'page', page, 'place', target, 'item', result, 'device', device) order by created_at desc), '[]')
               from (select * from ad order by created_at desc limit 30) s)
  ) into r;
  return r;
end $$;
revoke all on function mbti.get_ads(text, text) from public;
grant execute on function mbti.get_ads(text, text) to anon, authenticated;
