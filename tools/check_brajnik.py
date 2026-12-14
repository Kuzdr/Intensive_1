# -*- coding: utf-8 -*-
r"""Проверка новых событий бара «Бражник» (brajnikbar.ru).

Зачем: на /events анонсы появляются заранее, но БЕЗ ссылок на страницы
событий; страницы /tpost/... появляются незадолго до события на главной.
Этот скрипт ищет новые tpost-ссылки и показывает, каких событий ещё нет
в прототипах.

Использование:
    python -X utf8 tools/check_brajnik.py
        Быстрая проверка: HTTP-запросы к главной и /events + сравнение с
        уже известными прототипами/состоянием.

    python -X utf8 tools/check_brajnik.py --cdp
        Надёжная проверка для JS/Tilda: открывает главную и /events в
        обычном Edge через tools/cdp_read.py, потом читает сохранённый DOM
        из data/raw/cdp/. Требует установленный Edge.

    python -X utf8 tools/check_brajnik.py --cdp --save
        То же + запомнить найденные ссылки в data/sweep/brajnik_seen.json,
        чтобы в следующий раз показывать только действительно новое.

    python -X utf8 tools/check_brajnik.py --url https://brajnikbar.ru/tpost/...
        Проверить конкретную tpost-страницу (полезно для ручной проверки).

Выход:
    - печатает список новых / уже известных / ожидаемых без ссылки;
    - код выхода 0 всегда (это мониторинг, не ошибка сборки);
    - отчёт можно перенаправить в файл.

Ограничение: главная и /events — JS/Tilda. Обычный HTTP часто не видит
tpost-ссылки, поэтому для реальной регулярной проверки нужен --cdp или
ручной просмотр в браузере.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from urllib.request import Request, urlopen

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOTYPES_DIR = os.path.join(ROOT, "data", "prototypes")
STATE_PATH = os.path.join(ROOT, "data", "sweep", "brajnik_seen.json")
CDP_DIR = os.path.join(ROOT, "data", "raw", "cdp")
HOME_URL = "https://brajnikbar.ru/"
EVENTS_URL = "https://brajnikbar.ru/events"
TPOST_RE = re.compile(r"https?://brajnikbar\.ru/tpost/[A-Za-z0-9_-]+")
TPOST_SLUG_RE = re.compile(r"/tpost/([A-Za-z0-9_-]+)")


def log(msg: str) -> None:
    print(msg)


def fetch_text(url: str, timeout: int = 25) -> str:
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def load_known_from_prototypes() -> dict[str, dict]:
    known: dict[str, dict] = {}
    if not os.path.isdir(PROTOTYPES_DIR):
        return known
    for name in os.listdir(PROTOTYPES_DIR):
        pdir = os.path.join(PROTOTYPES_DIR, name)
        pjson = os.path.join(pdir, "prototype.json")
        if not os.path.isfile(pjson):
            continue
        try:
            data = json.load(open(pjson, encoding="utf-8"))
        except Exception:
            continue
        urls = []
        url = data.get("url")
        if isinstance(url, str):
            urls.append(url)
        for s in data.get("sources") or []:
            if isinstance(s, str):
                urls.append(s)
        for u in urls:
            m = TPOST_SLUG_RE.search(u)
            if m:
                known[m.group(1)] = {
                    "slug": m.group(1),
                    "url": "https://brajnikbar.ru/tpost/" + m.group(1),
                    "prototype": name,
                    "title": data.get("title", ""),
                    "date": data.get("date_iso", ""),
                }
        # also catch BR-* folder names as marker
        if name.startswith("BR-") and name not in {v.get("prototype") for v in known.values()}:
            known.setdefault("__proto__" + name, {"prototype": name, "title": data.get("title", ""), "date": data.get("date_iso", "")})
    return known


def load_state() -> dict:
    if not os.path.isfile(STATE_PATH):
        return {"seen": {}, "announced": {}}
    try:
        return json.load(open(STATE_PATH, encoding="utf-8"))
    except Exception:
        return {"seen": {}, "announced": {}}


def save_state(state: dict) -> None:
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    state["updated_at"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
        f.write("\n")


def extract_tpost_urls(text: str) -> list[str]:
    urls = TPOST_RE.findall(text or "")
    # normalize, dedupe preserving order
    out = []
    seen = set()
    for u in urls:
        u = u.rstrip(".,;)")
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def extract_announced_dates(text: str) -> list[str]:
    # heuristic: lines mentioning dates (dd.mm or month names) without tpost links
    # We keep it simple and just return interesting lines for manual review.
    out = []
    for raw in re.split(r"[\n\r]+", text or ""):
        line = re.sub(r"\s+", " ", raw).strip()
        if not line or len(line) > 240:
            continue
        if re.search(r"\b\d{1,2}[.\s]+(?:декабр|январ|феврал|март|апрел|ма[йя]|июн|июл|август|сентябр|октябр|ноябр)", line, re.I):
            if not TPOST_SLUG_RE.search(line):
                out.append(line)
    # dedupe
    res = []
    seen = set()
    for x in out:
        k = x.lower()
        if k not in seen:
            seen.add(k)
            res.append(x)
    return res[:30]


def run_cdp(url: str, tag: str) -> str:
    cmd = [sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "cdp_read.py"), tag, url]
    log(f"CDP: {' '.join(cmd)}")
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=120)
    except Exception as e:
        log(f"  CDP ошибка: {e}")
        return ""
    if p.stdout:
        for line in p.stdout.strip().splitlines()[-5:]:
            log("  " + line)
    if p.returncode != 0 and p.stderr:
        for line in p.stderr.strip().splitlines()[-5:]:
            log("  ! " + line)
    # cdp_read saves DOM to data/raw/cdp/<tag>.html
    # find latest matching file
    candidates = []
    if os.path.isdir(CDP_DIR):
        for fn in os.listdir(CDP_DIR):
            if fn.lower().startswith(tag.lower()) and fn.lower().endswith(".html"):
                candidates.append(os.path.join(CDP_DIR, fn))
    if not candidates:
        # fallback: try exact
        exact = os.path.join(CDP_DIR, tag + ".html")
        if os.path.isfile(exact):
            candidates = [exact]
    if not candidates:
        return ""
    candidates.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    try:
        return open(candidates[0], encoding="utf-8", errors="replace").read()
    except Exception:
        return ""


def read_source(url: str, tag: str, use_cdp: bool) -> tuple[str, str]:
    # returns (text, mode)
    if use_cdp:
        dom = run_cdp(url, tag)
        if dom:
            return dom, "cdp"
    try:
        html = fetch_text(url)
        return html, "http"
    except Exception as e:
        log(f"  HTTP ошибка для {url}: {e}")
        return "", "error"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cdp", action="store_true", help="читать главную/афишу через Edge CDP (рекомендуется)")
    ap.add_argument("--save", action="store_true", help="сохранить найденные ссылки в data/sweep/brajnik_seen.json")
    ap.add_argument("--notify", action="store_true", help="показать Windows-окно с результатом (удобно для Планировщика)")
    ap.add_argument("--url", action="append", default=[], help="дополнительная tpost-страница для проверки")
    args = ap.parse_args()

    known = load_known_from_prototypes()
    state = load_state()
    seen = state.setdefault("seen", {})

    # mark prototype-known as seen
    for slug, info in known.items():
        if slug.startswith("__proto__"):
            continue
        seen.setdefault(slug, {"url": info["url"], "prototype": info.get("prototype", ""), "first_seen": "from_prototype"})

    found_urls: list[str] = []
    modes = {}

    for url, tag in [(HOME_URL, "brajnik_home"), (EVENTS_URL, "brajnik_events")]:
        text, mode = read_source(url, tag, use_cdp=args.cdp)
        modes[url] = mode
        found_urls.extend(extract_tpost_urls(text))
        if mode == "http" and not extract_tpost_urls(text):
            log(f"[{mode}] {url} — tpost-ссылки не найдены (страница может быть JS/Tilda; попробуйте --cdp).")
        else:
            log(f"[{mode}] {url} — найдено tpost-ссылок: {len(extract_tpost_urls(text))}")

    for u in args.url:
        if u:
            found_urls.extend(extract_tpost_urls(u) or [u])

    # normalize/dedupe
    norm = []
    seen_url = set()
    for u in found_urls:
        m = TPOST_SLUG_RE.search(u)
        if not m:
            continue
        full = "https://brajnikbar.ru/tpost/" + m.group(1)
        if full not in seen_url:
            seen_url.add(full)
            norm.append(full)

    new_links = []
    known_links = []
    for u in norm:
        slug = TPOST_SLUG_RE.search(u).group(1)
        if slug in seen or slug in known:
            known_links.append(u)
        else:
            new_links.append(u)

    log("")
    log("=== Результат проверки Бражника ===")
    log(f"Известных tpost (прототипы+state): {len([k for k in seen.keys() if not k.startswith('__proto__')])}")
    log(f"Найдено ссылок сейчас: {len(norm)}")
    log(f"Новых ссылок: {len(new_links)}")

    if new_links:
        log("\nНОВЫЕ СОБЫТИЯ (есть ссылка /tpost/, но нет в прототипах):")
        for u in new_links:
            log(f"  - {u}")
        log("Действие: открыть страницу, проверить дубль на «Элементах»/в прототипах, затем сделать прототип по скиллу event-description.")
    else:
        log("\nНовых tpost-ссылок не найдено.")

    if known_links:
        log("\nУже известные:")
        for u in known_links:
            slug = TPOST_SLUG_RE.search(u).group(1)
            info = known.get(slug) or seen.get(slug) or {}
            proto = info.get("prototype", "")
            title = info.get("title", "")
            extra = f"  [{proto}]" if proto else ""
            if title:
                extra += f" {title}"
            log(f"  - {u}{extra}")

    # announced-without-link hint from /events (best effort)
    # Use CDP DOM text if available; otherwise HTTP text.
    events_text = ""
    # prefer cdp cached file
    for tag in ["brajnik_events"]:
        # try to read latest cdp file
        if os.path.isdir(CDP_DIR):
            cands = [os.path.join(CDP_DIR, fn) for fn in os.listdir(CDP_DIR) if fn.lower().startswith(tag) and fn.lower().endswith('.html')]
            cands.sort(key=lambda p: os.path.getmtime(p), reverse=True)
            if cands:
                try:
                    events_text = open(cands[0], encoding='utf-8', errors='replace').read()
                except Exception:
                    pass
    if not events_text:
        try:
            events_text = fetch_text(EVENTS_URL)
        except Exception:
            events_text = ""
    announced = extract_announced_dates(re.sub(r"<[^>]+>", " ", events_text))
    if announced:
        log("\nАнонсы/даты на /events (для ручной сверки, могут быть без ссылок):")
        for line in announced[:15]:
            log(f"  - {line}")
        log("Проверьте в браузере: для каких из этих анонсов ещё нет /tpost/ ссылки.")

    if args.save:
        for u in norm:
            slug = TPOST_SLUG_RE.search(u).group(1)
            seen.setdefault(slug, {"url": u, "first_seen": datetime.now().astimezone().isoformat(timespec="seconds")})
        save_state(state)
        log(f"\nСостояние сохранено: {STATE_PATH}")

    if not args.cdp:
        log("\nПримечание: главная и /events у Бражника JS/Tilda. Если новых ссылок нет, но вы ждёте 20.12/22.12, запустите с --cdp (нужен Edge) или проверьте главную вручную.")

    if args.notify:
        if new_links:
            msg = "Новые события Бражника:\n" + "\n".join(new_links[:10])
            title = "Бражник: найдены новые ссылки"
        else:
            msg = f"Новых tpost-ссылок не найдено. Известных: {len([k for k in seen.keys() if not k.startswith('__proto__')])}."
            title = "Бражник: новых ссылок нет"
        # Windows message box (no extra deps)
        ps = (
            "Add-Type -AssemblyName PresentationFramework;"
            f"[System.Windows.MessageBox]::Show({json.dumps(msg)}, {json.dumps(title)}) | Out-Null"
        )
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], timeout=30)
        except Exception as e:
            log(f"Не удалось показать окно уведомления: {e}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
