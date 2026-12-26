#!/usr/bin/env python
"""Small fetch helper for the OpenMinds recon session.

Usage:
  python fetch.py <url> [outfile] [--method METHOD] [--data DATA] [--json FILE]
"""
import argparse, json, sys, time
import requests

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("outfile", nargs="?")
    ap.add_argument("--method", default="GET")
    ap.add_argument("--data")
    ap.add_argument("--json")
    ap.add_argument("--header", action="append", default=[])
    ap.add_argument("--timeout", type=float, default=25)
    ap.add_argument("--headers-out")
    a = ap.parse_args()

    h = {"User-Agent": UA, "Accept": "*/*", "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}
    for kv in a.header:
        k, _, v = kv.partition(":")
        h[k.strip()] = v.strip()
    data = None
    if a.json:
        data = open(a.json, "rb").read()
        h.setdefault("Content-Type", "application/json")
    elif a.data is not None:
        data = a.data.encode("utf-8")
        h.setdefault("Content-Type", "application/json")
    t0 = time.time()
    r = requests.request(a.method, a.url, headers=h, data=data, timeout=a.timeout, allow_redirects=True)
    dt = time.time() - t0
    body = r.content
    if a.outfile:
        with open(a.outfile, "wb") as f:
            f.write(body)
    if a.headers_out:
        with open(a.headers_out, "w", encoding="utf-8") as f:
            f.write(f"{r.status_code} {r.reason}  ({dt:.2f}s) final={r.url}\n")
            for k, v in r.headers.items():
                f.write(f"{k}: {v}\n")
    print(f"[{r.status_code}] {r.request.method} {a.url} -> {r.url}  len={len(body)}  {dt:.2f}s  ct={r.headers.get('content-type')}")
    if not a.outfile:
        txt = r.text
        print(txt[:3000])
    return 0

if __name__ == "__main__":
    sys.exit(main())
