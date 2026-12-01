-- =====================================================================
-- MBTI 석사과정 mbti 스키마 4차: 보안 보강 (2026-11-24 운영자 승인 '전부')
-- ① 통계 기록 폭주 막기: log_event가 1분 300건·1시간 6,000건을 넘으면 조용히 버림
--    (이 DB는 HMS 업무 플랫폼과 같은 프로젝트라, 누가 기록을 쏟아부어 용량을 채우지 못하게)
-- ② 관리자 비밀번호 마구 대입 막기: 10분 안에 10번 틀리면 10분 잠금 (mbti.admin_try에 틀린 시각만 남김)
--    예전 _check는 틀리면 에러를 내서 요청 전체가 취소돼 '틀린 횟수'를 남길 수 없었음 →
--    관리자 함수들이 에러 대신 {"error":"pw"|"locked"}(purge_before는 -1/-2)를 돌려줌. 관리자 페이지(js/admin.js)는 두 방식 모두 처리
--    새 비밀번호를 정할 때 암호화 강도 bf 10 (지금 비밀번호는 그대로 쓰임)
-- ③ 이용 기록 자세히 (2026-12-01 운영자 '검사·궁합·MBTI×사주 기록을 내팔내본처럼, 개인정보 없이 결과만'):
--    log_event가 게임 이름 saju를 받고, test·game의 detail(작은 jsonb, 400자 이하: 궁합 관계·사주 일간·모임 유형 목록 등)을 남김
--    get_log(pw, period): 기간 안의 test·game 기록(최신순, 최대 3,000건) → 관리자 '이용 기록' 탭
-- 실행: Supabase SQL Editor에서 이 파일 전체를 한 번 실행 (mbti 스키마만 바꿈, public·saju·HMS는 건드리지 않음)
-- 순서: 사이트(admin.js)를 먼저 배포한 뒤 실행
-- =====================================================================

-- ② 틀린 비밀번호 기록 (anon은 못 봄)
create table if not exists mbti.admin_try (at timestamptz not null default now());
create index if not exists mbti_admin_try_at_idx on mbti.admin_try (at);
alter table mbti.admin_try enable row level security;
revoke all on mbti.admin_try from public, anon, authenticated;

-- 맞으면 null, 틀리면 'pw', 잠겨 있으면 'locked'
create or replace function mbti._ok(pw text) returns text
language plpgsql security definer set search_path = '' as $$
begin
  if (select count(*) from mbti.admin_try where at > now() - interval '10 minutes') >= 10 then
    return 'locked';
  end if;
  if exists (select 1 from mbti.admin a where a.pw_hash = extensions.crypt(coalesce(pw, ''), a.pw_hash)) then
    delete from mbti.admin_try where at < now() - interval '1 day';
    return null;
  end if;
  insert into mbti.admin_try default values;
  return 'pw';
end $$;
revoke all on function mbti._ok(text) from public, anon, authenticated;

create or replace function mbti.set_admin_password(pw text) returns void
language sql security definer set search_path = '' as $$
  insert into mbti.admin (id, pw_hash) values (1, extensions.crypt(pw, extensions.gen_salt('bf', 10)))
  on conflict (id) do update set pw_hash = excluded.pw_hash;
$$;
revoke all on function mbti.set_admin_password(text) from public, anon, authenticated;

-- get_stats: 비밀번호 확인만 바뀜 (나머지는 그대로)
create or replace function mbti.get_stats(pw text, period text default '7d') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  today date := (now() at time zone 'Asia/Seoul')::date;
  d0 date; unit text; r jsonb;
begin
  declare e text := mbti._ok(pw); begin if e is not null then return jsonb_build_object('error', e); end if; end;
  d0 := case period when 'today' then today when '7d' then today-6 when '30d' then today-29 when '365d' then today-364
        else coalesce((select (min(created_at) at time zone 'Asia/Seoul')::date from mbti.events), today) end;
  unit := case when period = 'today' then 'hour' when today - d0 > 92 then 'month' else 'day' end;
  with ev as (
    select e.*, date_trunc(unit, e.created_at at time zone 'Asia/Seoul') as t
    from mbti.events e where e.created_at >= (d0::timestamp at time zone 'Asia/Seoul') and e.kind <> 'insta'
  )
  select jsonb_build_object(
    'from', d0, 'to', today, 'unit', unit,
    'totals', (select jsonb_build_object(
        'visit', count(*) filter (where kind='visit'),
        'new_visit', count(*) filter (where kind='visit' and not coalesce(revisit,false)),
        'test', count(*) filter (where kind='test'),
        'quick', count(*) filter (where kind='test' and quick),
        'game', count(*) filter (where kind='game'),
        'share', count(*) filter (where kind='share')) from ev),
    'series', (select coalesce(jsonb_agg(x order by x->>'t'), '[]') from (
        select jsonb_build_object('t', to_char(t,'YYYY-MM-DD HH24'),
          'visit', count(*) filter (where kind='visit'), 'test', count(*) filter (where kind='test'),
          'game', count(*) filter (where kind='game'), 'share', count(*) filter (where kind='share')) x
        from ev group by t) s),
    'types', (select coalesce(jsonb_object_agg(type, n), '{}') from (select type, count(*) n from ev where kind='test' and type is not null group by type) s),
    'axes',  (select jsonb_build_array(round(avg(pct[1])), round(avg(pct[2])), round(avg(pct[3])), round(avg(pct[4]))) from ev where kind='test' and pct is not null),
    'games', (select coalesce(jsonb_object_agg(game, jsonb_build_object('plays', n, 'avg', a)), '{}') from (
        select game, count(*) n, round(avg(score)) a from ev where kind='game' and game is not null group by game) s),
    'gametypes', (select coalesce(jsonb_object_agg(type, n), '{}') from (select type, count(*) n from ev where kind='game' and type is not null group by type) s),
    'targets', (select coalesce(jsonb_object_agg(target, n), '{}') from (select target, count(*) n from ev where kind='share' and target is not null group by target) s),
    'src',     (select coalesce(jsonb_object_agg(coalesce(src,'?'), n), '{}') from (select src, count(*) n from ev where kind='visit' group by src) s),
    'device',  (select coalesce(jsonb_object_agg(coalesce(device,'?'), n), '{}') from (select device, count(*) n from ev where kind='visit' group by device) s),
    'browser', (select coalesce(jsonb_object_agg(coalesce(browser,'?'), n), '{}') from (select browser, count(*) n from ev where kind='visit' group by browser) s),
    'pages',   (select coalesce(jsonb_agg(jsonb_build_object('page', page, 'n', n) order by n desc), '[]') from (
        select page, count(*) n from ev where kind='visit' group by page order by n desc limit 20) s),
    'recent',  (select coalesce(jsonb_agg(to_jsonb(s) order by s.created_at desc), '[]') from (
        select created_at, kind, page, device, src, type, pct, quick, game, score, result, target
        from ev order by created_at desc limit 60) s),
    'insta',   (select coalesce(jsonb_agg(jsonb_build_object('at', created_at, 'd', detail) order by created_at desc), '[]') from (
        select created_at, detail from mbti.events where kind='insta' order by created_at desc limit 40) s),
    'all', (select jsonb_build_object('rows', count(*), 'since', min(created_at)) from mbti.events)
  ) into r;
  return r;
end $$;

-- get_records: 비밀번호 확인만 바뀜 (나머지는 그대로)
create or replace function mbti.get_records(pw text, d_from date, d_to date) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r jsonb;
begin
  declare e text := mbti._ok(pw); begin if e is not null then return jsonb_build_object('error', e); end if; end;
  select coalesce(jsonb_agg(to_jsonb(s) order by s.created_at), '[]') into r from (
    select * from mbti.events
    where created_at >= (d_from::timestamp at time zone 'Asia/Seoul') and created_at < ((d_to+1)::timestamp at time zone 'Asia/Seoul')
    order by created_at limit 50000) s;
  return r;
end $$;

-- get_ads: 비밀번호 확인만 바뀜 (나머지는 그대로)
create or replace function mbti.get_ads(pw text, period text default '7d') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  today date := (now() at time zone 'Asia/Seoul')::date;
  d0 date; unit text; r jsonb;
begin
  declare e text := mbti._ok(pw); begin if e is not null then return jsonb_build_object('error', e); end if; end;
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

-- get_visits: 비밀번호 확인만 바뀜 (나머지는 그대로)
create or replace function mbti.get_visits(pw text, period text default '7d') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  today date := (now() at time zone 'Asia/Seoul')::date;
  d0 date; unit text; r jsonb;
  since timestamptz := (select min(created_at) from mbti.events where kind = 'visit' and new_today is not null);
begin
  declare e text := mbti._ok(pw); begin if e is not null then return jsonb_build_object('error', e); end if; end;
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

-- purge_before: 틀리면 -1, 잠겨 있으면 -2
create or replace function mbti.purge_before(pw text, d date) returns int
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  declare e text := mbti._ok(pw); begin if e is not null then return case when e = 'locked' then -2 else -1 end; end if; end;
  delete from mbti.events where created_at < (d::timestamp at time zone 'Asia/Seoul');
  get diagnostics n = row_count;
  return n;
end $$;

-- ① log_event: 폭주 막기 줄만 더함 (나머지는 3차와 같음)
create or replace function mbti.log_event(p jsonb) returns void
language plpgsql security definer set search_path = '' as $$
declare
  k  text := p->>'kind';
  t  text := upper(p->>'type');
  pc int[];
begin
  if k is null or k not in ('visit','test','game','share','insta','ad') then return; end if;
  if length(p::text) > 3000 then return; end if;
  if (select count(*) from mbti.events where created_at > now() - interval '1 minute') >= 300
     or (select count(*) from mbti.events where created_at > now() - interval '1 hour') >= 6000 then return; end if;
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
    case when p->>'game' in ('guess','dayquest','speed','balance','match','group','love','career','diploma','saju') then p->>'game' end,
    (p->>'score')::int, left(p->>'result', 40),
    case when k = 'ad' then left(p->>'target', 30)
         when p->>'target' in ('share','copy','image','story') then p->>'target' end,
    case when k = 'insta' and jsonb_typeof(p->'detail') = 'object' then p->'detail'
         when k in ('test','game') and jsonb_typeof(p->'detail') = 'object' and length((p->'detail')::text) <= 400 then p->'detail' end,
    case when k = 'visit' then (p->>'new_today')::boolean end
  );
exception when others then
  return;
end $$;

revoke all on function mbti.log_event(jsonb), mbti.get_stats(text, text), mbti.get_records(text, date, date),
  mbti.purge_before(text, date), mbti.get_ads(text, text), mbti.get_visits(text, text) from public;
grant execute on function mbti.log_event(jsonb), mbti.get_stats(text, text), mbti.get_records(text, date, date),
  mbti.purge_before(text, date), mbti.get_ads(text, text), mbti.get_visits(text, text) to anon, authenticated;

-- ③ 이용 기록 (검사·게임 한 건씩, 개인정보 없음)
create or replace function mbti.get_log(pw text, period text default '7d') returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  today date := (now() at time zone 'Asia/Seoul')::date;
  d0 date; r jsonb;
begin
  declare e text := mbti._ok(pw); begin if e is not null then return jsonb_build_object('error', e); end if; end;
  d0 := case period when 'today' then today when '7d' then today-6 when '30d' then today-29 when '365d' then today-364
        else coalesce((select (min(created_at) at time zone 'Asia/Seoul')::date from mbti.events), today) end;
  select jsonb_build_object('from', d0, 'to', today, 'rows', coalesce(jsonb_agg(jsonb_build_object(
      'at', s.created_at, 'kind', s.kind, 'game', s.game, 'type', s.type, 'pct', s.pct, 'quick', s.quick,
      'score', s.score, 'result', s.result, 'detail', s.detail, 'page', s.page, 'device', s.device, 'src', s.src, 'via', s.via_share)
      order by s.created_at desc), '[]'))
  into r from (
    select * from mbti.events where kind in ('test','game') and created_at >= (d0::timestamp at time zone 'Asia/Seoul')
    order by created_at desc limit 3000) s;
  return r;
end $$;
revoke all on function mbti.get_log(text, text) from public;
grant execute on function mbti.get_log(text, text) to anon, authenticated;
