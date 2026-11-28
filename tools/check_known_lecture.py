# -*- coding: utf-8 -*-
r"""Обязательная проверка кандидата ДО вывода его в таблицу/очередь.

Сверяет лекцию с **нашим сайтом** (локальный снимок «Элементов»
``data/events.json``, из которого ``build.py`` собирает ``site/``), с
готовыми прототипами ``data/prototypes/*/prototype.json`` и с операционным
реестром решений ``data/sweep/known_events.json``. Живой elementy.ru в этой
проверке не используется — см. `source-monitor` п. 2.

Признаки совпадения:

1. та же ссылка/числовой ID источника (в т.ч. Timepad) — самый надёжный;
2. та же дата (или день/месяц, если года нет в источнике) и близкое ядро
   названия — ловит даже «XIX–XX» против «XIX–XXI» у 4102509/450561.

    python -X utf8 tools\check_known_lecture.py --title "Развитие концепции двух миров в XIX–XX веках" --date 2026-12-17
    python -X utf8 tools\check_known_lecture.py --json data\monitor\registry_candidates_2026-11-28.json

Код возврата 1, если найдено хоть одно совпадение (можно использовать как
гейт перед показом таблицы).
"""
import argparse
import difflib
import glob
import html
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTS = os.path.join(ROOT, "data", "events.json")
PROTOS = os.path.join(ROOT, "data", "prototypes")
REG = os.path.join(ROOT, "data", "sweep", "known_events.json")

MONTHS = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
    "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11,
    "декабря": 12,
}
MONTH_RE = re.compile(r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\b", re.I)
PREFIXES = (
    "онлайн трансляция лекции ", "онлайн трансляция ", "онлайн лекция ",
    "открытая запись подкаста ", "благотворительная лекция ",
    "публичная лекция ", "открытая лекция ", "интерактивная лекция ",
    "лекция экскурсия ", "экскурсия лекция ", "медтех лекторий ",
    "медтехлекторий ", "лекция ", "лекторий ",
)


def jload(path, default):
    with io.open(path, encoding="utf-8-sig") as f:
        return json.load(f) or default


def norm_title(s):
    """«&nbsp;», «ё», пунктуация и регистр не мешают сверке."""
    s = html.unescape(s or "").replace("\xa0", " ").lower().replace("ё", "е")
    s = re.sub(r"[^a-z0-9а-я ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def title_core(s):
    """Смысловое ядро: название в кавычках или заголовок без «Лекция …»."""
    t = norm_title(s)
    quoted = re.findall(r"«\s*([^»]{6,})\s*»", str(s or ""))
    if quoted:
        return max((norm_title(q) for q in quoted), key=len) or t
    for prefix in PREFIXES:
        if t.startswith(prefix):
            t = t[len(prefix):]
            break
    return t.strip(" .")


def parse_date(s):
    """Возвращает (год, месяц, день); год 0, если в источнике его нет."""
    s = html.unescape(str(s or "")).replace("\xa0", " ")
    m = re.search(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", s)
    if m:
        return int(m.group(1)), int(m.group(2)), int(m.group(3))
    m = re.search(r"\b(\d{1,2})\.(\d{1,2})\.(20\d{2})\b", s)
    if m:
        return int(m.group(3)), int(m.group(2)), int(m.group(1))
    m = MONTH_RE.search(s)
    if m:
        return 0, MONTHS[m.group(2).lower()], int(m.group(1))
    m = re.match(r"\s*(\d{1,2})\.(\d{1,2})\b", s)
    if m:
        return 0, int(m.group(2)), int(m.group(1))
    return None


def urls(candidate):
    out = []
    for key in ("url", "link", "sources", "links", "also_ids"):
        v = candidate.get(key) if isinstance(candidate, dict) else None
        if isinstance(v, (str, int)):
            out.append(str(v))
        elif isinstance(v, (list, tuple)):
            out += [str(x) for x in v]
    return out


def ids(candidate):
    """Числовые ID источников (Timepad/ВДНХ/«Элементы»/ID прототипа)."""
    found = set()
    for url in urls(candidate):
        found.update(re.findall(r"/events?/(\d+)", url))
        found.update(re.findall(r"-(\d{6,})(?:[-./]|$)", url))
    return found


def norm_url(value):
    """Ссылка без схемы/«www»/концевого слеша — slug Medio Modo и т.п."""
    u = html.unescape(str(value or "")).replace("\xa0", " ").replace("\ufeff", "").strip()
    return re.sub(r"^https?://(www\.)?", "", u, flags=re.I).rstrip("/").lower()


def url_keys(candidate):
    return set(filter(None, (norm_url(u) for u in urls(candidate))))


def load_known():
    """Сайт, готовые прототипы и операционный реестр решений."""
    known = []
    for ev in jload(EVENTS, []):
        known.append({
            "kind": "сайт",
            "id": "Элементы " + str(ev.get("id", "")),
            "date": ev.get("date_iso") or ev.get("date_dot") or "",
            "title": str(ev.get("title") or ""),
            "url": str(ev.get("url") or ""),
            "sources": (ev.get("reg_links") or []) if isinstance(ev.get("reg_links"), list) else [],
        })
    for path in sorted(glob.glob(os.path.join(PROTOS, "*", "prototype.json"))):
        d = jload(path, {})
        pid = os.path.basename(os.path.dirname(path))
        known.append({
            "kind": "прототип",
            "id": "прототип " + pid,
            "date": str(d.get("date_iso") or ""),
            "title": str(d.get("title") or ""),
            "url": str(d.get("url") or ""),
            "sources": d.get("sources") or [],
        })
    # Реестр решений: ссылка может совпадать даже при отличающемся заголовке
    # (Medio Modo «Новый год! С Сурдиным…» против «Новый год с Сурдиным…»).
    reg = jload(REG, {})

    def walk(node):
        if isinstance(node, dict):
            if node.get("url") and (node.get("title") or node.get("date")):
                known.append({
                    "kind": "реестр",
                    "id": "реестр %s (%s)" % (node.get("key", "?"),
                                              node.get("status", "?")),
                    "date": str(node.get("date") or ""),
                    "title": str(node.get("title") or ""),
                    "url": str(node.get("url") or ""),
                    "sources": [],
                })
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(reg)
    return known


def dates_close(a, b):
    """Один и тот же день; если год известен с двух сторон — он обязан совпасть."""
    if not a or not b:
        return False
    if a[0] and b[0] and a[0] != b[0]:
        return False
    return (a[1], a[2]) == (b[1], b[2])


def titles_close(a, b):
    a, b = title_core(a), title_core(b)
    if not a or not b:
        return False
    if a == b:
        return True
    short, long = sorted((a, b), key=len)
    if len(short) >= 12 and short in long:
        return True
    return (len(a) >= 12 and len(b) >= 12
            and difflib.SequenceMatcher(None, a, b).ratio() >= 0.84)


def find_in_known(candidate, known=None):
    """Список пояснений, почему кандидат уже обработан. Пусто — новое событие."""
    known = known if known is not None else load_known()
    hits = []
    cids = ids(candidate)
    curl = url_keys(candidate)
    cdate = parse_date(candidate.get("date") if isinstance(candidate, dict) else "")
    for entry in known:
        eids = ids(entry)
        if cids & eids:
            hits.append(entry["id"] + " (тот же ID)")
            continue
        if curl & url_keys(entry):
            hits.append(entry["id"] + " (та же ссылка)")
            continue
        if cdate and titles_close(candidate.get("title", ""), entry["title"]):
            edate = parse_date(entry["date"])
            if dates_close(cdate, edate):
                suffix = "" if cdate[0] and edate and edate[0] else " [день/месяц без года]"
                hits.append(entry["id"] + " (дата+название" + suffix + ")")
    return hits


def rows_from_json(path):
    data = jload(path, [])
    if isinstance(data, dict):
        data = next((data[k] for k in ("items", "cards", "events", "candidates")
                     if isinstance(data.get(k), list)), [])
    return [r for r in data if isinstance(r, dict)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--title", default="")
    ap.add_argument("--date", default="")
    ap.add_argument("--url", default="")
    ap.add_argument("--json", help="файл со списком кандидатов")
    args = ap.parse_args(argv)
    candidates = rows_from_json(args.json) if args.json else [
        {"title": args.title, "date": args.date, "url": args.url}]
    known = load_known()
    duplicates = 0
    for row in candidates:
        hits = find_in_known(row, known)
        label = str(row.get("title") or "")[:78]
        if hits:
            duplicates += 1
            print("УЖЕ ЕСТЬ: %s\n  %s" % (label, "; ".join(hits)))
        else:
            print("НОВОЕ:    " + label)
    print("ИТОГО: %d кандидатов, уже обработано %d" % (len(candidates), duplicates))
    return 1 if duplicates else 0


if __name__ == "__main__":
    sys.exit(main())
