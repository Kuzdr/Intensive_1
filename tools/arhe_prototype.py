# -*- coding: utf-8 -*-
"""Сборка прототипов описаний событий Центра «Архэ» (data/prototypes/<ID>/prototype.json).

Отдельный драйвер лектория — потому что у «Архэ» ДВА источника (свой сайт
arhe.msk.ru + регистрация на Timepad) и свой образец описания. Но весь разбор
берётся из общих адаптеров, а вся анкетная механика — из `tools/protolib.py`:
здесь только специфика «Архэ».

Что делает:
  1. читает страницу события arhe.msk.ru (`sources/tribe_events`) и страницу
     Timepad (`sources/timepad`) — с кэшем, без повторных загрузок;
  2. сливает их (год/даты — с сайта; билеты/цена/возраст — с Timepad);
  3. механически собирает поля 0–14 (привязка, даты, место, цена, лекторий…);
  4. собирает `desc_html` (шапка + аннотация + KLBLOCK + blockquote) и
     `extra_html` (стоимость, регистрация, адрес площадки, контакты, ссылки);
  5. автора ищет на «Элементах» (`sources/elementy`), иначе берёт из данных;
  6. пишет `prototype.json` и прогоняет валидатор `tools/check_prototype.py`.

Прозаические куски (текст аннотации, отформатированный план курса, «Лекцию
прочитает …») задаются в `tools/arhe_data.py` — генератор их не выдумывает, но
правильно оформляет (nbsp, KLBLOCK, blockquote) и складывает в нужные поля.

Использование:
    python -X utf8 tools\\arhe_prototype.py TP-4223719
    python -X utf8 tools\\arhe_prototype.py TP-4223719 --check       # не писать, показать
    python -X utf8 tools\\arhe_prototype.py --all
    python -X utf8 tools\\arhe_prototype.py TP-4223719 --no-validate
"""
import datetime
import importlib.util
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources"))
import protolib as P                    # noqa: E402
import timepad as tp                    # noqa: E402
import tribe_events as tribe            # noqa: E402

ROOT = P.ROOT
DATA_FILE = os.path.join(ROOT, "tools", "arhe_data.py")


def load_data():
    spec = importlib.util.spec_from_file_location("arhe_proto_data", DATA_FILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_ARHE_LONG = re.compile(
    r"https?://arhe\.msk\.ru/\?post_type=tribe_events&(?:amp;)?p=(\d+)")


def short_arhe_url(url: str) -> str:
    """Короткая публичная ссылка на страницу события «Архэ»: `?p=<id+1>`.

    В календаре «Архэ» адрес события выглядит как
    `https://arhe.msk.ru/?post_type=tribe_events&p=N`, но такая страница
    отдаёт 404 и на сайте не публикуется: публичная копия события — пост
    N+1 (`<link rel='shortlink'>` в HTML указывает N, однако работает
    именно N+1; проверено 05.12.2026 на семи событиях — заголовки страниц
    `?p=N+1` совпали с событиями). Поэтому и в поле 9 «Источники», и в
    «Доп. информации» публикуем ТОЛЬКО короткую форму `?p=N+1`
    (правило пользователя, повторено 05.12.2026).
    """
    return _ARHE_LONG.sub(
        lambda m: "https://arhe.msk.ru/?p=%d" % (int(m.group(1)) + 1), url)


def merge(cfg):
    """Читает оба источника и сливает в одно событие."""
    site = tribe.read(cfg["arhe"], file=cfg.get("arhe_file")) if cfg.get("arhe") else {}
    try:
        reg = tp.read(cfg.get("timepad") or site.get("timepad_url"),
                      file=cfg.get("timepad_file"))
    except Exception as exc:
        # Timepad иногда закрывается капчей Яндекса (см. reference/availability_log.md):
        # цена/возраст/текст берутся из конфига, поэтому страница Timepad НЕ обязательна.
        print("ВНИМАНИЕ: Timepad недоступен (%s). Собираю по данным сайта «Архэ»." % exc)
        reg = {}
    date_iso = cfg.get("date_iso") or site.get("date_iso") or ""
    date_iso_end = cfg.get("date_iso_end") or ""
    time_start = cfg.get("time_start") or site.get("time_start") or reg.get("time_start") or ""
    # Явная пустая строка в конфиге («time_end: ""») должна ПОБЕЖДАТЬ Timepad:
    # так мы осознанно отказываемся от времени окончания, если источники
    # расходятся или интервал неправдоподобен (правило 29.11.2026).
    time_end = cfg.get("time_end")
    if time_end is None:
        time_end = reg.get("time_end") or ""
    return {"site": site, "reg": reg, "date_iso": date_iso, "date_iso_end": date_iso_end,
            "time_start": time_start, "time_end": time_end}


def build_fields(ev, cfg, venue, today_dt):
    dt = P.d(ev["date_iso"])
    site, reg = ev["site"], ev["reg"]
    title = P.nbsp_normalize(cfg["title"])
    city = venue["city"]
    short = venue["short"]
    online = venue.get("online", False)
    online_only = venue.get("online_only", False)
    lectory = cfg.get("lectory") or "Лекторий Культурно-просветительского центра «Архэ»"
    course = cfg.get("course")  # {n, name, author_gen}

    if online_only:
        place2 = "ОНЛАЙН"
        short_online = "ОНЛАЙН"
        city_date = ""
    else:
        place2 = "%s, %s%s" % (city, short, " и&nbsp;ОНЛАЙН" if online else "")
        short_online = "%s%s" % (short, " и&nbsp;ОНЛАЙН" if online else "")
        city_date = city
    fields = []
    fields.append(P.field("0", "ID события", cfg["id"]))
    fields.append(P.field("1", "Привязка", P.binding(ev["date_iso"], ev["time_start"])))
    dates = []
    P.date_fields(dates, ev["date_iso"], ev["time_start"], ev["time_end"],
                  city_date, short_online, today_dt, ev.get("date_iso_end"))
    day7 = dates.pop()          # «7» ставится позже, после 6.4
    fields += dates

    if course:
        course_name = P.nbsp_normalize(course["name"])
        qtitle = title if title.startswith("«") else "«%s»" % title
        line = "%s<br>Лекция&nbsp;%d курса %s «%s»" % (
            qtitle, course["n"], course["author_gen"], course_name)
        tail_dot = "" if qtitle[-1:] in "?!." else "."
        line4 = "%s%s Лекция&nbsp;%d курса %s «%s»" % (
            qtitle, tail_dot, course["n"], course["author_gen"], course_name)
        # курс может называться вопросом («Кто управляет муравейником?») —
        # в этом случае второго знака (точки) не добавляем
        tail_sub = "" if course_name.endswith(("?", "!", ".")) else "."
        sub = "%s%s Лекция&nbsp;%d" % (course_name, tail_sub, course["n"])
    else:
        gen = cfg.get("author_gen") or ""
        line4 = (" ".join(x for x in [cfg.get("type", "Лекция"), gen, "«%s»" % title] if x)).replace("  ", " ")
        sub = cfg.get("sub") or "Научно-популярный лекторий «Архэ»"
        line = "%s<br>%s" % (sub, line4) if sub else line4
    fields.append(P.field("3", "Полный заголовок с подзаголовком", line))
    fields.append(P.field("4", "Полный заголовок без подзаголовка", line4))
    fields.append(P.field("5", "Название лекции", title))
    fields.append(P.field("6", "Подзаголовок", sub))
    fields.append(P.field("6.1", "Тип", cfg.get("kind") or cfg.get("type", "Лекция")))
    fields.append(P.field("6.2", "Место (из списка)", "%s, %s" % (city, short)))
    fields.append(P.field("6.3", "Лекторий", lectory))
    fields.append(P.field("6.4", "Тематики", P.nbsp_normalize(", ".join(cfg.get("topics") or [])) or "—"))
    fields.append(day7)
    fields.append(P.field("8", "Место", place2))
    fields.append(P.field("9", "Источники", "\n".join(cfg["sources"])))
    fields.append(P.field("10", "URL регистрации/покупки билета", cfg.get("registration", "")))
    fields.append(P.field("11", "Стоимость", P.nbsp_normalize(cfg.get("price", "")) or "—"))
    fields.append(P.field("12", "Возрастные ограничения", cfg.get("age") or reg.get("age") or "—"))
    if venue.get("address"):
        fields.append(P.field("13", "Адрес", P.nbsp_normalize(venue["address"])))
    fields.append(P.field("14", "Аудитория", cfg.get("audience") or "Для всех"))
    return fields


def para(s):
    """Нормализует nbsp и оборачивает в <p>, если кусок уже не блок.

    Куски с готовыми nbsp считаются предформатированными; их только оборачиваем.
    """
    if s.lstrip().startswith("<"):
        return s
    body = s if ("&nbsp;" in s or "\u00a0" in s) else P.nbsp_normalize(s)
    return "<p>%s</p>" % body


def build_desc(ev, cfg, venue):
    online = venue.get("online", False)
    parts = [P.lead_field({}, ev["date_iso"], ev["time_start"], ev["time_end"],
                          venue["city"], venue["short"], online,
                          venue.get("online_only", False), ev.get("date_iso_end"))]
    if cfg.get("intro"):
        parts.append(para(cfg["intro"]))
    parts.append("<KLBLOCK eltclub_authors_about/>")
    if cfg.get("theme"):
        parts.append(para(cfg["theme"]))
    parts.append('<blockquote class="small">')
    for b in cfg.get("body") or []:
        parts.append(para(b))
    if cfg.get("plan"):
        parts.append(para(cfg["plan"]))
    if cfg.get("post_plan"):
        parts.append(para(cfg["post_plan"]))
    if cfg.get("closer"):
        parts.append(para(cfg["closer"]))
    parts.append("</blockquote>")
    return "\n\n".join(parts)


def build_extra(ev, cfg, venue):
    reg = ev["reg"]
    out = []
    if cfg.get("price_extra"):
        out.append(para(cfg["price_extra"]))
    if cfg.get("registration") and not cfg.get("registration_embedded"):
        out.append('<p><a href="%s" target="_blank">Регистрация и&nbsp;оплата</a>.</p>'
                   % cfg["registration"])
    if venue.get("addr_html"):
        out.append(venue["addr_html"])
    if cfg.get("contacts"):
        out.append(para(cfg["contacts"]))
    out.append("<!-- @@@ -->")
    links = cfg.get("info_links")
    if not links:
        links = []
        for src in cfg["sources"]:
            label = cfg.get("source_labels", {}).get(src, "на сайте организатора")
            links.append('Информация о&nbsp;лекции <a href="%s" target="_blank">%s</a>.'
                         % (src, label))
        if links:
            links[-1] = links[-1][:-1]
    out.append('<p class="small">%s</p>' % "<br>\n\n".join(links))
    out.append('<p class="small"><a href="http://arhe.msk.ru/?page_id=369" '
               'target="_blank">О&nbsp;Лектории Центра «Архэ»</a></p>')
    return out


def build_authors(cfg):
    out = []
    for a in cfg.get("authors") or []:
        if a.get("on_elementy"):
            fields = P.author_known_fields(a["name"], a.get("full_name"),
                                           a.get("block_html", ""), a.get("photo", ""))
            out.append({"name": a["name"], "photo": a.get("photo", ""),
                        "on_elementy": True, "block_html": a.get("block_html", ""),
                        "fields": fields})
        else:
            fields = P.author_new_fields(a["name"], a.get("block_html", ""), a.get("photo", ""))
            out.append({"name": a["name"], "photo": a.get("photo", ""),
                        "on_elementy": False, "block_html": a.get("block_html", ""),
                        "fields": fields})
    return out


def build(cfg, today_dt=None):
    data = load_data()
    venue = data.VENUES[cfg["venue"]]
    ev = merge(cfg)
    if not ev["date_iso"] or not ev["time_start"]:
        raise SystemExit("нет даты/времени: проверьте источники " + cfg["id"])
    # Публичные ссылки «Архэ» — только в короткой форме `?p=<id+1>`
    # (см. short_arhe_url). Нормализуем и источники, и notes, чтобы длинная
    # форма не утекала ни в поле 9, ни в «Доп. информацию», ни в заметки.
    cfg = dict(cfg)
    cfg["sources"] = [short_arhe_url(s) for s in cfg.get("sources") or []]
    if cfg.get("info_links"):
        cfg["info_links"] = [short_arhe_url(s) for s in cfg["info_links"]]
    if cfg.get("notes"):
        cfg["notes"] = short_arhe_url(cfg["notes"])
    today_dt = today_dt or P.today()
    authors = build_authors(cfg)
    model = cfg.get("created_by_model") or "Big Pickle"
    notes = cfg.get("notes", "")
    if notes and not notes.startswith("[модель"):
        notes = "[модель: %s] %s" % (model, notes)
    proto = {
        "id": cfg["id"],
        "lectory": cfg.get("lectory") or "Лекторий Культурно-просветительского центра «Архэ»",
        "date_iso": ev["date_iso"],
        "date_iso_end": ev.get("date_iso_end") or "",
        "time_start": ev["time_start"],
        "time_end": ev["time_end"],
        "city": venue["city"],
        "place": "ОНЛАЙН" if venue.get("online_only") else "%s, %s%s" % (
            venue["city"], venue["short"],
            " и ОНЛАЙН" if venue.get("online") else ""),
        "lecturer": cfg.get("lecturer") or (cfg.get("authors") or [{}])[0].get("name", ""),
        "title": P.nbsp_normalize(cfg["title"]),
        "types": cfg.get("types") or ["Лекция"],
        "topics": cfg.get("topics") or [],
        "price_short": cfg.get("price_short", ""),
        "annot": P.nbsp_normalize(cfg.get("annot", "")),
        "url": cfg.get("url") or cfg["registration"] or cfg["sources"][0],
        "sources": cfg["sources"],
        "fields": build_fields(ev, cfg, venue, today_dt),
        "desc_html": build_desc(ev, cfg, venue),
        "extra_html": build_extra(ev, cfg, venue),
        "authors": authors,
        "verbatim_fragments": cfg.get("verbatim_fragments") or [],
        "photo_file": "",
        "notes": notes,
        "created_by_model": model,
    }
    return proto


def main():
    check = "--check" in sys.argv
    no_validate = "--no-validate" in sys.argv
    value_opts = ("--arhe-file", "--tp-file")
    skip = set()
    for name in value_opts:
        for i, a in enumerate(sys.argv):
            if a == name and i + 1 < len(sys.argv):
                skip.add(i + 1)
    args = [a for i, a in enumerate(sys.argv[1:], 1)
            if not a.startswith("--") and i not in skip]

    def opt(name):
        for i, a in enumerate(sys.argv):
            if a == name and i + 1 < len(sys.argv):
                return sys.argv[i + 1]
            if a.startswith(name + "="):
                return a.split("=", 1)[1]
        return None

    arhe_file, tp_file = opt("--arhe-file"), opt("--tp-file")
    data = load_data()
    ids = sorted(data.EVENTS) if ("--all" in sys.argv or not args) else args
    for pid in ids:
        cfg = data.EVENTS.get(pid)
        if not cfg:
            print("НЕТ ДАННЫХ: %s" % pid)
            continue
        cfg = dict(cfg)
        cfg.setdefault("id", pid)
        if arhe_file:
            cfg["arhe_file"] = arhe_file
        if tp_file:
            cfg["timepad_file"] = tp_file
        proto = build(cfg)
        if check:
            print(json.dumps(proto, ensure_ascii=False, indent=1))
            continue
        path = P.write_prototype(proto)
        print("OK %s -> %s" % (pid, path))
        if not no_validate:
            rc, out = P.validate(path)
            print("валидатор: rc=%d" % rc)
            print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
