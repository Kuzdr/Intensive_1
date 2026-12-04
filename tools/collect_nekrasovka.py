# -*- coding: utf-8 -*-
"""Сбор афиши Некрасовки (полный): афиша -> карточки событий -> классификация.

Скачивает https://nekrasovka.ru/afisha, берёт все ссылки /afisha/DD-MM-YYYY/ID,
докачивает каждую страницу события, извлекает поля, пропускает уже известные
(наш сайт/прототипы/реестр known_events.json) и раскладывает оставшиеся на
Нужно / Сомнительные / Не нужно.

Выход: data/monitor/nekrasovka_<stamp>.json и .md.
"""
import argparse
import datetime as dt
import html
import io
import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools.check_known_lecture import find_in_known, norm_url  # noqa: E402

AFISHA = "https://nekrasovka.ru/afisha"
RAW = os.path.join(ROOT, "data", "raw", "sites")
MON = os.path.join(ROOT, "data", "monitor")
HDR = {"User-Agent": "Mozilla/5.0 (compatible; Intensiv1-monitor/1.0)"}

MONTHS = {
    1: "января", 2: "февраля", 3: "марта", 4: "апреля", 5: "мая", 6: "июня",
    7: "июля", 8: "августа", 9: "сентября", 10: "октября", 11: "ноября", 12: "декабря",
}
MONTHS_REV = {v: k for k, v in MONTHS.items()}


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
        ct = (r.headers.get("Content-Type") or "").lower()
        m = re.search(r"charset=([\w\-]+)", ct)
        enc = m.group(1) if m else "utf-8"
        try:
            return raw.decode(enc, "ignore"), r.geturl()
        except LookupError:
            return raw.decode("utf-8", "ignore"), r.geturl()


def clean_text(s):
    s = html.unescape(s or "")
    s = re.sub(r"<script[^>]*>.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<style[^>]*>.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</p>|</li>|</div>|</h\d>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("\xa0", " ")
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in s.splitlines()]
    # keep non-empty, collapse repeats
    out = []
    for ln in lines:
        if not ln:
            if out and out[-1] != "":
                out.append("")
        else:
            out.append(ln)
    return "\n".join(out).strip()


def meta(s, prop):
    m = re.search(r'property="' + re.escape(prop) + r'"[^>]+content="(.*?)"', s, re.S | re.I)
    if not m:
        m = re.search(r'content="(.*?)"[^>]+property="' + re.escape(prop) + r'"', s, re.S | re.I)
    if not m:
        m = re.search(r'name="' + re.escape(prop) + r'"[^>]+content="(.*?)"', s, re.S | re.I)
    return html.unescape(m.group(1)).strip() if m else ""


def extract_links(afisha_html):
    links = re.findall(r'href="(/afisha/\d{2}-\d{2}-\d{4}/\d+)"', afisha_html)
    links += re.findall(r'href="(https://nekrasovka\.ru/afisha/\d{2}-\d{2}-\d{4}/\d+)"', afisha_html)
    out = []
    seen = set()
    for u in links:
        if u.startswith("/"):
            u = "https://nekrasovka.ru" + u
        u = u.split("#")[0].rstrip("/")
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def parse_date_from_url(url):
    m = re.search(r"/afisha/(\d{2})-(\d{2})-(\d{4})/(\d+)", url)
    if not m:
        return "", ""
    d, mo, y, eid = m.groups()
    iso = f"{y}-{mo}-{d}"
    try:
        dt.date(int(y), int(mo), int(d))
    except ValueError:
        return "", eid
    return iso, eid


def parse_time_age(text):
    # prefer explicit "HH:MM 16+" (age marker) — avoids library hours
    m2 = re.search(r"\b(\d{1,2}:\d{2})\s*(1[2-9]\+|[06]\+)(?!\d)", text)
    if m2:
        return m2.group(1), "", m2.group(2)
    # fallback: first HH:MM not part of opening-hours range
    m = re.search(r"\b(\d{1,2}:\d{2})\s*(?:[-–]\s*(\d{1,2}:\d{2}))?\s*(1[0-9]\+|[06]\+)?(?!\d)", text)
    time_s = m.group(1) if m else ""
    end_s = m.group(2) if (m and m.group(2)) else ""
    age = m.group(3) if (m and m.group(3)) else ""
    return time_s, end_s, age


def extract_event(url, page_html):
    title = ""
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", page_html, re.S | re.I)
    if h1:
        title = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", h1.group(1)))).strip()
    if not title:
        title = meta(page_html, "og:title")
    title = re.sub(r"\s+", " ", title).strip()

    desc = meta(page_html, "description") or meta(page_html, "og:description")
    text = clean_text(page_html)

    date_iso, eid = parse_date_from_url(url)
    time_s, end_s, age = parse_time_age(text)

    # place/address heuristics
    place = ""
    m = re.search(r"(арт-пространство|лекторий|конференц-зал|читальный зал|актовый зал|выставочный зал)", text, re.I)
    if m:
        place = m.group(1)
    address = ""
    if "Бауманская" in text:
        address = "Москва, ул. Бауманская, д. 58/25, стр. 14"
    elif "Трифоновская" in text or "Рижская" in text:
        address = "Москва, ул. Трифоновская, д. 61, корп. 1"
    elif "Головинское шоссе" in text or "Водный" in text:
        address = "Москва, Головинское шоссе, д. 5, ТЦ «Водный»"

    # price/registration
    price = "Бесплатно" if re.search(r"вход свободн|бесплат", text, re.I) else ""
    reg = ""
    for mm in re.finditer(r'href="([^"]+)"[^>]*>([^<]*Регистрац[^<]*)</a>', page_html, re.I | re.S):
        href = html.unescape(mm.group(1)).strip()
        if href and not href.startswith("mailto:"):
            reg = href
            break
    if not reg:
        for mm in re.finditer(r'href="(https?://[^"]*(?:timepad|ticketscloud|form|forms\.yandex|docs\.google)[^"]*)"', page_html, re.I):
            reg = html.unescape(mm.group(1)).strip()
            break
    if not reg:
        reg = url  # некрасовка обычно ведёт регистрацию со страницы события

    # speaker heuristic
    speaker = ""
    m = re.search(r"(?:Лекци[яи]\s+|встреча с\s+|лектор(?:ий)?\s+|Спикер[:\s]+)([А-ЯЁ][а-яё]+(?:\s+[А-ЯЁ][а-яё]+){1,2})", text)
    if m:
        cand = m.group(1).strip()
        # filter obvious false positives
        if not re.search(r"Библиотек|Некрасовк|Москв|Фонд|Клуб", cand):
            speaker = cand
    # stronger: "Лекция ... Екатерины Звоновой" in title
    m = re.search(r"([А-ЯЁ][а-яё]+(?:\s+[А-ЯЁ][а-яё]+){1,2})\s*$", re.sub(r"[»\"']+$", "", title))
    # not reliable; keep first

    # tags/keywords
    tags = []
    for mm in re.finditer(r'/afisha/\?tags=[^"]+"[^>]*>\s*([^<]+)', page_html, re.I):
        t = re.sub(r"\s+", " ", html.unescape(mm.group(1))).strip()
        if t and t not in tags:
            tags.append(t)

    return {
        "external_id": "nekrasovka-" + (eid or url.rsplit("/", 1)[-1]),
        "event_id": eid,
        "url": url,
        "title": title,
        "date_iso": date_iso,
        "time": time_s,
        "time_end": end_s,
        "age": age,
        "place": place,
        "address": address,
        "price": price,
        "reg_url": reg,
        "speaker_guess": speaker,
        "description": desc,
        "tags": tags,
    }


def classify(ev):
    title = (ev.get("title") or "")
    low = title.lower()
    desc = (ev.get("description") or "").lower()
    tags = " ".join(ev.get("tags") or []).lower()
    text = " ".join([low, desc, tags])

    hard_no = [
        "клуб настольн", "мастер-класс", "мастер класс", "вязани", "медитац",
        "йога", "квиз", "кинопоказ", "просмотр фильма", "настольн", "игра в го",
        "маджонг", "speaking club", "разговорн", "английск", "книжный клуб",
        "обучение основам", "тренинг", "танц", "рисован", "раскраш", "handmade",
        "прогулк", "экскурс", "дегустац", "вечеринк", "концерт", "перформанс",
        "stand-up", "стендап", "ярмарк", "читка", "спектакл", "театрализ",
        "интенсив", "семинар", "показ и обсуждение", "киноклуб",
    ]
    soft_no = ["клуб ", "кружок", "игротек", "чтения для детей", "для детей"]
    lecture_mark = ["лекци", "лектори", "разбор", "публичн", "научн", "истори",
                    "философ", "психолог", "нейро", "биолог", "физик", "астроном",
                    "медицин", "археолог", "антрополог", "лингвист", "эволюц",
                    "космос", "генет", "мозг", "экономик", "социолог", "политолог",
                    "эколог", "культуролог", "этик", "искусственн интеллект"]

    if any(x in low for x in hard_no):
        return "Не нужно", "формат не лекция/не научпоп (клуб/мастер-класс/игра/тренинг/развлечение)"
    if any(x in low for x in soft_no) and not any(x in low for x in ["лекци", "науч"]):
        return "Не нужно", "клуб/кружок/детский формат без признака научной лекции"
    if any(x in low for x in ["лекци", "лектори"]):
        if any(x in text for x in ["истори", "философ", "психолог", "нейро", "биолог", "физик", "астроном",
                                   "медицин", "археолог", "антрополог", "лингвист", "эволюц", "космос",
                                   "генет", "мозг", "эколог", "математ", "хими", "технолог", "этик"]):
            return "Нужно", "лекция с научным/научпоп содержанием"
        return "Сомнительные", "лекция, но научность/профиль нужно подтвердить по описанию"
    if any(x in low for x in ["разбор", "публичная встреча", "дискусси"]):
        return "Сомнительные", "похоже на встречу/разбор, нужна проверка формата и научности"
    if any(x in text for x in ["истори", "философ", "психолог", "нейро", "науч"]):
        return "Сомнительные", "тема рядом с наукой/гуманитарным знанием, формат неочевиден"
    return "Не нужно", "не похоже на научно-популярную лекцию"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sleep", type=float, default=0.4)
    args = ap.parse_args()

    stamp = args.date
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(MON, exist_ok=True)

    afisha_html, final = fetch(AFISHA)
    afisha_path = os.path.join(RAW, stamp, "nekrasovka-ru-afisha.html")
    os.makedirs(os.path.dirname(afisha_path), exist_ok=True)
    with io.open(afisha_path, "w", encoding="utf-8") as f:
        f.write(afisha_html)
    links = extract_links(afisha_html)
    print(f"afisha links: {len(links)}")

    rows = []
    seen_urls = set()
    for i, url in enumerate(links, 1):
        if args.limit and i > args.limit:
            break
        if norm_url(url) in seen_urls:
            continue
        seen_urls.add(norm_url(url))
        try:
            page, _ = fetch(url)
        except Exception as e:
            rows.append({"url": url, "error": str(e), "status": "fetch_error"})
            print(f"[{i}/{len(links)}] ERR {url}: {e}")
            continue
        ev = extract_event(url, page)
        # known check (site/prototypes/registry)
        cand = {"title": ev["title"], "date": ev["date_iso"], "url": ev["url"], "links": [ev["url"]]}
        matches = find_in_known(cand)
        ev["known_matches"] = [str(m) for m in matches]
        if matches:
            ev["bucket"] = "Уже обработано/есть на сайте"
            ev["why"] = "; ".join(str(m) for m in matches[:3])
        else:
            bucket, why = classify(ev)
            ev["bucket"] = bucket
            ev["why"] = why
        rows.append(ev)
        print(f"[{i}/{len(links)}] {ev['bucket']} | {ev['date_iso']} {ev.get('time','')} | {ev['title'][:90]}")
        time.sleep(args.sleep)

    report = {
        "source": AFISHA,
        "stamp": stamp,
        "afisha_snapshot": afisha_path,
        "total_links": len(links),
        "total_events": len(rows),
        "counts": {},
        "events": rows,
    }
    for r in rows:
        b = r.get("bucket", "error")
        report["counts"][b] = report["counts"].get(b, 0) + 1

    out_json = os.path.join(MON, f"nekrasovka_{stamp}.json")
    out_md = os.path.join(MON, f"nekrasovka_{stamp}.md")
    with io.open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")

    lines = []
    lines.append(f"# Некрасовка — полный сбор афиши ({stamp})")
    lines.append("")
    lines.append(f"- Афиша: {AFISHA}")
    lines.append(f"- Снимок афиши: `{afisha_path}`")
    lines.append(f"- Ссылок событий в афише: {len(links)}")
    lines.append(f"- Обработано страниц: {len(rows)}")
    lines.append("")
    lines.append("## Итог")
    for k in ["Нужно", "Сомнительные", "Не нужно", "Уже обработано/есть на сайте", "fetch_error"]:
        if report["counts"].get(k):
            lines.append(f"- {k}: {report['counts'][k]}")
    for bucket in ["Нужно", "Сомнительные", "Не нужно", "Уже обработано/есть на сайте"]:
        items = [r for r in rows if r.get("bucket") == bucket]
        if not items:
            continue
        lines.append("")
        lines.append(f"## {bucket}")
        for r in items:
            title = r.get("title", "(без названия)")
            url = r.get("url", "")
            ds = " ".join(x for x in [r.get("date_iso",""), r.get("time",""), r.get("age","") ] if x).strip()
            extra = r.get("why", "")
            speaker = r.get("speaker_guess") or ""
            lines.append(f"- {ds} — **{title}** ({url})")
            if speaker:
                lines.append(f"  - лектор/спикер (эвристика): {speaker}")
            if extra:
                lines.append(f"  - причина: {extra}")
            if r.get("known_matches"):
                lines.append(f"  - совпадения: {r['known_matches'][:2]}")
    with io.open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"saved: {out_json}")
    print(f"saved: {out_md}")
    print("counts:", report["counts"])


if __name__ == "__main__":
    main()
