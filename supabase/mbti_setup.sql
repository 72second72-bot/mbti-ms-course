-- =====================================================================
-- MBTI 석사과정 통계용 설정 (내팔내본과 같은 HMS Supabase 프로젝트 안의 별도 mbti 스키마)
-- * 기존 public·saju 스키마와 HMS 테이블·정책·함수는 전혀 건드리지 않아요.
-- * mbti 스키마가 이미 있으면 아무것도 만들지 않고 멈춰요.
-- * 개인정보(이름·생년월일·IP)는 받지 않아요. 익명 이용 기록만 남겨요.
-- * 방문자 브라우저는 테이블에 직접 접근할 수 없고, 아래 함수만 부를 수 있어요.
--     mbti.log_event     : 이용 기록 남기기 (누구나)
--     mbti.get_stats     : 통계 보기            (관리자 비밀번호)
--     mbti.get_records   : 기간별 기록 (CSV용)  (관리자 비밀번호)
--     mbti.purge_before  : 이 날짜 이전 정리    (관리자 비밀번호)
-- 실행 후 Supabase → Project Settings → API(Data API) → Exposed schemas 에 mbti 추가
-- =====================================================================

do $$ begin
  if exists (select 1 from pg_namespace where nspname = 'mbti') then
    raise exception 'mbti 스키마가 이미 있어요. 기존 것을 보호하기 위해 실행을 멈췄어요.';
  end if;
end $$;

create schema mbti;
revoke all on schema mbti from public;
grant usage on schema mbti to anon, authenticated;

create table mbti.events (
  id          bigint generated always as identity primary key,
  created_at  timestamptz not null default now(),
  kind        text not null check (kind in ('visit','test','game','share','insta')),
  page        text,          -- / , /test.html , /types/ENFP.html …
  device      text,          -- mobile / pc
  os          text,
  browser     text,
  screen      text,
  src         text,          -- 유입 경로: instagram / kakao / naver / google / direct …
  referrer    text,
  revisit     boolean,       -- 이 기기에서 예전에 온 적 있는지 (기기 식별값은 저장하지 않음)
  via_share   boolean,       -- 공유 링크로 들어왔는지
  type        text,          -- 검사·게임 결과 유형 (ENFP)
  pct         int[],         -- 검사 성향 비율 [E%,S%,T%,J%]
  quick       boolean,       -- 빠른 검사(20문항)인지
  game        text,          -- guess / dayquest / speed / balance / match
  score       int,
  result      text,          -- 등급·칭호 등
  target      text,          -- 공유: share / copy / image / story
  detail      jsonb          -- 인스타 게시 기록 등
);
create index mbti_events_created_idx on mbti.events (created_at);
create index mbti_events_kind_idx on mbti.events (kind, created_at);

create table mbti.admin (
  id      int primary key default 1 check (id = 1),
  pw_hash text not null
);

-- 정책을 만들지 않으므로 방문자는 테이블을 직접 읽거나 쓸 수 없음
alter table mbti.events enable row level security;
alter table mbti.admin  enable row level security;
revoke all on all tables in schema mbti from public, anon, authenticated;

-- ---------------------------------------------------------------------
-- 기록 남기기 (형식이 맞지 않는 값은 버림)
-- ---------------------------------------------------------------------
create function mbti.log_event(p jsonb) returns void
language plpgsql security definer set search_path = '' as $$
declare
  k  text := p->>'kind';
  t  text := upper(p->>'type');
  pc int[];
begin
  if k is null or k not in ('visit','test','game','share','insta') then return; end if;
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
    case when p->>'game' in ('guess','dayquest','speed','balance','match') then p->>'game' end,
    (p->>'score')::int, left(p->>'result', 40),
    case when p->>'target' in ('share','copy','image','story') then p->>'target' end,
    case when k = 'insta' and jsonb_typeof(p->'detail') = 'object' then p->'detail' end
  );
exception when others then
  return;
end $$;

create function mbti._check(pw text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from mbti.admin a where a.pw_hash = extensions.crypt(pw, a.pw_hash)) then
    raise exception '비밀번호가 맞지 않아요' using errcode = '28P01';
  end if;
end $$;

-- ---------------------------------------------------------------------
-- 통계 보기: period = today / 7d / 30d / 365d / all (한국 시간 00시 기준)
-- ---------------------------------------------------------------------
create function mbti.get_stats(pw text, period text default '7d') returns jsonb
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

-- 기간별 기록 (CSV 내려받기용, 최대 50,000줄)
create function mbti.get_records(pw text, d_from date, d_to date) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare r jsonb;
begin
  perform mbti._check(pw);
  select coalesce(jsonb_agg(to_jsonb(s) order by s.created_at), '[]') into r from (
    select * from mbti.events
    where created_at >= (d_from::timestamp at time zone 'Asia/Seoul') and created_at < ((d_to+1)::timestamp at time zone 'Asia/Seoul')
    order by created_at limit 50000) s;
  return r;
end $$;

-- 이 날짜 이전 기록 정리 (먼저 CSV로 백업하세요)
create function mbti.purge_before(pw text, d date) returns int
language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  perform mbti._check(pw);
  delete from mbti.events where created_at < (d::timestamp at time zone 'Asia/Seoul');
  get diagnostics n = row_count;
  return n;
end $$;

-- 관리자 비밀번호 설정 (SQL 편집기에서만 실행 가능)
create function mbti.set_admin_password(pw text) returns void
language sql security definer set search_path = '' as $$
  insert into mbti.admin (id, pw_hash) values (1, extensions.crypt(pw, extensions.gen_salt('bf')))
  on conflict (id) do update set pw_hash = excluded.pw_hash;
$$;

revoke all on function mbti.log_event(jsonb), mbti._check(text), mbti.get_stats(text, text), mbti.get_records(text, date, date),
  mbti.purge_before(text, date), mbti.set_admin_password(text) from public;
grant execute on function mbti.log_event(jsonb), mbti.get_stats(text, text), mbti.get_records(text, date, date),
  mbti.purge_before(text, date) to anon, authenticated;
-- _check, set_admin_password 는 anon/authenticated 에 권한을 주지 않음 (다른 함수 안에서만 쓰임)

-- =====================================================================
-- ▼ 마지막 줄: '여기에-비밀번호' 부분을 원하는 관리자 비밀번호로 바꾼 뒤 실행하세요.
--   (12자 이상, 내팔내본 관리자 비밀번호와 다르게 권장)
-- =====================================================================
select mbti.set_admin_password('여기에-비밀번호');
