# -*- coding: utf-8 -*-
"""Обход обычных HTML-источников из ``data/sources_list.md``.

Используется для полного обхода источников, кроме «Архэ»: Timepad-ленты
читаются отдельно через ``tools/sweep_timepad_all.py`` (Edge + CDP), сайт
ВДНХ — через ``tools/cdp_vdnh_collect.py``. Этот скрипт берёт все остальные
страницы-списки с типом HTML (не Timepad, не «Элементы», не ВДНХ), скачивает
их свежими HTTP-запросами и сохраняет снимки в ``data/raw/sites/<дата>/``.

Результат — ``data/monitor/ordinary_sites_<дата>.json``: для каждого источника
статус, код ответа, заголовок страницы и ссылки, похожие на анонсы лекций.
Ссылки НЕ добавляются в ``pending.json`` автоматически: их предъявляют
пользователю для решения вместе с кандидатами из Timepad/ВДНХ.

    python -X utf8 tools\\sweep_ordinary_sites.py --date 2026-11-28
    python -X utf8 tools\\sweep_ordinary_sites.py --date 2026-11-28 --limit 5
"""
import argparse
import io
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_LIST = os.path.join(ROOT, "data", "sources_list.md")
RAW = os.path.join(ROOT, "data", "raw", "sites")
MON = os.path.join(ROOT, "data", "monitor")
LOG = os.path.join(ROOT, ".opencode", "skills", "event-description",
                   "reference", "availability_log.md")

SKIP_HOSTS = ("timepad.ru", "elementy.ru", "vdnh.ru", "arhe.msk.ru")
LECTURE_WORDS = ("лекц", "семинар", "научн", "лектор", "открыт", "школ",
                 "биотех", "нейро", "физик", "астроном", "космос", "музей")
EVENT_PATH = re.compile(r"(lecture|lectures|events?|afisha|anons|meropriyatiya|"
                        r"catalog|tpost|openlectures)", re.I)


class LinksParser(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.title = ""
        self._in_title = False
        self.links = []
        self.headings = []
        self._heading = None
        self._heading_buf = []
        self._href = ""
        self._text = []

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        elif tag in ("h2", "h3", "h4", "h5"):
            self._heading = tag
            self._heading_buf = []
        elif tag == "a":
            self._href = dict(attrs).get("href", "")
            self._text = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == self._heading:
            text = " ".join("".join(self._heading_buf).split())
            if text:
                self.headings.append((self._heading, text))
            self._heading = None
        elif tag == "a" and self._href:
            text = " ".join("".join(self._text).split())
            self.links.append((self._href, text))
            self._href = ""

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._heading:
            self._heading_buf.append(data)
        elif self._href:
            self._text.append(data)


def parse_sources():
    """Возвращает (название, URL) для HTML-страниц-источников, кроме исключённых."""
    section = ""
    out = []
    with io.open(SOURCE_LIST, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if line.startswith("## "):
                section = line[3:].strip()
                continue
            if not line.startswith("|") or "http" not in line:
                continue
            if section.lower().startswith("архэ") or section.lower().startswith("элементы"):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 3:
                continue
            name, url, kind = cells[0], cells[1], cells[2]
            m = re.search(r"https?://[^\s\)\]]+", url)
            if not m:
                continue
            url = m.group(0)
            if any(h in url.lower() for h in SKIP_HOSTS):
                continue
            out.append((section, name, url, kind))
    return out


def slug(url):
    host = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
    return re.sub(r"[^a-z0-9]+", "-", host.lower()).strip("-")


def normalize_url(url):
    """Кодирует не-ASCII в пути/запросе (например ``?f=Лекция``)."""
    parts = urlsplit(url)
    return urlunsplit((parts.scheme, parts.netloc, quote(parts.path),
                       quote(parts.query, safe="=&%[]"), quote(parts.fragment)))


def fetch(url):
    url = normalize_url(url)
    req = urllib.request.Request(url, headers={
        "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/126.0 Safari/537.36"),
        "Accept-Language": "ru,en;q=0.9",
    })

    def open_with(ctx):
        with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
            return r.status, r.read(4 * 1024 * 1024), r.geturl()

    try:
        return open_with(ssl.create_default_context())
    except (urllib.error.URLError, ssl.SSLError) as e:
        # У части сайтов просрочен/кривой сертификат — повторяем без проверки TLS.
        if "ssl" not in str(e).lower():
            raise
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return open_with(ctx)


def log_errors(errors, stamp):
    if not errors:
        return
    lines = ["", "## Обход обычных сайтов %s" % stamp, ""]
    for e in errors:
        lines.append("- %s — %s: %s (1 попытка, повтор не выполнялся: "
                     "снимок делается в рамках полного обхода)" % (
                         e["url"], e["error_type"], e["message"]))
    with io.open(LOG, "a", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--limit", type=int, default=0, help="только первые N источников")
    a = ap.parse_args()
    dest = os.path.join(RAW, a.date)
    os.makedirs(dest, exist_ok=True)
    sources = parse_sources()
    if a.limit:
        sources = sources[:a.limit]
    results = []
    errors = []
    for section, name, url, kind in sources:
        item = {"section": section, "name": name, "url": url, "kind": kind}
        try:
            status, body, final_url = fetch(url)
            item.update({"status": "ok", "http_code": status, "final_url": final_url,
                         "bytes": len(body)})
            path = os.path.join(dest, slug(url) + ".html")
            with io.open(path, "wb") as f:
                f.write(body)
            item["snapshot"] = os.path.relpath(path, ROOT).replace("\\", "/")
            text = body.decode("utf-8", "replace")
            parser = LinksParser()
            try:
                parser.feed(text)
            except Exception:
                pass
            item["page_title"] = parser.title.strip()[:200]
            candidates = []
            seen = set()
            for href, text_ in parser.links:
                low = (href + " " + text_).lower()
                if not EVENT_PATH.search(low):
                    continue
                if href in seen or href.startswith(("#", "mailto:", "tel:")):
                    continue
                seen.add(href)
                href = urljoin(final_url, href)
                candidates.append({"url": href, "title": text_[:180]})
            item["candidates"] = candidates[:40]
            item["candidates_total"] = len(candidates)
            item["headings"] = [{"tag": tag, "text": text[:200]}
                                for tag, text in parser.headings[:80]]
            print("OK  ", status, name, "ссылок:", len(candidates),
                  "заголовков:", len(parser.headings))
        except Exception as e:
            etype = type(e).__name__
            msg = str(e)[:250]
            item.update({"status": "error", "error_type": etype, "message": msg})
            errors.append({"url": url, "error_type": etype, "message": msg})
            print("ERR ", name, etype, msg[:90])
        results.append(item)
    out = {"date": a.date, "count": len(results), "errors": len(errors), "items": results}
    path = os.path.join(MON, "ordinary_sites_%s.json" % a.date)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    log_errors(errors, a.date)
    print("Итог: %d источников, ошибок %d; файл %s" % (
        len(results), len(errors), os.path.relpath(path, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
