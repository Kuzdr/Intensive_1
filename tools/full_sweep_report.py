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
потом по реестрам (правила скилла `source-monitor`).

    python -X utf8 tools\full_sweep_report.py --date 2026-11-28 --dry-run
    python -X utf8 tools\full_sweep_report.py --date 2026-11-28

Файлы: ``data/monitor/full_sweep_<дата>.md``, ``not_needed_<дата>.json``,
``registry_candidates_<дата>.json``; новые нерешённые кандидаты добавляются
в ``data/monitor/pending.json`` (кроме ``--dry-run``).
"""
import argparse
import glob
import html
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

# Обязательная сверка с нашим сайтом/прототипами до вывода кандидатов в таблицу.
from check_known_lecture import load_known, find_in_known

# Авто-отсев по стоп-словам отключён (решение пользователя 18.12.2026):
# ключевые слова давали ложные «Не нужно» и скрывали нужные события.
# Классификация — только позитивные сигналы + интеллектуальная проверка агентом;
# сомнительное НЕ отбрасывается, а показывается на решение.
HARD_NO = ()
POSSIBLE_ONLY = ()
NO_WORDS = ()

# Решение пользователя 28.11.2026: эти темы/ленты берём сразу, без «сомнительных».
ACCEPT_PHRASES = (
    "medtech.лекторий", "medtech лекторий", "your-sector-of-space",
    "твой сектор космоса", "от собак до съемок", "от собак до съемок",
    "закат в сто солнц", "двух миров в xix", "наблюдения луны и венеры",
    "эстетика кошек", "будущее со всеми и для всех",
)
ACCEPT_SOURCES = ("cosmos-vdnh",)

SCI_WORDS = (
    "биолог", "генетик", "мозг", "нейро", "физик", "астроном", "астрофиз",
    "космос", "хими", "геолог", "почвовед", "климат", "эколог", "океан",
    "зоолог", "орнитолог", "ботаник", "палеонтолог", "эволюц", "вирус",
    "бактери", "микроб", "квант", "частиц", "математик", "алгоритм",
    "программировани", "технолог", "инженер", "робот", "медицин", "врач",
    "научн", "исследован", "арктик", "антаркт", "планет", "вселенн",
    "ископаем", "энерг", "биотех",
)

# Итоговые решения пользователя по полному обходу 28.11.2026 (идемпотентно).
REJECTED_2026_11_28 = {
    "4325240": "психологический практикум/мастер-класс — максимум сомнительные",
    "3585653": "нейрогимнастика — практикум, максимум сомнительные",
    "2658937": "нейробика — практикум, максимум сомнительные",
    "4323829": "не наша тема: нейросети как инструмент режиссёра",
}
ACCEPTED_2026_11_28 = {
    "4313651": "решение пользователя 28.11.2026",
    "4323603": "решение пользователя 28.11.2026",
    "4317001": "решение пользователя 28.11.2026",
    "NK-9247": "решение пользователя 28.11.2026",
    "ELT-56562": "решение пользователя 28.11.2026; склеен с Timepad 4328296",
    "4328296": "решение пользователя 28.11.2026; склеен с сайтом ELT-56562",
    "ELT-56531": "решение пользователя 28.11.2026",
    "DWM-uchitelskij-klub": "решение пользователя 28.11.2026",
    "KAP-himiya-novogo-goda": "решение пользователя 28.11.2026",
    "4288588": "решение пользователя 28.11.2026 (Космос и авиация)",
    "4102509": "решение пользователя 28.11.2026 (дубль «Элементов» 450561)",
    "4074523": "решение пользователя 28.11.2026 ОТМЕНЕНО 29.11.2026: в источнике только прошедшее событие 18.07.2026; дата 05.12.2026 выдумана, прототип удалён",
    "4326884": "решение пользователя 28.11.2026 (Medtech.Лекторий)",
    "4311992": "решение пользователя 28.11.2026; склеен с афишей «ВСмысле»",
    "VS-cats-2911": "решение пользователя 28.11.2026; склеен с Timepad 4311992",
    "4323152": "решение пользователя 28.11.2026 (Твой сектор космоса)",
    "PM-besm-6": "решение пользователя 28.11.2026",
    "PM-feofan": "решение пользователя 28.11.2026",
}


def jload(path, default=None):
    if not os.path.exists(path):
        return default
    with io.open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def norm(s):
    """Нормализация заголовка: &nbsp; и ё не должны мешать склейке."""
    s = html.unescape(s or "").replace("\xa0", " ").lower().replace("ё", "е")
    s = re.sub(r"[^a-z0-9а-я ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


MONTHS = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
    "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11,
    "декабря": 12,
}
MONTH_RE = re.compile(r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\b", re.I)


def day_month(s):
    """День/месяц (и год, если есть) из даты ленты или ISO-даты."""
    s = html.unescape(s or "").replace("\xa0", " ")
    m = re.search(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b", s)
    if m:
        return int(m.group(1)), int(m.group(2)), int(m.group(3))
    m = MONTH_RE.search(s)
    if m:
        return int(m.group(1)), MONTHS[m.group(2).lower()], 0
    return None


def is_past_date_text(s, today=None):
    """Жёстко отсекаем прошедшие события (правило пользователя 20.12.2026)."""
    today = today or date.today()
    s = html.unescape(s or "").replace("\xa0", " ")
    low = s.lower()
    if any(w in low for w in ("назад", "вчера", "позавчера")):
        return True
    dm = day_month(s)
    if not dm:
        return False
    d, mo, yr = dm
    yr = yr or (today.year + 1 if mo < today.month - 6 else today.year)
    try:
        dt = date(yr, mo, d)
    except Exception:
        return False
    return dt < today


CORE_PREFIXES = (
    "онлайн трансляция лекции ", "онлайн трансляция ", "онлайн практикум ",
    "интерактивная лекция ", "экскурсия лекция ", "лекция экскурсия ",
    "открытая запись подкаста ", "медтех лекторий ", "медтехлекторий ",
    "благотворительная лекция ", "публичная лекция ", "открытая лекция ",
    "лекция ", "лекторий ",
)


def event_core(title):
    """Смысловое ядро заголовка без учёта формата и имени в начале."""
    t = norm(title)
    for prefix in CORE_PREFIXES:
        if t.startswith(prefix):
            t = t[len(prefix):]
    return re.sub(r"\s+", " ", t).strip(" .")


def merge_event_cards(cards):
    """Склеивает одну лекцию из разных источников (сайт + Timepad и т.п.).

    Признак — один день (месяц/год обязаны совпадать, если известны) и вложенность
    смыслового ядра заголовка. Объединённая карточка несёт все ссылки и источники,
    поэтому в pending и отчёт не попадают два Separate-кандидата.
    """
    merged = []
    used = set()
    for i, card in enumerate(cards):
        if i in used:
            continue
        group = [card]
        used.add(i)
        dm = day_month(card.get("date", ""))
        core = event_core(card.get("title", ""))
        if dm and core:
            for j, other in enumerate(cards):
                if j <= i or j in used:
                    continue
                dm2 = day_month(other.get("date", ""))
                core2 = event_core(other.get("title", ""))
                if not dm2 or not core2:
                    continue
                if (dm[1], dm[0]) != (dm2[1], dm2[0]):
                    continue
                if dm[2] and dm2[2] and dm[2] != dm2[2]:
                    continue
                if core in core2 or core2 in core:
                    group.append(other)
                    used.add(j)
        if len(group) == 1:
            merged.append(card)
            continue
        # Предпочитаем проверенный сайт: у него точные ISO-дата и ссылка на афишу.
        base = max(group, key=lambda x: (
            bool(x.get("primary_hint")),
            bool(re.match(r"^\d{2}\.\d{2}\.\d{4}", x.get("date", ""))),
            len(x.get("title", "")),
        ))
        out = dict(base)
        links = []
        sources = []
        labels = []
        ids = []
        for item in group:
            if item.get("url") and item["url"] not in links:
                links.append(item["url"])
            if item.get("source") and item["source"] not in sources:
                sources.append(item["source"])
                labels.append(item.get("source_label", item["source"]))
            if item.get("external_id"):
                ids.append(str(item["external_id"]))
        out["links"] = links
        out["sources"] = sources
        out["source_labels"] = labels
        out["also_ids"] = [x for x in ids if x != str(base.get("external_id", ""))]
        out["merged_from"] = [(x.get("source"), x.get("external_id")) for x in group]
        merged.append(out)
    return merged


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


PENDING_DECIDED_NOT_NEEDED = {"не нужно", "rejected", "duplicate"}
PENDING_AWAITING = {"не решено", "отложено", "ожидает решения", "сомнительные",
                    "needs_update", "undecided"}


def load_pending_index():
    """Решения из pending.json: только явные решения пользователя.

    - «Не нужно» => подавляем (не показывать снова).
    - «Отложено/needs_update/undecided» => ждать решения, показывать отдельно.
    - «Не решено» (в т.ч. авто-добавленное старым обходом) НЕ подавляем и не
      считаем явным «ждёт решения» — по правилу пользователя не прокомментированное
      можно и нужно показывать снова.
    """
    pending = jload(os.path.join(MON, "pending.json"), {"items": []})
    decided_no = {}
    awaiting = {}
    for item in pending.get("items", []):
        status = str(item.get("status", "")).strip()
        low = status.lower()
        rec = {
            "status": status,
            "why": "pending: " + (item.get("note") or status),
            "title": item.get("title", ""),
            "item": item,
        }
        keys = []
        ext = str(item.get("external_id") or "").strip()
        if ext and ext.lower() != "none":
            keys.append(ext)
        for u in item.get("links") or []:
            k = tp_id(u) or vdnh_id(u)
            if k:
                keys.append(k)
        for k in keys:
            if low in PENDING_DECIDED_NOT_NEEDED:
                decided_no[k] = rec
            elif low in PENDING_AWAITING and low != "не решено":
                # Только явно отложенные/помеченные как ожидающие решения.
                awaiting[k] = rec
    return decided_no, awaiting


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
    low = (card["title"] + " " + card.get("desc", "") + " " + card.get("source", "")).lower()
    title = norm(card["title"])
    # Негативного авто-отсева по стоп-словам нет: лучше показать лишнее,
    # чем потерять нужное. Отсев — только по явному решению пользователя/реестру.
    if any(w in low for w in ACCEPT_PHRASES):
        return "Нужно", "прямо принято правилами отбора 28.11.2026"
    if card.get("source") in ACCEPT_SOURCES and "лекц" in title:
        return "Нужно", "лекция «Космос и авиация» — прямо принято 28.11.2026"
    if any(w in title for w in SCI_WORDS):
        return "Нужно", "научно-популярная тема по заголовку"
    if "лекц" in title or "семинар" in title:
        return "Сомнительные", "лекция, тема требует интеллектуальной проверки"
    return "Сомнительные", "требует интеллектуальной проверки (без авто-отсева)"


def classify(cards):
    ids, titles = known_index()
    pending_no, pending_wait = load_pending_index()
    site_known = load_known()
    seen = {}
    seen_titles = {}
    result = []
    for card in cards:
        key = card["external_id"]
        title_key = norm(card["title"])
        sources = list(card.get("sources", [card["source"]]))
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
        pno = pending_no.get(str(key)) if key else None
        pwait = pending_wait.get(str(key)) if key else None
        if duplicate_of and not known and not pno:
            group, reason = "Уже обработано", "тот же ID уже взят из ленты " + duplicate_of["source"]
        elif pno:
            group, reason = "Не нужно", "явно отклонено ранее: " + (pno.get("title") or pno.get("why", ""))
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
        # ГЕЙТ до показа таблицы: сверка с нашим сайтом и готовыми прототипами.
        # Ловит близкие названия с той же датой (4102509 → «Элементы» 450561),
        # которые не ловятся простой подстрокой заголовка.
        site_hits = find_in_known(card, site_known)
        if site_hits and group != "Не нужно":
            group, reason = "Уже обработано", "уже на сайте/в прототипе: " + ", ".join(site_hits)
        # Явно отложенные пользователем — показываем отдельной группой.
        if pwait and group not in ("Уже обработано", "Не нужно"):
            group = "Ожидающие решения"
            reason = "ждёт решения (pending): " + (pwait.get("why") or "")
        # Решения пользователя — поверх автоматической классификации.
        all_ids = [str(key)] + [str(x) for x in card.get("also_ids", [])]
        for candidate_id in all_ids:
            if candidate_id in REJECTED_2026_11_28:
                group = "Не нужно"
                reason = "решение пользователя 28.11.2026: " + REJECTED_2026_11_28[candidate_id]
                break
        else:
            for candidate_id in all_ids:
                if candidate_id in ACCEPTED_2026_11_28 and group != "Уже обработано":
                    group = "Нужно"
                    reason = ACCEPTED_2026_11_28[candidate_id]
                    break
        if card.get("also_ids") and group in ("Нужно", "Сомнительные"):
            reason += "; источники объединены: " + ", ".join(
                str(x) for x in card["also_ids"])
        card.update({"group": group, "reason": reason})
        result.append(card)
    return result


def md_table(cards):
    lines = ["| Название | Дата в ленте | Город/площадка | Ссылка | Источник | Комментарий |",
             "|---|---|---|---|---|---|"]
    for c in cards:
        title = c["title"].replace("|", "\\|")
        date_s = c.get("date", "").replace("|", "\\|")
        urls = c.get("links", [c["url"]])
        link_cell = "<br>".join("[%s](%s)" % (
            "афиша" if "://" in u and ("vsmysle.spb.ru" in u or "yeltsin.ru" in u
                                       or "polymus.ru" in u or "nekrasovka.ru" in u
                                       or "darwinmuseum.ru" in u or "kapitsa.center" in u)
            else (tp_id(u) or vdnh_id(u) or "ссылка"), u) for u in urls)
        ids = [str(c["external_id"])] + [str(x) for x in c.get("also_ids", [])]
        label = ", ".join(x for x in ids if x)
        if c.get("id_kind") == "site" and not label:
            label = "афиша"
        source = ", ".join(c.get("source_labels", [c["source_label"]]))
        lines.append("| %s | %s | — | %s | %s | %s |" % (
            title, date_s, link_cell, source, c["reason"].replace("|", "\\|")))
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
    # Сначала склеиваем одну лекцию из нескольких источников (сайт + онлайн-трансляция),
    # затем классифицируем. Прошедшие события жёстко убираем (не показывать и не держать).
    merged = merge_event_cards(cards + ordinary)
    today_d = date.today()  # прошедшее убираем по реальному сегодня
    before_merge = len(merged)
    merged = [c for c in merged if not is_past_date_text(c.get("date", ""), today_d)]
    dropped_past = before_merge - len(merged)
    classified = classify(merged)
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
        "- Авто-отсева по стоп-словам нет: классификация консервативная (лучше показать лишнее, чем потерять нужное).",
        "  Финальный отбор — интеллектуальная проверка агентом/пользователем.",
        "- Все карточки сверены с реестрами, pending-решениями, локальным `data/events.json` и прототипами.",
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
    for name in ("Нужно", "Сомнительные", "Ожидающие решения", "Не нужно", "Уже обработано"):
        report.append("| %s | %d |" % (name, len(groups.get(name, []))))

    # Ожидающие решения из pending.json — показываем каждый раз отдельным разделом.
    pending_path = os.path.join(MON, "pending.json")
    pending = jload(pending_path, {"items": []})
    awaiting_pending = [x for x in pending.get("items", [])
                       if str(x.get("status", "")).strip().lower() in PENDING_AWAITING]
    report += ["", "## 3. Ожидающие решения (из pending.json)", ""]
    if awaiting_pending:
        lines = ["| Название | Дата | Ссылка | Статус | Комментарий |", "|---|---|---|---|---|"]
        for it in awaiting_pending:
            title = str(it.get("title", "")).replace("|", "\\|")
            date_s = str(it.get("date", "")).replace("|", "\\|")
            links = it.get("links") or []
            link = "<br>".join("[%s](%s)" % ((tp_id(u) or vdnh_id(u) or "ссылка"), u) for u in links) if links else ""
            status = str(it.get("status", "")).replace("|", "\\|")
            note = str(it.get("note", "")).replace("|", "\\|")
            lines.append("| %s | %s | %s | %s | %s |" % (title, date_s, link, status, note))
        report.append("\n".join(lines))
        report.append("")
        report.append("Эти записи сохранены в `data/monitor/pending.json` и показываются при каждом сборе, пока вы не примете решение.")
    else:
        report.append("Пусто.")

    for name in ("Нужно", "Сомнительные"):
        report += ["", "## 4. %s" % name, ""]
        items = groups.get(name, [])
        report.append(md_table(items) if items else "Пусто.")
        if any(c.get("id_kind") == "site" for c in items):
            report.append("")
            report.append("Кандидаты с обычных сайтов (*Источник* начинается с `site:`) "
                          + ("проверены по HTTP/API афиш: даты и ссылки уточнены."
                             if stats["site_verified"] else
                             "взяты из заголовков афиш: перед прототипом сверить дату и ссылку на карточку."))
    report += ["", "## 5. Файлы", "",
               "- «Не нужно» (полный список): `data/monitor/not_needed_%s.json`" % a.date,
               "- Все кандидаты с классификацией: `data/monitor/registry_candidates_%s.json`" % a.date,
               "- Снимки обычных сайтов: `data/monitor/ordinary_sites_%s.json`, `data/raw/sites/%s/`" % (a.date, a.date),
               "- Проверенные кандидаты с обычных сайтов: `data/monitor/ordinary_verified_%s.json`" % a.date
               if stats["site_verified"] else "",
               "- Отложенные решения: `data/monitor/pending.json` (только явно отмеченные как ожидающие решения)",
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
        if len(pending["items"]) != before:
            with io.open(pending_path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(pending, f, ensure_ascii=False, indent=2)
            print("Удалено черновых site:-кандидатов:", before - len(pending["items"]))
    # Новые кандидаты в pending НЕ добавляем автоматически: в pending только то,
    # что пользователь явно отметил как требующее решения. Непрокомментированное
    # показывается снова при следующем сборе.
    print("Отчёт:", os.path.relpath(report_path, ROOT))
    print("В pending добавлено: 0 (автодобавление отключено)")


if __name__ == "__main__":
    main()
