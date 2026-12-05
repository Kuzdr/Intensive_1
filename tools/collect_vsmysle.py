import json, re, sys, io, time, html, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from check_known_lecture import find_in_known  # type: ignore

AFISHA_URL = 'https://vsmysle.spb.ru/afisha/'
SWEEP_PATH = ROOT / 'data/raw/cdp/sweep_2026-12-04_cards.json'
PENDING_PATH = ROOT / 'data/monitor/pending.json'

# User-confirmed exclusions (AGENTS.md / memory)
EXCLUDE_TITLE_RE = re.compile(
    r"татьяна\s+илай|думаем\s+вместе|скрижали\s+адаптивности|закрытые\s+клубы\s+и\s+сообщества\s+в\s+мировой\s+истории|великий\s+новгород",
    re.I,
)
# formats to exclude (not lectures)
EXCLUDE_FORMAT_RE = re.compile(
    r"практикум|тренинг|книжн\w+\s+клуб|экскурс|мастер-?класс|поэтическ\w+\s+прогулк|игра\b|спектакл|моноспектакл|перформанс|читк|просмотр|обсуждени\w*\s+фильм|ужин|квиз|концерт|тур\b",
    re.I,
)
# lecture-like
LECTURE_RE = re.compile(r"лекц|разбор|семинар|дискусс", re.I)


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; NK-collector/1.0)'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8', 'ignore')


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(s or '')).strip()


def extract_jsonld_blocks(page):
    blocks = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S | re.I):
        raw = m.group(1).strip()
        try:
            blocks.append(json.loads(raw))
        except Exception:
            pass
    return blocks


def parse_event_page(url, page):
    blocks = extract_jsonld_blocks(page)
    event = None
    product = None
    for b in blocks:
        t = b.get('@type')
        if t == 'Event':
            event = b
        elif t == 'Product':
            product = b
    h1m = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S | re.I)
    h1 = clean(re.sub('<[^>]+>', ' ', h1m.group(1))) if h1m else ''
    title = clean((event or {}).get('name') or h1)
    desc = clean((event or {}).get('description') or (product or {}).get('description') or '')

    # dates
    start = (event or {}).get('startDate') or ''
    end = (event or {}).get('endDate') or ''
    d = start[:10] if start else ''
    t_start = start[11:16] if len(start) >= 16 else ''
    t_end = end[11:16] if len(end) >= 16 else ''

    # mode / venue
    mode = (event or {}).get('eventAttendanceMode', '')
    locations = (event or {}).get('location') or []
    if isinstance(locations, dict):
        locations = [locations]
    venue = ''
    city = 'Санкт-Петербург'
    online = False
    offline = False
    for loc in locations:
        lt = loc.get('@type')
        if lt == 'Place':
            offline = True
            venue = clean(loc.get('name') or '')
            addr = loc.get('address') or {}
            street = clean(addr.get('streetAddress') or '')
            if street:
                venue = (venue + ', ' + street).strip(', ')
        elif lt == 'VirtualLocation':
            online = True
    if 'Mixed' in mode:
        online = True; offline = True
    elif 'Online' in mode:
        online = True
    elif 'Offline' in mode:
        offline = True

    # performer
    perf = (event or {}).get('performer')
    lecturer = ''
    if isinstance(perf, dict):
        lecturer = clean(perf.get('name') or '')
    elif isinstance(perf, list):
        lecturer = ', '.join(clean(p.get('name','')) for p in perf if isinstance(p, dict) and p.get('name'))

    # price
    price = None
    offers = (event or {}).get('offers') or (product or {}).get('offers') or {}
    if isinstance(offers, list):
        offers = offers[0] if offers else {}
    if isinstance(offers, dict):
        price = offers.get('price')
        if price is None:
            # try to parse
            ps = offers.get('lowPrice') or offers.get('highPrice')
            if ps is not None:
                price = ps

    # timepad link
    tp_links = re.findall(r'https://[a-z0-9\-]+\.timepad\.ru/event/(\d+)/?', page)
    tp_ids = list(dict.fromkeys(tp_links))
    tp_urls = [f'https://soobshchestvo-vsmysle.timepad.ru/event/{i}/' for i in tp_ids]
    # also keep actual host
    tp_urls_real = re.findall(r'https://[a-z0-9\-]+\.timepad\.ru/event/\d+/?', page)
    tp_urls_real = list(dict.fromkeys(tp_urls_real))

    # registration/buy link (prefer timepad or site)
    reg_url = ''
    if tp_urls_real:
        reg_url = tp_urls_real[0]
    else:
        # look for widget/yandex afisha buy
        m = re.search(r'https://(?:widget\.afisha\.yandex\.ru|afisha\.yandex\.ru)[^\s"\'<>]+', page)
        if m:
            reg_url = m.group(0)

    # category
    cats = []
    for b in blocks:
        if b.get('@type') == 'BreadcrumbList':
            for it in b.get('itemListElement', []):
                name = clean(it.get('name',''))
                if name and name not in ('ВСмысле', 'Афиша') and 'Лекция' not in name[:20]:
                    cats.append(name)
    # dedupe cats
    cats = [c for i,c in enumerate(cats) if c not in cats[:i]]

    return {
        'title': title,
        'h1': h1,
        'url': url,
        'date': d,
        'time_start': t_start,
        'time_end': t_end,
        'start': start,
        'end': end,
        'venue': venue,
        'city': city,
        'offline': offline,
        'online': online,
        'mode': 'очно+онлайн' if offline and online else ('онлайн' if online else ('очно' if offline else '')),
        'lecturer': lecturer,
        'price': price,
        'description': desc,
        'timepad_ids': tp_ids,
        'timepad_urls': tp_urls_real,
        'reg_url': reg_url,
        'categories': cats,
    }


def classify(rec):
    title = rec.get('title','')
    url = rec.get('url','')
    # explicit user instruction
    if 'istoriya-rozhdestva-ot-saturnaliy-do-novogo-goda' in url:
        return 'Нужно', 'указана пользователем (нужна)'
    if EXCLUDE_TITLE_RE.search(title):
        return 'Не нужно', 'исключение по правилу ВСмысле (имя/рубрика/тур)'
    # format exclusions based on title/url hints
    hay = (title + ' ' + url).lower()
    if EXCLUDE_FORMAT_RE.search(hay):
        # but be careful: "лекция" in title overrides
        if LECTURE_RE.search(title):
            pass
        else:
            return 'Не нужно', 'формат не лекция (практикум/игра/спектакль/клуб/экскурсия/мастер-класс и т.п.)'
    if LECTURE_RE.search(title):
        return 'Нужно (на утверждение)', 'лекция/разбор/семинар по теме (требует подтверждения)'
    # unknown format - сомнительно
    return 'Сомнительные', 'формат/тема требует подтверждения'


def load_pending_vsmysle():
    try:
        p = json.loads(PENDING_PATH.read_text(encoding='utf-8'))
    except Exception:
        return []
    items = p.get('items', []) if isinstance(p, dict) else p
    out = []
    for x in items:
        blob = ' '.join(str(x.get(k,'')) for k in ('url','source','title','organizer','lectory','note'))
        if 'vsmysl' in blob.lower() or 'ВСмысле' in blob or 'soobshchestvo-vsmysle' in blob:
            out.append(x)
    return out


def load_timepad_cards():
    try:
        d = json.loads(SWEEP_PATH.read_text(encoding='utf-8'))
        return d['feeds']['soobshchestvo-vsmysle']['cards']
    except Exception:
        return []


def main():
    asof = sys.argv[1] if len(sys.argv) > 1 else date.today().isoformat()
    print(f'collecting VSмысле afisha {asof}...')
    afisha = fetch(AFISHA_URL)
    links = re.findall(r'href="(/afisha/[^"]+/)"', afisha)
    seen=set(); urls=[]
    for l in links:
        if l not in seen and l != '/afisha/':
            seen.add(l); urls.append('https://vsmysle.spb.ru' + l)
    print(f'found {len(urls)} event links')

    records = []
    errors = []

    def work(u):
        try:
            page = fetch(u)
            return ('ok', u, parse_event_page(u, page))
        except Exception as e:
            return ('err', u, str(e))

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(work, u) for u in urls]
        for i, fut in enumerate(as_completed(futs), 1):
            status, u, payload = fut.result()
            if status == 'ok':
                records.append(payload)
            else:
                errors.append({'url': u, 'error': payload})
            if i % 20 == 0:
                print(f'  {i}/{len(urls)}')

    # sort by date/time
    records.sort(key=lambda r: (r.get('date') or '9999', r.get('time_start') or ''))

    # index timepad
    tp_cards = load_timepad_cards()
    tp_by_id = {str(c.get('id')): c for c in tp_cards}
    tp_matched = set()

    # enrich records with timepad match
    for r in records:
        matched = []
        for tid in r.get('timepad_ids', []):
            if tid in tp_by_id:
                matched.append(tp_by_id[tid])
                tp_matched.add(tid)
        # also try matching by normalized title/date
        if not matched:
            for tid, c in tp_by_id.items():
                if tid in tp_matched: continue
                # rough: same date and similar title tail
                ct = c.get('title','')
                # strip "Онлайн-трансляция лекции " prefix
                ct_norm = re.sub(r'^Онлайн-?трансляц[^\"]*?(?:лекции|практикума|семинара)\s*', '', ct, flags=re.I).strip(' «»"')
                rt = r.get('title','')
                rt_norm = re.sub(r'^Лекция\s+', '', rt, flags=re.I).strip()
                if ct_norm and rt_norm and (ct_norm.lower()[:40] in rt_norm.lower() or rt_norm.lower()[:40] in ct_norm.lower()):
                    matched.append(c); tp_matched.add(tid)
        r['timepad_matches'] = [{'id': c.get('id'), 'url': c.get('url'), 'title': c.get('title'), 'date': c.get('date')} for c in matched]
        # if timepad match says online but site didn't show virtual location, keep site as source of truth; but mark has_timepad
        r['has_timepad'] = bool(matched)

    # timepad-only cards (no site match)
    tp_only = []
    for tid, c in tp_by_id.items():
        if tid not in tp_matched:
            tp_only.append(c)

    # known check + classify
    def known_hit(candidate):
        res = find_in_known(candidate)
        if isinstance(res, list):
            res = res[0] if res else None
        if not res:
            return None
        if isinstance(res, str):
            return {'reason': res, 'source': 'known'}
        if isinstance(res, dict):
            return res
        return {'reason': str(res), 'source': 'known'}

    for r in records:
        urls_to_check = [r['url']] + r.get('timepad_urls', [])
        known = None
        for u in urls_to_check:
            known = known_hit({'url': u, 'title': r.get('title',''), 'date': r.get('date','')})
            if known:
                break
        if not known:
            known = known_hit({'title': r.get('title',''), 'date': r.get('date',''), 'url': r.get('url','')})
        if not known:
            for tid in r.get('timepad_ids', []):
                known = known_hit({'url': f'https://soobshchestvo-vsmysle.timepad.ru/event/{tid}/', 'title': r.get('title',''), 'date': r.get('date','')})
                if known:
                    break
        r['known'] = known
        if known:
            r['bucket'] = 'Уже обработано'
            reason = known.get('reason') or known.get('match') or known.get('type') or str(known)
            src = known.get('source') or known.get('where') or ''
            r['reason'] = f"совпадение: {reason}" + (f" ({src})" if src and src != 'known' else '')
        else:
            bucket, reason = classify(r)
            r['bucket'] = bucket
            r['reason'] = reason

    # classify tp-only
    tp_only_out = []
    for c in tp_only:
        tid = str(c.get('id'))
        url = c.get('url','')
        title = c.get('title','')
        known = known_hit({'url': url, 'title': title})
        bucket = 'Уже обработано' if known else None
        if known:
            reason = known.get('reason') or known.get('match') or known.get('type') or str(known)
            src = known.get('source') or known.get('where') or ''
            reason = f"совпадение: {reason}" + (f" ({src})" if src and src != 'known' else '')
        else:
            reason = None
        if not bucket:
            rec = {'title': title, 'url': url}
            bucket, reason = classify(rec)
            bucket = bucket + ' (только Timepad, нет пары на сайте)' if bucket != 'Уже обработано' else bucket
        tp_only_out.append({
            'id': c.get('id'), 'url': url, 'title': title, 'date': c.get('date'),
            'desc': c.get('desc',''), 'bucket': bucket, 'reason': reason, 'known': known,
        })

    # pending vsmysle
    pending_vs = load_pending_vsmysle()
    postponed = [x for x in pending_vs if str(x.get('status','')).lower().startswith('отлож')]
    unresolved = [x for x in pending_vs if str(x.get('status','')).lower().startswith('не реш')]

    report = {
        'generated_at': asof,
        'source_site': AFISHA_URL,
        'source_timepad_sweep': str(SWEEP_PATH.relative_to(ROOT)),
        'site_events_total': len(records),
        'timepad_cards_total': len(tp_cards),
        'timepad_only_unmatched': len(tp_only_out),
        'errors': errors,
        'records': records,
        'timepad_only': tp_only_out,
        'pending_vsmysle_postponed': postponed,
        'pending_vsmysle_unresolved': unresolved,
    }

    out_json = ROOT / f'data/monitor/vsmysle_{asof}.json'
    out_md = ROOT / f'data/monitor/vsmysle_{asof}.md'
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')

    # md
    lines = []
    lines.append(f'# ВСмысле — сбор {asof}')
    lines.append('')
    lines.append(f'- Сайт: {AFISHA_URL} — событий: {len(records)}')
    lines.append(f'- Timepad (sweep {SWEEP_PATH.name}): {len(tp_cards)} карточек, из них без пары на сайте: {len(tp_only_out)}')
    lines.append(f'- Ошибки загрузки страниц: {len(errors)}')
    lines.append('')
    # summary buckets
    from collections import Counter
    bucket_counts = Counter(r['bucket'] for r in records)
    lines.append('## Сводка (события сайта)')
    for k,v in bucket_counts.most_common():
        lines.append(f'- {k}: {v}')
    lines.append('')

    def render_rec(r):
        mode = r.get('mode','')
        tp = ', '.join(f"TP-{m['id']}" for m in r.get('timepad_matches',[])) or '-'
        price = r.get('price')
        price_s = f'{price} руб.' if price is not None else '?'
        lect = r.get('lecturer') or 'НЕ УКАЗАН'
        return f"| {r.get('date','')} {r.get('time_start','')}-{r.get('time_end','')} | {r.get('title','')} | {lect} | {mode} | {price_s} | {tp} | {r.get('bucket')} | {r.get('reason','')} | {r.get('url','')} |"

    # sections
    def section(name, items):
        lines.append(f'## {name} ({len(items)})')
        if not items:
            lines.append('Нет.')
            lines.append('')
            return
        lines.append('| Дата/время | Название | Лектор | Формат | Цена | Timepad | Статус | Причина | URL |')
        lines.append('|---|---|---|---|---|---|---|---|---|')
        for r in items:
            lines.append(render_rec(r))
        lines.append('')

    section('Нужно', [r for r in records if r['bucket']=='Нужно'])
    section('Нужно (на утверждение)', [r for r in records if r['bucket']=='Нужно (на утверждение)'])
    section('Сомнительные', [r for r in records if r['bucket']=='Сомнительные'])
    section('Не нужно', [r for r in records if r['bucket']=='Не нужно'])
    section('Уже обработано', [r for r in records if r['bucket']=='Уже обработано'])

    lines.append(f'## Timepad-карточки без пары на сайте ({len(tp_only_out)})')
    if tp_only_out:
        lines.append('| Дата | Название | Статус | Причина | URL |')
        lines.append('|---|---|---|---|---|')
        for c in tp_only_out:
            lines.append(f"| {c.get('date','')} | {c.get('title','')} | {c.get('bucket','')} | {c.get('reason','')} | {c.get('url','')} |")
    else:
        lines.append('Нет.')
    lines.append('')

    lines.append(f'## Отложенные (из pending, ВСмысле) ({len(postponed)})')
    if postponed:
        for x in postponed:
            lines.append(f"- [{x.get('status')}] {x.get('date','')} | {x.get('title','')} | {x.get('url','')} | note: {x.get('note','')}")
    else:
        lines.append('Нет.')
    lines.append('')

    lines.append(f'## Не решено (из pending, ВСмысле) ({len(unresolved)})')
    if unresolved:
        for x in unresolved:
            lines.append(f"- [{x.get('status')}] {x.get('date','')} | {x.get('title','')} | {x.get('url','')} | note: {x.get('note','')}")
    else:
        lines.append('Нет.')
    lines.append('')

    if errors:
        lines.append('## Ошибки')
        for e in errors:
            lines.append(f"- {e['url']}: {e['error']}")
        lines.append('')

    out_md.write_text('\n'.join(lines), encoding='utf-8')
    print(f'Wrote {out_json}')
    print(f'Wrote {out_md}')
    print(f'Site events: {len(records)}, TP only: {len(tp_only_out)}, errors: {len(errors)}')
    # print short summary
    for k,v in bucket_counts.most_common():
        print(f'  {k}: {v}')

if __name__ == '__main__':
    main()
