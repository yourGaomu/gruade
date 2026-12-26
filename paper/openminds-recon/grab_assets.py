#!/usr/bin/env python
"""Download every chunk listed in the Vite __vite__mapDeps table plus referenced assets."""
import os, re, sys, json, time
from concurrent.futures import ThreadPoolExecutor
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
ASSETS = os.path.join(RAW, "assets")
os.makedirs(ASSETS, exist_ok=True)
BASE = "https://openminds.one/"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
sess = requests.Session()
sess.headers.update({"User-Agent": UA, "Accept": "*/*", "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"})

def collect():
    found = set()
    for fn in os.listdir(RAW):
        if fn.endswith((".js", ".css", ".html")):
            try:
                s = open(os.path.join(RAW, fn), encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for m in re.finditer(r'assets/([A-Za-z0-9_.\-]+\.(?:js|css|png|svg|woff2?|ttf|jpg|jpeg|webp|wasm))', s):
                found.add(m.group(1))
            for m in re.finditer(r'\./([A-Za-z0-9_.\-]+\.(?:js|css))', s):
                found.add(m.group(1))
    return found

def dl(name):
    dest = os.path.join(ASSETS, name)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return (name, "cached", os.path.getsize(dest))
    for attempt in range(3):
        try:
            r = sess.get(BASE + "assets/" + name, timeout=40)
            if r.status_code == 200 and len(r.content) > 0 and not r.content.startswith(b"<!doctype"):
                open(dest, "wb").write(r.content)
                return (name, r.status_code, len(r.content))
            return (name, r.status_code, len(r.content))
        except Exception as e:
            err = str(e)
            time.sleep(1.5)
    return (name, "ERR " + err, 0)

for round_no in range(4):
    names = collect()
    have = set(os.listdir(ASSETS))
    todo = sorted(names - have)
    allnames = sorted(names)
    print(f"round {round_no}: referenced={len(allnames)} have={len(have)} todo={len(todo)}", flush=True)
    if not todo:
        break
    with ThreadPoolExecutor(max_workers=6) as ex:
        for res in ex.map(dl, todo):
            if res[1] != 200 and res[1] != "cached":
                print("  FAIL", res, flush=True)
    # write list
    open(os.path.join(RAW, "asset-manifest.txt"), "w", encoding="utf-8").write("\n".join(allnames))

have = sorted(os.listdir(ASSETS))
total = sum(os.path.getsize(os.path.join(ASSETS, f)) for f in have)
print(f"downloaded files={len(have)} total_bytes={total}")
# check for .map
for f in sorted(os.listdir(ASSETS)):
    if f.endswith(".js"):
        s = open(os.path.join(ASSETS, f), encoding="utf-8", errors="ignore").read()
        if "sourceMappingURL" in s:
            tail = s[-300:]
            print("MAP HINT", f, tail.replace("\n", " ")[-160:])
