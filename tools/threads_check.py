# -*- coding: utf-8 -*-
"""쓰레드 토큰 확인 (읽기만): 계정 id·이름, 토큰 남은 기간. Secrets THREADS_ACCESS_TOKEN"""
import os, sys, json, time, urllib.request, urllib.parse, urllib.error
TOK=os.environ.get("THREADS_ACCESS_TOKEN","")
if not TOK: sys.exit("Secrets에 THREADS_ACCESS_TOKEN이 없어요")
def get(path,**q):
    try:
        with urllib.request.urlopen(f"https://graph.threads.net/v1.0/{path}?"+urllib.parse.urlencode({**q,"access_token":TOK}),timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e: print("오류",e.code,e.read().decode()[:400]); sys.exit(1)
me=get("me",fields="id,username,threads_profile_picture_url")
print("계정:",me.get("username"),"id",me.get("id"))
try:
    with urllib.request.urlopen("https://graph.threads.net/debug_token?"+urllib.parse.urlencode({"input_token":TOK,"access_token":TOK}),timeout=30) as r: d=json.load(r).get("data",{})
    exp=d.get("expires_at") or d.get("data_access_expires_at")
    print("권한:",", ".join(d.get("scopes",[])) or "(확인 안 됨)")
    if exp: print("만료까지 약",round((exp-time.time())/86400),"일")
except Exception as e: print("토큰 정보 확인 생략:",e)
