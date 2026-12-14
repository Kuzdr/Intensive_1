# -*- coding: utf-8 -*-
"""Проверка валидности скиллов «Научного календаря».

Запускается из-под PowerShell ПЕРЕД КАЖДЫМ КОММИТОМ и после запуска
проекта/новой сессии (обязательное правило проекта, см. AGENTS.md).
Проверяет детерминированно:

1. в каждом каталоге `.opencode/skills/*` есть файл `SKILL.md`;
2. YAML-frontmatter (`name:`, `description:` между строками `---`) валиден
   (парсится штатным YAML-парсером, без ошибок синтаксиса); есть
   `name:` и `description:`, и `name` совпадает с именем каталога скилла;
3. все упоминаемые в `SKILL.md` локальные пути (`tools/…`,
   `reference/…`, `data/…`, `.opencode/…`) указывают на существующие
   файлы (сначала относительно папки скилла, затем корня проекта);
4. YAML-файлы упомянутых путей читаются (нет поломанной структуры);
5. МЕХАНИКА `tools/check_prototype.py` не ломает дословные вставки:
   режим `--fix` не правит текст внутри `verbatim_fragments`
   (регрессия 29.09.2026 — блок автора с «Элементов» расходился с оригиналом);
6. МЕХАНИКА кнопки ID источника: `build.py` распознаёт числовой ID
   в адресе сайта-источника и не берёт ID там, где его нет
   («Элементы», ВДНХ, Timepad, Архэ — правило 30.09.2026, сайты
   ВДНХ);
7. МЕХАНИКА правил nbsp: списки однобуквенных и двухбуквенных слов
   проверяются ВСЕХ регистров, включая заглавные «В тени…», «А вы…»
   (регрессия 30.09.2026, прототипы TP-4190696 и TP-4190703);
8. МЕХАНИКА абзацев описания: между блоками (</p>, </ul>, </blockquote>
   и следующим блочным тегом) обязана быть пустая строка — слитный
   `</p><p>` склеивает абзацы (урок TP-4211635, 19.10.2026);
9. МЕХАНИКА фото автора: у автора с on_elementy=true поле photo
   обязано быть заполнено (урок TP-4211635: на опубликованной странице
   у автора не было фото);
10. МЕХАНИКА вложенных кавычек: вторые «ёлочки» внутри «ёлочек» —
   ошибка, `--fix` переводит их в „лапки“ (ошибка 18.11.2026,
   EXP-261206: название с цитатой внутри);
11. МЕХАНИКА поля 7.4: «Описание автора» начинается с заглавной буквы,
   `--fix` поднимает первую букву (ошибка 18.11.2026, три прототипа
   «Экспериментаниума»).
 12. МЕХАНИКА дедупликации обхода: одно событие из двух источников
    (Timepad + сайт) распознаётся по дате и заголовку/автору, а реестр
    с BOM читается и не перезаписывается пустым (урок 22.11.2026);
 13. МЕХАНИКА оформления автора: двойная точка, дубль описания из поля
     7.4 в desc_html и упоминания имени без `<b><i>…</i></b>` ловятся
     валидатором (урок 23.11.2026, прототип TP-4316212);
 14. МЕХАНИКА помещения в дате/месте: зал/аудитория/этаж в полях 2 и 8
     и в первом абзаце шапки ловятся, а площадка «Аудиториум» и адрес
     не ловятся (урок 23.11.2026, прототип TP-4314755);
 15. МЕХАНИКА чтения страницы «Элементов»: карточки из блока «Ближайшие
     события» отсекаются, дата берётся только из шапки своего события,
     образцы до 01.03.2026 помечаются как слишком старые
     (урок 23.11.2026, страница 449173 и чужой `sublink2` 450833);
 16. МЕХАНИКА полной даты в афише на стыке лет: `<div class='hdates'>
     14.01.2027</div>` разбирается наравне с `hdates short_date`,
     явный год из афиши/шапки важнее года в тексте описания
     (урок 23.11.2026, событие 450765);
 17. МЕХАНИКА списков: пункт перечисления, оставшийся тире в `<p>`,
     ловится валидатором (тег 18), а генератор Medio Modo собирает
     тире-абзацы в `<ul><li>` (урок 24.11.2026, прототипы Алипова);
 18. МЕХАНИКА «ОНЛАЙН»: пометка в описании должна совпадать с полями
     2 и 8 (тег 19), а генератор Medio Modo добавляет её и в поля
     (урок 24.11.2026, `MM-261211-alipov-msk`);
 19. МЕХАНИКА общего Timepad-реестра: ID извлекается из ключа и URL,
     сверка идёт через префиксы лекториев, прототип с Timepad-источником
     узнаётся по ID, прошедшие даты удаляются (урок 26.11.2026);
 20. МЕХАНИКА «второй границы» Timepad: прошедшие в начале ленты
     пропускаются, стоп — на прошедшем после блока будущих, метки
     «позавчера/назад» важнее календарной даты (урок 26.11.2026, КЦ ЗИЛ).
 21. МЕХАНИКА обязательной сверки до вывода в таблицу: кандидат проверяется
     по нашему сайту (data/events.json) и прототипам, близкие названия с той
     же датой ловятся (урок 28.11.2026, 4102509 → «Элементы» 450561);
 22. МЕХАНИКА дедупликации прототипов: ссылка-источник совпадает только
     целиком, `.../piter` не считается ссылкой `.../piter-dop`
     (урок 28.11.2026, MM-261220-drobyshevskij-piter и «Элементы» 450967);
 23. МЕХАНИКА знака «№»: между ним и числом не бывает пробела (обычного
     или `&nbsp;`), `--fix` убирает его (урок 29.11.2026, ELT-56562);
 24. МЕХАНИКА возраста: «12+» в описании/доп. информации ловится, «18+»
     в доп. информации и возраст детской лекции — нет (урок ELT-56562);
 25. МЕХАНИКА характеристики автора: регалии без курсива в упоминании
     (тег 22) и дубль абзаца «Имя — характеристика», если она уже есть
     в анонсе (тег 23), ловятся; «Экскурсия» не путается с «экскурсовод»
     (урок 29.11.2026, прототип TP-4288588);
  26. МЕХАНИКА цены и адреса: сведения о Пушкинской карте в абзаце цены
      (тег 24), лишний nbsp после числа перед служебным словом (тег 25),
      «2-й этаж» вместо «2&nbsp;этаж» (тег 26) и «вход «А»» без nbsp
      (тег 27) ловятся, правильные варианты — нет (урок PM-besm-6).
 27. МЕХАНИКА карты и телефона: строка «Проезд» только с картой, без
     метро (тег 28), и телефон не в формате `+7(999)999-99-99` (тег 29) ловятся
     (урок PM-feofan, комментарий пользователя 29.11.2026);
 28. МЕХАНИКА цены «открытая лекция/трансляция/занятие» и добровольного
     взноса: без числовой суммы это «Бесплатно», числовая цена важнее,
     а прочерк в данных ловится проверкой согласованности
     (урок 451009, комментарий пользователя 30.11.2026).

Требует PyYAML (проверка YAML детерминированным парсером, а не «на глаз»).

Использование:

    python -X utf8 tools\\check_skills.py

Код возврата: 0 — всё ОК, 1 — найдены проблемы (коммитить нельзя).
"""
import os
import re
import sys
import types

try:
    import yaml
except ImportError:
    yaml = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)          # scrape.py импортирует orderlib из корня
SKILLS_DIR = os.path.join(ROOT, ".opencode", "skills")

# Пути, которые ищем в тексте SKILL.md (локальные, не URL)
PATH_TOKEN = re.compile(
    r"(?:tools|reference|data|\.opencode)[/\\][A-Za-z0-9_.+\-/\\]+"
)
# Символы, которые не могут стоять в конце пути (мусор из предложения)
TRAIL = ".,;:()\"'`*«»"


def norm(p: str) -> str:
    """`tools\\x` → `tools/x`, срезаем концевые знаки препинания."""
    p = p.replace("\\", "/").strip()
    return p.rstrip(TRAIL)


def parse_frontmatter(text: str):
    """Возвращает (meta, error). meta — dict из YAML-шапки между первыми
    `---`/`---`, error — текст ошибки YAML-парсинга или None."""
    if not text.startswith("---"):
        return {}, "нет YAML-frontmatter (файл не начинается с `---`)"
    end = text.find("\n---", 4)
    if end == -1:
        return {}, "не найдена закрывающая строка `---`"
    body = text[4:end]
    if yaml is None:
        return {}, "не установлен PyYAML (`python -X utf8 -m pip install pyyaml`)"
    try:
        meta = yaml.safe_load(body)
    except yaml.YAMLError as e:
        return {}, "YAML невалиден: %s" % e
    if not isinstance(meta, dict):
        return {}, "YAML-frontmatter должен быть словарём (получено %s)" % type(meta).__name__
    return meta, None


def check_skill(dir_path: str) -> list:
    """Проверяет один скилл. Возвращает список проблем (пустой — ОК)."""
    problems = []
    name = os.path.basename(dir_path)
    md = os.path.join(dir_path, "SKILL.md")
    if not os.path.isfile(md):
        return ["нет файла SKILL.md в %s" % name]

    with open(md, encoding="utf-8") as f:
        text = f.read()
    if text.startswith("\ufeff"):
        text = text[1:]  # снимаем BOM (некоторые редакторы его дописывают)

    meta, yerr = parse_frontmatter(text)
    if yerr:
        problems.append(yerr)
    else:
        if not meta.get("name"):
            problems.append("в frontmatter нет `name`")
        elif meta["name"] != name:
            problems.append("`name` (%s) != имя каталога (%s)" % (meta["name"], name))
        if not meta.get("description"):
            problems.append("в frontmatter нет `description`")

    for raw in PATH_TOKEN.findall(text):
        p = norm(raw)
        if not p:
            continue
        full = os.path.join(dir_path, p)
        if os.path.exists(full):
            if p.endswith((".yaml", ".yml", ".json")) and os.path.isfile(full):
                try:
                    open(full, encoding="utf-8").close()
                except OSError as e:
                    problems.append("путь %s: не читается (%s)" % (p, e))
            continue
        full = os.path.join(ROOT, p)
        if os.path.exists(full):
            continue
        problems.append("путь %s не найден (ни в скилле %s, ни в корне)" % (p, name))
    return problems


def check_verbatim_fix() -> list:
    """--fix не должен трогать дословные вставки (verbatim_fragments).

    Готовый блок с «Элементов» вставляется как есть: обычные пробелы внутри
    него — норма, и «причёсывание» тире/nbsp ломает дословность.
    """
    problems = []
    path = os.path.join(ROOT, "tools", "check_prototype.py")
    if not os.path.isfile(path):
        return problems
    import importlib.util
    spec = importlib.util.spec_from_file_location("_cp_mech", path)
    cp = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(cp)
    except Exception as e:                       # noqa: BLE001
        return ["tools/check_prototype.py не импортируется: %s" % e]
    frag = ["кафедры естественно-научных и гуманитарных дисциплин"]
    # «15 минут» и «6 книгах» — обычная пара число+слово: --fix обязан
    # поставить nbsp. «15 и» — служебное слово (тег 25, урок PM-besm-6),
    # nbsp перед «и» ставить НЕЛЬЗЯ, поэтому старый тест про "&nbsp;и"
    # устарел 29.11.2026 и заменён на проверку обычных случаев.
    text = ("<p>Лекция 3&nbsp;октября про 15 минут и о 6 книгах. Факультет "
            + frag[0] + ".</p>")
    out, _n = cp.apply_fixes(text, frag)
    if frag[0] not in out:
        problems.append("--fix исказил дословный фрагмент (verbatim_fragments)")
    if "&nbsp;минут" not in out or "&nbsp;книгах" not in out:
        problems.append("--fix перестал править nbsp вне дословных фрагментов")
    if "&nbsp;и" in out:
        problems.append("--fix поставил лишний nbsp перед служебным «и» после числа")
    return problems


def check_nbsp_case() -> list:
    """Правила nbsp после однобуквенных/двухбуквенных — ВСЕ РЕГИСТРЫ.

    Регрессия 30.09.2026 (прототипы TP-4190696 «В тени космических
    гигантов» и TP-4190703): списки ONE_LETTER/TWO_LETTER записаны в
    нижнем регистре, и без re.IGNORECASE заглавные «В тени…», «А вы…»
    не проверялись — ошибка проходила валидатор молча.
    """
    problems = []
    path = os.path.join(ROOT, "tools", "check_prototype.py")
    if not os.path.isfile(path):
        return problems
    import importlib.util
    spec = importlib.util.spec_from_file_location("_cp_case", path)
    cp = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(cp)
    except Exception as e:                       # noqa: BLE001
        return ["tools/check_prototype.py не импортируется: %s" % e]

    nb = "\u00a0"
    cases = [
        # (текст, ожидаем ошибку, комментарий)
        ("В тени космических гигантов", True, "заглавная «В» + обычный пробел"),
        ("в тени космических гигантов", True, "строчная «в» + обычный пробел"),
        ("В" + nb + "тени космических гигантов", False, "после «В» уже nbsp"),
        ("А вы знаете", True, "заглавная «А» + обычный пробел"),
        ("А" + nb + "вы знаете", False, "после «А» уже nbsp"),
        ("Космос и косметика", True, "«и» + обычный пробел"),
        ("Космос и" + nb + "косметика", False, "после «и» уже nbsp"),
        ("На лекции вы узнаете", False, "после «На» обычный пробел — верно"),
        ("На" + nb + "лекции вы узнаете", True, "после «На» nbsp запрещён"),
        ("на" + nb + "лекции вы узнаете", True, "после «на» nbsp запрещён"),
        ("Но" + nb + "это не так", True, "после «Но» nbsp запрещён"),
        ("Но это не так", False, "после «Но» обычный пробел — верно"),
        ("По" + nb + "1762 год", True, "после «По» nbsp запрещён"),
        ("по 1762 год", False, "после «по» обычный пробел — верно"),
    ]
    for text, want_hit, comment in cases:
        norm = cp.analyze(text)
        hit = (bool(cp.p_nbsp_missing_after_one_letter(norm))
               or bool(cp.p_nbsp_after_two_letter(norm)))
        if hit != want_hit:
            problems.append("nbsp-правило для %r дало ошибку=%s, ожидалось %s (%s)"
                            % (text, hit, want_hit, comment))
    return problems


def check_mm_nbsp_generation() -> list:
    """Генератор Medio Modo: nbsp после однобуквенных и перед числом.

    Урок 28.11.2026 (прототип `MM-261220-nikita-obraztsov-spb`): в
    `nbsp_normalize()` списки были нижнего регистра и требовали букву после
    слова, поэтому «В Советском…», «с 1991», «с 31», «с 2» проходили без
    nbsp, а валидатор их ловил уже в готовом прототипе.
    """
    import importlib.util

    problems = []
    path = os.path.join(ROOT, "tools", "mm_prototype.py")
    if not os.path.isfile(path):
        return ["нет tools/mm_prototype.py"]
    spec = importlib.util.spec_from_file_location("_mm_nbsp", path)
    mm = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mm)
    except Exception as e:                       # noqa: BLE001
        return ["tools/mm_prototype.py не импортируется: %s" % e]
    cases = [
        ("В Советском Союзе", "В&nbsp;Советском Союзе",
         "заглавная «В» в начале абзаца"),
        ("Спойлер: с 1991 по 2008", "Спойлер: с&nbsp;1991&nbsp;по 2008",
         "однобуквенное «с» перед годом; число+слово по общему правилу"),
        ("выросла с 31 до 72", "выросла с&nbsp;31&nbsp;до 72",
         "однобуквенное «с» перед числом; число+слово по общему правилу"),
        ("месяц — с 2 до 7", "месяц&nbsp;— с&nbsp;2&nbsp;до 7",
         "однобуквенное «с» после тире; число+слово по общему правилу"),
    ]
    for src, want, comment in cases:
        got = mm.nbsp_normalize(src)
        if want not in got:
            problems.append("генератор не поставил nbsp в %r: %r (%s)"
                            % (src, got, comment))
    if "по&nbsp;1762" in mm.nbsp_normalize("по 1762 год"):
        problems.append("двухбуквенное «по» не должно получать nbsp перед числом")
    return problems


def check_source_ids() -> list:
    """Кнопка ID источника распознаётся только там,
    где ID есть (и не берёт лишних кнопок).

    Правило пользователя 30.09.2026: у сайтов ВДНХ есть
    числовой ID в адресе, но кнопка его не была.
    """
    problems = []
    path = os.path.join(ROOT, "build.py")
    if not os.path.isfile(path):
        return problems
    import importlib.util
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)          # build.py импортирует protolib
    spec = importlib.util.spec_from_file_location("_build_mech", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:                   # noqa: BLE001
        return ["build.py не импортируется: %s" % e]
    cases = [
        ("https://elementy.ru/events/449133/Ekskursiya_lektsiya",
         ("449133", "Элементы")),
        ("https://vdnh.ru/events/3930/", ("3930", "ВДНХ")),
        ("https://cosmos-vdnh.timepad.ru/event/4190121/",
         ("4190121", "Timepad")),
        ("https://arche.ru/events/12345", ("12345", "Архэ")),
        ("https://arhe.msk.ru/?post_type=tribe_events&p=157528",
         ("157528", "Архэ")),
        ("https://lectory2.ru/#lecture_1003", ("1003", "Живой город")),
    ]
    for url, want in cases:
        got = tuple(mod.source_num_id(url))
        if got != want:
            problems.append("source_num_id(%s) = %r, ожидалось %r"
                            % (url, got, want))
    for url in ("https://vdnh.ru/places/maket-kosmicheskogo-korablya-buran/",
                "https://vdnh.ru/",
                "https://arhe.msk.ru/",
                "https://lectory2.ru/",
                "https://polymus.ru/events/detail/novgorod"):
        if mod.source_num_id(url)[0] is not None:
            problems.append("source_num_id(%s) выдал лишний ID" % url)
    return problems


def check_yo_mertvec() -> list:
    """«мертвец» — НИКОГДА не через «ё» (правило пользователя 07.10.2026).

    Ударение на последний слог («мертвЕц», «мертвецА») — ё взяться
    неоткуда. Проверяем обе стороны: слово с «ё» ловится как ошибка
    (и автоправится --fix в «е»), слово без «ё» — не трогается.
    """
    problems = []
    path = os.path.join(ROOT, "tools", "check_prototype.py")
    if not os.path.isfile(path):
        return problems
    import importlib.util
    spec = importlib.util.spec_from_file_location("_cp_mertvec", path)
    cp = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(cp)
    except Exception as e:                       # noqa: BLE001
        return ["tools/check_prototype.py не импортируется: %s" % e]

    cases = [
        ("В клетке лежал мёртвец", True, "«мёртвец» с ё — ошибка"),
        ("Мёртвец лежал в клетке", True, "«Мёртвец» с заглавной — ошибка"),
        ("мёртвеца", True, "форма «мёртвеца» с ё — ошибка"),
        ("мертвец в клетке", False, "«мертвец» без ё — верно, не трогаем"),
        ("мертвеца", False, "«мертвеца» без ё — верно"),
        ("мертвецА", False, "«мертвецА» без ё — верно"),
    ]
    for text, want_hit, comment in cases:
        hit = bool(cp.p_invariant_yo(cp.analyze(text)))
        if hit != want_hit:
            problems.append("инвариант «мёртвец» для %r дал срабатывание=%s, "
                            "ожидалось %s (%s)" % (text, hit, want_hit, comment))
    fixed, _n = cp.apply_fixes("Мёртвец", None)
    if "ё" in fixed or "Мертвец" not in fixed:
        problems.append("--fix не убрал «ё» из «Мёртвец» (стало %r)" % fixed)
    return problems


def _load_cp(tag: str):
    """Импортирует tools/check_prototype.py; (модуль, problems)."""
    path = os.path.join(ROOT, "tools", "check_prototype.py")
    if not os.path.isfile(path):
        return None, ["нет tools/check_prototype.py"]
    import importlib.util
    spec = importlib.util.spec_from_file_location(tag, path)
    cp = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(cp)
    except Exception as e:                   # noqa: BLE001
        return None, ["tools/check_prototype.py не импортируется: %s" % e]
    return cp, []


def _load_scrape(tag: str = "_scrape_price"):
    """Импортирует scrape.py; (модуль, problems)."""
    path = os.path.join(ROOT, "scrape.py")
    if not os.path.isfile(path):
        return None, ["нет scrape.py"]
    import importlib.util
    spec = importlib.util.spec_from_file_location(tag, path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as e:                   # noqa: BLE001
        return None, ["scrape.py не импортируется: %s" % e]
    return mod, []


def check_block_breaks() -> list:
    """Между блоками </p>/</ul>/</blockquote> и следующим блочным тегом
    обязана быть пустая строка (урок TP-4211635, 19.10.2026: описание
    без деления на абзацы — внутри blockquote стояло `</p><p>` слитно).
    Ловим слитный `</p><p>` и один перенос `</p>\\n<p`."""
    cp, problems = _load_cp("_cp_blocks")
    if cp is None:
        return problems
    cases = [
        ("<p>Один.</p><p>Два.</p>", True, "абзацы слитно"),
        ("<p>Один.</p>\n<p>Два.</p>", True, "между абзацами один перенос"),
        ("<p>Один.</p>\n\n<p>Два.</p>", False, "пустая строка — верно"),
        ("</p>\n\n<ul>\n<li>Раз</li>\n<li>Два</li>\n</ul>\n\n<p>Три.</p>",
         False, "список с переносами — верно"),
        ("</p>\n\n<ul><li>Раз</li><li>Два</li></ul>", False,
         "слитные элементы списка — не абзацы, не наша проверка"),
        ("</p><ul>", True, "список приклеен к абзацу"),
        ("</ul><p>", True, "абзац приклеен к списку"),
        ("<blockquote class=\"small\">\n\n<p>Аннотация.</p>\n\n<p>Ещё.</p>\n\n</blockquote>",
         False, "blockquote с пустыми строками — верно"),
        ("</p>\n\n<blockquote><p>Аннотация.</p></blockquote>", False,
         "blockquote после пустой строки — верно"),
    ]
    for text, want_hit, comment in cases:
        hit = bool(cp.p_block_breaks(text))
        if hit != want_hit:
            problems.append("проверка абзацев для %r дала срабатывание=%s, "
                            "ожидалось %s (%s)" % (text, hit, want_hit, comment))
    return problems


def check_dash_lists() -> list:
    """Пункты перечисления — `<ul><li>`, а не тире в `<p>` (24.11.2026)."""
    import importlib.util

    cp, problems = _load_cp("_cp_dashlist")
    if cp is None:
        return problems
    cases = [
        ({"desc_html": "<p>Узнаем:</p>\n\n<p>— первый?</p>"},
         True, "тире-пункт в описании"),
        ({"desc_html": "<p>Узнаем:</p>\n\n<ul>\n<li>первый?</li>\n<li>второй?</li>\n</ul>"},
         False, "правильный список"),
        ({"extra_html": ["<p>—&nbsp;пункт</p>"]},
         True, "тире-пункт в доп. информации"),
        ({"desc_html": "<p>Это не список, тут тире — внутри фразы.</p>"},
         False, "тире в середине абзаца — не список"),
    ]
    for proto, want, comment in cases:
        hit = bool(cp.p_dash_list_paragraphs(proto))
        if hit != want:
            problems.append("проверка тире-списка для %r дала %s, ожидалось %s (%s)"
                            % (proto, hit, want, comment))

    # Генератор Medio Modo: пункты, пришедшие каждый своим абзацем
    # (`<br /><br />`), тоже обязаны собраться в <ul><li>.
    path = os.path.join(ROOT, "tools", "mm_prototype.py")
    if not os.path.isfile(path):
        return problems + ["нет tools/mm_prototype.py"]
    spec = importlib.util.spec_from_file_location("_mm_dashlist", path)
    mm = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mm)
    except Exception as e:                       # noqa: BLE001
        return problems + ["tools/mm_prototype.py не импортируется: %s" % e]
    src = ("Вопрос:<br /><br />—&nbsp;первый?<br /><br />"
           "—&nbsp;второй?<br /><br />Приходите.")
    html = "\n\n".join(mm.paragraphs(src))
    if "<ul>\n<li>первый?</li>\n<li>второй?</li>\n</ul>" not in html or "<p>—" in html:
        problems.append("генератор Medio Modo не собрал тире-абзацы в <ul><li>: %r" % html)
    return problems


def check_online_consistency() -> list:
    """«ОНЛАЙН» в описании и в полях 2/8 — одна и та же пометка.

    Урок 24.11.2026 (`MM-261211-alipov-msk`): `desc_for()` добавлял
    «и ОНЛАЙН» в шапку, а `fields_for()` не добавлял ни в дату, ни в место.
    """
    import datetime
    import importlib.util

    cp, problems = _load_cp("_cp_online")
    if cp is None:
        return problems
    online_desc = ('<p class="small"><b>Пятница, 11&nbsp;декабря 2026&nbsp;года, '
                   '19:00, Москва, Аудиториум и&nbsp;ОНЛАЙН.</b></p>')
    plain_desc = ('<p class="small"><b>Пятница, 11&nbsp;декабря 2026&nbsp;года, '
                  '19:00, Москва, Аудиториум.</b></p>')

    def proto(desc, f2, f8):
        return {"desc_html": desc, "fields": [
            {"n": "2", "name": "Дата события", "value": f2},
            {"n": "8", "name": "Место", "value": f8},
        ]}

    pure2 = "11.12.2026, Москва, Аудиториум, 19:00"
    pure8 = "Москва, Аудиториум"
    on2 = "11.12.2026, Москва, Аудиториум и&nbsp;ОНЛАЙН, 19:00"
    on8 = "Москва, Аудиториум и&nbsp;ОНЛАЙН"
    cases = [
        (proto(online_desc, pure2, pure8), ["поле 2", "поле 8"],
         "онлайн только в описании"),
        (proto(online_desc, on2, on8), [], "всё согласовано"),
        (proto(plain_desc, pure2, pure8), [], "онлайн нет нигде"),
        (proto(plain_desc, on2, on8), ["поле 2", "поле 8"],
         "онлайн только в полях"),
    ]
    for p, want, comment in cases:
        got = [w for w, _fr in cp.p_online_fields_mismatch(p)]
        if got != want:
            problems.append("согласование ОНЛАЙН (%s): %s, ожидалось %s"
                            % (comment, got, want))
    # Аннотация карточки не участвует, шаблон пропускается
    p = proto(plain_desc, pure2, pure8)
    p["annot"] = "Лекция … и&nbsp;ОНЛАЙН."
    if cp.p_online_fields_mismatch(p):
        problems.append("annot не должен влиять на согласование ОНЛАЙН")
    if cp.p_online_fields_mismatch(proto(plain_desc, pure2, "(и ОНЛАЙН)"),
                                  proto_dir="_template"):
        problems.append("_template с подсказкой «(и ОНЛАЙН)» должен пропускаться")
    # Частичная проверка не ловит сквозное рассогласование
    sel = (set(), {"2"})
    if cp.p_online_fields_mismatch(cases[0][0], sel):
        problems.append("--only 2 не должен запускать сквозную проверку")

    # Генератор: поля 2 и 8 обязаны получить ту же пометку, что и описание.
    path = os.path.join(ROOT, "tools", "mm_prototype.py")
    if not os.path.isfile(path):
        return problems + ["нет tools/mm_prototype.py"]
    spec = importlib.util.spec_from_file_location("_mm_online", path)
    mm = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mm)
    except Exception as e:                       # noqa: BLE001
        return problems + ["tools/mm_prototype.py не импортируется: %s" % e]
    ev = {"date_iso": "2026-12-11", "time": "19:00", "city": "Москва",
          "slug": "alipov-msk", "url": "https://mediomodo.ru/alipov-msk",
          "online": True}
    cfg = {"title": "Нейробиология любви"}
    venue = {"short": "Аудиториум", "place": "Москва, Аудиториум",
             "address": "Москва, ул.&nbsp;Воздвиженка, 9"}
    fields = {x["n"]: x["value"] for x in mm.fields_for(
        ev, cfg, venue, datetime.date(2026, 11, 24))}
    if "ОНЛАЙН" not in fields.get("2", "") or "ОНЛАЙН" not in fields.get("8", ""):
        problems.append("генератор Medio Modo не добавил «ОНЛАЙН» в поля 2/8: %r"
                        % {n: fields.get(n) for n in ("2", "8")})
    # число в названии площадки: nbsp ПЕРЕД «и»
    venue2 = {"short": "LOFT 13", "place": "Москва, LOFT 13",
              "address": "Москва, ул.&nbsp;Воздвиженка, 9"}
    fields2 = {x["n"]: x["value"] for x in mm.fields_for(
        ev, cfg, venue2, datetime.date(2026, 11, 24))}
    if "13&nbsp;и&nbsp;ОНЛАЙН" not in fields2.get("8", ""):
        problems.append("генератор не поставил nbsp перед «и» после числа: %r"
                        % fields2.get("8"))
    return problems


def check_author_photo() -> list:
    """У автора с on_elementy=true фото обязано быть заполнено
    (урок TP-4211635, 19.10.2026: опубликованная страница — без фото)."""
    cp, problems = _load_cp("_cp_aphoto")
    if cp is None:
        return problems
    cases = [
        ({"authors": [{"name": "X", "on_elementy": True, "photo": ""}]},
         True, "on_elementy без фото"),
        ({"authors": [{"name": "X", "on_elementy": True,
                       "photo": "https://elementy.ru/images/eltevents/x_100.jpg"}]},
         False, "on_elementy с фото"),
        ({"authors": [{"name": "Y", "on_elementy": False, "photo": ""}]},
         False, "новый автор без фото — не этот пункт"),
        ({"authors": []}, False, "авторов нет"),
    ]
    for proto, want_hit, comment in cases:
        hit = bool(cp.author_photo_problems(proto))
        if hit != want_hit:
            problems.append("проверка фото автора для %r дала срабатывание=%s, "
                            "ожидалось %s (%s)" % (proto, hit, want_hit, comment))
    return problems


def check_author_photo_link() -> list:
    """Поле 7.7 «Ссылка на фотографию» у нового автора (правило 14.12.2026):
    `image://eltevents/` + имя файла из 7.6, иначе ошибка тега 33."""
    cp, problems = _load_cp("_cp_aphotolink")
    if cp is None:
        return problems

    def aut(name, f76, f77=None, on_elementy=False):
        fs = [{"n": "7.6", "name": "Файл фотографии", "value": f76}]
        if f77 is not None:
            fs.append({"n": "7.7", "name": "Ссылка на фотографию",
                       "value": f77})
        return {"name": name, "on_elementy": on_elementy, "fields": fs}

    cases = [
        ({"authors": [aut("Дарья Соколова", "sokolova-darya_120.jpg",
                          "image://eltevents/sokolova-darya_120.jpg")]},
         False, "правильная ссылка"),
        ({"authors": [aut("Дарья Соколова", "sokolova-darya_120.jpg")]},
         True, "у нового автора нет 7.7"),
        ({"authors": [aut("Дарья Соколова", "sokolova-darya_120.jpg",
                          "image://eltevents/other_120.jpg")]},
         True, "ссылка не совпадает с 7.6"),
        ({"authors": [aut("Дарья Соколова", "", "image://eltevents/x_120.jpg")]},
         True, "7.7 без файла 7.6"),
        ({"authors": [{"name": "X", "on_elementy": True, "fields": [
            {"n": "7.6", "value": ""}]}]},
         False, "автор с «Элементов» — 7.7 не требуется"),
        ({"authors": []}, False, "авторов нет"),
    ]
    for proto, want_hit, comment in cases:
        hit = bool(cp.author_photo_link_problems(proto))
        if hit != want_hit:
            problems.append("проверка 7.7 для %r дала срабатывание=%s, "
                            "ожидалось %s (%s)"
                            % (proto, hit, want_hit, comment))
    # --fix: недостающее 7.7 добавляется из 7.6
    proto = {"authors": [aut("Дарья Соколова", "sokolova-darya_120.jpg")]}
    fixed, n = cp.fix_proto_values(proto)
    vals = {str(f.get("n")): f.get("value")
            for f in (fixed.get("authors") or [{}])[0].get("fields") or []}
    want = "image://eltevents/sokolova-darya_120.jpg"
    if vals.get("7.7") != want or not n:
        problems.append("--fix не добавил 7.7: получилось %r (ожидалось %r)"
                        % (vals.get("7.7"), want))
    return problems


def check_nested_quotes() -> list:
    """Вторые «ёлочки» ВНУТРИ «ёлочек» — ошибка: вложенная цитата — „лапки“.

    Ошибка 18.11.2026 (прототип EXP-261206-gubin-mifologiya-nauki):
    название с цитатой внутри стояло целиком в ёлочках. Проверяем обе
    стороны и автоправку --fix.
    """
    cp, problems = _load_cp("_cp_quotes")
    if cp is None:
        return problems
    cases = [
        ("«Мифология науки: кричал ли Архимед «Эврика!»?»", True,
         "вторые ёлочки внутри ёлочек"),
        ("«Мифология науки: кричал ли Архимед „Эврика!“?»", False,
         "вложенные лапки — верно"),
        ("Мифология науки: кричал ли Архимед «Эврика!»?", False,
         "единственная пара без внешних ёлочек — верно"),
        ("«Ученые&nbsp;— детям» в&nbsp;рамках проекта", False,
         "одна пара — не вложенность"),
        ("<b>«Пираты Карибского моря»</b> и «Часть команды&nbsp;— часть "
         "корабля»", False, "две пары подряд, не вложенные"),
        ("<p>«Название «внутри» название»</p>", True,
         "вложенность внутри абзаца"),
        ("«Он сказал: „цикл «Ученые — детям» — мой“ цикл»", False,
         "третий уровень вложенности снова ёлочки — верно (2-й уровень в лапках)"),
    ]
    for text, want_hit, comment in cases:
        hit = bool(cp.p_nested_guillemets(cp.analyze(text)))
        if hit != want_hit:
            problems.append("проверка вложенных кавычек для %r дала "
                            "срабатывание=%s, ожидалось %s (%s)"
                            % (text, hit, want_hit, comment))
    src = "«Мифология науки: кричал ли Архимед «Эврика!»?»"
    want = "«Мифология науки: кричал ли Архимед „Эврика!“?»"
    fixed, _n = cp.apply_fixes(src, None)
    if fixed != want:
        problems.append("--fix не перевёл вложенные ёлочки в лапки: %r → %r"
                        % (src, fixed))
    fixed2, n2 = cp.apply_fixes(fixed, None)
    if n2:
        problems.append("--fix вложенных кавычек не идемпотентен: %r" % fixed2)
    return problems


def check_nested_b_head() -> list:
    """Один <b> на «автор + название» в шапке, без вложенных <b>.

    Ошибка 23.11.2026 (прототип TP-4318063 и ещё шесть ВДНХ):
    `<b><i>Имя</i> <b>«Название»</b></b>` вместо
    `<b><i>Имени</i> «Название»</b>`. Родительный падеж валидатор
    проверить не может, а вложенность — может.
    """
    cp, problems = _load_cp("_cp_bhead")
    if cp is None:
        return problems
    cases = [
        ({"desc_html": "<p class=\"small\">Дата.</p>\n\n"
                       "<p>Лекция <b><i>Марата Айрапетяна</i> «Космос как "
                       "бизнес»</b>.</p>\n\n<KLBLOCK eltclub_authors_about/>"},
         False, "один <b> на автора и название — верно"),
        ({"desc_html": "<p class=\"small\">Дата.</p>\n\n"
                       "<p>Лекция <b><i>Марат Айрапетян</i> <b>«Космос как "
                       "бизнес»</b></b>.</p>\n\n<KLBLOCK eltclub_authors_about/>"},
         True, "вложенные <b> — ошибка"),
        ({"desc_html": "<p class=\"small\">Дата.</p>\n\n"
                       "<p>Лекция <i>историка</i> <b><i>Андрея Шаповалова</i> "
                       "«Сибирские шаманы»</b>&nbsp;— седьмая лекция курса "
                       "<b>«Вселенная Сибири»</b>.</p>\n\n<KLBLOCK x/>"},
         False, "два последовательных <b>, не вложенных — верно"),
        ({"desc_html": ""}, False, "пустое описание"),
    ]
    for proto, want_hit, comment in cases:
        hit = bool(cp.p_nested_b_in_head(proto))
        if hit != want_hit:
            problems.append("проверка вложенных <b> в шапке дала "
                            "срабатывание=%s, ожидалось %s (%s)"
                            % (hit, want_hit, comment))
    return problems


def check_split_info_paras() -> list:
    """Ссылки-источники — одним абзацем, а не двумя `<p class="small">`.

    Ошибка 23.11.2026 (пять прототипов ВДНХ): «на сайте ВДНХ» и «на TimePad»
    стояли в двух абзацах. Общая информация о площадке (сайт лектория,
    соцсети) по-прежнему отдельный абзац — её проверка НЕ должна ловить.
    """
    cp, problems = _load_cp("_cp_infoparas")
    if cp is None:
        return problems
    a = '<p class="small">Информация о&nbsp;лекции <a href="x">на сайте ВДНХ</a>.</p>'
    b = '<p class="small">Информация о&nbsp;лекции <a href="y">на TimePad</a>.</p>'
    ok = ('<p class="small">Информация о&nbsp;лекции <a href="x">на сайте ВДНХ</a>.'
          '<br>\n\nИнформация о&nbsp;лекции <a href="y">на TimePad</a>.</p>')
    venue = '<p class="small"><a href="z">Сайт лектория</a>.</p>'
    cases = [
        ({"extra_html": [a, b]}, True, "два абзаца-источника — ошибка"),
        ({"extra_html": [ok]}, False, "один абзац через <br> — верно"),
        ({"extra_html": [b, venue]}, False,
         "источник + общая информация о площадке — верно"),
        ({"extra_html": [a, venue, b]}, False,
         "источники не соседние — не под это правило"),
        ({"extra_html": []}, False, "пустой extra_html"),
    ]
    for proto, want_hit, comment in cases:
        hit = bool(cp.p_split_info_paras(proto))
        if hit != want_hit:
            problems.append("проверка абзацев «Информация о лекции» дала "
                            "срабатывание=%s, ожидалось %s (%s)"
                            % (hit, want_hit, comment))
    return problems


def check_author_highlight_rules() -> list:
    """Три дефекта оформления автора (урок 23.11.2026, TP-4316212).

    1) двойная точка в видимом тексте (`.</i>.`);
    2) дубль описания автора из поля 7.4 в desc_html;
    3) упоминание имени автора без `<b><i>…</i></b>`.
    """
    cp, problems = _load_cp("_cp_author_rules")
    if cp is None:
        return problems

    # 1. двойная точка
    dot_cases = [
        ("Описание автора.</i>.", True, "две точки вокруг тега — ошибка"),
        ("SIRIUS-19..", True, "две точки в тексте — ошибка"),
        ("SIRIUS-19.", False, "одна точка — верно"),
        ("Подождите...", False, "многоточие — не ошибка"),
        ("", False, "пустой текст"),
    ]
    for text, want_hit, comment in dot_cases:
        hit = bool(cp.p_double_dot(text))
        if hit != want_hit:
            problems.append("проверка двойной точки дала %s, ожидалось %s (%s)"
                            % (hit, want_hit, comment))

    # 2. дубль описания автора
    desc_ok = ("<p>Лекция.</p>\n\n<p><b><i>Иван Иванов</i></b>&nbsp;— "
               "<i>ведущий редактор журнала</i>.</p>")
    desc_dup = ("<p><b><i>Иван Иванов</i></b>, ведущий редактор журнала, "
                "расскажет о важном.</p>\n\n<p><b><i>Иван Иванов</i></b>&nbsp;— "
                "<i>ведущий редактор журнала</i>.</p>")
    author = {"name": "Иван Иванов",
              "fields": [{"n": "7.4", "value": "<p>Ведущий редактор журнала.</p>"}]}
    dup_cases = [
        ({"desc_html": desc_ok, "authors": [author]}, False,
         "описание один раз — верно"),
        ({"desc_html": desc_dup, "authors": [author]}, True,
         "полное описание продублировано — ошибка"),
        ({"desc_html": desc_dup, "authors": [author],
          "verbatim_fragments": ["ведущий редактор журнала"]}, False,
         "дословная вставка не проверяется"),
        ({"desc_html": "", "authors": []}, False, "пустой прототип"),
    ]
    for proto, want_hit, comment in dup_cases:
        hit = bool(cp.author_desc_duplicates(proto))
        if hit != want_hit:
            problems.append("проверка дубля описания автора дала %s, "
                            "ожидалось %s (%s)" % (hit, want_hit, comment))

    # 3. выделение упоминаний
    hi_cases = [
        ("<p><b><i>Иван Иванов</i></b> расскажет.</p>", False,
         "имя жирным курсивом — верно"),
        ("<p><i>Биолог</i> <b><i>Иван Иванов</i></b> расскажет.</p>", False,
         "регалии курсивом, имя жирным курсивом — верно"),
        ("<p>Биолог Иван Иванов расскажет.</p>", True,
         "имя без выделения — ошибка"),
        ("<p>Биолог <i>Иван Иванов</i> расскажет.</p>", True,
         "только курсив без жирного — ошибка"),
        ("<p>Лекция <b><i>Ивана Иванова</i> «Название»</b>.</p>", False,
         "имя в родительном падеже в шапке внутри жирного — верно"),
        ("<p><b><i>Иван Иванов</i></b>&nbsp;— <i>биолог</i>.</p>", False,
         "абзац об авторе — верно"),
        ("<p>Дословно: Иван Иванов.</p>", True,
         "обычное упоминание без выделения — ошибка"),
    ]
    for desc, want_hit, comment in hi_cases:
        proto = {"desc_html": desc, "authors": [{"name": "Иван Иванов"}]}
        hit = bool(cp.author_mentions_unhighlighted(proto))
        if hit != want_hit:
            problems.append("проверка выделения упоминаний дала %s, "
                            "ожидалось %s (%s)" % (hit, want_hit, comment))
    proto = {"desc_html": "<p>Дословно: Иван Иванов.</p>",
             "authors": [{"name": "Иван Иванов"}],
             "verbatim_fragments": ["Дословно: Иван Иванов."]}
    if cp.author_mentions_unhighlighted(proto):
        problems.append("упоминание внутри verbatim_fragments не должно проверяться")

    # 3а. склонённые формы — наводка, но без ложных срабатываний на «…»
    inf_cases = [
        ("<p>лекция Станислава Дробышевского.</p>", True,
         "фамилия в родительном падеже без выделения — наводка"),
        ("<p>лекция <b><i>Станислава Дробышевского</i></b>.</p>", False,
         "выделенная форма — верно"),
        ("<p>президент «Проекты Дробышевского».</p>", False,
         "название организации в кавычках — не автора"),
        ("<p>лекция <b><i>Станислава Дробышевского</i></b> и&nbsp;труды Станислава Дробышевского.</p>",
         True, "второе упоминание без выделения — наводка"),
    ]
    for desc, want_hit, comment in inf_cases:
        proto = {"desc_html": desc, "authors": [{"name": "Станислав Дробышевский"}]}
        hit = bool(cp.author_inflected_mentions(proto))
        if hit != want_hit:
            problems.append("проверка склонённых форм дала %s, ожидалось %s (%s)"
                            % (hit, want_hit, comment))
    return problems


def check_author_desc_capital() -> list:
    """Поле 7.4 «Описание автора» начинается с заглавной буквы.

    Ошибка 18.11.2026 (прототипы EXP-261122/EXP-261206/EXP-261213): во всех
    трёх 7.4 начиналось со строчной; в тексте аннотации после тире строчная
    при этом правильна, поэтому проверяем только поле 7.4.
    """
    cp, problems = _load_cp("_cp_a74")
    if cp is None:
        return problems
    cases = [
        ({"authors": [{"name": "X", "fields": [
            {"n": "7.4", "value": "<p>специалист в&nbsp;области…</p>"}]}]},
         True, "7.4 со строчной — ошибка"),
        ({"authors": [{"name": "X", "fields": [
            {"n": "7.4", "value": "<p>Специалист в&nbsp;области…</p>"}]}]},
         False, "7.4 с заглавной — верно"),
        ({"authors": [{"name": "X", "fields": [
            {"n": "7.2", "value": "специалист"}]}]},
         False, "не 7.4 — не проверяем"),
        ({"authors": []}, False, "авторов нет"),
    ]
    for proto, want_hit, comment in cases:
        hit = bool(cp.author_desc_lowercase(proto))
        if hit != want_hit:
            problems.append("проверка заглавной в 7.4 для %r дала "
                            "срабатывание=%s, ожидалось %s (%s)"
                            % (proto, hit, want_hit, comment))
    src = "<p>специалист в&nbsp;области</p>"
    want = "<p>Специалист в&nbsp;области</p>"
    fixed, _n = cp.fix_author_desc_capital(src)
    if fixed != want:
        problems.append("--fix не поднял первую букву 7.4: %r → %r"
                        % (src, fixed))
    fixed2, n2 = cp.fix_author_desc_capital(fixed)
    if n2:
        problems.append("--fix заглавной в 7.4 не идемпотентен: %r" % fixed2)
    return problems


def check_room_in_place() -> list:
    """Зал/аудитория не должны попадать в поля 2/8 и в шапку.

    Ошибка 23.11.2026 (`TP-4314755`): локальная карточка ГПИБ разрешала
    «в полях 2/8 — город, площадка и зал «Под сводами»», и зал попал
    в «Дату события». Проверяем и ложные срабатывания: площадка
    «Аудиториум» — не аудитория, а адрес — законное место для зала.
    """
    cp, problems = _load_cp("_cp_room")
    if cp is None:
        return problems
    clean2 = ("28.11.2026, Москва, Государственная публичная историческая "
              "библиотека России, 13:30")
    bad2 = ("28.11.2026, Москва, Государственная публичная историческая "
            "библиотека России, зал «Под сводами», 13:30")
    cases = [
        ({"fields": [{"n": "2", "value": bad2}], "desc_html": ""},
         True, "зал в поле 2 — ошибка"),
        ({"fields": [{"n": "2", "value": clean2}], "desc_html": ""},
         False, "поле 2 без зала — верно"),
        ({"fields": [{"n": "8", "value": "Москва, ГПИБ, зал «Под сводами»"}]},
         True, "зал в поле 8 — ошибка"),
        ({"fields": [{"n": "2", "value": "05.12.2026, Москва, Аудиториум, 19:00"}]},
         False, "площадка «Аудиториум» — не помещение"),
        ({"fields": [], "desc_html":
          '<p class="small">28&nbsp;ноября, Москва, ГПИБ, зал «Под сводами».</p>'},
         True, "зал в первом абзаце шапки — ошибка"),
        ({"fields": [], "desc_html":
          '<p class="small">28&nbsp;ноября, Москва, ГПИБ.</p>\n\n'
          '<p>Лекция в&nbsp;зале «Под сводами».</p>'},
         False, "зал во втором абзаце — не шапка"),
        ({"fields": [{"n": "13", "value": "Адрес: …, зал «Под сводами»."}]},
         False, "адрес — законное место зала"),
        ({"fields": [], "desc_html": ""}, False, "пустой прототип"),
    ]
    for proto, want_hit, comment in cases:
        hit = bool(cp.p_room_in_place(proto))
        if hit != want_hit:
            problems.append("проверка помещения в дате/месте дала "
                            "срабатывание=%s, ожидалось %s (%s)"
                            % (hit, want_hit, comment))
    return problems


def check_number_sign_and_age() -> list:
    """«№» без пробела и возраст только в поле 12 (урок ELT-56562, 29.11.2026).

    Правила были в скиллах, но детерминированной проверки не было, а ручной
    аудит написал «№⍽180 — nbsp везде. OK.» и «возраст 12+ — только в поле
    12. OK.», хотя в desc_html стояло «№&nbsp;180», а 12+ — в абзаце
    стоимости и регистрации. Теперь оба ловятся тегами 20 и 21.
    """
    cp, problems = _load_cp("_cp_num_age")
    if cp is None:
        return problems
    for text, want, comment in [
        ("Библиотеки №180 им. Н. Ф. Федорова", False, "№ слитно — верно"),
        ("Библиотеки № 180 им. Н. Ф. Федорова", True, "№ + пробел — ошибка"),
        ("Библиотеки №&nbsp;180 им. Н. Ф. Федорова", True,
         "№ + nbsp — ошибка"),
        ("№570", False, "№ с трёхзначным числом слитно — верно"),
    ]:
        hit = bool(cp.p_number_sign_space(cp.analyze(text)))
        if hit != want:
            problems.append("проверка «№» для %r дала срабатывание=%s, "
                            "ожидалось %s (%s)" % (text, hit, want, comment))
    fixed, n = cp.apply_fixes("Библиотеки № 180", None)
    if not n or "№180" not in fixed or "№ 180" in fixed or "№&nbsp;180" in fixed:
        problems.append("--fix не убрал пробел после «№»: %r → %r (правок %d)"
                        % ("Библиотеки № 180", fixed, n))
    fixed2, n2 = cp.apply_fixes(fixed, None)
    if n2 or fixed2 != fixed:
        problems.append("--fix «№» не идемпотентен: %r → %r" % (fixed, fixed2))
    # после удаления пробела после «№» число обязано привязаться к слову
    # ПОСЛЕ него — иначе --fix оставляет новую ошибку (урок ELT-56562)
    fixed3, _ = cp.apply_fixes("Библиотеки №&nbsp;180 имени", None)
    if "№180&nbsp;имени" not in fixed3 or "№&nbsp;180" in fixed3:
        problems.append("--fix не поставил nbsp после числа за «№»: %r" % fixed3)
    if bool(cp.p_nbsp_missing_after_number(cp.analyze(fixed3))):
        problems.append("--fix оставил ошибку «число+слово» после «№»: %r"
                        % fixed3)

    cases = [
        ({"fields": [{"n": "12", "value": "12+"}],
          "desc_html": "<p>Лекция о космосе.</p>",
          "extra_html": ["<p>Вход свободный по регистрации.</p>"]},
         False, "возраст только в поле 12 — верно"),
        ({"fields": [{"n": "12", "value": "12+"}],
          "desc_html": "<p>Лекция о космосе. 12+.</p>"},
         True, "12+ в описании — ошибка"),
        ({"fields": [{"n": "12", "value": "12+"}],
          "extra_html": ["<p>Вход <b>свободный</b> по регистрации. 12+.</p>"]},
         True, "12+ в абзаце стоимости/регистрации — ошибка"),
        ({"fields": [{"n": "12", "value": "18+"}],
          "extra_html": ["<p>Только для взрослых. 18+.</p>"]},
         False, "18+ в доп. информации — допустимо"),
        ({"fields": [{"n": "14", "value": "Для школьников"}],
          "desc_html": "<p>Лекция для детей 7+ и их родителей.</p>"},
         False, "детская лекция — возраст в тексте допустим"),
        ({"fields": [], "desc_html": "<p>Фестиваль NAUKA 0+.</p>"},
         False, "NAUKA 0+ — название, не возраст"),
        ({"fields": [], "annot": "Лекция. 16+."},
         True, "16+ в аннотации карточки — ошибка"),
    ]
    for proto, want, comment in cases:
        hit = bool(cp.p_age_outside_field12(proto))
        if hit != want:
            problems.append("проверка возраста дала срабатывание=%s, "
                            "ожидалось %s (%s): %r"
                            % (hit, want, comment, proto))
    return problems


def check_author_char_and_dup() -> list:
    """Характеристика курсивом в КАЖДОМ упоминании и запрет дубля (29.11.2026).

    Урок прототипа TP-4288588: в анонсе «…на экскурсии-лекции экскурсовода
    Центра … Александра Локалова» характеристика осталась без `<i>`, а в
    конце был ещё абзац «Александр Локалов&nbsp;— экскурсовод центра…».
    Валидатор тогда не находил ни того, ни другого. Теперь это теги 22 и 23.
    """
    cp, problems = _load_cp("_cp_author_char")
    if cp is None:
        return problems
    author = {"name": "Александр Локалов",
              "fields": [{"n": "7.4",
                          "value": "Экскурсовод центра «Космонавтика и авиация»."}]}
    ok_desc = ("<p>Узнаем вместе на экскурсии-лекции <i>экскурсовода Центра "
               "«Космонавтика и&nbsp;авиация»</i> "
               "<b><i>Александра Локалова</i></b>.</p>")
    bad_desc = ("<p>Узнаем вместе на экскурсии-лекции экскурсовода Центра "
                "«Космонавтика и&nbsp;авиация» "
                "<b><i>Александра Локалова</i></b>.</p>")
    dup_desc = (bad_desc + "\n\n<p><b><i>Александр Локалов</i></b>&nbsp;— "
                "<i>экскурсовод центра «Космонавтика и&nbsp;авиация»</i>.</p>")
    cases = [
        (ok_desc, False, False, "курсив, дубля нет — верно"),
        (bad_desc, True, False, "характеристика без курсива — ошибка 22"),
        (dup_desc, True, True, "нет курсива и есть дубль — ошибки 22 и 23"),
        ("<p>Экскурсия-лекция <b><i>Александра Локалова</i> «Закат»</b>.</p>",
         False, False, "«Экскурсия» — не характеристика"),
        ("<p><b><i>Александр Локалов</i></b>&nbsp;— "
         "<i>экскурсовод центра «Космонавтика и авиация»</i>.</p>",
         False, False, "абзац автора без повтора в анонсе — верно"),
    ]
    for desc, want_char, want_dup, comment in cases:
        proto = {"desc_html": desc, "authors": [author]}
        hit_char = bool(cp.author_char_not_italic(proto))
        hit_dup = bool(cp.author_desc_paragraph_duplicate(proto))
        if hit_char != want_char or hit_dup != want_dup:
            problems.append("проверка характеристики/дубля дала %s/%s, "
                            "ожидалось %s/%s (%s)"
                            % (hit_char, hit_dup, want_char, want_dup, comment))
    proto = {"desc_html": bad_desc, "authors": [author],
             "verbatim_fragments": [bad_desc]}
    if cp.author_char_not_italic(proto):
        problems.append("курсив внутри verbatim_fragments проверяться не должен")
    return problems


def check_address_and_price() -> list:
    """Адрес и цена по уроку PM-besm-6 (29.11.2026): теги 24–27.

    Валидатор должен ловить: сведения о Пушкинской карте в абзаце цены,
    лишний nbsp после числа перед служебным словом («№1&nbsp;по»,
    «15:55&nbsp;до»), «2-й этаж» вместо «2&nbsp;этаж» и «вход «А»» без nbsp.
    При этом правильные варианты не должны давать срабатываний, а `--fix`
    не должен возвращать nbsp перед «по/до».
    """
    cp, problems = _load_cp("_cp_address_price")
    if cp is None:
        return problems

    text_cases = [
        (cp.p_nbsp_after_number_before_funcword,
         "вход через КПП №1&nbsp;по пропуску", True, "лишний nbsp перед «по»"),
        (cp.p_nbsp_after_number_before_funcword,
         "вход через КПП №1 по пропуску", False, "обычный пробел перед «по»"),
        (cp.p_nbsp_after_number_before_funcword,
         "После лекции с&nbsp;15:55&nbsp;до 16:30", True, "лишний nbsp перед «до»"),
        (cp.p_nbsp_after_number_before_funcword,
         "с&nbsp;15:55 до 16:30", False, "исправленный интервал времени"),
        (cp.p_nbsp_after_number_before_funcword,
         "6&nbsp;декабря 2026&nbsp;года", False, "число+месяц — nbsp нужен"),
        (cp.p_ordinal_floor, "2-й этаж, вход через КПП", True,
         "порядковое окончание у этажа"),
        (cp.p_ordinal_floor, "2&nbsp;этаж, вход через КПП", False,
         "этаж с nbsp и без окончания"),
        (cp.p_entrance_letter_plain, "далее вход «А».", True,
         "номер входа без nbsp"),
        (cp.p_entrance_letter_plain, "далее вход&nbsp;«А».", False,
         "номер входа с nbsp"),
    ]
    for fn, text, want, comment in text_cases:
        hit = bool(fn(cp.analyze(text)))
        if hit != want:
            problems.append("проверка %s для %r дала %s, ожидалось %s (%s)"
                            % (fn.__name__, text, hit, want, comment))

    # после отмены старого исключения для этажей «2 этаж» должно ловиться
    # общим правилом «число+слово» и исправляться через --fix
    if not cp.p_nbsp_missing_after_number(cp.analyze("2 этаж")):
        problems.append("правило «число+слово» не требует nbsp в «2 этаж»")
    fixed, n = cp.apply_fixes("далее 2 этаж, КПП №1 по", None)
    if "2&nbsp;этаж" not in fixed or "№1 по" not in fixed or "№1&nbsp;по" in fixed:
        problems.append("--fix испортил адрес: %r (правок %d)" % (fixed, n))
    if cp.p_nbsp_missing_after_number(cp.analyze(fixed)):
        problems.append("--fix оставил ошибку «число+слово» после правки адреса")

    bad = "<p>Стоимость билета: <b>2500&nbsp;руб.</b> Оплата по Пушкинской карте недоступна.</p>"
    good = "<p>Стоимость билета: <b>2500&nbsp;руб.</b> <a href=\"...\">Купить билет</a>.</p>"
    cases = [
        ({"extra_html": [bad]}, True, "карта в абзаце цены — ошибка 24"),
        ({"extra_html": [good]}, False, "цена без сведений о карте — верно"),
        ({"fields": [{"n": "11", "value": "2500 руб., Пушкинская карта"}],
          "extra_html": []}, True, "карта в поле 11 — ошибка 24"),
        ({"extra_html": [good],
          "notes": "оплата по Пушкинской карте недоступна, 2500 руб."},
         False, "notes — техзаметка, не информация о цене"),
    ]
    for proto, want, comment in cases:
        hit = bool(cp.pushkin_card_in_price(proto))
        if hit != want:
            problems.append("проверка Пушкинской карты дала %s, ожидалось %s (%s)"
                            % (hit, want, comment))
    return problems


def check_open_lecture_price() -> list:
    """«Открытая лекция/трансляция/занятие» и добровольный взнос = бесплатно.

    Урок пользователя 30.11.2026: у онлайн-занятия Ярослава Попова
    «Тираннозавр в лицах» (451009) в источнике сказано «Открытая трансляция
    будет проводиться здесь. Регистрация и добровольный оргвзнос», а на сайте
    был прочерк на месте цены. Числовая цена, если она есть, имеет приоритет.
    """
    scrape, problems = _load_scrape()
    if scrape is None:
        return problems

    cases = [
        ("Открытая трансляция будет проводиться здесь. "
         "Регистрация и добровольный оргвзнос.", "ОНЛАЙН", None, "Бесплатно",
         "реальная формулировка события 451009"),
        ("Открытая лекция пройдёт онлайн.", "ОНЛАЙН", None, "Бесплатно",
         "открытая лекция"),
        ("Открытое занятие для детей.", "Москва", "КЦ", "Бесплатно",
         "открытое занятие"),
        ("Вход свободный, добровольный взнос приветствуется.",
         "Москва", None, "Бесплатно", "добровольный взнос"),
        ("Открытая лекция. Стоимость билета: 500 руб.",
         "Москва", None, "500 руб.", "числовая цена важнее слова «открытая»"),
        ("Открытая трансляция. Стоимость билета: от 300 до 500 руб.",
         "Москва", None, "От 300 до 500 руб.", "диапазон цен не делаем бесплатным"),
    ]
    for text, city, place, want, comment in cases:
        got = scrape.short_price(text, city, place) or ''
        if got != want:
            problems.append("short_price(%r) дал %r, ожидалось %r (%s)"
                            % (text[:60], got, want, comment))

    # Проверка согласованности данных: прочерк/пусто там, где текст даёт цену.
    ev = [{"id": "TEST", "title": "Открытая трансляция",
           "city": "ОНЛАЙН", "place": None,
           "detail_text": cases[0][0], "price_short": None}]
    if not scrape.check_price_consistency(ev):
        problems.append("check_price_consistency не ловит прочерк вместо "
                        "«Бесплатно» у открытой трансляции")
    ev[0]["price_short"] = "Бесплатно"
    if scrape.check_price_consistency(ev):
        problems.append("check_price_consistency ругается на исправленную цену")
    return problems


def check_split_price() -> list:
    """Очно и онлайн могут стоить по-разному (правило 07.12.2026).

    События Анны Лебединец 450999/451000: «Посещение лекции в Москве
    бесплатное, по регистрации. Стоимость трансляции: 1000 руб.» — на сайте
    нельзя показывать просто «1000 руб.», надо «Бесплатно, онлайн
    1000 руб.» (слово «очно» не пишем). Обратная ситуация (очно платно,
    онлайн бесплатно) тоже возможна и встречается чаще.
    """
    scrape, problems = _load_scrape()
    if scrape is None:
        return problems

    cases = [
        ("Посещение лекции в Москве бесплатное, по регистрации. "
         "Стоимость трансляции: 1000 руб.",
         "Москва и ОНЛАЙН", "Научно-популярная библиотека «Научка»",
         "Бесплатно, онлайн 1000 руб.",
         "очно бесплатно, трансляция платная (450999/451000)"),
        ("Стоимость посещения: 1000 руб. Трансляция бесплатная.",
         "Москва и ОНЛАЙН", "Научка", "1000 руб., онлайн бесплатно",
         "очно платно, трансляция бесплатная"),
        ("Посещение 1000 руб., трансляция бесплатная.",
         "Москва и ОНЛАЙН", "Научка", "1000 руб., онлайн бесплатно",
         "та же обратная ситуация другой формулировкой"),
        ("Вход бесплатный. Открытая трансляция пройдет на канале.",
         "Москва и ОНЛАЙН", "Научка", "Бесплатно",
         "бесплатно и очно, и онлайн — дробная цена не нужна"),
        ("Вход бесплатный по предварительной регистрации.",
         "Москва и ОНЛАЙН", "Научка", "Бесплатно",
         "очно бесплатно, отдельной цены трансляции нет"),
        ("Стоимость билета: 500 руб.", "Москва", "Научка", "500 руб.",
         "обычная цена без разделения очно/онлайн"),
    ]
    for text, city, place, want, comment in cases:
        got = scrape.short_price(text, city, place) or ''
        if got != want:
            problems.append("short_price(%r) дал %r, ожидалось %r (%s)"
                            % (text[:60], got, want, comment))

    ev = [{"id": "TEST", "title": "Очно и онлайн",
           "city": "Москва и ОНЛАЙН", "place": "Научка",
           "detail_text": cases[0][0], "price_short": "1000 руб."}]
    if not scrape.check_price_consistency(ev):
        problems.append("check_price_consistency не ловит старую цену "
                        "«1000 руб.» вместо «Бесплатно, онлайн 1000 руб.»")
    ev[0]["price_short"] = "Бесплатно, онлайн 1000 руб."
    if scrape.check_price_consistency(ev):
        problems.append("check_price_consistency ругается на исправленную "
                        "дробную цену")
    return problems


def check_map_and_phone() -> list:
    """Карта без метро и телефон в старом формате (урок PM-feofan, 29.11.2026).

    Валидатор должен ловить отдельную строку «Проезд», где нет ничего
    кроме ссылки на карту (карту ставим сразу после адреса), и телефон
    вида `(916)&nbsp;008-12-04` вместо `+7(916)008-12-04`. Метро в строке
    проезда, правильный телефон и дословные вставки — не ошибка.
    """
    cp, problems = _load_cp("_cp_map_phone")
    if cp is None:
        return problems

    map_link = ('<a href="https://yandex.ru/maps/?text=..." target="_blank">'
                'Карта</a> (ЗАМЕНИТЬ!).')
    cases = [
        ("<p><b>Адрес:</b> Великий Новгород, Большая Московская улица, дом&nbsp;8/7.<br>\n\n"
         "<b>Проезд:</b> " + map_link + "</p>", True,
         "строка «Проезд» только с картой — ошибка 28"),
        ("<p><b>Адрес:</b> Москва, ул.&nbsp;Восточная, д.&nbsp;4.<br>\n\n"
         "<b>Проезд:</b> метро «Автозаводская». " + map_link + "</p>", False,
         "метро в строке проезда — верно"),
        ("<p><b>Адрес:</b> Тверь.<br>\n\n<b>Телефон:</b> +7(915)002-05-26.</p>",
         False, "телефон в правильном формате"),
        ("<p><b>Адрес:</b> Тверь.<br>\n\n<b>Телефон:</b> (916)&nbsp;008-12-04.</p>",
         True, "телефон без +7 и с nbsp — ошибка 29"),
        ("<p><b>Телефон:</b> 8 (916) 008-12-04.</p>", True,
         "телефон с 8 и пробелами — ошибка 29"),
    ]
    for extra, want, comment in cases:
        proto = {"extra_html": [extra]}
        hit = bool(cp.empty_transit_line(proto) or cp.bad_phone_format(proto))
        if hit != want:
            problems.append("проверка карты/телефона для %r дала %s, ожидалось %s (%s)"
                            % (extra[:60], hit, want, comment))

    verbatim = "<b>Телефон:</b> (495)&nbsp;088-92-81."
    proto = {"extra_html": ["<p>" + verbatim + "</p>"],
             "verbatim_fragments": [verbatim]}
    if cp.bad_phone_format(proto):
        problems.append("дословная вставка с телефоном не должна переоформляться")
    return problems


def check_author_cards() -> list:
    """Каждому автору — своя карточка в `authors` (урок TP-4317348, 29.11.2026).

    Одна карточка с перечислением имён в `name` или 7.2 — ошибка; одиночное
    имя, отчество и список в `lecturer` — не ошибка.
    """
    cp, problems = _load_cp("_cp_author_cards")
    if cp is None:
        return problems

    def card(name, name72):
        return {"authors": [{"name": name, "fields": [
            {"n": "7.2", "value": name72},
        ]}]}

    cases = [
        (card("Дмитрий Маличенко, Сергей Корнилов", "Дмитрий Маличенко, Сергей Корнилов"),
         True, "общая карточка на двоих через запятую"),
        (card("Дмитрий Маличенко", "Дмитрий Маличенко и Сергей Корнилов"),
         True, "общая карточка через «и» в поле 7.2"),
        (card("Дмитрий Маличенко", "Дмитрий Маличенко"),
         False, "один автор — верно"),
        (card("Иван Дмитриевич Веневцев", "Иван Веневцев"),
         False, "полное имя с отчеством — не список авторов"),
    ]
    for proto, want, comment in cases:
        hit = bool(cp.combined_author_cards(proto))
        if hit != want:
            problems.append("проверка карточек авторов для %r дала %s, "
                            "ожидалось %s (%s)"
                            % (proto["authors"][0]["name"], hit, want, comment))
    return problems


def check_fondnauk_standard() -> list:
    """Стандарт оформления проектов Дробышевского (тег 31, образец 451032).

    Валидатор должен ловить для лектория fondnauk: абзац про лекторий;
    карту в отдельной строке; «Инструкцию как пройти»; некомпактные
    соцсети; отсутствие жирного у названия вечера и обеих лекций.
    Дословные вставки и чужие лектории — не ошибка.
    """
    cp, problems = _load_cp("_cp_fondnauk")
    if cp is None:
        return problems

    base = {"lectory": "Проекты Станислава Дробышевского",
            "url": "https://fondnauk.timepad.ru/event/1/", "extra_html": [], "desc_html": ""}

    def proto(extra=None, desc="", **kw):
        q = dict(base)
        q["extra_html"] = extra or []
        q["desc_html"] = desc
        q.update(kw)
        return q

    SOCIAL = ("<p class=\"small\">«Проекты Станислава Дробышевского» "
              "<a href=\"https://t.me/fondnauk\" target=_blank>в&nbsp;Телеграме</a>, "
              "<a href=\"https://vk.com/fondnauk\" target=_blank>ВКонтакте</a>, "
              "<a href=\"https://www.youtube.com/@fondnauk\" target=_blank>на YouTube</a>.</p>")

    desc_ok = ("<p>Предновогодняя встреча интеллектуального клуба "
               "<b><i>Алексея Савватеева</i></b> и&nbsp;<b><i>Станислава Дробышевского</i></b> "
               "<b>«Человек в&nbsp;эпоху искусственного интеллекта»</b>.</p>"
               "<KLBLOCK eltclub_authors_about/>"
               "<blockquote class=\"small\">"
               "<p><b><i>Алексей Савватеев</i></b>&nbsp;— <b>«Математика в&nbsp;эпоху ИИ»</b>. X</p>"
               "<p><b><i>Станислав Дробышевский</i></b>&nbsp;— <b>«Мозг человека в&nbsp;эпоху ИИ»</b>. Y</p>"
               "</blockquote>")

    cases = [
        # не фонд — всегда чисто
        (proto(extra=["<p><b>Адрес:</b> X.<br>\n\n<b>Проезд:</b> Y.<br>\n\n"
                     "<a href=\"https://yandex.ru/maps/-/A\" target=\"_blank\">Карта</a>.</p>"],
               desc="«Математика в&nbsp;эпоху ИИ»", lectory="Архэ", url="https://arhe.ru/x"),
         False, "не проекты Дробышевского — не проверяем"),
        # абзац про лекторий
        (proto(extra=["<p>Общественное движение популяризации науки "
                      "<b>«Проекты Станислава Дробышевского»</b>&nbsp;— это некоммерческое.</p>"]),
         True, "абзац про лекторий — ошибка"),
        # карта в отдельной строке
        (proto(extra=["<p><b>Адрес:</b> Москва.<br>\n\n<b>Проезд:</b> метро «Х»."
                     "<br>\n\n<a href=\"https://yandex.ru/maps/-/A\" target=\"_blank\">Карта</a>.</p>"]),
         True, "карта в отдельной строке — ошибка"),
        # карта в строке проезда — верно
        (proto(extra=["<p><b>Адрес:</b> Москва.<br>\n\n<b>Проезд:</b> метро «Х». "
                     "<a href=\"https://yandex.ru/maps/-/A\" target=\"_blank\">Карта</a>.</p>"]),
         False, "карта в строке проезда — верно"),
        # Инструкция как пройти
        (proto(extra=["<p class=\"small\">Информация о&nbsp;событии X.<br>\n\n"
                     "Инструкция как пройти: <a href=\"https://t.me/fondnauk/1\">в Telegram-канале фондов</a>.</p>"]),
         True, "строка «Инструкция как пройти» — ошибка"),
        # соцсети не компактны
        (proto(extra=["<p class=\"small\"><a href=\"https://vk.com/fondnauk\">Проекты Дробышевского ВКонтакте</a><br>\n\n"
                     "<a href=\"https://t.me/fondnauk\">Проекты Дробышевского в&nbsp;Telegram</a></p>"]),
         True, "длинные подписи соцсетей — ошибка"),
        # компактные соцсети — верно
        (proto(extra=[SOCIAL], verbatim_fragments=[SOCIAL]), False, "компактные соцсети дословно — верно"),
        # жирное выделение
        (proto(desc="<p><b><i>Алексея Савватеева</i></b> «Человек в&nbsp;эпоху искусственного интеллекта».</p>"
                   "<blockquote><p><b><i>Алексей Савватеев</i></b>&nbsp;— «Математика в&nbsp;эпоху ИИ». X</p>"
                   "<p><b><i>Станислав Дробышевский</i></b>&nbsp;— «Мозг человека в&nbsp;эпоху ИИ». Y</p></blockquote>"),
         True, "названия без жирного — ошибка"),
        (proto(desc=desc_ok), False, "всё жирное на месте — верно"),
    ]
    for q, want, comment in cases:
        hit = bool(cp.fondnauk_standard(q))
        if hit != want:
            problems.append("проверка стандарта Дробышевского для %s дала %s, "
                            "ожидалось %s (%s)" % (comment, hit, want, comment))
    return problems


def check_elementy_scope() -> list:
    """Только своё событие при разборе «Элементов»; образцы — с марта 2026.

    Ошибка 23.11.2026: на странице 449173 строка «Вечерняя школа
    Политехнического музея» в `sublink2` взята из карточки события 450833
    под заголовком «Ближайшие события» и записана как подзаголовок
    Гагаринки. Плюс 449173 датирована 08.10.2025 — такой образец не годится.
    """
    problems = []
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import elementy_detail as E
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать elementy_detail: %s" % exc]
    page = (
        "<div class='mb itemhead event'><div class='hdates'>08.10.2025</div>"
        "<div class='sublink'>Москва, Библиотека им. Гагарина</div></div>\n"
        "<h2>Ближайшие события</h2>\n"
        "<a href='/events/450833/Vechernyaya_shkola'><div class='sublink2'>"
        "Вечерняя школа Политехнического музея</div></a>\n"
        "<div class='itemblock memo'><p>Своё описание события.</p></div>"
    )
    own = E.own_event_html(page)
    for token, label in [("450833", "ID чужой карточки"),
                         ("Вечерняя школа", "чужой sublink2")]:
        if token in own:
            problems.append("в своё событие попал %s: %r" % (label, own))
    for token, label in [("Библиотека им. Гагарина", "своя площадка"),
                         ("Своё описание", "своё описание")]:
        if token not in own:
            problems.append("из своего события потеряна %s: %r" % (label, own))
    if E.event_date(page) != "2025-10-08":
        problems.append("дата взята не из шапки своего события: %s"
                        % E.event_date(page))
    if not E.sample_too_old(page):
        problems.append("образец от 08.10.2025 не помечен как старый")
    fresh = page.replace("08.10.2025", "05.03.2026")
    if E.sample_too_old(fresh):
        problems.append("образец от 05.03.2026 ошибочно помечен как старый")
    plain = "<div class='mb itemhead event'><p>Своё событие.</p></div>"
    if E.own_event_html(plain) != plain:
        problems.append("страница без «Ближайших событий» изменилась напрасно")
    return problems


def check_sweep_dedup() -> list:
    """Одно событие из двух источников распознаётся как одно (22.11.2026),
    а реестр с BOM читается и не перезаписывается пустым (урок CLI в тот же
    день, когда 124 события чуть не превратились в 7).
    """
    problems = []
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import sweep_lectories as S
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать sweep_lectories: %s" % exc]
    base = {"date": "2026-12-05", "time": "17:00",
            "title": "От Бернейса до блогеров: сто лет управления общественным мнением",
            "author": "Фёдор Сердотецкий"}
    site = {"date": "2026-12-05", "time": "17:00",
            "title": "Лекция преподавателя РАНХиГС и РУДН Федора Сердотецкого "
                     "«От Бернейса до блогеров: сто лет управления общественным мнением»",
            "author": "Федор Сердотецкий"}
    other = {"date": "2026-12-05", "time": "19:00",
             "title": "Мария Кюри: радиоактивность, ответственность, свобода",
             "author": "Елизавета Губанова"}
    next_day = dict(base, date="2026-12-06")
    for a, b, want, label in [
        (base, site, True, "Timepad и сайт — одно событие"),
        (base, other, False, "две лекции в один день — разные события"),
        (base, next_day, False, "тот же заголовок в другой день"),
    ]:
        got = S.same_event(a, b)
        if got != want:
            problems.append("дедупликация: %s — результат %s, ожидалось %s"
                            % (label, got, want))
    reg = {"lectories": {"zil": {"events": [dict(base, key="ZIL-4307285")]}}}
    found = S.find_existing(reg, dict(site, key="SITE-1155"))
    if not found or found[1]["key"] != "ZIL-4307285":
        problems.append("find_existing не нашёл событие по отпечатку")
    # BOM: тот же JSON с \ufeff в начале должен читаться идентично
    import io
    import json
    import tempfile
    data = {"version": 1, "lectories": {"x": {"events": [{"key": "K"}]}}}
    fd, path = tempfile.mkstemp(suffix=".json")
    try:
        with io.open(path, "w", encoding="utf-8-sig") as f:
            json.dump(data, f, ensure_ascii=False)
        if S.load_json(path, None) != data:
            problems.append("load_json не читает JSON с BOM")
    finally:
        os.close(fd)
        os.remove(path)
    return problems


def check_timepad_registry() -> list:
    """Общий ID-реестр: один Timepad ID = одно событие в любом таймпэде.

    Урок 26.11.2026: прототип/решение под одним префиксом не должны
    появляться заново под другим; ID прототипа считается только при наличии
    Timepad-источника, прошедшие даты из реестра убираются.
    """
    problems = []
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import sweep_lectories as S
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать sweep_lectories: %s" % exc]

    cases = [
        ({"key": "TP-4288577", "url": "https://vdnh.ru/events/4184/",
          "sources": ["https://cosmos-vdnh.timepad.ru/event/4288577/"]},
         {"4288577"}, "Timepad-источник в sources"),
        ({"key": "ZIL-4307285", "url": "https://zilcc.ru/afisha",
          "sources": ["https://zilcc.timepad.ru/event/4307285/"]},
         {"4307285"}, "Timepad ID в ключе и источнике"),
        ({"key": "VD-4306", "url": "https://vdnh.ru/events/4306/"},
         set(), "число в ключе ВДНХ — не Timepad ID"),
        ({"key": "NK-9203", "url": "https://site.ru/9203"},
         set(), "число в ключе «Некрасовки» — не Timepad ID"),
    ]
    for event, want, label in cases:
        got = S.timepad_ids(event)
        if got != want:
            problems.append("извлечение Timepad ID (%s): %s, ожидалось %s"
                            % (label, got, want))

    # Тот же ID под другим префиксом — уже учтённое событие.
    reg = {"lectories": {"zil": {"events": [
        {"key": "ZIL-4307285", "date": "2026-12-05",
         "title": "От Бернейса до блогеров", "status": "added",
         "url": "https://zilcc.timepad.ru/event/4307285/"}]}}}
    found = S.find_existing(reg, {
        "key": "SITE-1155", "date": "2026-12-05", "title": "Другое название",
        "url": "https://drugoi.timepad.ru/event/4307285/"})
    if not found or found[1]["key"] != "ZIL-4307285":
        problems.append("find_existing не нашёл событие по общему Timepad ID")

    # Прототип с Timepad-источником узнаётся по ID, даже если URL другой.
    info = {"date": "2026-12-05", "key": "TP-4455667", "status": "added"}
    proto = {"urls": {"https://site.ru/a"}, "ids": {"4455667": info}}
    new = {"key": "OTHER-1", "date": "2026-12-05",
           "url": "https://site.ru/b"}
    by_id = {"key": "TP-4455667", "date": "2026-12-05",
             "url": "https://zilcc.ru/afisha#4455"}
    usual, done = S.split_prototyped([new, by_id], proto)
    if usual != [new] or done != [by_id]:
        problems.append("сверка с прототипом по ID не сработала: %r / %r"
                        % (usual, done))

    # Решение в реестре обновляет ID-запись; прошедшая дата удаляется.
    # Дата «в будущем» считается от сегодняшнего дня, иначе тест состарится.
    import datetime
    future = (datetime.date.today()
              + datetime.timedelta(days=30)).isoformat()
    reg2 = {"lectories": {"a": {"events": [
        {"key": "TP-4455667", "date": future, "status": "added",
         "url": "https://a.timepad.ru/event/4455667/",
         "title": "Будущее событие"},
        {"key": "TP-1111111", "date": "2026-10-01", "status": "rejected",
         "url": "https://b.timepad.ru/event/1111111/",
         "title": "Прошедшее событие"}]}}}
    idx, changed = S.sync_timepad_index(reg2, proto, save=False)
    if not changed or "4455667" not in idx or "1111111" in idx:
        problems.append("общий ID-реестр не собран или не очищен: %r" % idx)
    reg2["lectories"]["a"]["events"][0]["status"] = "rejected"
    idx2, _ = S.sync_timepad_index(reg2, proto, save=False)
    if idx2.get("4455667", {}).get("status") != "rejected":
        problems.append("статус решения не попал в общий ID-реестр")
    if S.sync_timepad_index(reg2, proto, save=False)[1]:
        problems.append("пересборка ID-реестра не идемпотентна")

    # Две записи с одним ID — не «одно событие в двух источниках».
    reg3 = {"lectories": {
        "a": {"events": [{"key": "A", "date": "2026-12-05", "title": "X",
                          "url": "https://x.timepad.ru/event/5555555/"}]},
        "b": {"events": [{"key": "B", "date": "2026-12-05", "title": "Y",
                          "url": "https://z.timepad.ru/event/5555555/"}]}}}
    if S.check_registry_duplicates(reg3):
        problems.append("один Timepad ID в двух лекториях помечен дублем")

    # --mark по числовому ID обновляет все записи с этим ID, включая пару
    # «сайт + Timepad», иначе пересборка реестра вернула бы старый статус.
    import copy
    reg4 = {"lectories": {"vdnh": {"events": [
        {"key": "TP-5555555", "date": future, "status": "duplicate",
         "url": "https://x.timepad.ru/event/5555555/"},
        {"key": "VD-123", "date": future, "status": "duplicate",
         "also_ids": ["TP-5555555"], "url": "https://vdnh.ru/events/123"}]}}}
    proto_empty = {"urls": set(), "ids": {}}
    idx4, _ = S.sync_timepad_index(reg4, proto_empty, save=False)
    args = types.SimpleNamespace(mark="5555555", mark_status="rejected",
                                 note="причина", lectory=None, date=None,
                                 title=None, url=None, author=None,
                                 tp_index=copy.deepcopy(idx4), proto=proto_empty)
    old_save = S.save_json
    S.save_json = lambda *a, **kw: None
    try:
        S.do_mark({"lectories": [{"key": "vdnh", "name": "ВДНХ"}]}, reg4, args)
    finally:
        S.save_json = old_save
    records = reg4["lectories"]["vdnh"]["events"]
    if any(r["status"] != "rejected" for r in records):
        problems.append("--mark по ID обновил не все записи с этим ID")
    idx5, _ = S.sync_timepad_index(reg4, proto_empty, save=False)
    if idx5.get("5555555", {}).get("status") != "rejected":
        problems.append("решение по ID потерялось при пересборке реестра")
    return problems


def check_timepad_stop_boundary() -> list:
    """Timepad: стоп на прошедшем ПОСЛЕ блока будущих, не на первом прошедшем.

    Урок 26.11.2026 (лента КЦ ЗИЛ): в начале первой страницы пять прошедших
    карточек, затем 15 будущих, и только на второй странице — `4289673`
    «10 часов назад». Это и есть «вторая граница»: лидирующие прошедшие
    пропускаются, следующую страницу после них открываем.
    """
    problems = []
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import cdp_vdnh_timepad_collect as T
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать cdp_vdnh_timepad_collect: %s" % exc]

    for text, want in [
        ("10 часов назад", True),
        ("позавчера", True),
        ("вчера", True),
        ("через 12 часов", False),
        ("через 5 дней", False),
        ("сегодня", False),
        ("завтра", False),
        ("послезавтра", False),
        ("8 ноября %d" % (T.TODAY.year - 1), True),
    ]:
        got = T.is_past(text)
        if got != want:
            problems.append("is_past(%r) = %s, ожидалось %s"
                            % (text, got, want))

    from datetime import timedelta
    months_rev = {v: k for k, v in T.MONTHS.items()}
    old = T.TODAY - timedelta(days=3)
    no_year_past = "%d %s" % (old.day, months_rev[old.month])
    if not T.is_past(no_year_past):
        problems.append("дата без года раньше сегодняшней не признана прошедшей: %r"
                        % no_year_past)
    soon = T.TODAY + timedelta(days=5)
    with_year_future = "%d %s %d" % (soon.day, months_rev[soon.month], soon.year)
    if T.is_past(with_year_future):
        problems.append("будущая дата с явным годом признана прошедшей: %r"
                        % with_year_future)

    def card(i, past, date_text):
        return {"id": i, "past": past, "date": date_text}

    cards = [
        card(3943251, True, "179 дней назад"),
        card(3886403, True, "242 дня назад"),
        card(4277639, False, "через 12 часов"),
        card(4277996, False, "завтра"),
        card(4289673, True, "10 часов назад"),
        card(4289705, False, "через 16 дней"),
    ]
    messages = []
    future, seen, stop = T.select_future_cards(cards, False, messages.append)
    if [c["id"] for c in future] != [4277639, 4277996]:
        problems.append("вторая граница: выбраны %r, ожидалось [4277639, 4277996]"
                        % [c["id"] for c in future])
    if not seen or not stop:
        problems.append("вторая граница: seen_future=%s, stop=%s (ожидалось True/True)"
                        % (seen, stop))
    if not any("пропущено прошедшее в начале" in m for m in messages):
        problems.append("лидирующие прошедшие не помечены как пропущенные: %r"
                        % messages)
    if not any("4289673" in m for m in messages):
        problems.append("остановка на второй границе не зафиксирована в логе: %r"
                        % messages)

    # Прошедшая карточка после будущей на следующей странице тоже граница,
    # а будущие карточки ДО неё продолжают список.
    page2 = [card(4301558, False, "через 22 дня"),
             card(4309116, True, "3 дня назад")]
    future2, seen2, stop2 = T.select_future_cards(page2, seen)
    if [c["id"] for c in future2] != [4301558] or not seen2 or not stop2:
        problems.append("переход между страницами: %r, seen=%s, stop=%s"
                        % ([c["id"] for c in future2], seen2, stop2))

    # Страница только из прошедших не останавливает обход сама по себе —
    # её обрабатывает main(), проверяя `not page_future and not seen_future`.
    only_past, seen3, stop3 = T.select_future_cards(
        [card(1, True, "3 дня назад")], False)
    if only_past or seen3 or stop3:
        problems.append("страница без будущих дала future=%r, seen=%s, stop=%s"
                        % (only_past, seen3, stop3))
    return problems


def check_elementy_full_date() -> list:
    """Афиша на стыке лет: полная дата с годом и приоритет этого года.

    23.11.2026 событие 450765 в афише — `<div class='hdates'>14.01.2027</div>`,
    а первая строка описания всё ещё «14 января 2026 года». Парсер должен
    понимать оба класса даты и не верить году из текста, если афиша дала
    год явно.
    """
    problems = []
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    try:
        import scrape
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать scrape: %s" % exc]

    for raw, want in [
        ("08.12", ("08.12", None, None, None)),
        ("11&ndash;<wbr/>13.12", ("11.12", "13.12", None, None)),
        ("28.10—05.11", ("28.10", "05.11", None, None)),
        ("14.01.2027", ("14.01", None, 2027, 2027)),
        ("28.12.2026—05.01.2027", ("28.12", "05.01", 2026, 2027)),
    ]:
        got = scrape.parse_date_hint(raw)
        if got != want:
            problems.append("parse_date_hint(%r) = %r, ожидалось %r"
                            % (raw, got, want))
    if scrape.short_date_span("14.01.2027") != ("14.01", None):
        problems.append("short_date_span не понимает полную дату с годом")
    for snippet, want in [
        ("<div class='hdates'>14.01.2027</div>", "14.01.2027"),
        ("<div class='hdates short_date'>08.12</div>", "08.12"),
    ]:
        m = scrape.HDATES_RE.search(snippet)
        if not m or m.group(1) != want:
            problems.append("HDATES_RE не нашёл дату в %r" % snippet)
    if scrape.range_end_iso("2026-12-28", "05.01", 2027) != "2027-01-05":
        problems.append("range_end_iso не берёт явный год конца диапазона")

    # год из афиши перебивает год из текста описания
    fake = {"detail_html": "x", "detail_text": "x", "date_iso": "2026-01-14",
            "date_iso_end": None, "time_start": "19:00", "time_end": "20:30",
            "annot": None, "price_raw": None, "price_short": "Бесплатно",
            "reg_links": [], "speakers": [], "head_date": None}
    old_parse = scrape.parse_detail
    try:
        scrape.parse_detail = lambda ev: dict(fake)
        base = {"id": "450765", "date_dot": "14.01", "weekday": "Четверг",
                "time": "19:00"}
        out = scrape.enrich(dict(base, date_year=2027), sleep=0)
        if out["date_iso"] != "2027-01-14":
            problems.append("год из афиши не применён: %s" % out["date_iso"])
        out = scrape.enrich(dict(base), sleep=0)
        if out["date_iso"] != "2026-01-14":
            problems.append("без явного года дата из текста изменена: %s"
                            % out["date_iso"])
        # шапка страницы тоже может дать год, когда афиша без явного года
        fake["head_date"] = "2027-01-14"
        out = scrape.enrich(dict(base), sleep=0)
        if out["date_iso"] != "2027-01-14":
            problems.append("год из шапки страницы не применён: %s"
                            % out["date_iso"])
        fake["head_date"] = None
    finally:
        scrape.parse_detail = old_parse
    return problems


def check_known_gate() -> list:
    """Гейт «сначала сверка с сайтом/прототипами, потом таблица» (28.11.2026).

    Воспроизводит урок `institut-filosofii 4102509`: простая подстрока
    заголовка не находила опубликованное «Развитие концепции двух миров
    в XIX–XXI веках» (450561). Сверка по дате+почти-названию обязана найти дубль.
    """
    problems = []
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    try:
        import check_known_lecture as K
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать check_known_lecture: %s" % exc]
    known = [
        {"kind": "сайт", "id": "Элементы 450561", "date": "2026-12-17",
         "title": "Развитие концепции двух миров в XIX–XXI веках",
         "url": "https://elementy.ru/events/450561/", "sources": []},
        {"kind": "прототип", "id": "прототип TEST-9999", "date": "2026-12-19",
         "title": "Тестовая лекция о наблюдательной астрономии",
         "url": "", "sources": ["https://test.timepad.ru/event/9999999/"]},
        {"kind": "реестр", "id": "реестр MM-261211-ng-msk (duplicate)",
         "date": "2026-12-11", "title": "Новый год с Сурдиным и Семихатовым",
         "url": "https://mediomodo.ru/ss-msk", "sources": []},
    ]
    cases = [
        ({"title": "Развитие концепции двух миров в XIX–XX веках",
          "date": "2026-12-17", "url": "https://institut-filosofii--2026.timepad.ru/event/4102509/"},
         True, "XIX–XX против XIX–XXI в тот же день"),
        ({"title": "Тестовая лекция о наблюдательной астрономии",
          "date": "17 декабря c 19:00", "url": "https://test.timepad.ru/event/9999999/"},
         True, "тот же Timepad ID"),
        ({"title": "Новый год! С Владимиром Сурдиным и Алексеем Семихатовым!",
          "date": "2026-12-11", "url": "https://mediomodo.ru/ss-msk"},
         True, "тот же slug в реестре при другом заголовке"),
        ({"title": "Развитие концепции двух миров в XIX–XX веках",
          "date": "2026-12-18", "url": ""},
         False, "похожее название в другой день"),
        ({"title": "Лекция о происхождении персидских ковров",
          "date": "2027-02-01", "url": ""},
         False, "новая лекция"),
    ]
    for candidate, want, label in cases:
        got = bool(K.find_in_known(candidate, known))
        if got != want:
            problems.append("гейт сверки: %s — результат %s, ожидалось %s"
                            % (label, got, want))
    if not os.path.isfile(os.path.join(ROOT, "tools", "check_known_lecture.py")):
        problems.append("нет tools/check_known_lecture.py")
    return problems


def check_source_url_boundary() -> list:
    """Ссылка-источник в дедупликации совпадает ЦЕЛОЙ, не по префиксу.

    Урок 28.11.2026: `mediomodo.ru/drobyshevskij-piter` находился внутри
    `mediomodo.ru/drobyshevskij-piter-dop` (450967), и новый прототип
    MM-261220-drobyshevskij-piter скрывался как ложный дубль.
    """
    problems = []
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    try:
        import protolib as PL
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать protolib: %s" % exc]

    def event(title, url, date="2026-12-20"):
        return {"id": "450967", "date_iso": date, "title": title,
                "lecturer": "Станислав Дробышевский",
                "detail_html": '<p><a href="%s">Купить билет</a>.</p>' % url,
                "url": "https://elementy.ru/events/450967/"}

    proto = {"date_iso": "2026-12-20",
             "title": "Биологическое будущее человека",
             "lecturer": "Станислав Дробышевский",
             "url": "https://mediomodo.ru/drobyshevskij-piter",
             "sources": ["https://mediomodo.ru/drobyshevskij-piter"]}
    cases = [
        (event("Настоящий мужик. Как менялось представление о маскулинности",
               "https://mediomodo.ru/drobyshevskij-piter-dop"),
         False, "Slug-piter НЕ дубль slug-piter-dop"),
        (event("Настоящий мужик. Как менялось представление о маскулинности",
               "https://mediomodo.ru/drobyshevskij-piter"),
         True, "тот же slug — дубль"),
        (event("Настоящий мужик. Как менялось представление о маскулинности",
               "https://mediomodo.ru/drobyshevskij-piter/"),
         True, "тот же slug с завершающим слешем — дубль"),
        (event("Настоящий мужик. Как менялось представление о маскулинности",
               "https://mediomodo.ru/drobyshevskij-piter?p=1"),
         True, "тот же slug с параметром — дубль"),
        (event("Настоящий мужик. Как менялось представление о маскулинности",
               "https://mediomodo.ru/drobyshevskij-piter-dop", "2026-12-21"),
         False, "другая дата — не дубль"),
    ]
    for ev, want, label in cases:
        res = PL.find_duplicate(proto, [ev])
        hits = res[0]
        got = bool(hits)
        if got != want:
            problems.append("дедупликация: %s — дубль=%s, ожидалось %s (%s)"
                            % (label, got, want, hits))
    if not os.path.isfile(os.path.join(ROOT, "protolib.py")):
        problems.append("нет protolib.py")
    return problems


def check_arhe_short_url() -> list:
    """Ссылки «Архэ» публикуем в короткой форме `?p=<id+1>`.

    Урок 05.12.2026 (повторный): в поле 9 и «Доп. информации» снова оказались
    адреса `https://arhe.msk.ru/?post_type=tribe_events&p=N` — на сайте таких
    ссылок нет, и они отдают 404. Рабочая публичная страница — `?p=N+1`
    (проверяется по заголовку страницы).
    """
    problems = []
    tools_dir = os.path.join(ROOT, "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    try:
        import arhe_prototype as AP
    except Exception as exc:                        # noqa: BLE001
        return ["не удалось импортировать arhe_prototype: %s" % exc]

    cases = [
        ("https://arhe.msk.ru/?post_type=tribe_events&p=158592",
         "https://arhe.msk.ru/?p=158593", "длинная форма → короткая (+1)"),
        ("https://arhe.msk.ru/?post_type=tribe_events&amp;p=157315",
         "https://arhe.msk.ru/?p=157316", "HTML-вариант &amp; → короткая"),
        ("https://arhe.msk.ru/?p=158593",
         "https://arhe.msk.ru/?p=158593", "короткая форма не меняется"),
        ("https://tsentr-arhe-v-sankt-peter.timepad.ru/event/4344392/",
         "https://tsentr-arhe-v-sankt-peter.timepad.ru/event/4344392/",
         "чужая ссылка не меняется"),
    ]
    for src, want, label in cases:
        got = AP.short_arhe_url(src)
        if got != want:
            problems.append("%s: получено %s, ожидалось %s" % (label, got, want))
    return problems


def main() -> None:
    if not os.path.isdir(SKILLS_DIR):
        print("нет каталога .opencode/skills")
        sys.exit(1)

    skill_dirs = sorted(d for d in os.listdir(SKILLS_DIR)
                        if os.path.isdir(os.path.join(SKILLS_DIR, d)))
    if not skill_dirs:
        print("в .opencode/skills нет скиллов")
        sys.exit(1)

    ok = True
    for d in skill_dirs:
        problems = check_skill(os.path.join(SKILLS_DIR, d))
        tag = "OK  " if not problems else "FAIL"
        print("%s %s" % (tag, d))
        for p in problems:
            print("     - %s" % p)
        ok = ok and not problems

    mech = check_verbatim_fix()
    print("%s механика: --fix не трогает verbatim_fragments"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_nbsp_case()
    print("%s механика: правила nbsp учитывают регистр букв"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_mm_nbsp_generation()
    print("%s механика: генератор Medio Modo — nbsp после однобуквенных и перед числом"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_source_ids()
    print("%s механика: кнопка ID источника"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_yo_mertvec()
    print("%s механика: «мертвец» никогда не через «ё»"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_block_breaks()
    print("%s механика: пустая строка между абзацами описания"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_dash_lists()
    print("%s механика: пункты списка — <ul><li>, не тире в <p>"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_online_consistency()
    print("%s механика: «ОНЛАЙН» согласован в описании и полях 2/8"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_author_photo()
    print("%s механика: фото автора при on_elementy"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_author_photo_link()
    print("%s механика: 7.7 «Ссылка на фотографию» у нового автора"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_nested_quotes()
    print("%s механика: вложенные кавычки (ёлочки → лапки)"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_nested_b_head()
    print("%s механика: вложенные <b> в шапке описания"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_split_info_paras()
    print("%s механика: ссылки-источники одним абзацем"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_author_highlight_rules()
    print("%s механика: автор — двойная точка, дубль, выделения"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_author_desc_capital()
    print("%s механика: поле 7.4 с заглавной буквы"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_room_in_place()
    print("%s механика: зал/аудитория не в дате/месте и не в шапке"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_number_sign_and_age()
    print("%s механика: «№» без пробела и возраст только в поле 12"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_author_char_and_dup()
    print("%s механика: характеристика автора курсивом и запрет дубля"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_address_and_price()
    print("%s механика: цена без карты, адрес с этажом и номером входа"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_open_lecture_price()
    print("%s механика: открытая лекция/трансляция = бесплатно"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_split_price()
    print("%s механика: очно и онлайн могут стоить по-разному"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_map_and_phone()
    print("%s механика: карта сразу после адреса и формат телефона"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_author_cards()
    print("%s механика: каждому автору своя карточка, не общая"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_fondnauk_standard()
    print("%s механика: стандарт проектов Дробышевского (тег 31, образец 451032)"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_sweep_dedup()
    print("%s механика: дедупликация источников и чтение BOM реестра"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_timepad_registry()
    print("%s механика: общий Timepad-реестр по ID" %
          ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_timepad_stop_boundary()
    print("%s механика: Timepad — стоп на второй границе (после будущих)"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_elementy_scope()
    print("%s механика: только своё событие, образцы с марта 2026"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_elementy_full_date()
    print("%s механика: полная дата с годом в афише «Элементов»"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_known_gate()
    print("%s механика: сверка с сайтом/прототипами до вывода в таблицу"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_source_url_boundary()
    print("%s механика: ссылка-источник не совпадает по префиксу"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    mech = check_arhe_short_url()
    print("%s механика: ссылки «Архэ» — короткая форма ?p=<id+1>"
          % ("OK  " if not mech else "FAIL"))
    for p in mech:
        print("     - %s" % p)
    ok = ok and not mech

    print()
    if ok:
        print("РЕЗУЛЬТАТ: все скиллы валидны.")
        sys.exit(0)
    print("РЕЗУЛЬТАТ: найдены проблемы — исправить и прогнать заново.")
    sys.exit(1)


if __name__ == "__main__":
    main()