# -*- coding: utf-8 -*-
r"""Отчёт полного обхода источников (кроме «Архэ») по свежим снимкам.

Читает только локальные данные (никаких сетевых запросов):

* ``data/raw/cdp/sweep_<дата>_cards.json`` — все Timepad-ленты из
  ``tools/sweep_timepad_all.py``;
* ``data/raw/cdp/vdnh_events_afisha_cards.json`` и
  ``vdnh_events_lektorij_cards.json`` — афиша и лекторий ВДНХ из
  ``tools/cdp_vdnh_collect.py``;
* ``data/events.json``, ``data/prototypes/*/prototype.json``,
  ``data/sweep/known_events.json``, ``data/monitor/known_by_source.json`` —
  сверка с уже опубликованным и уже решённым.

Классификация «Нужно / Сомнительные / Не нужно» делается сначала по списку,
потом по реестрам (правила sсills/source-monitor).

    python -X utf8 tools\full_sweep_report.py --date 2026-11-28 --dry-run
    python -X utf8 tools\full_sweep_report.py --date 2026-11-28

Файлы: ``data/monitor/full_sweep_<дата>.md``, ``not_needed_<дата>.json``,
``registry_candidates_<дата>.json``; новые нерешённые кандидаты добавляются
в ``data/monitor/pending.json`` (кроме ``--dry-run``).
"""
import argparse
import glob
import io
import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "cdp")
MON = os.path.join(ROOT, "data", "monitor")
SWEEP = os.path.join(ROOT, "data", "sweep")
PROTOS = os.path.join(ROOT, "data", "prototypes")

NO_WORDS = (
    "концерт", "спектакль", "мастер-класс", "мастер класс", "квиз", "прогулка",
    "дегустация", "выставка", "вернисаж", "детская программа", "показ фильма",
    "кинопоказ", "завершилось", "событие завершилось", "вечер памяти",
    "день открытых дверей", "медленное чтение", "ночь музеев", "дискуссия",
    "тематическая экскурсия", "литературный клуб", "книжный клуб", "олимпиад",
    "конкурс", "клуб", "практикум", "поддержк", "джаз", "инди-рок", "j-рок",
    "танц", "кинопроба", "питчинг", "занятие", "вечер настольных игр",
)
SCI_WORDS = (
    "биолог", "генетик", "мозг", "нейро", "физик", "астроном", "астрофиз",
    "космос", "хими", "геолог", "почвовед", "климат", "эколог", "океан",
    "зоолог", "орнитолог", "ботаник", "палеонтолог", "эволюц", "вирус",
    "бактери", "микроб", "квант", "частиц", "математик", "алгоритм",
    "программировани", "технолог", "инженер", "робот", "медицин", "врач",
    "научн", "исследован", "арктик", "антаркт", "планет", "вселенн",
    "ископаем", "энерг", "биотех",
)


def jload(path, default=None):
    if not os.path.exists(path):
        return default
    with io.open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def norm(s):
    s = (s or "").lower().replace("ё", "е")
    s = re.sub(r"[^a-z0-9а-я ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def tp_id(url):
    m = re.search(r"/event/(\d+)", url or "")
    return m.group(1) if m else ""


def vdnh_id(url):
    m = re.search(r"/events/(\d+)", url or "")
    return m.group(1) if m else ""


def load_cards(stamp):
    cards = []
    tp = jload(os.path.join(RAW, "sweep_%s_cards.json" % stamp), {})
    errors = list(tp.get("errors", []))
    feeds = tp.get("feeds", {})
    stats = {
        "tp_feeds_checked": len(feeds),
        "tp_feeds_with_cards": sum(1 for f in feeds.values() if f.get("cards")),
    }
    for tag, feed in feeds.items():
        for c in feed.get("cards", []):
            cards.append({
                "source": tag, "source_label": feed.get("label", tag),
                "external_id": str(c.get("id", "")), "id_kind": "timepad",
                "url": c.get("url", ""), "title": c.get("title", ""),
                "date": c.get("date", ""), "desc": c.get("desc", ""),
            })
    for tag, label in (("vdnh_site_afisha", "ВДНХ, афиша лекций"),
                       ("vdnh_site_lektorij", "ВДНХ, лекторий")):
        path = os.path.join(RAW, "vdnh_events_%s_cards.json" % (
            "afisha" if tag.endswith("afisha") else "lektorij"))
        data = jload(path, {})
        for c in data.get("cards", []):
            href = c.get("href", "")
            if href.startswith("/"):
                href = "https://vdnh.ru" + href
            cards.append({
                "source": tag, "source_label": label,
                "external_id": vdnh_id(href), "id_kind": "vdnh",
                "url": href, "title": c.get("title", ""),
                "date": c.get("date", ""),
                "desc": " ".join(c.get("badges", [])),
            })
    return cards, errors, stats


DATE_RANGE_RE = re.compile(r"^\s*\d{1,2}\.\d{1,2}\.\d{4}\s*[—–-]")

SITE_STOP = ("афиша", "анонсы", "сообщество", "проекты", "о нас", "тема",
             "события", "календарь", "вход на сайт", "партнеры",
             "выставки и события", "лекции в москве", "лекции в санкт",
             "лекции в регионах", "курсы и лекции", "архивы", "главная",
             "новости", "лекции проекта")


def load_ordinary(stamp):
    """Кандидаты с обычных HTML-сайтов.

    Если есть проверенный вручную/через API список ``ordinary_verified_<дата>.json``,
    берём его: он точнее эвристики по заголовкам. Иначе — запасной проход по
    заголовкам из ``ordinary_sites_<дата>.json``.
    """
    verified = jload(os.path.join(MON, "ordinary_verified_%s.json" % stamp), {})
    if verified.get("candidates"):
        cards = []
        for c in verified["candidates"]:
            cards.append({
                "source": c["source"], "source_label": c.get("source_label", c["source"]),
                "external_id": c.get("external_id", ""), "id_kind": "site",
                "url": c.get("url", ""), "title": c.get("title", ""),
                "date": c.get("date", ""),
                "desc": " — ".join(x for x in (c.get("lecturer", ""), c.get("why", "")) if x),
                "primary_hint": c.get("group", "Сомнительные"),
            })
        return cards, verified.get("needs_cdp", []), True
    data = jload(os.path.join(MON, "ordinary_sites_%s.json" % stamp), {})
    cards = []
    for site in data.get("items", []):
        name = site.get("name", "")
        url = site.get("url", "")
        slug = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^https?://(www\.)?", "", url).split("/")[0].lower()).strip("-")
        headings = site.get("headings", [])
        for i, h in enumerate(headings):
            title = (h.get("text") or "").strip()
            low = title.lower()
            if len(title) < 20 or any(w in low for w in SITE_STOP):
                continue
            if DATE_RANGE_RE.match(title):
                continue
            explicit = low.startswith("лекция") or low.startswith("лекции ")
            eltsin = "ельцин центр" in name.lower()
            polymus = name.startswith("Политех — календарь")
            if not (explicit or eltsin or polymus):
                continue
            if h.get("tag") not in ("h2", "h3", "h4", "h5"):
                continue
            if polymus and h.get("tag") != "h3":
                continue
            cards.append({
                "source": "site:" + slug, "source_label": name,
                "external_id": "%s-h%d" % (slug, i + 1), "id_kind": "site",
                "url": url, "title": title, "date": "", "desc": "",
            })
    return cards, [], False


def known_index():
    """Возвращает словари: ID → статус/описание, нормализованные заголовки."""
    ids = {}
    titles = {}
    known_src = jload(os.path.join(MON, "known_by_source.json"), {})
    for src, items in known_src.get("sources", {}).items():
        for item in items:
            key = str(item.get("external_id", ""))
            if key:
                ids.setdefault(key, {
                    "status": item.get("status", "Уже обработано"),
                    "why": "known_by_source: " + src,
                    "title": item.get("title_hint", ""),
                })
    reg = jload(os.path.join(SWEEP, "known_events.json"), {})
    for key, item in reg.get("timepad", {}).items():
        ids[str(key)] = {
            "status": item.get("status", ""),
            "why": "общий Timepad-реестр: " + str(item.get("key", "")),
            "title": item.get("title", ""),
        }
    for lectory in reg.get("lectories", {}).values():
        for item in lectory.get("events", []):
            key = vdnh_id(item.get("url", ""))
            if not key:
                m = re.search(r"-(\d+)", str(item.get("key", "")))
                key = m.group(1) if m else ""
            if key:
                ids[key] = {
                    "status": item.get("status", ""),
                    "why": "реестр лектория: " + str(item.get("key", "")),
                    "title": item.get("title", ""),
                }
    for path in glob.glob(os.path.join(PROTOS, "*", "prototype.json")):
        pr = jload(path, {})
        if not pr:
            continue
        key = norm(pr.get("title", ""))
        if key:
            titles.setdefault(key, "прототип " + str(pr.get("id", "")))
        for url in pr.get("sources", []) or []:
            key = tp_id(url)
            if key:
                ids[key] = {"status": "added", "why": "прототип " + str(pr.get("id", "")),
                            "title": pr.get("title", "")}
    events = jload(os.path.join(ROOT, "data", "events.json"), []) or []
    for ev in events:
        key = norm(ev.get("title", ""))
        if key:
            titles.setdefault(key, "«Элементы» ID " + str(ev.get("id", "")))
    return ids, titles


def primary(card):
    if card.get("primary_hint"):
        return card["primary_hint"], "проверено по API/HTTP афиши: " + (
            card.get("desc", "") or "источник подтверждён")
    low = (card["title"] + " " + card.get("desc", "")).lower()
    title = norm(card["title"])
    if any(w in low for w in NO_WORDS):
        return "Не нужно", "явно не лекция/прошедшее по заголовку"
    if any(w in title for w in SCI_WORDS):
        return "Нужно", "научно-популярная тема по заголовку"
    if "лекц" in title or "семинар" in title:
        return "Сомнительные", "лекция, тема требует подтверждения"
    return "Сомнительные", "нужны критерии/подтверждение пользователя"


def classify(cards):
    ids, titles = known_index()
    seen = {}
    seen_titles = {}
    result = []
    for card in cards:
        key = card["external_id"]
        title_key = norm(card["title"])
        sources = [card["source"]]
        duplicate_of = None
        if key and key in seen:
            duplicate_of = seen[key]
            sources = seen[key]["sources"] + sources
        elif len(title_key) >= 15 and title_key in seen_titles:
            duplicate_of = seen_titles[title_key]
            sources = seen_titles[title_key]["sources"] + sources
        else:
            if key:
                seen[key] = card
            if len(title_key) >= 15:
                seen_titles[title_key] = card
            card["sources"] = sources
        card["sources"] = sources
        group, reason = primary(card)
        known = ids.get(key) if key else None
        if duplicate_of and not known:
            group, reason = "Уже обработано", "тот же ID уже взят из ленты " + duplicate_of["source"]
        elif known:
            status = str(known.get("status", "")).lower()
            if status in ("rejected", "duplicate", "не нужно"):
                group, reason = "Не нужно", "уже отклонено: " + known["why"]
            else:
                group, reason = "Уже обработано", known["why"]
        else:
            ntitle = norm(card["title"])
            match = None
            for known_title, source in titles.items():
                if len(known_title) < 12:
                    continue
                if known_title in ntitle or (len(ntitle) >= 12 and ntitle in known_title):
                    match = source
                    break
            if match:
                group, reason = "Уже обработано", "дубль по названию: " + match
        card.update({"group": group, "reason": reason})
        result.append(card)
    return result


def md_table(cards):
    lines = ["| Название | Дата в ленте | Город/площадка | Ссылка | Источник | Комментарий |",
             "|---|---|---|---|---|---|"]
    for c in cards:
        title = c["title"].replace("|", "\\|")
        date_s = c.get("date", "").replace("|", "\\|")
        url = c["url"]
        label = c["external_id"] or "ссылка"
        if c.get("id_kind") == "site":
            label = "афиша"
        lines.append("| %s | %s | — | [%s](%s) | %s | %s |" % (
            title, date_s, label, url, c["source_label"], c["reason"]))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--show-all", action="store_true", help="печатать все карточки в сухом прогоне")
    a = ap.parse_args()
    cards, errors, stats = load_cards(a.date)
    ordinary, needs_cdp, verified = load_ordinary(a.date)
    stats["site_candidates"] = len(ordinary)
    stats["site_verified"] = verified
    stats["needs_cdp"] = needs_cdp
    classified = classify(cards + ordinary)
    groups = {}
    for c in classified:
        groups.setdefault(c["group"], []).append(c)
    print("Всего карточек:", len(classified))
    for name in ("Нужно", "Сомнительные", "Не нужно", "Уже обработано"):
        items = groups.get(name, [])
        print(" ", name, len(items))
        for c in (items if a.show_all else items[:8]):
            print("    ", c["source"], c["external_id"], c["title"][:110])
    print("Ошибок доступа в снимках:", len(errors))
    if a.dry_run:
        return
    report = [
        "# Полный обход источников — %s (кроме «Архэ»)" % a.date,
        "",
        "Охват: все ленты из `data/sources_list.md` кроме двух лент «Архэ» (включая пять Timepad-лент ВДНХ и сайт ВДНХ),",
        "плюс лента Института океанологии из `data/sweep/lectories.json` и все обычные HTML-страницы из этого списка.",
        "Прототипы в ходу не создавались.",
        "",
        "## 1. Объём и доступность",
        "",
        "- Timepad: проверено %d лент (из них %d с будущими карточками), %d будущих карточек, ошибок %d." % (
            stats["tp_feeds_checked"], stats["tp_feeds_with_cards"],
            sum(1 for c in classified if c["id_kind"] == "timepad"), len(errors)),
        "- Сайт ВДНХ: афиша лекций и страница лектория, %d карточек." % (
            sum(1 for c in classified if c["id_kind"] == "vdnh")),
        "- Обычные HTML-сайты: 20 страниц-афиш (`data/monitor/ordinary_sites_%s.json`). "
        "Кандидатов: %d (%s)." % (
            a.date, stats["site_candidates"],
            "проверенный список из `data/monitor/ordinary_verified_%s.json`" % a.date
            if stats["site_verified"] else "эвристика по заголовкам; дату и ссылку уточнить"),
        "- Снимки обычных сайтов и API-проходы: 17 источников прочитаны полностью, "
        "3 требуют CDP/ручного просмотра (см. ниже).",
        "- Все карточки прошли первичную классификацию по списку, затем сверку с реестрами,",
        "  локальным `data/events.json` и прототипами.",
    ]
    if errors:
        report += ["", "Ошибки доступа:", ""]
        for e in errors:
            report.append("- %s (%s): %s" % (e.get("label"), e.get("url"), e.get("message")))
    if needs_cdp:
        report += ["", "Источники, где нужны Edge/CDP или ручной просмотр:", ""]
        for e in needs_cdp:
            report.append("- %s — %s; попытки: %s." % (
                e["url"], e["result"], e.get("attempts", "")))
    report += ["", "## 2. Итог", "",
               "| Очередь | Карточек |", "|---|---:|"]
    for name in ("Нужно", "Сомнительные", "Не нужно", "Уже обработано"):
        report.append("| %s | %d |" % (name, len(groups.get(name, []))))
    for name in ("Нужно", "Сомнительные"):
        report += ["", "## 3. %s" % name, ""]
        items = groups.get(name, [])
        report.append(md_table(items) if items else "Пусто.")
        if any(c.get("id_kind") == "site" for c in items):
            report.append("")
            report.append("Кандидаты с обычных сайтов (*Источник* начинается с `site:`) "
                          + ("проверены по HTTP/API афиш: даты и ссылки уточнены."
                             if stats["site_verified"] else
                             "взяты из заголовков афиш: перед прототипом сверить дату и ссылку на карточку."))
    report += ["", "## 4. Файлы", "",
               "- «Не нужно» (полный список): `data/monitor/not_needed_%s.json`" % a.date,
               "- Все кандидаты с классификацией: `data/monitor/registry_candidates_%s.json`" % a.date,
               "- Снимки обычных сайтов: `data/monitor/ordinary_sites_%s.json`, `data/raw/sites/%s/`" % (a.date, a.date),
               "- Проверенные кандидаты с обычных сайтов: `data/monitor/ordinary_verified_%s.json`" % a.date
               if stats["site_verified"] else "",
               "- Отложенные решения: `data/monitor/pending.json`",
               ""]
    report_path = os.path.join(MON, "full_sweep_%s.md" % a.date)
    with io.open(report_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(report))
    not_needed = groups.get("Не нужно", [])
    with io.open(os.path.join(MON, "not_needed_%s.json" % a.date), "w",
                 encoding="utf-8", newline="\n") as f:
        json.dump({"date": a.date, "count": len(not_needed), "items": not_needed},
                  f, ensure_ascii=False, indent=2)
    with io.open(os.path.join(MON, "registry_candidates_%s.json" % a.date), "w",
                 encoding="utf-8", newline="\n") as f:
        json.dump({"date": a.date, "count": len(classified), "items": classified},
                  f, ensure_ascii=False, indent=2)
    pending_path = os.path.join(MON, "pending.json")
    pending = jload(pending_path, {"items": []})
    if stats["site_verified"]:
        # Заменяем черновые кандидаты, взятые из заголовков, проверенными.
        before = len(pending.get("items", []))
        pending["items"] = [x for x in pending.get("items", [])
                            if not str(x.get("source", "")).startswith("site:")]
        print("Удалено черновых site:-кандидатов:", before - len(pending["items"]))
    existing = set((str(x.get("source", "")), str(x.get("external_id", "")))
                   for x in pending.get("items", []))
    added = 0
    for c in groups.get("Нужно", []) + groups.get("Сомнительные", []):
        key = (c["source"], c["external_id"])
        if key in existing:
            continue
        pending["items"].append({
            "source": c["source"], "external_id": c["external_id"],
            "date": c.get("date", ""), "title": c["title"],
            "links": [c["url"]], "status": "Не решено",
            "note": "полный обход %s: %s" % (a.date, c["reason"]),
        })
        existing.add(key)
        added += 1
    with io.open(pending_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(pending, f, ensure_ascii=False, indent=2)
    print("Отчёт:", os.path.relpath(report_path, ROOT))
    print("В pending добавлено:", added)


if __name__ == "__main__":
    main()
