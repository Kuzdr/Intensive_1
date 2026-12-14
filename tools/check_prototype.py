# -*- coding: utf-8 -*-
"""Детерминированная проверка прототипа описания события «Научного календаря».

Запускается из-под PowerShell ОБЯЗАТЕЛЬНО перед показом пользователю любого
прототипа (формальные поля + HTML-код описания), в связке с проходами
`proofreading` (п. 0) и `post-check`. Валидатор повторяет МЕХАНИКУ правил из
скиллов (nbsp, «ё», тире, кавычки, сущности) и находит расхождения, которые
пропускает «внимательный» проход по памяти.

Использование (PowerShell):

    python -X utf8 tools\\check_prototype.py data\\prototypes\\<ID>\\prototype.json

    python -X utf8 tools\\check_prototype.py prototype.txt

Первый способ — основной: файл .json скрипт сам разбирает как прототип
(автоопределение по расширению; ключ --json принимается, но не обязателен),
собирает текст ИЗ prototype.json
(все формальные поля, заголовок, аннотация карточки, описание, доп. информация,
блок автора), дополнительно проверяет поле 1 «Привязка» по формуле и ловит
зал/аудиторию в полях 2/8 и в первом абзаце шапки (тег 17), пункты
перечисления тире в `<p>` (тег 18), рассогласование «ОНЛАЙН» в описании
и полях 2/8 (тег 19), пробел после «№» (тег 20), возрастные пометки
в описании/доп. информации вместо поля 12 (тег 21), характеристику автора
без курсива в упоминании (тег 22) и дублирующий абзац «Имя — характеристика»,
если она уже есть в тексте анонса (тег 23). Урок PM-besm-6 (29.11.2026):
сведения о Пушкинской карте в абзаце цены (тег 24), лишний nbsp после числа
перед служебным словом «№1&nbsp;по» (тег 25), «2-й этаж» вместо «2&nbsp;этаж»
(тег 26) и «вход «А»» без nbsp перед номером входа (тег 27). Урок PM-feofan
(29.11.2026): строка «Проезд», в которой только карта (тег 28), и телефон
не в формате `+7(999)999-99-99` (тег 29). Для проектов Дробышевского
(тег 31, образец 451032, 01.12.2026): нет абзаца про лекторий; карта
в строке проезда; нет «Инструкции как пройти»; компактные ссылки на
соцсети; жирное выделение названия вечера и обеих лекций.
Второй — для проверки текста, набранного в чат.

С ключом --fix скрипт ПЕРЕД проверкой применяет механические автоправки
nbsp/«ё»-инвариантов и сущностей тире (только однозначную механику, которую
валидатор помечает ошибкой), записывает файл и затем печатает результат
проверки исправленного текста:

    python -X utf8 tools\\check_prototype.py --json data\\...\\prototype.json --fix

Автоправки — только механика: nbsp после однобуквенных, удаление nbsp после
двухбуквенных, nbsp у чисел/тире/инициалов, «пойдёт» → «пойдет», сущности
тире, вторые «ёлочки» внутри «ёлочек» → „лапки“, заглавная буква в поле 7.4
«Описание автора», удаление пробела между «№» и числом. Возраст из описания
НЕ удаляется автоматически: нужно решить, что он есть в поле 12.
Тонкие места (наводка «название организации?», прямые
кавычки, лапки без внешних ёлочек, римские цифры, «ё» по списку yo_words)
остаются человеку — их валидатор печатает наводками после правок. Правила
не живут здесь: при изменении правила правим скилл, а этот файл — только
зеркало механики.

ПРАВИЛО ДОСЛОВНЫХ ВСТАВОК (verbatim_fragments): в prototype.json верхнего
уровня может быть задан массив строк `verbatim_fragments`. Тексты из него
копируются с «Элементов» дословно («простое правило вырезания кода и вставки
его в описание»). Валидатор в пределах всех вхождений этих строк ПРОПУСКАЕТ
правила проверки (nbsp/«ё»/тире/инварианты) — ошибки не выводятся, чтобы не
ломать готовый блок автора/текста с источника. Режим --fix их тоже НЕ трогает
(иначе «причёсывание» тире/nbsp расходилось бы с оригиналом).

Требования к регистрации фрагмента:
  * строка фрагмента должна СОВПАДАТЬ с текстом в прототипе побайтово
    (регистр, пробелы, `&nbsp;`) — иначе вхождение не найдётся и правила
    сработают как обычно;
  * если один и тот же готовый блок вставлен в разных формах (например
    «Клинический психолог…» в полях автора и «клинический психолог…» после
    тире в тексте описания) — регистрируем КАЖДУЮ форму отдельным элементом,
    либо (лучше) не переписываем готовый блок под свой текст;
  * на правило 1h (настоящий U+00A0 в данных вместо текста «&nbsp;»)
    дословность НЕ распространяется: это требование к записи данных, а не
    к типографике.

ЧАСТИЧНАЯ ПРОВЕРКА (--only): правим конкретное поле прототипа — проверяем
и пересобираем ТОЛЬКО его, а не весь прототип:

    python -X utf8 tools\\check_prototype.py --json data\\...\\prototype.json --only desc
    python -X utf8 tools\\check_prototype.py --json data\\...\\prototype.json --only 6.3,7.4
    python -X utf8 tools\\check_prototype.py --json data\\...\\prototype.json --only extra --fix

Области: fields, title, annot, lecturer, desc, extra, authors (синонимы
«поля», «заголовок», «описание», «доп», «автор» и т. п. — на русском).
Номера полей — как в прототипе: 2, 2.1, 6.3, 7.4. Работает и с --fix:
правятся только выбранные поля. Проверка поля 1 «Привязка» тоже входит в
выборку только при --only fields или --only 1.
ПЕРЕД ПОКАЗОМ пользователю прогон всё равно ПОЛНЫЙ: --only — для точечных
правок в середине работы, чтобы не гонять полный проход ради одного поля.
"""
import datetime
import html
import io
import json
import os
import re
import sys

# --- нормализация: приводим все варианты nbsp к «±», чтобы регулярки простые
ENTITIES_NBSP = {
    "&nbsp;": "\u00A0",
    "&#160;": "\u00A0",
    "&#xa0;": "\u00A0",
}
NBSP_SYM = "\u00A0"
SENT = "\u00B1"  # sentinel для nbsp в проанализированном тексте

ONE_LETTER = ("в", "с", "к", "о", "у", "и", "а")  # после них nbsp обязателен
TWO_LETTER = ("от", "на", "по", "из", "за", "до", "для")  # после них nbsp НЕЛЬЗЯ
NO_NBSP_WORDS = ("но", "не")  # nbsp не ставим
# Служебные слова, к которым число НЕ относится: «КПП №1 по пропуску»,
# «с 15:55 до 16:30», «LOFT 13 и ОНЛАЙН». NBSP после числа перед ними —
# лишний (урок пользователя 29.11.2026, прототип PM-besm-6, тег 25).
NUM_FUNC_WORDS = (
    "и", "а", "но", "не", "ни", "же", "бы", "ли", "да",
    "в", "с", "к", "о", "у",
    "по", "на", "до", "за", "из", "от", "для", "при", "про", "через",
    "после", "перед", "над", "под", "без", "со", "об", "ко", "около",
)

CYR = r"а-яёА-ЯЁ"

# «ё» в словах-инвариантах — ставить НЕЛЬЗЯ (скилл `proofreading`, п. 1)
YO_INVARIANTS = (
    "ещё", "Ещё", "её", "Её",
    "учёный", "Учёный", "учёные", "Учёные",
    # прочие формы того же слова-инварианта (добавлено 04.11.2026, научная
    # дача TP-4258099: «учёными» проскочило — в списке были только
    # «учёный/учёные»; на «Элементах» пишут «молодых ученых», «с учеными»)
    "учёными", "Учёными", "учёных", "Учёных", "учёным", "Учёным",
    "учёного", "Учёного", "учёному", "Учёному",
    "идёт", "Идёт", "вперёд", "Вперёд",
    # обычные глаголы (будущее время) — без смыслоразличительной пары;
    # «ё» лишняя (прототип Секачевой, урок 26.09.2026)
    "пойдёт", "Пойдёт", "пройдёт", "Пройдёт",
    "разберёт", "Разберёт", "разберём", "Разберём",
    # основа слова «мертвец» (правило пользователя 07.10.2026: ударение
    # на последний слог — «мертвЕц/мертвецА», ё взяться неоткуда).
    # Ищется как подстрока — покрывает все формы: мёртвец, мёртвеца,
    # мёртвецом, мёртвела, мёртветь и т.п.
    "мёртве", "Мёртве",
    # обычное слово без смыслоразличительной пары: «полёт/полётов/полётах»
    # пишем через «е» — «полет», «полетов». Добавлено 15.10.2026, прототип
    # 0+-261019-Odintsev: «полётов» проскочило, потому что слова не было
    # ни в этом списке, ни в yo_words.txt (была только наводка-СПРАВОЧНО).
    # Ищется как подстрока — покрывает все формы.
    "полёт", "Полёт",
    # имя «Илья» в творительном падеже: «Ильёй» → «Ильей» (вердикт пользователя
    # 27.10.2026: это окончание, не корень; у распространённого личного имени
    # нет сомнений в месте ударения). Единственное санкционированное исключение
    # к правилу «слова, где „ё“ не нужно, не вносятся в инварианты».
    "Ильёй", "ильёй",
)

# Слова для проверки «ё» — из tools/yo_words.txt (пополняемый список).
# Категории файла (заголовки «# -- N -- …»):
#   1 — проверить ТОЛЬКО эту конкретную форму (не нужна ли «ё»);
#   2 — проверить во всех формах (механически — по начальной форме);
#   3 — всегда писать с «ё» в ЭТОЙ форме (без «ё» — ошибка);
#   4 — всегда писать с «ё» во всех формах (по основе слова, ошибка).
# Слово с ЗАГЛАВНОЙ буквы в файле — проверять, только если в тексте оно
# написано с заглавной.


def load_yo_list(path: str) -> dict:
    """Читает tools/yo_words.txt → {номер_категории: [слова]}."""
    cats = {1: [], 2: [], 3: [], 4: []}
    head_re = re.compile(r"^#\s*--\s*(\d)\s*--")
    cur = None
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            m = head_re.match(line)
            if m:
                cur = int(m.group(1))
                continue
            if line.startswith("#") or cur not in cats:
                continue
            cats[cur].append(line)
    return cats


_YO_LESS = str.maketrans("ёЁ", "еЕ")
_YO_VOWELS = "аеиоуыэюяАЕИОУЫЭЮЯ"
# Типичные падежные/родовые окончания для поиска «во всех формах» (первый
# вариант — само слово без окончания). Ограниченный набор — чтобы «небо» не
# ловило «небосклон»/«небесный».
_YO_ENDINGS = (
    "", "а", "о", "я", "е", "ь", "у", "ю", "ы", "и",
    "ом", "ем", "ам", "ям", "ах", "ях", "ов", "ев",
    "ой", "ей", "ий", "ая", "ое", "ые", "ых", "ую", "юю",
    "ами", "ями", "ого", "ему",
)


def _find_yo_forms(t: str, words, all_forms=False, allow_suffix=False):
    """Ищет формы слов из списка без «ё». Возвращает [(match, слово_из_списка)].
    Слово с ЗАГЛАВНОЙ буквы в списке — находим, только если в тексте оно
    написано с заглавной (правило файла yo_words.txt).
    all_forms — «во всех формах»: основа без конечной гласной + типичные
    окончания. allow_suffix — разрешить произвольное окончание (не используем,
    оставлено запасным)."""
    hits = []
    CYR_LOW = "а-яё"
    for w in words:
        base = w.translate(_YO_LESS)
        if all_forms:
            core = base[:-1] if base[-1] in _YO_VOWELS else base
            tail = "(?:%s)" % "|".join(re.escape(e) for e in _YO_ENDINGS)
        else:
            core = base
            tail = re.escape("")
        if w[0].isupper():
            pat = re.compile(
                r"(?<![%s])(%s%s)(?![%s])" % (CYR, re.escape(core), tail, CYR),
                re.UNICODE,
            )
        else:
            pat = re.compile(
                r"(?<![%s])(%s%s)(?![%s])" % (CYR, re.escape(core), tail, CYR),
                re.IGNORECASE | re.UNICODE,
            )
        for m in pat.finditer(t):
            hits.append((m, w))
    hits.sort(key=lambda hm: hm[0].start())
    return hits


def load(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def analyze(text: str) -> str:
    for ent, sym in ENTITIES_NBSP.items():
        text = text.replace(ent, sym)
    text = text.replace(NBSP_SYM, SENT)
    return text


def verbatim_ranges(t: str, fragments) -> list:
    """Диапазоны [start, end) в анализируемом тексте t, занимаемые ДОСЛОВНЫМИ
    вставками с «Элементов» (блок автора, подзаголовок и т. п.).

    Такие фрагменты в prototype.json помечаются ключом `verbatim_fragments`
    (правило: готовый код/текст с «Элементов» копируется в описание как есть,
    без переоформления типографики). Валидатор пропускает по ним правила
    nbsp/«ё»/тире — это каноничный текст «Элементов», а не наш набор.
    """
    ranges = []
    for frag in fragments or []:
        f = analyze(str(frag))
        start = 0
        while True:
            i = t.find(f, start)
            if i < 0:
                break
            ranges.append((i, i + len(f)))
            start = i + len(f)
    return ranges


def in_verbatim(pos, ranges) -> bool:
    return any(a <= pos < b for a, b in ranges)


def p_nbsp_missing_after_one_letter(t: str):
    """Однобуквенный предлог/союз + ОБЫЧНЫЙ пробел — должен быть nbsp.

    re.IGNORECASE обязателен (регрессия 30.09.2026, TP-4190703): список
    ONE_LETTER записан в нижнем регистре, и без флага заглавное «В» в начале
    названия («В тени космических гигантов») никогда не проверялось — ошибка
    проходила валидатор молча.
    Теперь также ловит: предлог + пробел + цифра (напр. «с 31 декабря», «в 2025 году»).
    """
    # перед буквой
    pat1 = re.compile(
        r"(?<![%s])([%s])\s+(?=[%s])" % (CYR, "".join(ONE_LETTER), CYR),
        re.UNICODE | re.IGNORECASE,
    )
    # перед цифрой (контекстные случаи: «с 31», «в 10», «к 1»)
    pat2 = re.compile(
        r"(?<![%s])([%s])\s+(?=\d)" % (CYR, "".join(ONE_LETTER)),
        re.UNICODE | re.IGNORECASE,
    )
    hits = list(pat1.finditer(t)) + list(pat2.finditer(t))
    hits.sort(key=lambda m: m.start())
    return hits


def p_notes_yo_audit(t: str):
    """В заметках (notes) НЕ пишем разбор/аудит буквы «ё» с вердиктами.

    Заметки печатаются на странице прототипа, поэтому список вида
    «Аудит «ё»: «пройдет» → «пройдёт» …» читается как часть описания и
    выглядит мусором (ошибка 30.09.2026, прототип TP-4190696). Плюс такой
    разбор легко уносит неверные вердикты: «пройдёт» — слово-инвариант,
    «ё» в нём не нужна.
    """
    pat = re.compile(r"[Аа]удит\s*«?\s*ё\s*»?", re.UNICODE)
    return [m for m in pat.finditer(t)]


def p_nbsp_after_two_letter(t: str):
    """nbsp сразу после двухбуквенных предлогов и «но»/«не» — нельзя.

    Дальше может идти ЛЮБОЕ слово, число или открывающая кавычка: правило
    «nbsp только после однобуквенных» действует и на цифры, и на «ёлочки».
    Реальный пропуск (26.09.2026, СПбГУ): «по&nbsp;1762 год» — после «по»
    nbsp не ставится никогда, а не только перед буквой.

    re.IGNORECASE обязателен (регрессия 30.09.2026, TP-4190696 и TP-4190703):
    список слов записан в нижнем регистре, и без флага заглавное «На&nbsp;…»
    в начале названия или абзаца не проверялось.
    """
    words = list(TWO_LETTER) + list(NO_NBSP_WORDS)
    pat = re.compile(
        r"(?<![%s])((?:%s))%s(?=[%s0-9«„])" % (CYR, "|".join(words), SENT, CYR),
        re.UNICODE | re.IGNORECASE,
    )
    return [m for m in pat.finditer(t)]


def p_nbsp_missing_after_number(t: str):
    """Число + ОБЫЧНЫЙ пробел + слово — должен быть nbsp («10 октября»).

    ИСКЛЮЧЕНИЕ 1: число уже привязано nbsp к слову ДО него («Лекция&nbsp;1
    курса…») — тогда к слову ПОСЛЕ число не относится, и nbsp после числа
    НЕ нужен.
    ИСКЛЮЧЕНИЕ 2: строки-даты формальных полей 2.1/2.3/2.4 («01 октября 2026»).
    ИСКЛЮЧЕНИЕ 3: число привязано дефисом к слову ДО него.
    ИСКЛЮЧЕНИЕ 4 (стиль проекта): после числа не ставим NBSP перед словами
    «корпус», «строение», «дом» и перед служебными словами NUM_FUNC_WORDS
    («№1 по», «15:55 до»). ПЕРЕСМОТРЕНО пользователем 29.11.2026 (PM-besm-6):
    этаж — стандартный элемент адреса, пишем «2&nbsp;этаж» БЕЗ окончания,
    nbsp после числа обязателен; прежняя запись «4 этаж» (25.11.2026)
    для этажей отменена.
    """
    pat = re.compile(r"\d +(?=[А-Яа-яЁё])", re.UNICODE)
    bound = t.find("<")
    if bound < 0:
        bound = len(t)
    adm = _admin_date_only_spans(t, bound)
    # слова, после которых NBSP между числом и словом НЕ нужен по стилю
    no_nbsp_after_num_words = (
        "корпус", "корпуса", "корпусу", "корпусом", "корпусе", "корпусов", "корпусам", "корпусами", "корпусах",
        "строение", "строения", "строению", "строением", "строении",
        "дом", "дома", "дому", "домом", "доме",
    ) + NUM_FUNC_WORDS
    out = []
    for m in pat.finditer(t):
        i = m.start()
        while i > 0 and t[i - 1].isdigit():
            i -= 1
        if i > 0 and t[i - 1] == SENT:
            continue
        # ИСКЛЮЧЕНИЕ 3
        if i > 0 and t[i - 1] == '-' and i >= 2 and (
                t[i - 2].isalpha() or t[i - 2] in ('»', '„', '№')):
            continue
        if any(s <= m.start() < e for s, e in adm):
            continue
        # ИСКЛЮЧЕНИЕ 4: проверить слово после пробела
        # извлекаем следующее слово
        after = m.end()  # позиция после пробела (m.match включает пробел)
        # m.group() ends with space? паттерн r"\d +" значит цифры + пробелы
        rest = t[m.end():]  # текст после пробела
        # взять первое слово
        wmatch = re.match(r"([А-Яа-яЁё]+)", rest, re.UNICODE)
        if wmatch:
            w = wmatch.group(1).lower()
            if w in no_nbsp_after_num_words:
                continue
        out.append(m)
    return out


def p_nbsp_after_number_before_funcword(t: str):
    """Лишний nbsp ПОСЛЕ числа перед служебным словом (тег 25, PM-besm-6).

    «КПП №1&nbsp;по заранее оформленному пропуску» — число 1 относится к
    «КПП №», а «по» — самостоятельный предлог; nbsp здесь разрывает фразу.
    То же «с 15:55&nbsp;до 16:30», «LOFT 13&nbsp;и ОНЛАЙН». Слова из
    NUM_FUNC_WORDS к числу не относятся, поэтому между ними обычный пробел.
    """
    alt = "|".join(sorted(NUM_FUNC_WORDS, key=len, reverse=True))
    pat = re.compile(
        r"\d%s(?=(?:%s)(?![А-Яа-яЁё]))" % (SENT, alt),
        re.UNICODE | re.IGNORECASE,
    )
    return [m for m in pat.finditer(t)]


def p_ordinal_floor(t: str):
    """«2-й этаж» — ошибка, нужно «2&nbsp;этаж» без окончания (тег 26, PM-besm-6).

    Этаж — стандартный элемент адреса; после числа нужен nbsp, порядковое
    окончание (-й/-ой и т.п.) не пишется. Правило 25.11.2026 «4 этаж»
    для этажей отменено пользователем 29.11.2026.
    """
    pat = re.compile(
        r"(?<!\w)\d+-(?:й|ой|ий|ая|ое|ые|ых|ому|ыми)\s+"
        r"этаж(?:а|у|е|ом|ей|ам|ами|ах)?(?![А-Яа-яЁё])",
        re.UNICODE | re.IGNORECASE,
    )
    return [m for m in pat.finditer(t)]


def p_entrance_letter_plain(t: str):
    """«вход «А»» без nbsp перед буквой-номером входа (тег 27, PM-besm-6).

    Буква здесь — номер входа, поэтому «вход&nbsp;«А»», как «аудитория&nbsp;217».
    """
    pat = re.compile(
        r"(?<!\w)вход[ \t]+(?=[«„][А-ЯЁA-Z][»“])",
        re.UNICODE | re.IGNORECASE,
    )
    return [m for m in pat.finditer(t)]


_PUSHKIN_CARD = re.compile(
    r"Пушкин(?:ск)?(?:ой|ая|ые|ым|ими|ых)?[ \t%s]*карт(?:а|е|ы|ой|у|ам|ами|ах)?"
    % SENT,
    re.UNICODE | re.IGNORECASE,
)
_PRICE_CONTEXT = re.compile(
    r"стоим|цена|цены|билет|руб|₽|купить|оплат|бесплат|регистрац|взросл|детск",
    re.UNICODE | re.IGNORECASE,
)


def pushkin_card_in_price(proto: dict, sel=None) -> list:
    """Сведения о Пушкинской карте в абзаце цены (тег 24, PM-besm-6).

    Пользователь: «Не нужно включать в информацию о цене сведения о
    возможности и тем более о невозможности купить по Пушкинской карте».
    Смотрим только видимые блоки прототипа (поля, аннотацию, описание,
    доп. информацию); `notes` — техзаметка ведущего, не информация о цене.
    """
    out = []

    def scan(where, value):
        if not isinstance(value, str) or not value.strip():
            return
        m = _PUSHKIN_CARD.search(value)
        if m and _PRICE_CONTEXT.search(value):
            s = max(0, m.start() - 60)
            out.append((where, value[s:m.end() + 60].replace("\n", " ")))

    for f in proto.get("fields") or []:
        if sel is None or sel_field(sel, str(f.get("n"))):
            scan("поле %s" % f.get("n"), f.get("value") or f.get("name"))
    for area, key in (("annot", "annot"), ("desc", "desc_html"),
                      ("title", "title"), ("lecturer", "lecturer")):
        if sel is None or sel_block(sel, area):
            scan(key, proto.get(key))
    if sel is None or sel_block(sel, "extra"):
        for i, x in enumerate(proto.get("extra_html") or []):
            scan("доп. информация %d" % (i + 1), x)
    return out


_TRANSIT_LINE = re.compile(r"<b>\s*Проезд\s*:\s*</b>", re.UNICODE | re.IGNORECASE)


def empty_transit_line(proto: dict, sel=None) -> list:
    """Строка «Проезд», где нет ничего кроме карты (тег 28, PM-feofan).

    Если метро/маршрута нет, отдельный пункт «Проезд» НЕ нужен: ссылка на
    карту идёт сразу после адреса, в той же строке. Метро, «пешком от…»
    и другое описание маршрута делают строку проезда осмысленной.
    """
    out = []
    if sel is not None and not sel_block(sel, "extra"):
        return out
    for i, x in enumerate(proto.get("extra_html") or []):
        if not isinstance(x, str):
            continue
        for m in _TRANSIT_LINE.finditer(x):
            tail = x[m.end():]
            stop = re.search(r"<br\s*/?>|</p>", tail, re.UNICODE | re.IGNORECASE)
            if stop:
                tail = tail[:stop.start()]
            vis = visible_text(tail)
            vis = vis.replace("(ЗАМЕНИТЬ!)", "")
            vis = re.sub(r"\bКарта\b", "", vis, flags=re.UNICODE | re.IGNORECASE)
            vis = re.sub(r"[^\w]", "", vis, flags=re.UNICODE)
            if not vis:
                out.append(("доп. информация %d" % (i + 1),
                            x[m.start():m.end() + len(tail)]))
    return out


_PHONE = re.compile(
    r"(?:\+7|8)?(?:&nbsp;|[ \t])*\(?(\d{3})\)?(?:&nbsp;|[ \t])*"
    r"(\d{3})[-–—](\d{2})[-–—](\d{2})(?!\d)",
    re.UNICODE,
)


def bad_phone_format(proto: dict, sel=None) -> list:
    """Телефон не в формате `+7(999)999-99-99` (тег 29, PM-feofan).

    Смотрим только «Дополнительную информацию»; дословные вставки
    `verbatim_fragments` не переоформляем.
    """
    out = []
    if sel is not None and not sel_block(sel, "extra"):
        return out
    fragments = proto.get("verbatim_fragments") or []
    for i, x in enumerate(proto.get("extra_html") or []):
        if not isinstance(x, str):
            continue
        vrange = _raw_verbatim_ranges(x, fragments)
        for m in _PHONE.finditer(x):
            if in_verbatim(m.start(), vrange):
                continue
            expected = "+7(%s)%s-%s-%s" % m.groups()
            if m.group(0) != expected:
                out.append(("доп. информация %d" % (i + 1), m.group(0), expected))
    return out


def _is_fondnauk(proto: dict) -> bool:
    """Лекторий «Проекты Станислава Дробышевского» (тег 31)."""
    lectory = proto.get("lectory") or ""
    url = proto.get("url") or ""
    sources = proto.get("sources") or []
    hay = " ".join([lectory, url] + [str(s) for s in sources]).lower()
    return "дробышевского" in hay or "fondnauk" in hay


def _paragraphs(html: str) -> list:
    return re.findall(r"<p\b[^>]*>.*?</p>", html or "", re.S | re.I)


def fondnauk_standard(proto: dict, sel=None) -> list:
    """Стандарт оформления проектов Дробышевского (тег 31, 01.12.2026).

    По опубликованному образцу «Элементов» 451032 и указанию пользователя:
      1) не нужен абзац про лекторий («Общественное движение популяризации
         науки «Проекты Станислава Дробышевского»…»);
      2) ссылка на карту в той же строке, что и инструкция по проезду;
      3) не нужна строка «Инструкция как пройти…»;
      4) компактные ссылки на соцсети «Проектов Станислава Дробышевского»
         одним абзацем (короткие подписи, без <br>, дословно с 451032);
      5) название вечера и названия обеих лекций выделены жирным <b>…</b>.
    Дословные вставки `verbatim_fragments` не переоформляем.
    """
    out = []
    if not isinstance(proto, dict) or not _is_fondnauk(proto):
        return out
    if sel is not None and not sel_block(sel, "extra") and not sel_block(sel, "desc"):
        return out
    extras = [x for x in (proto.get("extra_html") or []) if isinstance(x, str)]
    joined_extra = "\n".join(extras)
    verbatim = [v for v in (proto.get("verbatim_fragments") or []) if isinstance(v, str)]
    frag_set = verbatim

    def _is_verbatim(snippet: str) -> bool:
        return any(snippet in v for v in frag_set)

    # 1) абзац про лекторий
    for x in extras:
        vis = visible_text(x).lower()
        if _is_verbatim(visible_text(x)):
            continue
        if ("общественное движение популяризации науки" in vis
                or ("некоммерческое неправительственное" in vis
                    and "проекты станислава дробышевского" in vis)):
            out.append(("абзац про лекторий",
                        visible_text(x)[:200],
                        "не нужен: уберите абзац о движении «Проекты Станислава "
                        "Дробышевского» (образец 451032)"))

    # 3) строка «Инструкция как пройти»
    if re.search(r"инструкция\s+как\s+пройти", joined_extra, re.I | re.UNICODE):
        m = re.search(r"инструкция\s+как\s+пройти[^<]*", joined_extra, re.I | re.UNICODE)
        out.append(("строка «Инструкция как пройти»",
                    (m.group(0) if m else "Инструкция как пройти")[:200],
                    "не нужна; оставьте только «Информация о … на TimePad» "
                    "(и «фондов» здесь неуместно)"))

    # 2) карта в той же строке, что и проезд
    for x in extras:
        if _is_verbatim(visible_text(x)):
            continue
        for m in _TRANSIT_LINE.finditer(x):
            tail = x[m.end():]
            stop = re.search(r"</p>", tail, re.I)
            block = tail[:stop.start()] if stop else tail
            map_link = re.search(r"<a\b[^>]*>\s*Карта\s*</a>", block, re.I | re.UNICODE)
            if map_link:
                before = block[:map_link.start()]
                if re.search(r"<br\s*/?>", before, re.I):
                    out.append(("карта в отдельной строке",
                                (m.group(0) + before + map_link.group(0))[:200],
                                "ссылка на карту должна быть в той же строке, "
                                "что и инструкция по проезду (уберите <br> перед Карта)"))

    # 4) компактные ссылки на соцсети
    BAD_SOCIAL = [
        "проекты дробышевского вконтакте",
        "проекты дробышевского в&nbsp;telegram",
        "проекты дробышевского в telegram",
        "youtube-канал",
    ]
    social_paras = [x for x in extras if "vk.com/fondnauk" in x
                    or "t.me/fondnauk" in x or "youtube.com/@fondnauk" in x]
    for x in social_paras:
        if _is_verbatim(visible_text(x)):
            continue
        vis_l = visible_text(x).lower()
        for bad in BAD_SOCIAL:
            if bad.replace("&nbsp;", " ") in vis_l.replace("&nbsp;", " "):
                out.append(("соцсети не компактны", visible_text(x)[:200],
                            "компактная строка дословно с 451032; короткие подписи "
                            "«в&nbsp;Телеграме / ВКонтакте / на YouTube»"))
                break
        if re.search(r"<br\s*/?>", x, re.I):
            out.append(("соцсети не компактны", visible_text(x)[:200],
                        "одна строка, без <br>; дословно с 451032"))
    if len(social_paras) > 1:
        out.append(("соцсети в нескольких абзацах", "\n".join(social_paras)[:200],
                    "одна компактная строка, не несколько абзацев"))

    # 5) жирное выделение названия вечера и обеих лекций
    if sel is None or sel_block(sel, "desc"):
        desc = proto.get("desc_html") or ""
        CHECKS = [
            ("название вечера «Человек в эпоху искусственного интеллекта»",
             r"«Человек\s+в&nbsp;эпоху\s+искусственного\s+интеллекта»",
             r"<b\s*[^>]*>\s*«Человек\s+в&nbsp;эпоху\s+искусственного\s+интеллекта»\s*</b>"),
            ("название лекции «Математика в эпоху ИИ»",
             r"«Математика\s+в&nbsp;эпоху\s+ИИ»",
             r"<b\s*[^>]*>\s*«Математика\s+в&nbsp;эпоху\s+ИИ»\s*</b>"),
            ("название лекции «Мозг человека в эпоху ИИ»",
             r"«Мозг\s+человека\s+в&nbsp;эпоху\s+ИИ»",
             r"<b\s*[^>]*>\s*«Мозг\s+человека\s+в&nbsp;эпоху\s+ИИ»\s*</b>"),
        ]
        for label, present_re, bold_re in CHECKS:
            if re.search(present_re, desc, re.I | re.UNICODE) and not re.search(bold_re, desc, re.I | re.UNICODE):
                m = re.search(present_re, desc, re.I | re.UNICODE)
                out.append((label, m.group(0) if m else label,
                            "выделить жирным <b>…</b> (указание пользователя 01.12.2026; образец 451032)"))
    return out


_ADMIN_DATE_LINE = re.compile(
    r"^\d{1,2}\s+([а-яё]+)\s+\d{4}\s*$", re.MULTILINE | re.UNICODE
)
_ADMIN_MONTHS = {
    "января", "февраля", "марта", "апреля", "мая", "июня",
    "июля", "августа", "сентября", "октября", "ноября", "декабря",
}


def _admin_date_only_spans(t: str, bound: int):
    """Позиции строк-дат формальных полей 2.1/2.3/2.4 («01 октября 2026»)."""
    spans = []
    for m in _ADMIN_DATE_LINE.finditer(t):
        if m.end() > bound:
            continue
        if m.group(1).lower() in _ADMIN_MONTHS:
            spans.append((m.start(), m.end()))
    return spans


def p_nbsp_double_number(t: str):
    """Число между двумя nbsp — запрещено: число не может относиться сразу
    к обоим соседним словам. Правильно с одной стороны обычный пробел:
    «Лекция&nbsp;1 курса…» (число привязано к «Лекция»).

    ИСКЛЮЧЕНИЕ: левый nbsp после ОДНОБУКВЕННОГО предлога/союза
    («В&nbsp;2025&nbsp;году») — это обязательный nbsp после предлога (п. 1),
    он не привязывает число к левому слову; число относится только к слову
    справа, двойной привязки нет.
    """
    out = []
    for m in re.finditer(r"%s\d+%s" % (SENT, SENT), t):
        left = t[m.start() - 1] if m.start() > 0 else ""
        if left.lower() in ONE_LETTER:
            continue
        out.append(m)
    return out


def p_nbsp_missing_initials(t: str):
    """Инициалы + ОБЫЧНЫЙ пробел + (инициал|фамилия) — должен быть nbsp.

    Тут инициалы: заглавная + точка, перед которой НЕ соседняя заглавная
    (иначе это последняя буква аббревиатуры: «США. Как…» — не инициалы).
    """
    pat_ii = re.compile(r"(?<![А-ЯЁ])[А-ЯЁ]\. +[А-ЯЁ]\.", re.UNICODE)  # М. В.
    pat_is = re.compile(
        r"(?<![А-ЯЁ])[А-ЯЁ]\. +[А-ЯЁ][а-яё]{2,}", re.UNICODE
    )  # М. Ломоносов
    hits = [m for m in pat_ii.finditer(t)] + [m for m in pat_is.finditer(t)]
    hits.sort(key=lambda m: m.start())
    return hits


def p_nbsp_missing_nauka(t: str):
    """Частное правило: «NAUKA 0+» — nbsp между NAUKA и числом обязателен."""
    pat = re.compile(r"NAUKA +\d\+", re.UNICODE)
    return [m for m in pat.finditer(t)]


def p_nbsp_before_dash_missing(t: str):
    """Перед «—» (в середине предложения) ОБЯЗАТЕЛЬНО nbsp."""
    pat = re.compile(r"([%s0-9»)])\s+—" % CYR, re.UNICODE)
    return [m for m in pat.finditer(t)]


def p_nbsp_after_dash(t: str):
    """После «—» НИКОГДА не ставим nbsp (только обычный пробел)."""
    pat = re.compile(r"—%s" % SENT, re.UNICODE)
    return [m for m in pat.finditer(t)]


def p_nbsp_around_en_dash(t: str):
    """Тире-интервал «–» (числа/время): nbsp рядом НЕ ставим."""
    pat = re.compile(r"(?:%s–)|(?:–%s)" % (SENT, SENT), re.UNICODE)
    return [m for m in pat.finditer(t)]


_BLOCK_OPEN = r"(?:<(?:p|ul|ol|blockquote)(?=[\s>])|<KLBLOCK)"
_BLOCK_CLOSE = r"(?:</p>|</ul>|</ol>|</blockquote>)"
_P_BLOCK_SLITO = re.compile(_BLOCK_CLOSE + _BLOCK_OPEN)
_P_BLOCK_ONE_NL = re.compile(_BLOCK_CLOSE + r"\n" + _BLOCK_OPEN)


def p_block_breaks(t: str):
    """Между блоками (</p>, </ul>, </ol>, </blockquote>) и следующим
    блочным тегом обязана быть ПУСТАЯ строка (\\n\\n): иначе абзацы
    склеиваются при разборе по пустым строкам — описание выходит без
    деления на абзацы (урок TP-4211635, 19.10.2026: внутри blockquote
    стояло `</p><p>` слитно). Ловим обе поломки: слитно и один перенос.
    Внутри списка (`<ul>\\n<li>`, между `</li>` и `<li>`) пустая строка
    не нужна — один перенос там норма, наши правила туда не заходят.
    """
    hits = [m for m in _P_BLOCK_SLITO.finditer(t)]
    hits += [m for m in _P_BLOCK_ONE_NL.finditer(t)]
    hits.sort(key=lambda m: m.start())
    return hits


_BQ = re.compile(r"(?s)<blockquote\b[^>]*>(.*?)</blockquote>")


class _FakeM:
    """Заглушка match-объекта с фиксированными позициями (для emit/ctx/frag)."""

    def __init__(self, start, end, text):
        self._s, self._e, self._g = start, end, text

    def start(self):
        return self._s

    def end(self):
        return self._e

    def group(self, *a):
        return self._g


def p_blockquote_bare_paragraphs(t: str):
    """Голый (не обёрнутый в блочный тег) текст внутри <blockquote> —
    ОШИБКА: каждый абзац цитаты должен быть `<p>…</p>`. При публикации
    («Элементы») переносы строк внутри blockquote теряются, и голые
    абзацы склеиваются в один (урок TP-4275452, 12.11.2026: абзацы
    аннотации Майзульса слились на опубликованной странице). Строки,
    начинающиеся с «<» (уже блочный тег), не трогаем."""
    out = []
    for bm in _BQ.finditer(t):
        inner = bm.group(1)
        base = bm.start(1)
        off = 0
        for line in inner.split("\n"):
            s = line.strip()
            if s and not s.startswith("<"):
                abs_start = base + off + (len(line) - len(line.lstrip()))
                out.append(_FakeM(abs_start, abs_start + len(s), s))
            off += len(line) + 1
    return out


def author_photo_problems(proto) -> list:
    """Фото автора обязательно, если автор уже есть на «Элементах»
    (on_elementy): блок «Об авторе» без фото неполон (урок TP-4211635,
    19.10.2026 — на опубликованной странице у автора не было фото).
    Фото копируется дословно с «Элементов» (URL вида
    https://elementy.ru/images/eltevents/…_100.jpg)."""
    out = []
    if not isinstance(proto, dict):
        return out
    for a in proto.get("authors") or []:
        if a.get("on_elementy") and not str(a.get("photo") or "").strip():
            out.append(
                "у автора «%s» on_elementy=true, но пусто фото — "
                "копировать с «Элементов» дословно" % (a.get("name") or "?"))
    return out


def author_photo_link_problems(proto) -> list:
    """Поля фото у НОВОГО автора (нет на «Элементах») — правило 14.12.2026.

    7.6 «Файл фотографии» обязателен всегда (даже если фото в источнике нет):
    формат `familiya-imya_120.jpg` (латиница, нижний регистр, дефис).
    7.7 «Ссылка на фотографию» обязателен и равен `image://eltevents/` + 7.6.
    Возвращает [(сообщение, это_ошибка)].
    """
    out = []
    if not isinstance(proto, dict):
        return out
    for a in proto.get("authors") or []:
        if a.get("on_elementy"):
            continue
        fields = {str(f.get("n")): f for f in a.get("fields") or []}
        fname = str((fields.get("7.6") or {}).get("value") or "").strip()
        link = str((fields.get("7.7") or {}).get("value") or "").strip()
        name = a.get("name") or "?"
        if not fname:
            msg = ("у нового автора «%s» нет/пусто поле 7.6 «Файл фотографии» — "
                   "оно обязательно (формат familiya-imya_120.jpg), даже если фото нет" % name)
            if link:
                msg += "; 7.7 заполнено, но ссылка строится из 7.6"
            out.append((msg, True))
            continue
        if fname.startswith("http://") or fname.startswith("https://"):
            out.append(("поле 7.6 у нового автора «%s» содержит URL, а должно быть имя файла "
                        "формата familiya-imya_120.jpg (не ссылка)" % name, True))
        elif not re.match(r"^[a-z0-9][a-z0-9._-]*_120\.(jpg|jpeg|png)$", fname):
            out.append(("поле 7.6 у нового автора «%s»: «%s» — ожидается формат "
                        "familiya-imya_120.jpg (латиница, нижний регистр, дефис)" % (name, fname), True))
        want = "image://eltevents/" + fname
        if not link:
            out.append(("у нового автора «%s» нет поля 7.7 «Ссылка на фотографию» — "
                        "добавьте `%s` (или запустите с --fix)" % (name, want), True))
        elif link != want:
            out.append(("поле 7.7 у автора «%s»: «%s», а должно быть «%s» "
                        "(image://eltevents/ + имя файла из 7.6)" % (name, link, want), True))
    return out


def combined_author_cards(proto) -> list:
    """Одна карточка на нескольких авторов — ошибка (урок TP-4317348, 29.11.2026).

    Каждый автор из источника получает СВОЮ карточку в `authors`: свои поля
    7.1–7.6 и свой `block_html`. Общая карточка со списком имён в `name`
    или 7.2 (`«Имя Фамилия, Имя Фамилия»`, `«Имя Фамилия и Имя Фамилия»`)
    не создаётся — даже если все авторы новые и без фотографий.
    """
    out = []
    if not isinstance(proto, dict):
        return out
    many = re.compile(r",\s*[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+"
                      r"|\s+и\s+[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+")
    for a in proto.get("authors") or []:
        values = [("name", str(a.get("name") or ""))]
        for f in a.get("fields") or []:
            if str(f.get("n")) == "7.2":
                values.append(("7.2", str(f.get("value") or "")))
        for label, txt in values:
            if many.search(txt):
                out.append((label, txt[:160]))
                break
    return out


def p_invariant_yo(t: str):
    hits = []
    for w in YO_INVARIANTS:
        for m in re.finditer(re.escape(w), t):
            hits.append(m)
    hits.sort(key=lambda m: m.start())
    return hits


def p_all_yo(t: str):
    return list(re.finditer(r"[ёЁ]", t))


def p_org_name_warning(t: str):
    """Наводка: nbsp между обычными много-буквенными словами (без чисел,
    инициалов, сокращений с точкой) — вероятно, nbsp внутри названия.
    Случаи «от&nbsp;…», «до&nbsp;…» etc. здесь не дублируем (это ошибка
    п. 2), поэтому отсекаем левое слово == двухбуквенный предлог/«но»/«не»."""
    pat = re.compile(
        r"(?<![%s])([%s]{2,})%s(?=[%s]{2,})" % (CYR, CYR, SENT, CYR),
        re.UNICODE,
    )
    banned = set(TWO_LETTER) | set(NO_NBSP_WORDS)
    return [m for m in pat.finditer(t) if m.group(1).lower() not in banned]


def p_straight_quotes(t: str):
    # кавычки в HTML-атрибутах (внутри <…>) не считаем: маскируем теги
    masked = re.sub(r"<[^>]+>", lambda m: " " * len(m.group(0)), t)
    return [m for m in re.finditer(r'"', masked)]


def p_lapki_without_outer(t: str):
    """Лапки „…“ без внешних ёлочек — ошибка (правило скилла post-check п. 9a).

    Лапки допустимы ТОЛЬКО как вложенные кавычки внутри «…». Если вокруг
    «…» нет, единственные кавычки должны быть ёлочками.
    Из реальной обратной связи (26.09.2026, Gerasimov): в формальном поле
    5 «Название лекции» стояло „всечеловеческий“ без внешних кавычек.
    """
    masked = re.sub(r"<[^>]+>", lambda m: " " * len(m.group(0)), t)
    hits = []
    for m in re.finditer("“", masked):
        open_idx = masked.rfind("„", 0, m.start())
        if open_idx < 0:
            hits.append(m)          # закрывающая без открывающей
            continue
        before, after = masked[:open_idx], masked[m.end():]
        inside = before.rfind("«") > before.rfind("»") and after.find("»") > -1
        if not inside:
            hits.append(m)
    for m in re.finditer("„", masked):          # одиночная открывающая
        if masked.find("“", m.end()) == -1:
            hits.append(m)
    hits.sort(key=lambda m: m.start())
    return hits


def p_entities_typo(t: str):
    return list(
        re.finditer(r"&(?:mdash|ndash|#8212|#8211|#151|#150);", t)
    )


def p_nested_guillemets(t: str):
    """Вторые «ёлочки» ВНУТРИ «ёлочек» — ошибка: вложенная цитата — „лапки“.

    Правило скилла `event-description` (разд. 3в п. 3) и `post-check` п. 9a:
    когда название целиком взято в «ёлочки», его внутренняя часть пишется
    в „лапках“: «Мифология науки: кричал ли Архимед „Эврика!“?».
    Даже если в источнике обе пары стоят ёлочками (ошибка 18.11.2026,
    прототип EXP-261206-gubin-mifologiya-nauki).

    Возвращает список псевдосовпадений по внутренним парам (позиция
    открывающей « … позиция после закрывающей »).

    Уровни вложенности чередуются, как в типографике: 1 — «ёлочки»,
    2 — „лапки“, 3 — снова «ёлочки». Поэтому ошибкой считаются пары,
    стоящие на ЧЁТНОМ уровне (2, 4, …): вторая пара должна быть „лапками“,
    а третья (внутри лапок) снова ёлочками — и это не ошибка.
    Уровень считаем по ВСЕМ кавычкам (« », „ “), а не только по ёлочкам,
    иначе вложенные лапки не участвовали бы в счёте.
    """
    masked = re.sub(r"<[^>]+>", lambda m: " " * len(m.group(0)), t)
    OPEN = "\u00ab\u201e"
    CLOSE = "\u00bb\u201c"
    stack = []                     # позиции открывающих кавычек
    out = []
    for m in re.finditer("[\u00ab\u00bb\u201e\u201c]", masked):
        ch = m.group(0)
        if ch in OPEN:
            stack.append(m.start())
        elif stack:
            op = stack.pop()
            level = len(stack) + 1     # 1 — внешняя пара, 2 — вложенная …
            # закрывающая кавычка должна быть парной к открывающей
            if ch == "\u00bb" and masked[op] == "\u00ab" and level % 2 == 0:
                out.append(_Span(op, m.end(), t[op:m.end()]))
    return out


def author_desc_lowercase(proto, sel=None) -> list:
    """Поле 7.4 «Описание автора» обязано начинаться с ЗАГЛАВНОЙ буквы.

    Правило скилла `event-description` (разд. 3, п. 7.4) и `post-check` п. 12:
    это самостоятельное описание в модальном окне, а не продолжение фразы
    после тире (там, в тексте аннотации, строчная — правильно).
    Ошибка 18.11.2026, прототипы EXP-2611xx/EXP-2612xx: во всех трёх 7.4
    начиналось со строчной («специалист в&nbsp;области…»).
    """
    out = []
    if not isinstance(proto, dict):
        return out
    for a in proto.get("authors") or []:
        for f in a.get("fields") or []:
            if str(f.get("n")) != "7.4":
                continue
            body = re.sub(r"^\s*(?:<[^>]+>\s*)*", "", f.get("value") or "")
            ch = body[:1]
            if ch and ch.isalpha() and ch == ch.lower():
                out.append(
                    "поле 7.4 у автора «%s» начинается со строчной («%s…») — "
                    "описание автора пишется с заглавной буквы"
                    % (a.get("name") or "?", body[:40]))
    return out


def fix_author_desc_capital(value: str) -> tuple:
    """Первая буква поля 7.4 — заглавная (механика --fix, правило 18.11.2026).

    Возвращает (значение, сколько_исправлено). Теги в начале
    (`<p>…`) сохраняются, меняется только первая буква.
    """
    if not isinstance(value, str):
        return value, 0
    m = re.match(r"^\s*(?:<[^>]+>\s*)*(\S)", value, re.S)
    if not m:
        return value, 0
    i = m.start(1)
    ch = value[i]
    if not ch.isalpha() or ch != ch.lower() or ch.upper() == ch:
        return value, 0
    return value[:i] + ch.upper() + value[i + 1:], 1


# --- правила, добавленные по обратной связи пользователя 28.09.2026 ----------

ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
         "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX")


class _Span:
    """Псевдосовпадение регулярного выражения: нужно только для отчёта."""

    def __init__(self, start, end, group=""):
        self._s, self._e, self._g = start, end, group

    def start(self):
        return self._s

    def end(self):
        return self._e

    def group(self, n=0):
        return self._g


def p_roman_spacing(t: str):
    """Римские цифры в номерах (Петра&nbsp;I, Екатерины&nbsp;II) требуют
    неразбиваемого пробела.

    Перед римской цифрой nbsp обязателен. После — только если дальше идёт
    слово или запятая («Петра&nbsp;I&nbsp;до», «Екатерины&nbsp;II,&nbsp;…»);
    после цифры точка, кавычка или конец фразы — там ничего не нужно.
    В URL и именах файлов правило не применяем.
    ИСКЛЮЧЕНИЕ (записано пользователем 29.09.2026): если перед цифрой стоит
    слово латиницей («GTA VI», «Grand Theft Auto VI»), это часть названия, а не
    римский номер, — правило не применяем. Русские номера всегда идут после
    кириллического слова.
    """
    pat = re.compile(
        r"(?<![A-Za-z0-9])(?:%s)(?![A-Za-z0-9])" % "|".join(ROMAN),
        re.UNICODE,
    )
    out = []
    for m in pat.finditer(t):
        before = t[m.start() - 1] if m.start() else ""
        after = t[m.end()] if m.end() < len(t) else ""
        if before in "-_/\\.:0123456789\u2013\u2212" or after in "-_/\\.:0123456789\u2013\u2212":
            continue                      # часть URL, имени файла, времени, диапазона (тире/дефис)
        if before == " " and re.search(
                r"[A-Za-z][A-Za-z-]*$", t[:m.start()].rstrip(SENT + " ")):
            continue                      # «GTA VI» — часть названия латиницей
        if before == SENT:
            if after == " " or (after and (after.isalpha() or after == ",")):
                if after != SENT:
                    out.append(m)
        else:
            out.append(m)
    return out


# Буквенные сокращения: ВНУТРИ ставим nbsp («и&nbsp;т.&nbsp;п.»), после
# последней точки — обычный пробел.


def p_abbrev_spacing(t: str):
    """Внутри буквенных сокращений («и т. п.», «т. е.», «и др.») — только
    неразбиваемые пробелы. Обычный пробел внутри — ошибка."""
    sep = r"[\s%s]" % SENT
    pats = [
        r"и%s+т\.%s+п\." % (sep, sep),
        r"и%s+т\.%s+д\." % (sep, sep),
        r"т\.%s+е\." % sep,
        r"т\.%s+п\." % sep,
        r"и%s+др\." % sep,
        r"см\.%s+т\.%s+е\." % (sep, sep),
    ]
    out = []
    for p in pats:
        for m in re.finditer(r"(?<![А-Яа-яЁё])%s(?![А-Яа-яЁё])" % p, t, re.UNICODE):
            base = m.start()
            for rel in re.finditer(r"\s", m.group(0)):
                a = base + rel.start()
                out.append(_Span(a, a + 1, " "))
    return out


def p_raw_nbsp_in_data(raw: str):
    """Настоящий U+00A0 в данных запрещён: в prototype.json неразбиваемый
    пробел записывается текстом `&nbsp;` (решение пользователя 28.09.2026),
    иначе его не видно глазами и он теряется при копировании.

    analyze() превращает его в sentinel, поэтому проверяем ИСХОДНЫЙ текст.
    """
    return [m for m in re.finditer("\u00A0", raw)]


def p_number_sign_space(t: str):
    """Между «№» и числом пробела НЕТ: «№180», не «№ 180» и не «№&nbsp;180».

    Урок прототипа ELT-56562 (29.11.2026): правило давно есть в скиллах
    `proofreading` (п. 2) и `post-check` (п. 3), но детерминированной проверки
    не было, а в аудите написали «№⍽180 — nbsp везде. OK.», хотя в тексте
    «Библиотеки №180 им. Н. Ф. Федорова» пробела нет и не нужно. Тег 20 ловит
    ЛЮБОЙ пробел после «№» (обычный и nbsp); --fix его убирает.
    """
    return [m for m in re.finditer(r"№([ \t%s]+)(?=\d)" % SENT, t)]


_AGE_RE = re.compile(r"(?<![\dA-Za-z])(0|[1-9]|1[0-8])\+(?!\d)", re.UNICODE)
_KIDS_RE = re.compile(
    r"для детей|детск|детям|детей|дети|школьник|семейн|дошколь|младш(?:ий|ие|их|ему)",
    re.IGNORECASE | re.UNICODE,
)
_NAUKA_RE = re.compile(r"NAUKA[ \t%s]*0\+" % SENT, re.IGNORECASE)


def _mask_non_text(s: str) -> str:
    """Заменить HTML-теги и URL пробелами той же длины, чтобы позиции
    совпадали с исходной строкой (плюс внутри атрибута/ссылки не возраст)."""
    s = re.sub(r"<[^>]*>", lambda m: " " * len(m.group(0)), s)
    s = re.sub(r"https?://\S+", lambda m: " " * len(m.group(0)), s)
    return s


def p_age_outside_field12(p: dict, sel=None):
    """Возраст («12+», «16+» …) в тексте описания/доп. информации — ошибка.

    Возраст живёт в поле 12. Исключения (правило пользователя 28.09.2026,
    `post-check` п. 11 и `event-description` п. 12): «18+» в доп. информации
    (мероприятие только для взрослых) и возраст для детской/школьной лекции —
    там пометка может быть частью текста.

    Урок ELT-56562 (29.11.2026): «12+» стояло в абзаце про стоимость
    и регистрацию, а аудит написал «возраст 12+ — только в поле 12. OK.».
    Тег 21 ловит эту ошибку механически; --fix возраст НЕ трогает — нужно
    решить, что пометка есть в поле 12, и убрать её вручную.
    """
    if sel is not None and not any(
        sel_block(sel, a) for a in ("desc", "extra", "annot")
    ):
        return []
    aud = field_value(p, "14") or ""
    desc = p.get("desc_html") or ""
    extra = "\n".join(p.get("extra_html") or [])
    kid = bool(
        _KIDS_RE.search(aud)
        or _KIDS_RE.search(_mask_non_text(desc))
        or _KIDS_RE.search(_mask_non_text(extra))
    )
    out = []
    checks = (("desc_html", "desc", "описании"),
              ("annot", "annot", "аннотации карточки"))
    for key, area, where in checks:
        raw = p.get(key) or ""
        if not raw or (sel is not None and not sel_block(sel, area)):
            continue
        masked = _NAUKA_RE.sub(lambda m: " " * len(m.group(0)),
                               _mask_non_text(raw))
        for m in _AGE_RE.finditer(masked):
            if kid:
                continue
            ctx = raw[max(0, m.start() - 55):m.end() + 55].replace("\n", " ")
            out.append((where, m.group(0), ctx))
    if sel is None or sel_block(sel, "extra"):
        for raw in p.get("extra_html") or []:
            if not raw:
                continue
            masked = _NAUKA_RE.sub(lambda m: " " * len(m.group(0)),
                                   _mask_non_text(raw))
            for m in _AGE_RE.finditer(masked):
                if kid or m.group(0) == "18+":
                    continue
                ctx = raw[max(0, m.start() - 55):m.end() + 55].replace("\n", " ")
                out.append(("доп. информации", m.group(0), ctx))
    return out


def frag(t: str, m) -> str:
    s = max(0, m.start() - 4)
    return "…" + t[s : m.end() + 4].replace("\n", " ").strip() + "…"


# ------------------------------------------- режим --fix (автоправки механики)

def _spans_fix(t: str, fragments=None):
    """Собирает список (start, end, replacement) механических правок nbsp/«ё».

    Работаем в sentinel-тексте (t), чтобы использовать те же правила, что и
    проверка: правки «один в один» совпадают с тем, что валидатор помечает
    ошибкой. Заменяем ТОЛЬКО однозначную механику, которую человек всё равно
    правит одинаково:
      * nbsp после однобуквенных предлогов/союзов — добавить;
      * nbsp после двухбуквенных («от/на/по/из/за/до/для/но/не») — убрать;
      * nbsp между числом и словом — добавить (с исключениями валидатора);
      * «двойной» nbsp вокруг числа — оставить левый, убрать правый;
      * инициалы и «NAUKA 0+» — добавить nbsp;
      * nbsp перед «—» — добавить, после «—» и у тире-интервала «–» — убрать;
      * «ё» в словах-инвариантах («пойдёт» → «пойдет») — убрать;
      * HTML-сущности тире (&mdash; и т.п.) — заменить символом;
      * пробел между «№» и числом — убрать («№180», урок ELT-56562);
      * сырой U+00A0 — заменяется на «&nbsp;» при обратной конвертации.

    НЕ авто-правим (нужен человек): наводки «название организации?», прямые
    кавычки, лапки, римские цифры, добавление «ё» по списку yo_words
    (категории 1–4 — смысл решает пользователь).

    ДОСЛОВНЫЕ ВСТАВКИ С «ЭЛЕМЕНТОВ» (`fragments` = verbatim_fragments) НЕ ТРОГАЕМ
    вообще: в них обычные пробелы — это каноничный вид чужого готового блока,
    и «причесывание» тире/nbsp ломает дословность (правило пользователя
    01.10.2026). Раньше --fix их правил, и блок автора расходился с оригиналом.
    """
    spans = []  # (start, end, replacement)
    vrange = verbatim_ranges(t, fragments)

    def add_remove(a, b, repl):
        if vrange and in_verbatim(a, vrange):
            return                      # дословная вставка с «Элементов»
        spans.append((a, b, repl))

    # nbsp после однобуквенного: заменить пробел-группу на один sentinel
    for m in p_nbsp_missing_after_one_letter(t):
        add_remove(m.end(1), m.end(), SENT)
    # nbsp после двухбуквенного: вернуть обычный пробел (последний символ m — sentinel)
    for m in p_nbsp_after_two_letter(t):
        add_remove(m.end() - 1, m.end(), " ")
    # число + обычный пробел + слово: добавить nbsp (последний символ m — пробел)
    for m in p_nbsp_missing_after_number(t):
        add_remove(m.end() - 1, m.end(), SENT)
    # двойной nbsp вокруг числа: убрать правый, оставить левый (число к слову ДО)
    for m in p_nbsp_double_number(t):
        add_remove(m.end() - 1, m.end(), " ")
    # инициалы: заменить все обычные пробелы внутри m на nbsp
    for m in p_nbsp_missing_initials(t):
        for i, ch in enumerate(m.group(0)):
            if ch == " ":
                add_remove(m.start() + i, m.start() + i + 1, SENT)
    # NAUKA 0+
    for m in p_nbsp_missing_nauka(t):
        for i, ch in enumerate(m.group(0)):
            if ch == " ":
                add_remove(m.start() + i, m.start() + i + 1, SENT)
    # nbsp перед «—»: заменить пробелы между словом и тире
    for m in p_nbsp_before_dash_missing(t):
        add_remove(m.start() + 1, m.end() - 1, SENT)
    # nbsp после «—»: убрать
    for m in p_nbsp_after_dash(t):
        add_remove(m.end() - 1, m.end(), " ")
    # nbsp у тире-интервала «–»: убрать со всех сторон
    for m in p_nbsp_around_en_dash(t):
        for i, ch in enumerate(m.group(0)):
            if ch == SENT:
                add_remove(m.start() + i, m.start() + i + 1, " ")
    # «ё» в словах-инвариантах — убрать (ё→е)
    for m in p_invariant_yo(t):
        add_remove(m.start(), m.end(), m.group(0).replace("ё", "е").replace("Ё", "Е"))
    # HTML-сущности тире → символ
    ENT_TYPO = {
        "&mdash;": "—", "&ndash;": "–",
        "&#8212;": "—", "&#8211;": "–",
        "&#151;": "—", "&#150;": "–",
    }
    for m in p_entities_typo(t):
        add_remove(m.start(), m.end(), ENT_TYPO.get(m.group(0).lower(), m.group(0)))
    # обычные пробелы ВНУТРИ буквенных сокращений («и т. п.» → «и&nbsp;т.&nbsp;п.»)
    for m in p_abbrev_spacing(t):
        add_remove(m.start(), m.end(), SENT)
    # вторые «ёлочки» внутри «ёлочек» → „лапки“ (вложенная цитата)
    for sp in p_nested_guillemets(t):
        add_remove(sp.start(), sp.start() + 1, "\u201e")
        add_remove(sp.end() - 1, sp.end(), "\u201c")
    # пробел между «№» и числом — убрать (урок ELT-56562). Заодно ставим
    # nbsp между числом и следующим словом: до удаления пробела правило
    # «число+слово» пропускало его как «число, привязанное к слову ДО».
    for m in p_number_sign_space(t):
        a, b = m.start(1), m.end(1)
        add_remove(a, b, "")
        patched = t[:a] + t[b:]
        for mm in p_nbsp_missing_after_number(patched):
            # регулярка ловит только ПОСЛЕДНЮЮ цифру числа («180» → «0 »),
            # поэтому отматываем к первой цифре и сравниваем с «№»
            i = mm.start()
            while i > a and patched[i - 1].isdigit():
                i -= 1
            if i == a and patched[a - 1] == "№":
                shift = b - a
                add_remove(mm.end() - 1 + shift, mm.end() + shift, SENT)

    # убираем вложенные/пересекающиеся правки, применяем «с конца»
    spans.sort(key=lambda s: s[0])
    chosen = []
    used_end = -1
    for sp in spans:
        if sp[0] >= used_end:
            chosen.append(sp)
            used_end = sp[1]
    return chosen


def apply_fixes(text_orig: str, fragments=None) -> tuple:
    """Применяет механические правки к ИСХОДНОМУ тексту (с «&nbsp;»).

    Возвращает (исправленный_текст, число_изменённых_фрагментов). Сырой
    U+00A0 при этом нормализуется к тексту «&nbsp;» (rule проекта).

    fragments — verbatim_fragments: диапазоны дословных вставок с
    «Элементов», внутри которых NOTHING не правится (см. _spans_fix).
    """
    t = analyze(text_orig)
    chosen = _spans_fix(t, fragments)
    if not chosen:
        return text_orig, 0
    for a, b, repl in sorted(chosen, key=lambda s: s[0], reverse=True):
        t = t[:a] + repl + t[b:]
    out = t.replace(SENT, "&nbsp;")
    return out, len(chosen)


def fix_document_text(text: str, fragments=None) -> tuple:
    return apply_fixes(text, fragments)


# Канон «Доп.информации»: после <br> — РОВНО одна пустая строка, то есть
# <br>\n\n и сразу за ней текст (либо конец строки). Всё остальное — лишние
# пустые строки, пробелы в конце строки или текст сразу после <br>.
# Правка съедает все пробелы и переводы строк после <br> и ставит канон,
# поэтому повторный запуск ничего не меняет.
BR_BAD = re.compile(r"<br>(?!\n\n(?:[^\n]|\Z))[ \t]*(?:\r?\n[ \t]*)*")


def fix_br_blank(text: str) -> tuple:
    """После каждого <br> в «Доп.информации» — пустая строка (правило скилла).

    <br> — это перенос строки ВНУТРИ абзаца, а не разделитель блоков, поэтому
    в исходнике после него читается продолжение того же абзаца. Пустая строка
    после <br> ничего не меняет в HTML, но делает исходник читаемым.

    Возвращает (текст, сколько_исправлено).
    """
    return BR_BAD.subn("<br>\n\n", text)


# «и ОНЛАЙН» в шапке описания: законное место — ТОЛЬКО первый абзац
# (дата/время/город/площадка). Во втором абзаце (название лекции или
# фестиваля) пометка — дубль (правило пользователя 07.11.2026, прототип
# Семихатова 18.11.2026: «… что нет» и&nbsp;ОНЛАЙН.»).
ONLINE_IN_HEAD_RE = re.compile(
    r"(?:&nbsp;|\u00A0|[ \t])*и(?:&nbsp;|\u00A0|[ \t])+ОНЛАЙН")


def _head_blocks(desc: str):
    """Абзацы шапки описания: всё до <KLBLOCK, разбитое по пустым строкам."""
    head = (desc or "").split("<KLBLOCK", 1)[0]
    return [b for b in re.split(r"\n\s*\n", head) if b.strip()]


def p_online_outside_first_para(proto: dict) -> list:
    """«ОНЛАЙН» во втором абзаце шапки описания -> [(текст абзаца), ...].

    Онлайн упоминается только в первом абзаце (после города и площадки);
    во втором абзаце шапки пометки быть не должно — это дубль.
    """
    blocks = _head_blocks((proto or {}).get("desc_html") or "")
    return [b for b in blocks[1:] if re.search(r"ОНЛАЙН", b)]


def p_online_fields_mismatch(proto: dict, sel=None, proto_dir: str = "") -> list:
    """Рассогласование «ОНЛАЙН» между описанием и полями 2/8.

    Пометка об онлайн-трансляции ставится ОДИНАКОВО в шапке описания
    (после города и площадки) и в полях 2 «Дата события» и 8 «Место».
    Краткая аннотация карточки (`annot`) в проверку НЕ входит. Урок
    24.11.2026 (`MM-261211-alipov-msk`): в описании «… Аудиториум и
    ОНЛАЙН», а в полях 2/8 пометки нет.

    Возвращает [(где, фрагмент), ...]. `_template` пропускаем: там
    «(и ОНЛАЙН)» в поле 8 — подсказка в шаблоне, а не событие.
    """
    if proto_dir == "_template":
        return []
    # Это СКВОЗНАЯ проверка: Partial --only проверяет только то, что просили.
    if sel is not None and not (
            sel_block(sel, "desc") and sel_field(sel, "2") and sel_field(sel, "8")):
        return []
    desc_online = "ОНЛАЙН" in ((proto or {}).get("desc_html") or "")
    out = []
    for n in ("2", "8"):
        v = field_value(proto or {}, n) or ""
        if ("ОНЛАЙН" in v) != desc_online:
            out.append(("поле %s" % n, v[:160] or "(пусто)"))
    return out


def p_nested_b_in_head(proto: dict) -> list:
    """Вложенные <b> в шапке описания -> [(текст абзаца), ...].

    Правило 20.10.2026 (прототип ZIL-4289705): один <b> на блок
    «автор + название», закрывается ТОЛЬКО после названия. Ошибка
    23.11.2026 (прототип TP-4318063 и ещё шесть ВДНХ): имя и название
    обёрнуты в два вложенных <b>, а имя стоит в именительном падеже.
    """
    blocks = _head_blocks((proto or {}).get("desc_html") or "")
    return [b for b in blocks[1:]
            if re.search(r"<b\b[^>]*>(?:(?!</b>).)*<b\b", b, re.S | re.I)]


def fix_online_head(text: str) -> tuple:
    """Убирает «и ОНЛАЙН» из абзацев шапки, кроме первого.

    Возвращает (текст, сколько_исправлено). Пустые строки-разделители
    (\\n\\n) сохраняются, поэтому блоки не склеиваются.
    """
    head, sep, tail = (text or "").partition("<KLBLOCK")
    if not sep:
        return text, 0
    core = head.rstrip("\r\n \t")
    trailing = head[len(core):] or "\n\n"
    blocks = re.split(r"\n\s*\n", core)
    n_all = 0
    for i, b in enumerate(blocks):
        if i == 0:
            continue
        b2, n = ONLINE_IN_HEAD_RE.subn("", b)
        n_all += n
        blocks[i] = b2
    if not n_all:
        return text, 0
    return "\n\n".join(blocks) + trailing + sep + tail, n_all



_KLBLOCK_RE = re.compile(r'<KLBLOCK', re.I)


def p_header_para_tags(t: str):
    """Все теги абзацев на месте (правило пользователя 03.12.2026, TP-4321847).

    Второй абзац шапки («Лекция <…>»Название».» / «Экскурсия-лекция …» и т.п.)
    обязан быть обёрнут в <p>…</p>, как и первый, и стоять перед
    <KLBLOCK .../>; голый текст между блочными тегами недопустим.
    """
    out = []
    if not isinstance(t, str):
        return out
    # work only on header area before KLBLOCK
    m = _KLBLOCK_RE.search(t)
    head = t[:m.start()] if m else t
    blocks = re.split(r"\n\s*\n", head.strip())
    # filter trailing empty
    blocks = [b for b in blocks if b.strip()]
    if len(blocks) >= 2:
        second = blocks[1].strip()
        if not second.startswith("<p"):
            out.append(second[:120])
    # bare text not inside any block tag in header
    # strip all tags; anything left in a block that isn't a tag-only block
    for b in blocks:
        s = b.strip()
        # remove leading/trailing block tags
        inner = re.sub(r"</?(?:p|ul|ol|li|blockquote)(?:\s[^>]*)?>", "", s).strip()
        if inner and not s.startswith("<") and not s.startswith("Лекция"):
            # bare text block
            pass
    return out

def check_br_blank(proto: dict, sel=None) -> list:
    """Ошибки «после <br> нет пустой строки» по блокам extra_html."""
    out = []
    blocks = proto.get("extra_html")
    if not isinstance(blocks, list):
        return out
    if sel is not None and not sel_block(sel, "extra"):
        return out
    for i, b in enumerate(blocks, 1):
        if not isinstance(b, str):
            continue
        n = len(BR_BAD.findall(b))
        if n:
            out.append(("ОШИБКА",
                        "после <br> нет ровно одной пустой строки (блок %d, %d шт.) — "
                        "добавьте пустую строку или запустите с --fix" % (i, n)))
    return out


_DASH_PARA_RE = re.compile(
    r'<p(?:\s[^>]*)?>\s*(?:&nbsp;|\u00A0)?\s*[—–−-](?:\s|&nbsp;|\u00A0)', re.S)


def p_extra_html_shape(proto: dict, sel=None) -> list:
    """extra_html должен быть списком абзацев, а не строкой.

    Ошибка 12.12.2026: extra_html был сохранён строкой; сборщик/рендер
    итерировал строку посимвольно и превратил «Доп. информацию» в сотни
    абзацев. Порог >15 абзацев после описания/зоны «Об авторе» — тревога
    (правило пользователя 12.12.2026).
    """
    if sel is not None and not sel_block(sel, "extra"):
        return []
    extra = proto.get("extra_html")
    out = []
    if isinstance(extra, str):
        out.append(("ERROR", "extra_html — строка, а не список абзацев; это ломает рендер (побуквенное разбиение). Храните список строк по абзацам/блокам."))
        parts = [x for x in re.split(r"\n\s*\n", extra.strip()) if x.strip()]
        if len(parts) > 15:
            out.append(("ERROR", "extra_html: %d абзацев после описания — подозрительно много (>15), проверьте структуру" % len(parts)))
        return out
    if extra is None:
        return []
    if not isinstance(extra, list):
        out.append(("ERROR", "extra_html должен быть списком строк, получен %s" % type(extra).__name__))
        return out
    n = len([x for x in extra if isinstance(x, str) and x.strip()])
    if n > 15:
        out.append(("ERROR", "extra_html: %d абзацев/блоков (>15) — подозрительно много, вероятно разбивка побуквенно/построчно. Проверьте структуру." % n))
    return out


def p_dash_list_paragraphs(proto: dict, sel=None) -> list:
    """Пункты перечисления, оставшиеся как `<p>— …</p>` вместо `<ul><li>`.

    В описании используются только абзацы `<p>` и списки `<ul><li>`;
    каждый пункт перечисления — отдельный `<li>`, пустые строки только
    между блоками (внутри `<ul>` их нет). Урок 24.11.2026: в трёх
    прототипах Алипова список из четырёх пунктов остался тире-абзацами,
    хотя соседние прототипы тот же список уже оформили через `<ul>`.
    """
    if sel is not None and not (sel_block(sel, "desc") or sel_block(sel, "extra")):
        return []
    areas = []
    if sel is None or sel_block(sel, "desc"):
        areas.append(("desc_html", proto.get("desc_html")))
    if sel is None or sel_block(sel, "extra"):
        for i, block in enumerate(proto.get("extra_html") or [], 1):
            areas.append(("extra_html[%d]" % i, block))
    out = []
    for where, block in areas:
        if not isinstance(block, str):
            continue
        for m in _DASH_PARA_RE.finditer(block):
            frag = block[max(0, m.start() - 20):m.end() + 90].replace("\n", " ")
            out.append((where, frag))
    return out


def p_split_info_paras(proto: dict) -> list:
    """Два соседних абзаца «Информация о лекции …» -> [(первый, второй), ...].

    Ошибка 23.11.2026 (прототипы TP-4306298, TP-4312127, TP-4314509,
    TP-4316212, TP-4317015): «… на сайте ВДНХ» и «… на TimePad» стояли
    двумя `<p class="small">`. По общему правилу 12.11.2026 все ссылки-
    источники именно об этом событии идут в ОДНОМ абзаце через `<br>` и
    пустую строку (образец — опубликованная 449455). Общая информация
    о площадке/организаторе — отдельный абзац, её не трогаем.
    """
    extra = (proto or {}).get("extra_html")
    if not isinstance(extra, list):
        return []
    out = []
    for a, b in zip(extra, extra[1:]):
        if not (isinstance(a, str) and isinstance(b, str)):
            continue
        if (a.lstrip().startswith('<p class="small">')
                and b.lstrip().startswith('<p class="small">')
                and re.search(r"Информация о(?:&nbsp;|\u00A0|\s)лекции", a)
                and re.search(r"Информация о(?:&nbsp;|\u00A0|\s)лекции", b)):
            out.append((a, b))
    return out


# --- Оформление автора: три дефекта, найденные 23.11.2026 (TP-4316212) ---

# Две точки подряд, в том числе разделённые закрывающими тегами (`.</i>.`).
DOUBLE_DOT_RE = re.compile(r"(?<!\.)\.(?:</[^>]+>)*\.(?!\.)")


def p_double_dot(t: str):
    """Две точки подряд в видимом тексте (типично `.</i>.`) -> match-объекты.

    Ошибка 23.11.2026: в трёх прототипах ВДНХ хвостовой абзац об авторе
    заканчивался «…</i>.» — лишняя точка осталась после закрывающего тега.
    Тройная точка (многоточие) не ловится: это корректный знак.
    """
    return list(DOUBLE_DOT_RE.finditer(t or ""))


def visible_text(s: str) -> str:
    """Текст без HTML-тегов и сущностей, с нормальными пробелами (для сравнений)."""
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = re.sub(r"&nbsp;|&#160;|&#xa0;|\u00a0", " ", s, flags=re.I)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def author_name_re(name: str):
    """Регулярка для точного имени «Имя Фамилия» с любыми nbsp/пробелами."""
    parts = [re.escape(p) for p in (name or "").split() if p]
    if not parts:
        return None
    return re.compile(r"(?:&nbsp;|&#160;|\u00a0|[ \t])+".join(parts))


def is_bold_italic(raw: str, start: int, end: int) -> bool:
    """Находится ли фрагмент [start,end) внутри `<b>…<i>…</i>…</b>`.

    Важна именно вложенность: `<b><i>Имя</i></b>` и `<b><i>Имени</i> «Название»</b>`
    верны, а `<i>Имя</i>` без жирного или `<b>Имя</b>` без курсива — нет.
    """
    before = raw[:start]
    opens = list(re.finditer(r"<b\b[^>]*>", before))
    if not opens:
        return False
    closes = list(re.finditer(r"</b\s*>", before))
    last_open = opens[-1].start()
    last_close = closes[-1].start() if closes else -1
    if last_close > last_open:
        return False
    if not re.search(r"<i\b[^>]*>", before[last_open:]):
        return False
    after = raw[end:]
    m_i = re.search(r"</i\s*>", after)
    m_b = re.search(r"</b\s*>", after)
    if m_i is None:
        return False
    return m_b is None or m_i.start() < m_b.start()


def author_desc_duplicates(proto: dict, sel=None) -> list:
    """Повтор описания автора из поля 7.4 в desc_html -> [(имя, описание, n)].

    Правило пользователя 23.11.2026: если полное описание автора уже есть
    в тексте описания (с выделениями), дублировать его в конце не нужно.
    Проверяем ТОЛЬКО дословный повтор (нормализованный текст 7.4 встречается
    в desc_html два и более раза) — это однозначная механика. Частичные
    совпадения («почти то же самое») остаются на человеческий проход.
    """
    if sel is not None and not sel_block(sel, "desc"):
        return []
    desc = (proto or {}).get("desc_html") or ""
    if not desc:
        return []
    frag_txt = [visible_text(x).lower() for x in (proto or {}).get("verbatim_fragments") or []
                if isinstance(x, str)]
    dn = visible_text(desc).lower()
    out = []
    for a in (proto or {}).get("authors") or []:
        for f in a.get("fields") or []:
            if str(f.get("n")) != "7.4":
                continue
            d = visible_text(f.get("value") or "").rstrip(" .").lower()
            if len(d) < 15 or any(d in ft for ft in frag_txt):
                continue
            cnt, pos = 0, 0
            while True:
                i = dn.find(d, pos)
                if i < 0:
                    break
                cnt += 1
                pos = i + len(d)
            if cnt >= 2:
                out.append((a.get("name") or "", d, cnt))
    return out


def author_mentions_unhighlighted(proto: dict, sel=None) -> list:
    """Упоминания имени автора в desc_html без `<b><i>…</i></b>`.

    Правило пользователя 23.11.2026: «в любом случае, если есть дополнительное
    упоминание автора в тексте, нужны выделения». Ищем точное имя из карточки
    автора (склонённые формы человек проверяет по чек-листу post-check).
    Дословные вставки verbatim_fragments не трогаем.
    """
    if sel is not None and not sel_block(sel, "desc"):
        return []
    desc = (proto or {}).get("desc_html") or ""
    if not desc:
        return []
    vrange = _raw_verbatim_ranges(desc, (proto or {}).get("verbatim_fragments"))
    out = []
    for a in (proto or {}).get("authors") or []:
        name = (a.get("name") or "").strip()
        rx = author_name_re(name)
        if rx is None:
            continue
        for m in rx.finditer(desc):
            if vrange and in_verbatim(m.start(), vrange):
                continue
            if is_bold_italic(desc, m.start(), m.end()):
                continue
            ctx = desc[max(0, m.start() - 60):m.end() + 90].replace("\n", " ")
            out.append((name, ctx))
    return out


def author_inflected_mentions(proto: dict, sel=None) -> list:
    """Склонённые формы фамилии автора без выделения — НАВОДКА (тег 16а).

    Точное имя «Имя Фамилия» ловится проверкой 16. Здесь ищем фамилию с любым
    окончанием («Сурдиным», «Щепкина»), чтобы не пропустить упоминание в
    косвенном падеже. Склонённая форма часто встречается и в названии
    организации («Проекты Дробышевского») — такие вхождения внутри «…»
    пропускаем. Проверка намеренно НЕ блокирующая: решение за человеком.
    """
    if sel is not None and not sel_block(sel, "desc"):
        return []
    desc = (proto or {}).get("desc_html") or ""
    if not desc:
        return []
    vrange = _raw_verbatim_ranges(desc, (proto or {}).get("verbatim_fragments"))
    quotes = []
    for qm in re.finditer(r"«", desc):
        qend = desc.find("»", qm.end())
        if qend != -1:
            quotes.append((qm.start(), qend + 1))
    out = []
    for a in (proto or {}).get("authors") or []:
        surname = (a.get("name") or "").split()[-1:] or []
        if not surname or len(surname[0]) < 4:
            continue
        stem = re.escape(surname[0][:max(4, len(surname[0]) - 2)])
        rx = re.compile(r"\b" + stem + r"[а-яёА-ЯЁ]*\b")
        for m in rx.finditer(desc):
            if vrange and in_verbatim(m.start(), vrange):
                continue
            if any(a0 <= m.start() < b0 for a0, b0 in quotes):
                continue
            if is_bold_italic(desc, m.start(), m.end()):
                continue
            ctx = desc[max(0, m.start() - 55):m.end() + 75].replace("\n", " ")
            out.append((a.get("name") or "", m.group(0), ctx))
    return out


def _author_char_stem(a: dict) -> str:
    """Основа первого Significant слова описания автора из поля 7.4."""
    for f in (a or {}).get("fields") or []:
        if str(f.get("n")) == "7.4":
            words = re.findall(r"[А-Яа-яЁё]{6,}", visible_text(f.get("value") or ""))
            if words:
                # 8 букв, чтобы «экскурсовод» не путать с «Экскурсия/экскурсии»
                return words[0][:8].lower()
    return ""


def _author_surname_re(name: str):
    parts = (name or "").split()
    if not parts or len(parts[-1]) < 4:
        return None
    return re.compile(r"\b" + re.escape(parts[-1][:max(4, len(parts[-1]) - 2)])
                      + r"[а-яёА-ЯЁ]*\b")


def is_italic_at(raw: str, start: int, end: int) -> bool:
    """Находится ли фрагмент [start,end) внутри `<i>…</i>`."""
    before = raw[:start]
    opens = list(re.finditer(r"<i\b[^>]*>", before))
    if not opens:
        return False
    closes = list(re.finditer(r"</i\s*>", before))
    last_open = opens[-1].start()
    last_close = closes[-1].start() if closes else -1
    if last_close > last_open:
        return False
    return bool(re.search(r"</i\s*>", raw[end:]))


def _raw_verbatim_ranges(t: str, fragments) -> list:
    """Диапазоны дословных вставок в СЫРОМ HTML (позиции совпадают с t).

    Общая `verbatim_ranges()` работает с текстом после `analyze()` (там
    `&nbsp;` заменён на однобайтовый маркер), поэтому для проверок по сырому
    `desc_html` нужны диапазоны именно в нём.
    """
    ranges = []
    for frag in fragments or []:
        f = str(frag)
        variants = {f, f.replace("&nbsp;", "\u00a0"), f.replace("\u00a0", "&nbsp;")}
        for v in variants:
            if not v:
                continue
            start = 0
            while True:
                i = t.find(v, start)
                if i < 0:
                    break
                ranges.append((i, i + len(v)))
                start = i + len(v)
    return ranges


def author_char_not_italic(proto: dict, sel=None) -> list:
    """Характеристика автора рядом с упоминанием, но без `<i>…</i>`.

    Урок пользователя 29.11.2026, прототип TP-4288588: «Узнаем вместе на
    экскурсии-лекции экскурсовода Центра … Александра Локалова» — имя
    выделено `<b><i>`, а характеристика «экскурсовода…» осталась без курсива.
    Правило «характеристика курсивом в КАЖДОМ упоминании» действует и на
    склонённые формы. Дословные вставки не трогаем.
    """
    if sel is not None and not sel_block(sel, "desc"):
        return []
    desc = (proto or {}).get("desc_html") or ""
    if not desc:
        return []
    vrange = _raw_verbatim_ranges(desc, (proto or {}).get("verbatim_fragments"))
    out = []
    for a in (proto or {}).get("authors") or []:
        stem = _author_char_stem(a)
        srx = _author_surname_re(a.get("name") or "")
        if not stem or srx is None:
            continue
        name_pos = [m.start() for m in srx.finditer(desc)]
        if not name_pos:
            continue
        crx = re.compile(r"\b" + re.escape(stem) + r"[а-яёА-ЯЁ]*\b", re.I)
        for m in crx.finditer(desc):
            if vrange and in_verbatim(m.start(), vrange):
                continue
            if is_italic_at(desc, m.start(), m.end()):
                continue
            if not any(abs(m.start() - p) <= 180 for p in name_pos):
                continue
            ctx = desc[max(0, m.start() - 60):m.end() + 90].replace("\n", " ")
            out.append((a.get("name") or "", m.group(0), ctx))
    return out


def author_desc_paragraph_duplicate(proto: dict, sel=None) -> list:
    """Абзац «Имя — характеристика», если характеристика уже есть в анонсе.

    Урок пользователя 29.11.2026, прототип TP-4288588: «<b><i>Александр
    Локалов</i></b>&nbsp;— <i>экскурсовод центра …</i>.» дублировал ту же
    информацию, что уже была в тексте анонса («экскурсовода Центра …»),
    и был удалён. Поле 7.4 и блок автора при этом остаются.
    """
    if sel is not None and not sel_block(sel, "desc"):
        return []
    desc = (proto or {}).get("desc_html") or ""
    if not desc:
        return []
    vrange = _raw_verbatim_ranges(desc, (proto or {}).get("verbatim_fragments"))
    out = []
    for a in (proto or {}).get("authors") or []:
        stem = _author_char_stem(a)
        name = (a.get("name") or "").strip()
        if not stem or not name:
            continue
        crx = re.compile(r"\b" + re.escape(stem) + r"[а-яёА-ЯЁ]*\b", re.I)
        for pm in re.finditer(r"<p\b[^>]*>(.*?)</p>", desc, re.S):
            if vrange and in_verbatim(pm.start(1), vrange):
                continue
            vis = visible_text(pm.group(1))
            if not vis.lower().startswith(name.lower()):
                continue
            if not re.match(re.escape(name) + r"\s*[—–-]\s*\S+", vis):
                continue
            if not crx.search(vis):
                continue
            if any(not (pm.start(1) <= m.start() < pm.end(1))
                   and not (vrange and in_verbatim(m.start(), vrange))
                   for m in crx.finditer(desc)):
                out.append((name, vis[:160]))
    return out


def fix_proto_values(proto: dict, sel=None) -> tuple:
    """Применяет автоправки к строковым значениям prototype.json.

    Возвращает (новый_дикt, сколько_полей_изменено). Правки применяются к
    каждому значению ОТДЕЛЬНО (как и проверка по полям), чтобы не задевать
    границы между полями в склеенном текке.

    sel — выборка --only: None — правим всё, иначе только выбранные области
    и номера полей (частичная правка).

    Дословные вставки из `verbatim_fragments` (готовые блоки с «Элементов»)
    передаются в apply_fixes и потому остаются нетронутыми во ВСЕХ полях,
    включая поля автора 7.4 и block_html.
    """
    changed = 0
    fragments = proto.get("verbatim_fragments") if isinstance(proto, dict) else None

    def fix_str(s):
        nonlocal changed
        if not isinstance(s, str) or not s.strip():
            return s
        fx, n = apply_fixes(s, fragments)
        if n:
            changed += 1
            return fx
        return s

    def want_block(area, key):
        if sel is None:
            return True
        return sel_block(sel, area)

    p2 = dict(proto)
    for f in p2.get("fields") or []:
        if "value" in f and (sel is None or sel_field(sel, str(f.get("n")))):
            f["value"] = fix_str(f["value"])
    for key, area in (("title", "title"), ("annot", "annot"),
                      ("lecturer", "lecturer"), ("desc_html", "desc"),
                      ("photo_file", "authors")):
        if key in p2 and want_block(area, key):
            if key == "desc_html" and isinstance(p2[key], str):
                # «и ОНЛАЙН» — только в первом абзаце шапки (правило 07.11.2026)
                fixed, n = fix_online_head(p2[key])
                if n:
                    changed += 1
                p2[key] = fix_str(fixed)
            else:
                p2[key] = fix_str(p2[key])
    extra = p2.get("extra_html")
    if isinstance(extra, list) and want_block("extra", "extra_html"):
        fixed = []
        for x in extra:
            if isinstance(x, str):
                x, n = fix_br_blank(fix_str(x))
                if n:
                    changed += 1
            fixed.append(x)
        p2["extra_html"] = fixed
    for a in p2.get("authors") or []:
        want = sel is None or sel_block(sel, "authors")
        if want and "name" in a:
            a["name"] = fix_str(a["name"])
        for f in a.get("fields") or []:
            if "value" in f and (want or sel_field(sel, str(f.get("n")))):
                val = fix_str(f["value"])
                if str(f.get("n")) == "7.4":
                    val, n = fix_author_desc_capital(val)
                    if n:
                        changed += 1
                f["value"] = val
        if "block_html" in a and (want or sel_field(sel, "7.4")):
            a["block_html"] = fix_str(a["block_html"])
        # Поле 7.7 у нового автора = image://eltevents/ + имя файла из 7.6
        if (not a.get("on_elementy")
                and (want or sel_field(sel, "7.7") or sel_field(sel, "7.6"))):
            fields = a.get("fields") or []
            by_n = {str(f.get("n")): f for f in fields}
            f76, f77 = by_n.get("7.6"), by_n.get("7.7")
            fname = str((f76 or {}).get("value") or "").strip()
            if fname:
                wantv = "image://eltevents/" + fname
                if f77 is None:
                    newf = {"n": "7.7", "name": "Ссылка на фотографию",
                            "value": wantv}
                    if f76 is not None:
                        fields.insert(fields.index(f76) + 1, newf)
                    else:
                        fields.append(newf)
                    changed += 1
                elif str(f77.get("value") or "").strip() != wantv:
                    f77["value"] = wantv
                    changed += 1
    return p2, changed


# ------------------------------------------------- режим --json (сам прототип)

# Области частичной проверки/правки (--only). Ключ — служебное имя области,
# значение — синонимы, которые понимает командная строка.
AREA_ALIASES = {
    "fields": ("fields", "поля", "формальные"),
    "title": ("title", "заголовок"),
    "annot": ("annot", "аннотация"),
    "lecturer": ("lecturer", "лектор"),
    "desc": ("desc", "description", "описание", "текст"),
    "extra": ("extra", "доп", "допинфо", "допинформация"),
    "authors": ("authors", "author", "автор", "авторы"),
    # notes — заметки ведущего прототипа; они ПЕЧАТАЮТСЯ на странице
    # прототипа, поэтому проверяются наравне с остальным текстом
    # (ошибка 30.09.2026: в notes попал разбор «ё» с неверными вердиктами).
    "notes": ("notes", "заметки", "примечание", "примечания", "комментарий"),
}
_AREA_BY_ALIAS = {a: k for k, names in AREA_ALIASES.items() for a in names}


def parse_only(spec):
    """Разбор --only «desc,extra,7.4» -> (areas, nums) либо None.

    В areas — имена ОБЛАСТЕЙ (см. AREA_ALIASES), в nums — номера формальных
    полей и полей автора («2», «6.3», «7.4»). Пусто — проверяем всё.
    Неизвестный элемент списка — понятная ошибка, а не молчаливая проверка
    не того (молча проверять не то опаснее, чем остановиться).
    """
    if not spec:
        return None
    areas, nums = set(), set()
    for tok in re.split(r"[,\s]+", str(spec).strip()):
        if not tok:
            continue
        low = tok.lower()
        if low in _AREA_BY_ALIAS:
            areas.add(_AREA_BY_ALIAS[low])
        elif re.fullmatch(r"\d+(?:\.\d+)*", tok):
            nums.add(tok)
        else:
            print("НЕПОНЯТНЫЙ элемент --only: «%s».\nДопустимо: области %s"
                  " или номера полей (2, 6.3, 7.4)."
                  % (tok, ", ".join(sorted(AREA_ALIASES))))
            sys.exit(2)
    if not areas and not nums:
        return None
    return areas, nums


def sel_field(sel, n) -> bool:
    """Входит ли формальное поле с номером n в выборку --only."""
    areas, nums = sel
    if nums and n in nums:
        return True
    return bool(areas) and "fields" in areas and not nums


def sel_block(sel, area) -> bool:
    """Входит ли текстовый блок (title/annot/lecturer/desc/extra) в выборку.

    Если указаны ТОЛЬКО номера полей (например --only 7.4), блоки не берутся:
    пользователь просил конкретное поле, а не весь прототип.
    """
    areas, nums = sel
    return bool(areas) and area in areas


def sel_authors(sel) -> bool:
    """Брать ли блок автора (поля 7.1–7.6 и block_html)."""
    areas, nums = sel
    if areas and "authors" in areas:
        return True
    return bool(nums) and any(n.split(".")[0] == "7" for n in nums)


def proto_text(p: dict, sel=None) -> str:
    """Весь текст прототипа, который видит пользователь: формальные поля,
    заголовок, аннотация карточки, описание, доп. информация, авторский блок.

    Собираем ОТ САМОГО JSON, а не вручную: ручной список уже упускал блоки
    (аннотацию карточки, описание автора) — и ошибки в них проходили незамеченными.

    Значения полей разделяем строкой «=====» и НЕ подписываем номерами полей:
    иначе номер склеивается со значением и даёт ложные срабатывания правил nbsp
    («2.1 06 октября» превращается в пару «1» + «06»).

    sel = (areas, nums) из --only: None — берём ВСЁ. Иначе берём только
    выбранные области/поля (частичная проверка и частичный --fix).
    """
    SEP = "====="
    parts = [SEP]

    def add(s):
        if s and str(s).strip():
            parts.append(str(s).strip())
            parts.append(SEP)

    if sel is None:
        def field_ok(n):
            return True
    else:
        def field_ok(n):
            return sel_field(sel, str(n))
    for f in p.get("fields") or []:
        if field_ok(f.get("n")):
            add(f.get("value"))
    for area, key in (("title", "title"), ("annot", "annot"),
                      ("lecturer", "lecturer"), ("desc", "desc_html")):
        if sel is None or sel_block(sel, area):
            add(p.get(key))
    if sel is None or sel_block(sel, "extra"):
        for x in p.get("extra_html") or []:
            add(x)
    if sel is not None and not sel_authors(sel):
        return "\n".join(parts)
    aus = p.get("authors")
    if not isinstance(aus, list) or not aus:
        aus = [p["author"]] if isinstance(p.get("author"), dict) else []
    for a in aus:
        want_block = sel is None or sel_block(sel, "authors")
        if want_block:
            add(a.get("name"))
        for f in a.get("fields") or []:
            n = str(f.get("n"))
            if want_block or sel_field(sel, n):
                add(f.get("value"))
        # block_html — это HTML-форма поля 7.4, берём вместе с ним
        if want_block or sel_field(sel, "7.4"):
            add(a.get("block_html"))
    return "\n".join(parts)


def field_value(p: dict, n: str) -> str:
    for f in p.get("fields") or []:
        if f.get("n") == n:
            return f.get("value") or ""
    return ""


def binding_index(hour: int, minute: int) -> str:
    """Индекс времени поля 1 «Привязка» (скилл event-description, разд. 3, п. 1).

    Одна цифра по часу: 12 часов и раньше — «0», 13…20 часов — «час − 12»,
    21 час и позже — «9».

    Вторая цифра (минуты) дописывается ТОЛЬКО для времени 13:00–20:59:
    :00 — не дописывается, до :30 — «4», ровно :30 — «6», после :30 — «8».
    Вне этого диапазона минуты в привязке не участвуют.

    Примеры: 19:00 → …7; 19:30 → …76; 19:45 → …78; 11:30 → …0; 22:45 → …9.
    """
    if hour <= 12:
        head = "0"
    elif hour <= 20:
        head = str(hour - 12)
    else:
        head = "9"
    if not (13 <= hour <= 20) or minute == 0:
        return head
    return head + ("4" if minute < 30 else ("6" if minute == 30 else "8"))


def binding_hint(hh: int, mm: int) -> str:
    """Пояснение к ожидаемой второй цифре привязки (для сообщения об ошибке)."""
    if not (13 <= hh <= 20):
        return "для этого времени вторая цифра не ставится"
    if mm == 0:
        return "начало ровно в час — минуты не дописываются"
    return "минуты: до :30 — 4, ровно :30 — 6, после :30 — 8"


def check_binding(p: dict):
    """Проверка поля 1 «Привязка» по prototype.json. Возвращает
    [(уровень, сообщение), ...]: уровень 'ОШИБКА' или 'НАВОДКА'."""
    out = []
    v = field_value(p, "1").strip()
    if not v:
        out.append(("ОШИБКА", "нет поля 1 «Привязка» "
                    "(если время начала известно — поле обязательно)"))
        return out
    date_iso = (p.get("date_iso") or "")[:10]
    tm = (p.get("time_start") or "").strip()[:5]
    if not date_iso or not re.match(r"^\d{2}:\d{2}$", tm):
        out.append(("НАВОДКА", "в JSON нет date_iso/time_start — "
                    "привязку «%s» проверить нечем" % v))
        return out
    try:
        d = datetime.date(*map(int, date_iso.split("-")))
    except Exception:
        out.append(("НАВОДКА", "не разобралась дата события «%s»" % date_iso))
        return out
    hh, mm = int(tm[:2]), int(tm[3:5])
    idx = binding_index(hh, mm)
    padded = "%04d.%02d.%02d" % (d.year, d.month, d.day)
    # ведущие нули в дате — наводка, а не ошибка: сверяем все варианты записи
    variants = [padded,
                "%04d.%d.%02d" % (d.year, d.month, d.day),
                "%04d.%02d.%d" % (d.year, d.month, d.day),
                "%04d.%d.%d" % (d.year, d.month, d.day)]
    if v == padded + idx:
        return out
    if v in [x + idx for x in variants[1:]]:
        out.append(("НАВОДКА", "дата в привязке «%s» без ведущих нулей — "
                    "сверить формат с «Элементами» (обычно %s)" % (v, padded)))
        return out
    if any(v.startswith(x) for x in variants):
        out.append(("ОШИБКА", "индекс времени в привязке «%s» != «%s» "
                    "(начало %s; %s)" % (v, idx, tm, binding_hint(hh, mm))))
    else:
        out.append(("ОШИБКА", "привязка «%s» не соответствует дате события "
                    "(для начала в %s ожидалось %s)" % (v, tm, padded + idx)))
    return out


# Зал/аудитория/этаж — это помещение, а не площадка-организация. Слово
# «Аудиториум» (название площадки) НЕ ловим: после «аудитори» должен идти
# именно «я/и/ю» и граница слова (правило пользователя 23.11.2026).
ROOM_IN_PLACE = re.compile(
    r"(?<!\w)(?:зал|аудитори[яию]|этаж(?:а|е)?|кабинет|комнат[аы]|помещени[еяи])(?!\w)",
    re.I,
)


def p_room_in_place(p: dict, sel=None) -> list:
    """Помещение в полях 2/8 или в первом абзаце шапки описания.

    Возвращает [(где, фрагмент, найденное слово), ...]. Зал/аудитория
    относятся к адресу (поле 13 и блок адреса «Доп. информации»), а не
    к дате/месту и не к шапке (урок `TP-4314755`, 23.11.2026).
    """
    out = []
    for n in ("2", "8"):
        if sel is not None and not sel_field(sel, n):
            continue
        v = field_value(p, n)
        m = ROOM_IN_PLACE.search(v) if v else None
        if m:
            out.append(("поле %s" % n, v, m.group(0)))
    if sel is None or sel_block(sel, "desc"):
        head = p.get("desc_html") or ""
        first = re.split(r"</p>", head, maxsplit=1)[0]
        first = re.sub(r"<[^>]+>", "", first)
        first = first.replace("&nbsp;", " ").replace(NBSP_SYM, " ").strip()
        m = ROOM_IN_PLACE.search(first)
        if m:
            out.append(("первый абзац шапки", first[:160], m.group(0)))
    return out


def main() -> None:
    args = [a for a in sys.argv[1:] if a]
    if not args:
        print(__doc__)
        sys.exit(2)
    fix_mode = False
    if "--fix" in args:
        fix_mode = True
        args = [a for a in args if a != "--fix"]
    only = None
    if "--only" in args:
        i = args.index("--only")
        if i + 1 >= len(args):
            print("после --only нужен список: области (desc, extra, authors) "
                  "и/или номера полей (2, 6.3, 7.4)")
            sys.exit(2)
        only = args[i + 1]
        args = [a for j, a in enumerate(args) if j not in (i, i + 1)]
    sel = parse_only(only)
    json_mode = False
    proto = None
    if args[0] in ("--json", "-j"):
        if len(args) < 2:
            print("укажите путь к prototype.json")
            sys.exit(2)
        args = [args[1]] + args[2:]
    # Файл .json разбираем ВСЕГДА как JSON-прототип, даже без --json:
    # иначе он читается как сырой текст, и кавычки/эскейпы JSON дают
    # сотни ложных срабатываний (урок 19.10.2026). --json оставлен
    # для совместимости со старыми командами.
    if args[0].endswith(".json"):
        json_mode = True
        with io.open(args[0], encoding="utf-8") as f:
            proto = json.load(f)
        if sel is not None:
            print("ЧАСТИЧНАЯ ПРОВЕРКА (--only %s): берём только выбранные поля. "
                  "Перед показом пользователю нужен ПОЛНЫЙ прогон." % only)
        orig = proto_text(proto, sel)
        if fix_mode:
            proto, n_fields = fix_proto_values(proto, sel)
            if n_fields:
                with io.open(args[0], "w", encoding="utf-8") as fw:
                    json.dump(proto, fw, ensure_ascii=False, indent=2)
                orig = proto_text(proto, sel)
                print("--fix: авто-правки в %d полях %s" % (n_fields, args[0]))
            else:
                print("--fix: авто-правок не потребовалось: %s" % args[0])
    else:
        orig = load(args[0])
        if fix_mode:
            fx, n = apply_fixes(orig)
            if n:
                with io.open(args[0], "w", encoding="utf-8") as fw:
                    fw.write(fx)
                orig = fx
                print("--fix: авто-правки в %d фрагментах %s" % (n, args[0]))
            else:
                print("--fix: авто-правок не потребовалось: %s" % args[0])
    t = analyze(orig)

    # Дословные вставки с «Элементов» (готовый блок/текст копируется как есть,
    # без переоформления типографики): правила nbsp/«ё»/тире по ним не выдаём.
    vrange = []
    if json_mode and isinstance(proto, dict):
        vrange = verbatim_ranges(t, proto.get("verbatim_fragments"))

    hard = []
    warns = []

    def display(segment):
        """Для вывода: обратно превращаем sentinel nbsp в «&nbsp;»."""
        return segment.replace(SENT, "&nbsp;")

    def emit(tag, msg, m, *, is_warn=False):
        if vrange and hasattr(m, "start") and in_verbatim(m.start(), vrange):
            return
        (warns if is_warn else hard).append(
            (tag, msg, ctx(t, m.start()), frag(t, m), display)
        )

    for m in p_nbsp_missing_after_one_letter(t):
        emit("1", "нет nbsp после однобуквенного «%s»" % m.group(1), m)
    for m in p_nbsp_after_two_letter(t):
        emit("2", "nbsp после «%s» — нельзя" % m.group(1), m)
    for m in p_nbsp_missing_after_number(t):
        emit("1a", "нет nbsp между числом и словом", m)
    for m in p_nbsp_double_number(t):
        emit("1d", "nbsp с обеих сторон числа — число привязано к обоим соседним словам, запрещено", m)
    for m in p_nbsp_missing_initials(t):
        emit("1b", "нет nbsp между инициалами/инициалом и фамилией", m)
    for m in p_nbsp_missing_nauka(t):
        emit("1c", "частное правило: ожидается «NAUKA&nbsp;0+» (nbsp между NAUKA и числом)", m)
    for m in p_nbsp_before_dash_missing(t):
        emit("3", "нет nbsp ПЕРЕД «—»", m)
    for m in p_nbsp_after_dash(t):
        emit("4", "nbsp ПОСЛЕ «—» — нельзя", m)
    for m in p_nbsp_around_en_dash(t):
        emit("5", "nbsp рядом с тире-интервалом «–» — нельзя", m)
    for m in p_block_breaks(t):
        emit("1i", "нет пустой строки между блоками — абзацы склеятся "
             "(после </p>/</ul>/</blockquote> перед блочным тегом нужен "
             "\\n\\n, не слитно и не одним переносом)", m)
    for m in p_header_para_tags(t):
        emit("1k", "теги абзацев на месте: второй абзац шапки "
             "(Лекция … «Название».) должен быть обёрнут в "
             "<p>…</p>, перед <KLBLOCK …/>", m)
    for m in p_blockquote_bare_paragraphs(t):
        emit("1j", "голый абзац внутри <blockquote> — обернуть в <p>…</p> "
             "(каждый абзац цитаты — блочный тег; при публикации переносы "
             "теряются и абзацы склеятся в один)", m)
    for m in p_invariant_yo(t):
        emit("6", "«ё» в слове-инварианте — убрать", m)
    invariant_starts = {m.start() for m in p_invariant_yo(t)}
    for m in p_all_yo(t):
        if m.start() not in invariant_starts:
            emit("6b", "буква «ё» в тексте — нужен вердикт аудита: по умолчанию «ё» не ставим; оставить только при закрытом основании (смыслоразличительная пара е/ё, фамилия/иностранное слово по правилу, слово из yo_words кат.3–4/явного исключения). Массовая замена ё→е запрещена — править точечно по вердикту", m, is_warn=True)
    for m in p_notes_yo_audit(t):
        emit("6a", "разбор/аудит буквы «ё» — убрать из текста прототипа", m)

    # notes — техзаметки ведущего, но они ПЕЧАТАЮТСЯ на странице прототипа,
    # поэтому проверяем их ОТДЕЛЬНО от типографики: обычные правила nbsp/тире
    # к ним не применяются (это не текст для читателя), а вот «ё»-инварианты
    # и разбор «ё» с вердиктами — да, они видны пользователю.
    # Ошибка 30.09.2026: в notes попало «пройдет» → «пройдёт».
    if json_mode and isinstance(proto, dict):
        notes_raw = proto.get("notes") or ""
        if notes_raw and (sel is None or sel_block(sel, "notes")):
            for m in p_invariant_yo(analyze(notes_raw)):
                hard.append((
                    "6e",
                    "«ё» в слове-инварианте в notes — убрать (notes видны на странице)",
                    notes_raw[max(0, m.start() - 40):m.end() + 40],
                    m.group(0),
                    display,
                ))
    for m in p_entities_typo(t):
        emit("7", "сущность тире в HTML (использовать символ —/–)", m)
    for m in p_org_name_warning(t):
        emit("8", "nbsp между обычными словами (название организации?)", m, is_warn=True)
    for m in p_straight_quotes(t):
        emit("9", 'прямые кавычки " — заменить на «»/„“', m, is_warn=True)
    for m in p_lapki_without_outer(t):
        emit("9a", "лапки „…“ без внешних ёлочек — заменить на «…»", m)
    for m in p_nested_guillemets(t):
        emit("9b", "вторые «ёлочки» внутри «ёлочек» — вложенная цитата "
             "пишется „лапками“", m)
    for m in p_roman_spacing(t):
        emit("1f", "римская цифра без nbsp с обеих сторон («Петра&nbsp;I&nbsp;до»)", m)
    for m in p_abbrev_spacing(t):
        emit("1g", "внутри сокращения обычный пробел — нужен nbsp («и&nbsp;т.&nbsp;п.»)", m)
    for m in p_raw_nbsp_in_data(orig):
        # позиция — в исходном тексте, поэтому контекст строим из orig
        s = max(0, m.start() - 30)
        seg = orig[s: m.end() + 30].replace("\n", " ")
        hard.append(("1h", "настоящий U+00A0 в данных — писать текстом «&nbsp;»",
                     seg, seg, lambda x: x.replace("\u00A0", "<U+00A0>")))
    if json_mode and (sel is None or sel_field(sel, "1")):
        for level, msg in check_binding(proto):
            (hard if level == "ОШИБКА" else warns).append(
                ("1e", msg, "", msg, display)
            )
    if json_mode and isinstance(proto, dict):
        # «ОНЛАЙН» в описании и в полях 2/8 — одна и та же пометка (урок 24.11.2026)
        pid_dir = os.path.basename(os.path.dirname(os.path.abspath(args[0])))
        for where, fragment in p_online_fields_mismatch(proto, sel, pid_dir):
            hard.append((
                "19",
                "«ОНЛАЙН» есть в описании, но отсутствует в %s (или наоборот) — "
                "пометка об онлайн-трансляции ставится одинаково в шапке "
                "описания и в полях 2 «Дата события» / 8 «Место»; аннотация "
                "карточки (annot) не проверяется" % where,
                fragment, fragment, display,
            ))
        # Зал/аудитория не в полях 2/8 и не в шапке (урок TP-4314755)
        for where, fragment, word in p_room_in_place(proto, sel):
            msg = ("помещение «%s» в %s — зал/аудитория/этаж пишутся только "
                   "в адресе (поле 13 и блок адреса), а не в дате/месте "
                   "и не в шапке" % (word, where))
            hard.append(("17", msg, fragment[:160], fragment[:160], display))
        # Знак «№» пишется слитно с номером (урок ELT-56562)
        for m in p_number_sign_space(t):
            emit("20", "пробел между «№» и числом — пишем слитно «№180»; "
                 "уберите вручную или запустите с --fix", m)
        # Возраст — только в поле 12, в т.ч. не в абзаце стоимости/регистрации
        if sel is None or any(sel_block(sel, a) for a in ("desc", "extra", "annot")):
            for where, age, fragment in p_age_outside_field12(proto, sel):
                hard.append((
                    "21",
                    "возраст «%s» в %s — у недетской лекции он указывается "
                    "ТОЛЬКО в поле 12; уберите и из абзаца стоимости "
                    "и регистрации (проверьте, что поле 12 заполнено)"
                    % (age, where),
                    fragment, fragment, display,
                ))
    if json_mode:
        # «Доп.информация»: после каждого <br> — пустая строка (правило скилла)
        for level, msg in check_br_blank(proto, sel):
            hard.append(("1f", msg, "", msg, display))
        # Пункты перечисления тире в <p> — только <ul><li> (урок 24.11.2026)
        if sel is None or sel_block(sel, "desc") or sel_block(sel, "extra"):
            for where, fragment in p_dash_list_paragraphs(proto, sel):
                hard.append((
                    "18",
                    "пункт перечисления в %s оформлен тире в <p> — каждый пункт "
                    "списка пишется <li> внутри <ul> (пустые строки только "
                    "между блоками, не внутри списка)" % where,
                    fragment[:160], fragment[:200], display,
                ))
        # Ссылки-источники об этом событии — одним абзацем (правило 12.11.2026)
        if sel is None or sel_block(sel, "extra"):
            for kind, msg in p_extra_html_shape(proto, sel):
                hard.append(("32", msg, "extra_html", "extra_html", display))

            for a, b in p_split_info_paras(proto):
                msg = ("ссылки «Информация о лекции …» даны в двух абзацах "
                       "«Доп. информации» — объедините в один "
                       "`<p class=\"small\">…<br>⏎⏎…</p>` (образец — 449455)")
                hard.append(("13", msg, a[:160].replace("\n", " "),
                             (a + " | " + b)[:200].replace("\n", " "), display))
        # Стандарт оформления проектов Дробышевского (тег 31, образец 451032)
        if sel is None or sel_block(sel, "extra") or sel_block(sel, "desc"):
            for where, fragment, msg in fondnauk_standard(proto, sel):
                hard.append(("31", msg + " — %s" % where,
                             fragment[:160].replace("\n", " "),
                             fragment[:200].replace("\n", " "), display))
    if json_mode and isinstance(proto, dict):
        # Автор с on_elementy обязан иметь фото (урок TP-4211635)
        for msg in author_photo_problems(proto):
            hard.append(("7a", msg, "", msg, display))
        # Каждому автору — своя карточка, а не общая (урок TP-4317348)
        for label, names in combined_author_cards(proto):
            msg = ("карточка автора объединяет несколько имен (%s: «%s») — "
                   "каждому автору своя карточка в `authors` со своими "
                   "полями 7.1–7.6 и `block_html`" % (label, names))
            hard.append(("30", msg, names, names, display))
        # Поле 7.7 «Ссылка на фотографию» у нового автора (14.12.2026)
        if (sel is None or sel_block(sel, "authors")
                or sel_field(sel, "7.7") or sel_field(sel, "7.6")):
            for msg, is_err in author_photo_link_problems(proto):
                if is_err:
                    hard.append(("33", msg, "", msg, display))
                else:
                    warns.append(("33", msg, "", msg, display))
        # Поле 7.4 «Описание автора» — с заглавной буквы (правило 18.11.2026)
        for msg in author_desc_lowercase(proto, sel):
            hard.append(("7b", msg, "", msg, display))
        # «и ОНЛАЙН» — только в первом абзаце шапки (правило 07.11.2026)
        if sel is None or sel_block(sel, "desc"):
            for block in p_online_outside_first_para(proto):
                hard.append((
                    "11",
                    "«ОНЛАЙН» во втором абзаце шапки описания — онлайн "
                    "упоминается только в первом абзаце (после города и "
                    "площадки); уберите вручную или запустите с --fix",
                    block[:160].replace("\n", " "),
                    block[:160].replace("\n", " "),
                    display,
                ))
            for block in p_nested_b_in_head(proto):
                hard.append((
                    "12",
                    "вложенные <b> в шапке описания — один <b> на блок "
                    "«автор + название», закрывается после названия; "
                    "имя автора — в родительном падеже",
                    block[:160].replace("\n", " "),
                    block[:160].replace("\n", " "),
                    display,
                ))
        # Двойная точка в видимом тексте (правило 23.11.2026)
        for m in p_double_dot(t):
            emit("14", "две точки подряд — оставьте одну (часто «.</i>»)", m)
        # Оформление автора: дубль описания и упоминания без выделений
        for name, d, cnt in author_desc_duplicates(proto, sel):
            msg = ("описание автора «%s» уже есть в тексте описания (%d раза) "
                   "— уберите дублирующий абзац в конце" % (name, cnt))
            hard.append(("15", msg, d, d, display))
        for name, context in author_mentions_unhighlighted(proto, sel):
            msg = ("упоминание автора «%s» без выделений — имя жирным курсивом "
                   "<b><i>…</i></b>, регалии курсивом <i>…</i>" % name)
            hard.append(("16", msg, context, context, display))
        for name, form, context in author_inflected_mentions(proto, sel):
            msg = ("склонённая форма «%s» имени «%s» без выделения — проверить "
                   "(если это упоминание автора, выделить <b><i>…</i></b>)"
                   % (form, name))
            warns.append(("16а", msg, context, context, display))
        # Характеристика курсивом в КАЖДОМ упоминании и запрет дубля (29.11.2026)
        for name, form, context in author_char_not_italic(proto, sel):
            msg = ("характеристика автора «%s» («%s») без курсива — "
                   "в каждом упоминании регалии выделяются <i>…</i>"
                   % (name, form))
            hard.append(("22", msg, context, context, display))
        for name, vis in author_desc_paragraph_duplicate(proto, sel):
            msg = ("абзац «%s…» дублирует характеристику автора «%s», "
                   "уже приведённую в тексте анонса — удалите абзац"
                   % (vis, name))
            hard.append(("23", msg, vis, vis, display))
        # Урок PM-besm-6 (29.11.2026): цена без сведений о карте, адрес без
        # лишнего nbsp после номера, этаж и номер входа по правилам адреса.
        for where, fragment in pushkin_card_in_price(proto, sel):
            hard.append((
                "24",
                "сведения о Пушкинской карте в %s — в информацию о цене "
                "не включаем ни возможность, ни невозможность оплаты; "
                "оставьте только стоимость и ссылку на билет" % where,
                fragment, fragment, display,
            ))
        # Урок PM-feofan (29.11.2026): нет метро — карту ставим сразу после
        # адреса; телефон — только +7(999)999-99-99, без скобок «(916) 008-…».
        if sel is None or sel_block(sel, "extra"):
            for where, fragment in empty_transit_line(proto, sel):
                hard.append((
                    "28",
                    "%s: строка «Проезд» без метро/маршрута — карту ставим "
                    "сразу после адреса, без отдельного пункта «Проезд»" % where,
                    fragment, fragment, display,
                ))
            for where, phone, expected in bad_phone_format(proto, sel):
                hard.append((
                    "29",
                    "%s: телефон «%s» не в формате «%s» — пишем "
                    "+7(999)999-99-99 без пробелов и nbsp" % (where, phone, expected),
                    phone, phone, display,
                ))
    for m in p_nbsp_after_number_before_funcword(t):
        emit("25", "nbsp после числа перед служебным словом — пишем обычный "
             "пробел («КПП №1 по», «15:55 до 16:30»)", m)
    for m in p_ordinal_floor(t):
        emit("26", "порядковое окончание у этажа — пишем «2&nbsp;этаж» "
             "без окончания, с nbsp после числа", m)
    for m in p_entrance_letter_plain(t):
        emit("27", "буква-номер входа без nbsp — пишем «вход&nbsp;«А»»", m)

    # Слова для проверки «ё» из tools/yo_words.txt (пополняемый список)
    try:
        yo_list = load_yo_list(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yo_words.txt"))
    except FileNotFoundError:
        yo_list = {}

    # категория 1 — проверить конкретную форму, не нужна ли «ё» (наводка)
    for m, w in _find_yo_forms(t, yo_list.get(1, [])):
        emit("6a", "по списку yo_words: «%s» — проверить, не нужна ли „ё“" % m.group(0), m, is_warn=True)
    # категория 2 — проверить во всех формах (наводка)
    for m, w in _find_yo_forms(t, yo_list.get(2, []), all_forms=True):
        emit("6b", "по списку yo_words: «%s» — проверить во всех формах, не нужна ли „ё“" % m.group(0), m, is_warn=True)
    # категория 3 — всегда с «ё» в этой форме (ошибка)
    for m, w in _find_yo_forms(t, yo_list.get(3, [])):
        emit("6c", "по списку yo_words: «%s» — здесь всегда нужна „ё“" % m.group(0), m)
    # категория 4 — всегда с «ё» во всех формах (ошибка, по основе слова)
    for m, w in _find_yo_forms(t, yo_list.get(4, []), all_forms=True):
        emit("6d", "по списку yo_words: «%s» — всегда нужна „ё“ (во всех формах)" % m.group(0), m)

    print("=== ОШИБКИ (исправить обязательно) ===")
    if not hard:
        print("нет")
    for tag, msg, c, f, disp in hard:
        print("%s  %-52s :: %s" % ("ОШИБКА", msg, disp(c)))
        print("        найден фрагмент: %s" % disp(f))
    print()
    print("=== НАВОДКИ (проверить вручную по post-check) ===")
    if not warns:
        print("нет")
    for tag, msg, c, f, disp in warns:
        print("%-9s %-52s :: %s" % ("НАВОДКА", msg, disp(c)))
        print("        фрагмент: %s" % disp(f))

    yo = p_all_yo(t)
    already = set(m.start() for m in p_invariant_yo(t))
    extra_yo = [m for m in yo if m.start() not in already]
    print()
    print("=== СПРАВОЧНО: все «ё» в тексте (проверить каждую по скиллу) ===")
    if not yo:
        print("нет")
    for m in yo:
        lbl = "ИНВАРИАНТ" if m.start() in already else "Проверить"
        print("%-10s «%s» :: %s" % (lbl, m.group(0), ctx(t, m.start()).replace(SENT, "&nbsp;")))

    print()
    if hard:
        print(
            "РЕЗУЛЬТАТ: найдено ошибок %d, наводок %d — исправить и прогнать заново."
            % (len(hard), len(warns))
        )
        sys.exit(1)
    if warns or yo:
        print("РЕЗУЛЬТАТ: ошибок нет, наводок %d (проверить вручную)." % len(warns))
        sys.exit(0)
    print("РЕЗУЛЬТАТ: ошибок нет, наводок нет.")


def ctx(t: str, start: int, span: int = 48) -> str:
    s = max(0, start - span // 2)
    return t[s : s + span].replace("\n", "\\n")


if __name__ == "__main__":
    main()