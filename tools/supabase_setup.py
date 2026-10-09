# -*- coding: utf-8 -*-
"""Supabase mbti 스키마 1회 설정 (GitHub Actions 'Supabase 1회 설정', 수동 실행)
Secrets: SUPABASE_ACCESS_TOKEN(개인 액세스 토큰, 설정 후 삭제), MBTI_ADMIN_PW(관리자 페이지 비밀번호)
① 기존 스키마 목록을 읽기만 함 ② mbti 스키마가 없을 때만 supabase/mbti_setup.sql 실행
③ Data API 노출 스키마에 mbti 추가(기존 항목 유지) ④ 공개 키로 기록 시험
기존 public·saju·HMS 스키마/테이블/정책/함수는 바꾸지 않음"""
import os, sys, json, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from common import SITE
REF = SITE["supabase_url"].split("//")[1].split(".")[0]
TOK = os.environ.get("SUPABASE_ACCESS_TOKEN", ""); PW = os.environ.get("MBTI_ADMIN_PW", "")
API = f"https://api.supabase.com/v1/projects/{REF}"
def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json", "User-Agent": "mbti-ms-course-setup"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: t = r.read().decode(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e: print("오류", e.code, e.read().decode()[:800]); sys.exit(1)
def sql(q): return call("POST", "/database/query", {"query": q})
if not TOK: sys.exit("Secrets에 SUPABASE_ACCESS_TOKEN이 없어요")
if len(PW) < 12: sys.exit("Secrets의 MBTI_ADMIN_PW가 없거나 12자보다 짧아요")
dry = "--dry" in sys.argv
print("프로젝트:", REF, "(시험 모드: 읽기만)" if dry else "")
names = [r["nspname"] for r in sql("select nspname from pg_namespace where nspname not like 'pg\\_%' and nspname <> 'information_schema' order by 1")]
print("기존 스키마:", ", ".join(names))
cfg = call("GET", "/postgrest"); cur = [s.strip() for s in (cfg.get("db_schema") or "").split(",") if s.strip()]
print("지금 노출 스키마:", ", ".join(cur))
if dry: sys.exit(0)
if "mbti" in names: print("mbti 스키마가 이미 있어서 만들기는 건너뜀")
else:
    body = open(os.path.join(os.path.dirname(__file__), "..", "supabase", "mbti_setup.sql"), encoding="utf-8").read()
    sql(body.split("select mbti.set_admin_password(")[0]); print("mbti 스키마·테이블·함수 만들기 완료")
    sql("select mbti.set_admin_password('" + PW.replace("'", "''") + "')"); print("관리자 비밀번호 설정 완료")
if "mbti" not in cur: call("PATCH", "/postgrest", {"db_schema": ", ".join(cur + ["mbti"])}); print("노출 스키마에 mbti 추가 완료")
else: print("mbti는 이미 노출되어 있음")
time.sleep(20)
req = urllib.request.Request(SITE["supabase_url"] + "/rest/v1/rpc/log_event", method="POST",
    data=json.dumps({"p": {"kind": "insta", "result": "setup", "detail": {"title": "Supabase 설정 시험"}}}).encode(),
    headers={"apikey": SITE["supabase_key"], "Authorization": "Bearer " + SITE["supabase_key"], "Content-Type": "application/json", "Content-Profile": "mbti"})
try:
    with urllib.request.urlopen(req, timeout=30) as r: print("기록 시험 성공", r.status)
except urllib.error.HTTPError as e: print("기록 시험 실패", e.code, e.read().decode()[:300], "(반영에 1~2분 걸릴 수 있음)")
print("끝. Supabase 액세스 토큰은 이제 지워 주세요")
