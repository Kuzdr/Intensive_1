# -*- coding: utf-8 -*-
r"""Свежий обход ВСЕХ Timepad-афиш из data/sources_list.md через Edge/CDP.

Исключаются только ленты «Архэ»; ленты ВДНХ включаются. Дополнительно
читается лента institut-okeanologii-im-p из data/sweep/lectories.json.
Остановка — на «второй границе» (первом прошедшем событии после блока
будущих), как в tools/cdp_vdnh_timepad_collect.py.

    python -X utf8 tools\sweep_timepad_all.py

Снимки DOM и карточки: data/raw/cdp/sweep_<дата>_*.html / _cards.json.
"""
import io
import json
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp_vdnh_collect import Browser, OUTDIR, ROOT
from cdp_vdnh_timepad_collect import navigate, parse_cards, select_future_cards

TODAY = date.today()
STAMP = TODAY.isoformat()
SOURCES = os.path.join(ROOT, "data", "sources_list.md")
LECTORIES = os.path.join(ROOT, "data", "sweep", "lectories.json")


def tag_from_url(url):
    host = url.split("//", 1)[1].split(".timepad", 1)[0]
    return re.sub(r"[^a-z0-9]+", "-", host.lower()).strip("-")


def feeds():
    found = []
    text = io.open(SOURCES, "r", encoding="utf-8").read()
    for line in text.splitlines():
        m = re.search(r"\|\s*([^|]+?)\s*\|\s*(https://[^\s|]*timepad\.ru/events/)\s*\|", line)
        if not m:
            continue
        label, url = m.group(1).strip(), m.group(2)
        if "архэ" in label.lower():
            continue
        found.append((tag_from_url(url), label, url))
    with io.open(LECTORIES, "r", encoding="utf-8") as f:
        config = json.load(f)
    for lectory in config.get("lectories", []):
        for source in lectory.get("sources", []):
            url = source.get("url", "")
            if "institut-okeanologii-im-p.timepad.ru/events/" not in url:
                continue
            item = (tag_from_url(url), "Институт океанологии (Timepad)", url)
            if item not in found:
                found.append(item)
    return found


def main():
    feed_list = feeds()
    print("Лент:", len(feed_list))
    out = {
        "date": STAMP,
        "feeds": {},
        "errors": [],
    }
    b = Browser(feed_list[0][2], needle="timepad.ru", wait=12)
    try:
        for tag, label, url in feed_list:
            cards = []
            known = set()
            seen_future = False
            pages = 0
            try:
                for page in range(1, 9):
                    target = url if page == 1 else url + "?page=%d" % page
                    navigate(b, target)
                    t = b.evaljs("document.documentElement.outerHTML")
                    path = os.path.join(OUTDIR, "sweep_%s_%s_p%d.html" % (STAMP, tag, page))
                    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                        f.write(t)
                    pages = page
                    found = parse_cards(t)
                    future, seen_future, stop = select_future_cards(
                        found, seen_future, lambda msg: print("  " + msg))
                    for card in future:
                        if card["id"] not in known:
                            card["source"] = tag
                            cards.append(card)
                            known.add(card["id"])
                    print("%-28s p%d: %d карточек, будущих %d (итого %d)" % (
                        tag, page, len(found), len(future), len(cards)))
                    if not found or stop:
                        break
                    if not future and not seen_future:
                        break
            except Exception as exc:  # недоступность одной ленты не роняет обход
                message = "%s: %s: %s" % (tag, type(exc).__name__, str(exc)[:300])
                print("ОШИБКА " + message)
                out["errors"].append({
                    "tag": tag, "label": label, "url": url,
                    "error": type(exc).__name__, "message": str(exc)[:500],
                })
            out["feeds"][tag] = {
                "label": label, "url": url, "pages": pages,
                "count": len(cards), "cards": cards,
            }
            path = os.path.join(OUTDIR, "sweep_%s_cards.json" % STAMP)
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(out, f, ensure_ascii=False, indent=2)
    finally:
        b.close()
    total = sum(x["count"] for x in out["feeds"].values())
    print("ИТОГО: %d лент, %d будущих карточек, ошибок %d" % (
        len(out["feeds"]), total, len(out["errors"])))
    print("Файл:", os.path.relpath(os.path.join(OUTDIR, "sweep_%s_cards.json" % STAMP), ROOT))


if __name__ == "__main__":
    main()
