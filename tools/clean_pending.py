# -*- coding: utf-8 -*-
r"""Очистка data/monitor/pending.json от событий двух категорий.

Категории (правило 11.12.2026, настройка пользователя):
  1) уже стоят на сайте / уже есть прототип / уже решены в реестре —
     проверка тем же механизмом, что и перед показом кандидата
     (``check_known_lecture.find_in_known``: data/events.json,
     data/prototypes/*, data/sweep/known_events.json);
  2) прошедшие события — дата раньше сегодняшней (только при уверенном
     разборе даты).

Запуск:
    python -X utf8 tools\clean_pending.py            # применить
    python -X utf8 tools\clean_pending.py --dry-run  # только показать

Скрипт идемпотентный. Используется и вручную, и при обновлении сайта
(serve.py вызывает его на шаге обновления), чтобы pending.json не
разрастался старыми/уже обработанными записями.
"""
import argparse
import io
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PENDING = os.path.join(ROOT, "data", "monitor", "pending.json")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_known_lecture import find_in_known, load_known, parse_date as _parse_date  # noqa: E402

MONTHS = {
    "января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
    "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11,
    "декабря": 12,
}


def parse_date_value(value):
    """Дата (y,m,d) или None. Понимает форматы pending.json."""
    if value is None:
        return None
    s = str(value).strip()
    if not s:
        return None
    d = _parse_date(s)
    if d:
        return d
    # "25 декабря c 19:30..." / "Москва 30 января 2027 ..."
    m = re.search(r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(20\d{2})\b", s, re.I)
    if m:
        return int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))
    m = re.search(r"\b(\d{1,2})\s+(" + "|".join(MONTHS) + r")\b", s, re.I)
    if m:
        # год не указан — не угадываем (иначе можно ошибочно удалить будущее)
        return 0, MONTHS[m.group(2).lower()], int(m.group(1))
    # диапазон "16–17 января 2027" / "16-17 января 2027" — берём последний день
    m = re.search(r"\b\d{1,2}\s*[–-]\s*(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(20\d{2})\b", s, re.I)
    if m:
        return int(m.group(3)), MONTHS[m.group(2).lower()], int(m.group(1))
    return None


def is_past(item, today):
    d = parse_date_value(item.get("date") or "")
    if not d:
        return False, None
    y, m, day = d
    if y == 0:
        # Без года не угадываем (можно ошибочно удалить будущее/повторяющееся).
        return False, None
    try:
        dt = date(y, m, day)
    except ValueError:
        return False, None
    return dt < today, dt.isoformat()


def is_on_site(item, known):
    candidate = {
        "title": item.get("title") or "",
        "date": item.get("date") or "",
        "url": item.get("url") or "",
        "links": item.get("links") or [],
        "sources": item.get("links") or [],
    }
    # также пробуем ID из внешнего id / ссылок
    ext = item.get("external_id") or item.get("id") or item.get("source_id") or ""
    if ext and not candidate["url"]:
        candidate["url"] = str(ext)
    hits = find_in_known(candidate, known=known)
    # "Уже на сайте" = реально на сайте/в прототипе. Реестр считаем только
    # если статус означает, что событие опубликовано/добавлено (added,
    # on_elementy, duplicate/published). Реестр undecided/rejected/needed —
    # не "на сайте", такие записи из pending не удаляем по этой категории.
    filtered = []
    for h in hits:
        if h.startswith("сайт ") or h.startswith("прототип ") or h.startswith("Элементы "):
            filtered.append(h)
        elif h.startswith("реестр "):
            m = re.search(r"\(([^)]+)\)\s*\(", h)
            status = (m.group(1).strip().lower() if m else "")
            if status in ("added", "on_elementy", "duplicate", "published", "merged", "склеено"):
                filtered.append(h)
            # иначе (undecided/rejected/needed/не нужно/не решено/...) — не удаляем
        else:
            filtered.append(h)
    return filtered


def clean_pending(today=None, dry_run=False, path=PENDING):
    today = today or date.today()
    with io.open(path, encoding="utf-8-sig") as f:
        data = json.load(f)
    items = data.get("items", [])
    known = load_known()

    kept = []
    removed = []
    for item in items:
        past, past_date = is_past(item, today)
        hits = is_on_site(item, known)
        reasons = []
        if past:
            reasons.append("прошло (%s)" % past_date)
        if hits:
            reasons.append("уже на сайте: " + "; ".join(hits[:2]))
        if reasons:
            removed.append({
                "title": item.get("title") or "",
                "date": item.get("date") or "",
                "status": item.get("status") or "",
                "url": item.get("url") or "",
                "reasons": reasons,
            })
        else:
            kept.append(item)

    data["items"] = kept
    if not dry_run:
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")

    return {
        "total": len(items),
        "kept": len(kept),
        "removed": len(removed),
        "removed_items": removed,
        "dry_run": dry_run,
        "today": today.isoformat(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--path", default=PENDING)
    args = ap.parse_args()
    res = clean_pending(dry_run=args.dry_run, path=args.path)
    mode = "ПРОБНЫЙ ПРОГОН" if res["dry_run"] else "ОЧИСТКА"
    print("%s: всего %d, оставлено %d, удалено %d (сегодня %s)" % (
        mode, res["total"], res["kept"], res["removed"], res["today"]))
    for it in res["removed_items"]:
        reasons = " | ".join(it["reasons"])
        print("  - [%s] %s (%s) :: %s" % (it["status"], it["title"], it.get("date") or "без даты", reasons))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
