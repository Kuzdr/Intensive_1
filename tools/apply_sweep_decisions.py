# -*- coding: utf-8 -*-
r"""Применение решений пользователя 28.11.2026 к очередям и реестру.

Один идемпотентный проход:

* ``data/monitor/pending.json`` — статусы принятых/отвергнутых/склеенных
  кандидатов;
* ``data/sweep/known_events.json`` — те же решения в операционном реестре,
  чтобы следующий обход не поднял их заново.

Источник решений — константы ``ACCEPTED_2026_11_28`` / ``REJECTED_2026_11_28``
из ``tools/full_sweep_report.py`` (не дублируем их здесь).

    python -X utf8 tools\apply_sweep_decisions.py --dry-run
    python -X utf8 tools\apply_sweep_decisions.py
"""
import argparse
import glob
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from full_sweep_report import ACCEPTED_2026_11_28, REJECTED_2026_11_28

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MON = os.path.join(ROOT, "data", "monitor")
SWEEP = os.path.join(ROOT, "data", "sweep")
PENDING = os.path.join(MON, "pending.json")
KNOWN = os.path.join(SWEEP, "known_events.json")
PROTOS = os.path.join(ROOT, "data", "prototypes")

# Второстепенный ID -> (каноническая запись, пояснение).
MERGED_ALIASES = {
    "4328296": ("ELT-56562", "сайт Ельцин-центра и Timepad — одно событие"),
    "4311992": ("VS-cats-2911", "очная лекция и онлайн-трансляция — одно событие"),
    "4329028": ("VS-261212-antropologiya",
                "онлайн-трансляция уже есть в прототипе очной лекции"),
    "4313389": ("VS-261213-vodovozov-lovushki-mozga",
                "онлайн-трансляция уже есть в прототипе очной лекции"),
}
# Онлайн-трансляции «ВСмысле», уже опубликованные на «Элементах».
PUBLISHED = {
    "4175325": "450544",  # Состав Вселенной: основные ингредиенты
    "4174911": "450539",  # Сердце человека: вечный двигатель или нежный мотор?
    "4175660": "450543",  # Горизонты Вселенной и скорость ее расширения
    "4313651": "451003",  # Современные вызовы и системы космической отрасли (СПбПУ)
    "4102509": "450561",  # Развитие концепции двух миров в XIX–XXI веках (Институт философии)
}
# Куда класть сайтовые ID в реестре лекториев.
SITE_LECTORY = {
    "NK-9247": "nekrasovka",
    "ELT-56562": "yeltsin-ekb",
    "ELT-56531": "yeltsin-ekb",
    "DWM-uchitelskij-klub": "darwin",
    "KAP-himiya-novogo-goda": "kapitsa",
    "PM-besm-6": "polymus",
    "PM-feofan": "polymus",
    "VS-cats-2911": "vsmysle",
}
TP_LECTORY = {
    "4325240": "zil", "3585653": "yeltsin-ekb", "2658937": "yeltsin-ekb",
    "4323829": "yeltsin-ekb", "4313651": "spbstuni", "4323603": "spbstuni",
    "4317001": "yadro-engineer", "4288588": "vdnh",
    "4102509": "institut-filosofii", "4074523": "astrocamp",
    "4326884": "medtech", "4323152": "your-sector-of-space",
    "4328296": "yeltsin-ekb", "4311992": "vsmysle",
    "4329028": "vsmysle", "4313389": "vsmysle",
    "4175325": "vsmysle", "4174911": "vsmysle", "4175660": "vsmysle",
}


def jload(path, default):
    with io.open(path, encoding="utf-8-sig") as f:
        return json.load(f) or default


def jsave(path, data):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def load_prototypes():
    """ID прототипа и все его ссылки — чтобы связать кандидата с прототипом."""
    rows = []
    for path in sorted(glob.glob(os.path.join(PROTOS, "*", "prototype.json"))):
        d = jload(path, {})
        rows.append((os.path.basename(os.path.dirname(path)), d))
    return rows


def proto_for(ids, links, protos):
    """Найти прототип по его ID или по одной из ссылок события."""
    found = []
    for pid, data in protos:
        sources = [str(x) for x in (data.get("sources") or [])]
        sources.append(str(data.get("url") or ""))
        if pid in ids or any(link and link in sources for link in links):
            found.append(pid)
    return found[0] if found else ""


def note_add(item, text):
    old = str(item.get("note") or "").strip()
    if text in old:
        return
    item["note"] = (old + "; " if old else "") + text


def proto_link(pid, links):
    for link in links:
        m = re.search(r"/event/(\d+)/?", link)
        if m:
            return "https://" + link.split("/")[2] + "/event/" + m.group(1) + "/"
    return ""


def apply_pending(protos, dry):
    data = jload(PENDING, {"items": []})
    items = data.get("items", [])
    index = {}
    for item in items:
        for key in [str(item.get("external_id") or "")] + [
                str(x) for x in (item.get("also_ids") or [])]:
            if key:
                index.setdefault(key, item)
    changed = []

    for alias, (canonical, why) in MERGED_ALIASES.items():
        item = index.get(alias)
        if not item:
            continue
        item["status"] = "Склеено"
        note_add(item, "склеено с %s: %s" % (canonical, why))
        changed.append((alias, item["status"]))

    for tid, elt_id in PUBLISHED.items():
        item = index.get(tid)
        if not item:
            continue
        item["status"] = "Дубль «Элементов»"
        note_add(item, "уже опубликовано на «Элементах» (ID %s)" % elt_id)
        changed.append((tid, item["status"]))

    for tid, why in sorted(REJECTED_2026_11_28.items()):
        item = index.get(tid)
        if not item:
            changed.append((tid, "НЕТ В ОЧЕРЕДИ"))
            continue
        item["status"] = "Не нужно"
        note_add(item, "решение пользователя 28.11.2026: " + why)
        changed.append((tid, item["status"]))

    for canonical, why in sorted(ACCEPTED_2026_11_28.items()):
        item = index.get(canonical)
        if not item:
            changed.append((canonical, "НЕТ В ОЧЕРЕДИ"))
            continue
        if canonical in MERGED_ALIASES or canonical in PUBLISHED:
            continue  # уже помечена как склеенная/опубликованная
        ids = {canonical} | {str(x) for x in (item.get("also_ids") or [])}
        links = [str(x) for x in (item.get("links") or [])]
        pid = proto_for(ids, links, protos)
        item["status"] = "Добавлено" if pid else "Не решено"
        if pid:
            item["prototype_id"] = pid
            note_add(item, "прототип data/prototypes/%s/prototype.json" % pid)
        else:
            note_add(item, "ВНИМАНИЕ: прототип не найден, проверить вручную")
        changed.append((canonical, item["status"] + (":" + pid if pid else "")))

    comment = str(data.get("_comment") or "")
    marker = "28.11.2026 полный обход всех источников"
    add = (" Решение пользователя 28.11.2026 применено: принятые события ушли "
           "в прототипы, отвергнутые помечены «Не нужно», дубли — «Дубль "
           "«Элементов»», склеенные записи — «Склеено» "
           "(см. tools/apply_sweep_decisions.py).")
    if add.strip() not in comment:
        data["_comment"] = comment + add
    if not dry:
        jsave(PENDING, data)
    return changed


def apply_known(protos, dry):
    reg = jload(KNOWN, {"lectories": {}, "timepad": {}})
    reg.setdefault("lectories", {})
    reg.setdefault("timepad", {})
    changed = []

    def record(key, status, note, title="", date="", url="", lectory="",
               site=False, also=None):
        if site:
            node = reg["lectories"].setdefault(lectory, {"events": []})
            events = node.setdefault("events", [])
            rec = next((x for x in events if str(x.get("key")) == str(key)), None)
            if rec is None:
                rec = {"key": str(key), "source_status": "candidate",
                       "first_seen": "2026-11-28"}
                events.append(rec)
        else:
            rec = reg["timepad"].setdefault(str(key), {})
        rec["status"] = status
        rec["note"] = note
        if title:
            rec["title"] = title
        if date:
            rec["date"] = date
        if url:
            rec["url"] = url
        if lectory:
            rec["lectory"] = lectory
        rec["source"] = "full_sweep_2026-11-28"
        rec["last_seen"] = "2026-11-28"
        if also:
            rec["also_ids"] = sorted(set((rec.get("also_ids") or []) + list(also)))

    # Склеенные второстепенные ID — duplicate со ссылкой на каноническую запись.
    for alias, (canonical, why) in MERGED_ALIASES.items():
        record(alias, "duplicate", "склеено с %s: %s" % (canonical, why),
               lectory=TP_LECTORY.get(alias, ""),
               also=[canonical, MERGED_ALIASES.get(canonical, (canonical,))[0]])
        changed.append((alias, "duplicate"))

    for tid, elt_id in PUBLISHED.items():
        record(tid, "on_elementy", "опубликовано на «Элементах» (ID %s)" % elt_id,
               lectory=TP_LECTORY.get(tid, ""))
        changed.append((tid, "on_elementy"))

    for tid, why in sorted(REJECTED_2026_11_28.items()):
        record(tid, "rejected", "решение пользователя 28.11.2026: " + why,
               lectory=TP_LECTORY.get(tid, ""))
        changed.append((tid, "rejected"))

    for canonical, why in sorted(ACCEPTED_2026_11_28.items()):
        if canonical in MERGED_ALIASES or canonical in PUBLISHED:
            continue
        ids = {canonical}
        links = []
        title, date = "", ""
        for item in jload(PENDING, {"items": []}).get("items", []):
            if str(item.get("external_id")) == canonical:
                ids |= {str(x) for x in (item.get("also_ids") or [])}
                links = [str(x) for x in (item.get("links") or [])]
                title = str(item.get("title") or "")
                date = str(item.get("date") or "")
                date = re.match(r"\d{2}\.\d{2}\.\d{4}", date).group(0) \
                    if re.match(r"\d{2}\.\d{2}\.\d{4}", date) else ""
                break
        pid = proto_for(ids, links, protos)
        if not pid:
            changed.append((canonical, "НЕТ ПРОТОТИПА"))
            continue
        if canonical in SITE_LECTORY:
            record(canonical, "added", "прототип %s; %s" % (pid, why),
                   title=title, date=date, url=links[0] if links else "",
                   lectory=SITE_LECTORY[canonical], site=True,
                   also=[x for x in ids if x != canonical])
        else:
            record(canonical, "added", "прототип %s; %s" % (pid, why),
                   title=title, date=date, url=links[0] if links else "",
                   lectory=TP_LECTORY.get(canonical, ""),
                   also=[x for x in ids if x != canonical])
        changed.append((canonical, "added:" + pid))

    if not dry:
        jsave(KNOWN, reg)
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    protos = load_prototypes()
    print("Прототипов на диске:", len(protos))
    print("--- pending.json ---")
    for key, status in apply_pending(protos, a.dry_run):
        print(" ", key, "->", status)
    print("--- known_events.json ---")
    for key, status in apply_known(protos, a.dry_run):
        print(" ", key, "->", status)
    print("Режим:", "probный (файлы не менялись)" if a.dry_run else "записано")


if __name__ == "__main__":
    main()
