# -*- coding: utf-8 -*-
r"""Полный список афиши «ВСмысле» + классификация на утверждение.

Не делает выводов только по онлайн-трансляциям Timepad: основой служит
полная афиша сайта ``https://vsmysle.spb.ru/afisha/?w=all`` (все карточки),
к которой приклеиваются Timepad-трансляции, уже обработанные события
и решения пользователя.

    python -X utf8 tools\vsmysle_full_report.py --date 2026-11-28

Снимок сайта: ``data/raw/sites/<дата>/vsmysle-all.html`` (если его нет —
скрипт скачает). Снимок Timepad: ``data/raw/cdp/sweep_<дата>_cards.json``.
Результат: ``data/monitor/vsmysle_full_<дата>.json`` и ``.md``.
Никаких статусов в ``pending.json`` не меняет — сначала утверждение пользователя.
"""
import argparse
import glob
import html
import io
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None
from full_sweep_report import day_month, event_core, norm
from apply_sweep_decisions import PUBLISHED

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MON = os.path.join(ROOT, "data", "monitor")
SITES = os.path.join(ROOT, "data", "raw", "sites")
CDP = os.path.join(ROOT, "data", "raw", "cdp")
PROTOS = os.path.join(ROOT, "data", "prototypes")
AFISHA = "https://vsmysle.spb.ru/afisha/?w=all"
MONTHS = {"янв": 1, "фев": 2, "мар": 3, "апр": 4, "май": 5, "июн": 6,
          "июл": 7, "авг": 8, "сен": 9, "окт": 10, "ноя": 11, "дек": 12}

# Решения пользователя и прежние правила отбора «ВСмысле».
EXPLICIT_ACCEPT = ("эстетика кошек",)
EXPLICIT_REJECT = (
    "татьяны илай", "татьяна илай", "думаем вместе",
    "как научиться оптимизму", "скрижали адаптивности", "закрытые клубы",
    "тур в великий новгород",
)
NO_FORMAT = ("Групповое занятие", "Игра", "Спектакль", "Книжный клуб",
             "Киноклуб", "Вечеринка", "Нетворкинг", "Экскурсия", "Другое")
SCIENCE = (
    "астрофизика", "астроном", "биолог", "физик", "хими", "геолог", "почвовед",
    "медицин", "нейрофизиолог", "археолог", "антрополог", "палеонтолог",
    "искусственный интеллект", "технолог", "математик", "эволюц", "климат",
    "океан", "вселенн", "космос", "мозг", "народная медицина",
)
HUMANITIES_DOUBT = ("философия", "психология", "история имён", "ономастик",
                    "лингвистик", "языкозна", "социолог")


def jload(path, default):
    with io.open(path, encoding="utf-8-sig") as f:
        return json.load(f) or default


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(s or "").replace("\xa0", " ")).strip()


def card_date(card):
    dt = card.select_one(".dt")
    day = month = 0
    if dt:
        m = re.search(r"(\d{1,2})\s*([а-яё]{3})", clean(dt.get_text(" ", strip=True)), re.I)
        if m:
            day = int(m.group(1))
            month = MONTHS.get(m.group(2)[:3].lower(), 0)
    year = 2026
    if card.get("data-end"):
        year = datetime.fromtimestamp(int(card["data-end"])).year
    if month and month < 11 and year == 2026:
        year = 2027  # афиша осенью 2026 показывает события января–марта 2027
    return "%04d-%02d-%02d" % (year, month, day) if day and month else ""


def parse_afisha(path):
    text = io.open(path, encoding="utf-8", errors="replace").read()
    soup = BeautifulSoup(text, "html.parser")
    rows = []
    for card in soup.find_all("article", class_="card"):
        a = card.select_one("a.ttl")
        if not a:
            continue
        kind_el = card.select_one(".kind")
        kind = clean(kind_el.get_text(" ", strip=True)) if kind_el else ""
        host_el = card.select_one(".host")
        meta_el = card.select_one(".meta")
        meta = clean(meta_el.get_text(" ", strip=True)) if meta_el else ""
        t = re.match(r"(\d{1,2}:\d{2})", meta)
        price_el = card.select_one(".pr")
        url = "https://vsmysle.spb.ru" + a["href"]
        rows.append({
            "date": card_date(card),
            "time": t.group(1) if t else "",
            "title": clean(a.get_text(" ", strip=True)),
            "host": clean(host_el.get_text(" ", strip=True)) if host_el else "",
            "kind": kind,
            "format": kind.split("·")[-1].strip() if "·" in kind else kind,
            "meta": meta[:120],
            "price": clean(price_el.get_text(" ", strip=True)) if price_el else "",
            "url": url,
            "id": os.path.basename(a["href"].rstrip("/")),
        })
    return rows


def timepad_rows(date):
    path = os.path.join(CDP, "sweep_%s_cards.json" % date)
    if not os.path.exists(path):
        return []
    d = jload(path, {})
    return [dict(x, source=src) for src, feed in d.get("feeds", {}).items()
            for x in feed.get("cards", [])
            if src == "soobshchestvo-vsmysle"]


def known_events():
    """Уже опубликованное и уже описанное — чтобы не предлагать заново."""
    known = []
    for e in jload(os.path.join(ROOT, "data", "events.json"), []):
        known.append(("Элементы " + str(e.get("id")), str(e.get("date_iso") or e.get("date") or ""),
                      str(e.get("title") or "")))
    for path in glob.glob(os.path.join(PROTOS, "*", "prototype.json")):
        d = jload(path, {})
        known.append((os.path.basename(os.path.dirname(path)),
                      str(d.get("date_iso") or ""), str(d.get("title") or "")))
    return known


def find_known(row, known):
    core = event_core(row["title"])
    hits = []
    for key, date, title in known:
        if date and date != row["date"]:
            continue
        t = event_core(title)
        if core and t and (core in t or t in core):
            hits.append(key)
    return hits


def parse_dm(s):
    """Дата карточки сайта (ISO через дефис) или ленты Timepad (словами)."""
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s or "")
    if m:
        return int(m.group(3)), int(m.group(2)), int(m.group(1))
    return day_month(s)


def match_timepad(row, tp):
    dm = parse_dm(row["date"])
    tp_dm = parse_dm(tp.get("date", ""))
    if not dm or not tp_dm or (dm[1], dm[0]) != (tp_dm[1], tp_dm[0]):
        return False
    core = event_core(row["title"])
    other = event_core(tp.get("title", ""))
    return bool(core) and bool(other) and (core in other or other in core)


def known_timepad_ids():
    """Timepad-трансляции, уже покрытые прототипом или публикацией «Элементов»."""
    ids = {tid: "Элементы " + eid for tid, eid in PUBLISHED.items()}
    for path in glob.glob(os.path.join(PROTOS, "*", "prototype.json")):
        d = jload(path, {})
        pid = os.path.basename(os.path.dirname(path))
        for url in [str(d.get("url") or "")] + [str(x) for x in (d.get("sources") or [])]:
            m = re.search(r"/event/(\d+)/?", url)
            if m:
                ids[m.group(1)] = pid
    return ids


def classify(row, known):
    low = clean(row["title"] + " " + row["kind"]).lower()
    if known:
        return "Уже обработано", ", ".join(known)
    if any(x in low for x in EXPLICIT_REJECT):
        return "Не нужно", "прямое правило отбора «ВСмысле»"
    if row["format"] in NO_FORMAT:
        return "Не нужно", "формат «%s» — не научно-популярная лекция" % row["format"]
    if "лекц" not in low:
        return "Не нужно", "не лекция"
    if any(x in low for x in EXPLICIT_ACCEPT):
        return "Нужно", "прямое решение пользователя 28.11.2026"
    if any(x in low for x in SCIENCE):
        return "Нужно", "естественнонаучная/медицинская тема"
    if any(x in low for x in HUMANITIES_DOUBT):
        return "Сомнительные", "гуманитарная/психологическая тема — нужна проверка по содержанию"
    return "Не нужно", "гуманитарно-развлекательная тема без научного содержания"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="2026-11-28")
    ap.add_argument("--fetch", action="store_true", help="перекачать афишу")
    a = ap.parse_args()
    folder = os.path.join(SITES, a.date)
    path = os.path.join(folder, "vsmysle-all.html")
    if a.fetch or not os.path.exists(path):
        import urllib.request
        os.makedirs(folder, exist_ok=True)
        req = urllib.request.Request(AFISHA, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=40) as resp:
            text = resp.read().decode("utf-8", errors="replace")
        io.open(path, "w", encoding="utf-8").write(text)
        print("Скачано:", path, len(text), "байт")

    rows = parse_afisha(path)
    tp = timepad_rows(a.date)
    known = known_events()
    used_tp = set()
    for row in rows:
        row["known"] = find_known(row, known)
        row["group"], row["reason"] = classify(row, row["known"])
        row["online"] = []
        for i, item in enumerate(tp):
            if i not in used_tp and match_timepad(row, item):
                row["online"].append(str(item.get("id")))
                used_tp.add(i)
    tp_known = known_timepad_ids()
    leftovers = []
    for i, item in enumerate(tp):
        if i in used_tp:
            continue
        tid = str(item.get("id"))
        if tid in tp_known:
            leftovers.append({"date": item.get("date", ""), "title": item.get("title", ""),
                              "id": tid, "url": item.get("url", ""),
                              "group": "Уже обработано", "reason": tp_known[tid]})
            continue
        low = clean(item.get("title", "")).lower()
        if "практикум" in low or "игра" in low:
            group, reason = "Не нужно", "практикум/игра"
        else:
            group, reason = "Сомнительные", "трансляция без очной карточки в афише"
        leftovers.append({"date": item.get("date", ""), "title": item.get("title", ""),
                          "id": str(item.get("id")), "url": item.get("url", ""),
                          "group": group, "reason": reason})

    out = {"date": a.date, "source": AFISHA, "cards": len(rows),
           "timepad_total": len(tp), "timepad_matched": len(used_tp),
           "items": rows, "unmatched_timepad": leftovers}
    os.makedirs(MON, exist_ok=True)
    json_path = os.path.join(MON, "vsmysle_full_%s.json" % a.date)
    md_path = os.path.join(MON, "vsmysle_full_%s.md" % a.date)
    with io.open(json_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")

    from collections import Counter
    counts = Counter(r["group"] for r in rows)
    lines = ["# Полная афиша «ВСмысле» — %s (на утверждение)" % a.date, "",
             "Снято с `%s`: %d карточек. Timepad-трансляций: %d, из них приклеено к очным: %d."
             % (AFISHA, len(rows), len(tp), len(used_tp)), "",
             "Группы: " + ", ".join("%s — %d" % (k, v) for k, v in sorted(counts.items())) + ".",
             "", "Статус «Уже обработано» означает опубликованное на «Элементах» или готовый прототип:",
             "новых решений по этим карточкам не требуется.", ""]
    for group in ("Нужно", "Сомнительные", "Не нужно", "Уже обработано"):
        lines += ["## " + group, "",
                  "| Дата | Название | Автор | Тип | Почему | Онлайн | Ссылка |",
                  "| --- | --- | --- | --- | --- | --- | --- |"]
        for r in rows:
            if r["group"] != group:
                continue
            lines.append("| %s %s | %s | %s | %s | %s | %s | [афиша](%s) |" % (
                r["date"], r["time"], r["title"].replace("|", "\\|"), r["host"],
                r["kind"], r["reason"], ", ".join(r["online"]), r["url"]))
        lines.append("")
    if leftovers:
        lines += ["## Трансляции без очной карточки", "",
                  "| Дата | Название | ID | Решение | Почему |",
                  "| --- | --- | --- | --- | --- |"]
        for r in leftovers:
            lines.append("| %s | %s | %s | %s | %s |" % (
                r["date"], r["title"].replace("|", "\\|"), r["id"], r["group"], r["reason"]))
        lines.append("")
    with io.open(md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print("Карточек:", len(rows), "|", dict(counts))
    print("Timepad: всего", len(tp), "приклеено", len(used_tp), "без очной карточки", len(leftovers))
    print("Файлы:", json_path, md_path, sep="\n  ")


if __name__ == "__main__":
    main()
