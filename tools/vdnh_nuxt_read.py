# -*- coding: utf-8 -*-
r"""Разбор `__NUXT_DATA__` сохранённой страницы vdnh.ru.

Применяется, когда Vue не отрисовал карточки афиши (в DOM одни скелетоны),
но данные пришли в серверном payload. Скрипт не делает сетевых запросов.

    python -X utf8 tools\vdnh_nuxt_read.py data/raw/cdp/vdnh_events_afisha_step0.html
    python -X utf8 tools\vdnh_nuxt_read.py <файл> --objects 20

Основан на механизме devalue из tools/scrape_polymus.py (NuxtData).
"""
import argparse
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scrape_polymus import NuxtData, NEXT_RE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK_RE = re.compile(r"(?:timepad\.ru/event/|vdnh\.ru/events/)\d+")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="путь к сохранённому HTML (data/raw/cdp/...)")
    ap.add_argument("--objects", type=int, default=10, help="сколько объектов со ссылками показать")
    a = ap.parse_args()
    path = a.file
    if not os.path.isabs(path):
        path = os.path.join(ROOT, path)
    html = io.open(path, "r", encoding="utf-8").read()
    m = NEXT_RE.search(html)
    if not m:
        print("В файле нет __NUXT_DATA__")
        return 1
    nd = NuxtData(json.loads(m.group(1).strip()))
    root = nd.val(0)
    print("Ключи data:", list((root or {}).get("data", {}))[:30])
    shown = 0
    for i, raw in enumerate(nd.arr):
        if not isinstance(raw, dict) or len(raw) < 3:
            continue
        try:
            obj = nd.val(i)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        text = " ".join(str(v) for v in obj.values() if isinstance(v, (str, int, float)))
        if LINK_RE.search(text):
            shown += 1
            if shown <= a.objects:
                print("---", i, {k: str(v)[:140] for k, v in list(obj.items())[:12]})
    print("Объектов со ссылками на события:", shown)
    return 0


if __name__ == "__main__":
    sys.exit(main())
