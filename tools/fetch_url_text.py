#!/usr/bin/env python3
"""Fetch a URL and print readable text or extracted links.

Usage:
  python -X utf8 tools/fetch_url_text.py URL [--links REGEX] [--text] [--max N]

- Default: prints page title + main text (simple html->text).
- --links REGEX: print unique links whose href matches REGEX (full URLs).
- --text: print extracted text (default if no --links).
- --max N: limit number of links/text chars shown (default 200 links / 20000 chars).

Retries: 3 attempts with 2s/5s backoff on network errors.
Saves nothing; just prints to stdout.
"""
from __future__ import annotations
import argparse, re, sys, time, html as ihtml
from urllib.parse import urljoin

import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def fetch(url: str, timeout: int = 25) -> requests.Response:
    last = None
    for i, wait in enumerate([0, 2, 5]):
        if wait:
            time.sleep(wait)
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=timeout, allow_redirects=True)
            r.encoding = r.apparent_encoding or r.encoding or "utf-8"
            return r
        except Exception as e:
            last = e
            print(f"[attempt {i+1}/3] error: {e}", file=sys.stderr)
    raise last  # type: ignore


def html_to_text(raw: str) -> str:
    # remove scripts/styles
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    # line breaks for block tags
    raw = re.sub(r"(?i)<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?i)</(p|div|li|h[1-6]|tr|section|article|header|footer|blockquote)>", "\n", raw)
    raw = re.sub(r"(?i)<li[^>]*>", "\n- ", raw)
    text = re.sub(r"(?s)<[^>]+>", " ", raw)
    text = ihtml.unescape(text)
    # collapse whitespace
    lines = []
    for line in text.splitlines():
        line = re.sub(r"[ \t\u00a0]+", " ", line).strip()
        if line:
            lines.append(line)
    # dedupe consecutive identical lines
    out = []
    for l in lines:
        if not out or out[-1] != l:
            out.append(l)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--links", metavar="REGEX", help="extract hrefs matching regex")
    ap.add_argument("--text", action="store_true", help="print extracted text")
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--timeout", type=int, default=25)
    args = ap.parse_args()

    r = fetch(args.url, timeout=args.timeout)
    print(f"STATUS {r.status_code}  FINAL {r.url}")
    # title
    m = re.search(r"(?is)<title[^>]*>(.*?)</title>", r.text)
    if m:
        print("TITLE:", ihtml.unescape(re.sub(r"\s+", " ", m.group(1)).strip()))

    if args.links:
        pat = re.compile(args.links)
        found = []
        seen = set()
        for href in re.findall(r"""(?is)href\s*=\s*["']([^"']+)["']""", r.text):
            href = ihtml.unescape(href.strip())
            if pat.search(href):
                full = urljoin(r.url, href)
                # normalize trailing slash dupes
                key = full
                if key not in seen:
                    seen.add(key)
                    found.append(full)
        print(f"LINKS {len(found)} (showing up to {args.max})")
        for l in found[: args.max]:
            print(l)
        return

    # default text
    text = html_to_text(r.text)
    limit = args.max if args.max != 200 else 20000
    print(f"TEXT_CHARS {len(text)} (showing {min(len(text), limit)})")
    print(text[:limit])


if __name__ == "__main__":
    main()
