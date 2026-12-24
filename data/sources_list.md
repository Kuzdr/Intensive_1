# Источники мониторинга (страницы списков/афиш)

> Список **страниц-источников для поиска новых событий** (афиши/списки), а не отдельных карточек. Обновлять вручную при появлении новых страниц. Для каждого источника указаны основной и запасные способы обхода и ссылки на инструкции в репозитории.

## Структура и поля

В таблицах: **Организатор/лента**, **URL страницы-списка**, **Тип**, **Основной способ**, **Запасные способы**, **Инструкции/примечания** (ссылки на файлы правил в репозитории).

---

## Общие правила обхода (из проекта)

- **Любой `timepad.ru` / поддомены Timepad (списки/афиши, карточки при разборе): ОСНОВНОЙ способ — запуск Edge через CDP/скрипты проекта.** Не использовать `webfetch`/прямые HTTP как первый шаг.  
  Инструкции: `AGENTS.md` («Способ получения страниц Timepad…»), `.opencode/skills/update-data/SKILL.md`. Инструменты: `tools/cdp_read.py`, `tools/timepad_parse.py`; кэши `data/raw/cdp/`. Запасные: сохранённые HTML в `data/raw/cdp/`, ручной просмотр в Edge и сохранение. При недоступности: `.opencode/skills/event-description/reference/availability_log.md` (повторы 1 мин → 5 мин).
- **`elementy.ru/events`:** сбор `scrape.py`, разбор карточек `tools/elementy_detail.py`. Инструкции: `AGENTS.md`, `ПАМЯТКА.md`, `update-data` skill. При сбое/пустой афише не затирать `data/events.json`, писать в `availability_log.md`.
- **JS-тяжёлые сайты:** `webfetch` часто только оболочка; основной способ — CDP/ручной просмотр в Edge, кэши `data/raw/`. Инструкции: `AGENTS.md`, `update-data` skill, `availability_log.md` при сбоях.
- **Обычные HTML:** `webfetch` (text/markdown) первой попыткой; запасные — повторы по правилу недоступности (`availability_log.md`, 1→5 мин), кэши/CDP/ручной просмотр. Инструкции: `AGENTS.md`, `update-data` skill.

---

## Элементы (сверка и выкачивание) — не включать в таблицы списка источников

- **Не включать как источник мониторинга в таблицы списка выше.** `https://elementy.ru/events` — агрегатор/основной поток проекта, а не очередной организатор для первичного поиска «новых» событий.
- **Сверяться с «Элементами» и с имеющимися данными/прототипами обязательно:** при обзоре любых источников из этого файла проверять дубли по дате/названию/автору/ID на «Элементах» и в репозитории (`data/events.json`, `data/prototypes/*/prototype.json`) по правилам проекта; учитывать, что событие может уже быть опубликовано.
- **Как выкачивать/обновлять (инструкция):** основной способ — `python -X utf8 scrape.py` (обновляет `data/events.json` с merge-логикой), разбор деталей — `tools/elementy_detail.py`, сборка — `python -X utf8 build.py`. При недоступности/ошибках — `AGENTS.md`, `ПАМЯТКА.md` (в т.ч. правило про пустую афишу/403), запись в `.opencode/skills/event-description/reference/availability_log.md`, повторы 1 мин → 5 мин. Локально цикл может запускаться через `serve.py` (кнопка), смысл тот же.
- **Инструкции:** `AGENTS.md`, `ПАМЯТКА.md`, `.opencode/skills/update-data/SKILL.md`, `.opencode/skills/event-description/reference/availability_log.md`.

---

## Архэ

**Дубли URL событий:** предпочтительно `https://arhe.msk.ru/?p=<ID>` > `https://arhe.msk.ru/?post_type=tribe_events&p=<ID>` (ID может отличаться на 1 — сверять по содержимому) > текстовый `?tribe_events=…` (только если других нет). Склеивать дубли по дате/названию/автору. **Важно:** не ставим курсы целиком, ставим отдельные лекции курсов.

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Архэ (страница) | https://arhe.msk.ru/?page_id=369 | HTML | webfetch / HTTP | Недоступность → `availability_log.md`, повторы 1→5 мин; кэши/CDP | `AGENTS.md`, `.opencode/skills/update-data/SKILL.md` (раздел Архэ) |
| Архэ (лента Tribe Events) | https://arhe.msk.ru/?post_type=tribe_events | HTML | webfetch / HTTP | См. выше | Основная лента сайта Архэ. |
| Архэ (страница) | https://arhe.msk.ru/?page_id=332 | HTML | webfetch / HTTP | См. выше | Страница-список/афиша. |
| Архэ (страница) | https://arhe.msk.ru/?page_id=3466 | HTML | webfetch / HTTP | См. выше | Страница-список/афиша. |
| Архэ (страница) | https://arhe.msk.ru/?page_id=81748 | HTML | webfetch / HTTP | См. выше | Страница-список/афиша. |
| Архэ (страница) | https://arhe.msk.ru/?page_id=32233 | HTML | webfetch / HTTP | См. выше | Страница-список/афиша. |
| Архэ (страница) | https://arhe.msk.ru/?page_id=77150 | HTML | webfetch / HTTP | См. выше | Страница-список/афиша. |
| Архэ (страница) | https://arhe.msk.ru/?page_id=14417 | HTML | webfetch / HTTP | См. выше | Добавлено по запросу. |
| Архэ, Timepad (Москва/общая) | https://arhe-events.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md` при сбоях. |
| Архэ, Timepad (СПб) | https://tsentr-arhe-v-sankt-peter.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## ВДНХ

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| ВДНХ (сайт) | https://vdnh.ru/events/ | HTML/JS (SPA) | **Edge/CDP или ручной обход в браузере** (JS обязателен) | Кэши `data/raw/*`; при автоматизации — CDP. `webfetch` даёт только оболочку. | **Важно:** фильтр «Лекции»; подгрузка порциями кнопкой «Показать ещё» (JS). Инструкции: `AGENTS.md`, `.opencode/skills/update-data/SKILL.md`, `availability_log.md` при сбоях. |
| Лекторий ВДНХ (Timepad) | https://lektorij-vdnh.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill. |
| Космос и авиация ВДНХ (Timepad) | https://cosmos-vdnh.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill. |
| Музей «Слово» (ВДНХ, Timepad) | https://slovo-vdnh.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill. |
| Павильон «АТОМ» (ВДНХ, Timepad) | https://atom-lab.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Добавлено по указанию пользователя. `AGENTS.md`, `update-data` skill. |
| Центр биотехнологий «БИОТЕХ» (ВДНХ, Timepad) | https://muzey-biotekh.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Добавлено по указанию пользователя. `AGENTS.md`, `update-data` skill. |

---

## КЦ ЗИЛ

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| КЦ ЗИЛ (афиша, сайт) | https://zilcc.ru/afisha | HTML | webfetch (text/markdown) | Недоступность → `availability_log.md` (1→5 мин), кэши/CDP/ручной просмотр | Желательно выбирать типы событий «Лекция», «Научное шоу». `AGENTS.md`, `.opencode/skills/update-data/SKILL.md`, `availability_log.md`. |
| КЦ ЗИЛ (Timepad) | https://zilcc.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Medio Modo

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Medio Modo (сайт) | https://mediomodo.ru/catalog | HTML | webfetch первой попыткой | Недоступность → `availability_log.md` (1→5 мин), кэши/CDP/ручной просмотр | Каталог/список событий. Карточки — страницы вида `mediomodo.ru/<slug>`. Инструкции: `AGENTS.md`, `.opencode/skills/update-data/SKILL.md`, `availability_log.md`. |

---

## Прямая речь

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Сайт «Прямая речь» (pryamaya.ru) | https://www.pryamaya.ru/?page=1&dateFrom=&dateTo=&formats%5B%5D=85 | HTML | webfetch первой попыткой | Кэши/ручной просмотр; `availability_log.md` при сбоях | Фильтр по формату (лекции). Карточки событий на pryamaya.ru. Инструкции: `AGENTS.md`, `update-data` skill. |

---

## Проекты Станислава Дробышевского (Фонд науки)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Фонд науки (Timepad) | https://fondnauk.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Лекторий «Живой город» (lectory2)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Живой город (сайт) | https://lectory2.ru/ | HTML/JS | webfetch первой попыткой; при JS — CDP/ручной просмотр | Кэши `data/raw/*`, CDP в Edge; `availability_log.md` при сбоях | В данных встречались ссылки вида `lectory2.ru/#lecture_<id>`. Инструкции: `AGENTS.md`, `update-data` skill (правила по Живому городу в AGENTS). |

---

## Neurocampus

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Neurocampus (Timepad) | https://neurocampus.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |
| Neurocampus (сайт) | https://neurocampus.su/events | HTML | webfetch первой попыткой | Недоступность → `availability_log.md` (1→5 мин), кэши/CDP/ручной просмотр | Карточки `neurocampus.su/tpost/...`. Инструкции: `AGENTS.md`, `update-data` skill. |

---

## Историчка

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Историчка (Timepad) | https://istorichka.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. Сайт Исторички — при необходимости уточнить/добавить. |

---

## РГПУ им. А.И. Герцена (Открытый кампус и проекты)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Открытый кампус Герценовского университета (анонсы) | https://www.herzen.spb.ru/about/proyekty/otkrytyy-kampus/anonsy/ | HTML | webfetch первой попыткой | Недоступность → `availability_log.md` (1→5 мин), кэши/CDP/ручной просмотр | `AGENTS.md`, `update-data` skill. |
| Открытый кампус (Timepad) | https://terraherz-spb.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |
| Проект «Современные достижения науки и техники» (Институт физики РГПУ) | https://sdnt-project.herzen.spb.ru/openlectures/ | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | `AGENTS.md`, `update-data` skill. |

---

## Некрасовка (ЦУНБ им. Н.А. Некрасова)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Некрасовка (афиша) | https://nekrasovka.ru/afisha | HTML | webfetch первой попыткой | Недоступность → `availability_log.md` (1→5 мин), кэши/CDP/ручной просмотр | Карточки `nekrasovka.ru/afisha/...`. Инструкции: `AGENTS.md`, `update-data` skill. |

---

## Политехнический музей

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Политех — цикл «Вечерняя школа» | https://polymus.ru/education/cycle/vechernyaya-shkola-politekhnicheskogo-muzeya | HTML | webfetch первой попыткой | Кэши/ручной просмотр; `availability_log.md` при сбоях | Карточки `polymus.ru/events/detail/...`. `AGENTS.md`, `update-data` skill. |
| Политех — календарь/афиша | https://polymus.ru/pages/calendar | HTML | webfetch первой попыткой | Кэши/CDP/ручной просмотр; `availability_log.md` при сбоях | Общий календарь событий. `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Дарвиновский музей

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Дарвиновский музей (сайт, проекты/события) | https://www.darwinmuseum.ru/projects/event | HTML | webfetch первой попыткой | Недоступность → `availability_log.md` (1→5 мин), кэши/CDP/ручной просмотр | Указано пользователем как страница-источник; проверять актуальность раздела. `AGENTS.md`, `update-data` skill. |
| darwinmuseum.timepad.ru | https://darwinmuseum.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Московский зоопарк

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Московский зоопарк (образовательные лекции) | https://moscowzoo.ru/education/open-lecture | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | `AGENTS.md`, `update-data` skill. |
| moscowzoo.timepad.ru | https://moscowzoo.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## СПбГУ (Санкт-Петербургский государственный университет)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| СПбГУ (календарь событий, сайт) | https://spbu.ru/news-events/calendar/ | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | Календарь событий самого госуниверситета (проверено 29.11.2026). Сюда НЕ относятся `school.spbstu.ru` и `spbstuni.timepad.ru` — это СПбПУ. `AGENTS.md`, `update-data` skill. |

---

## СПбПУ (Санкт-Петербургский политехнический университет Петра Великого / Санкт-Петербургский Политех)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| СПбПУ (афиша событий, сайт «Школьникам») | https://school.spbstu.ru/events/ | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | Добавлено 29.11.2026: страницы конкретных событий, например открытый лекторий по физике. `AGENTS.md`, `update-data` skill. |
| СПбПУ (лекторий новых технологий, сайт) | https://school.spbstu.ru/lektorii_novyh_tehnologiy/ | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | Ранее ошибочно значился под СПбГУ; домен `spbstu.ru` — это СПбПУ. `AGENTS.md`, `update-data` skill. |
| spbstuni.timepad.ru (СПбПУ) | https://spbstuni.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Лента принадлежит СПбПУ, не СПбГУ. `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Институт философии РАН

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| institut-filosofii--2026.timepad.ru | https://institut-filosofii--2026.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Московский планетарий (разделы)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Трибуна учёного (курсы) | https://planetarium-moscow.ru/courses/tribuna-uchenogo | HTML | webfetch первой попыткой | Кэши/CDP; `availability_log.md` при сбоях | Пример ленты раздела; при необходимости проверять другие `/courses/...`. `AGENTS.md`, `update-data` skill. |

---

## Лекторий «Вольнослушатель»

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Вольнослушатель (Timepad) | https://volnoslushatel.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `.opencode/skills/update-data/SKILL.md`, `availability_log.md`. |

---

## Парк науки ННГУ «Лобачевский Lab»

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Лобачевский Lab (Timepad) | https://lobachevskylab.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill. |
| Парк науки ННГУ (сайт, мероприятия) | https://naukann.ru/meropriyatiya/ | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Зануда

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Зануда (Timepad) | https://zanuda.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Astrocamp

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Astrocamp (Timepad) | https://astrocamp.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Свидетели научпопа

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Свидетели научпопа (Timepad) | https://nauchpop-moscow.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Технопарк Физтех-лицея им. Капицы

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Капица (сайт, лекции) | https://kapitsa.center/lecture_categories/lectures/ | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | `AGENTS.md`, `update-data` skill. |

---

## Курилка Гутенберга

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Курилка Гутенберга (Timepad, основной) | https://kurilka-gutenberga-events.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |
| Курилка Гутенберга (Timepad, Тюмень/другой) | https://kurilkaintmn.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Ельцин Центр

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Ельцин Центр (Екатеринбург, лекции) | https://yeltsin.ru/affairs/?cid=2&t=lecture | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | `AGENTS.md`, `update-data` skill. |
| Ельцин Центр (Москва, лекции) | https://yeltsin.ru/affairs/?cid=1&t=lecture | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | Добавлено по запросу (филиал в Москве). `AGENTS.md`, `update-data` skill. |
| Ельцин Центр (Timepad) | https://yeltsin-center.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Музей криптографии

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Музей криптографии (события) | https://cryptography-museum.ru/events | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | `AGENTS.md`, `update-data` skill. |

---

## Академия Грамоты

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Академия Грамоты (Timepad) | https://academy-gramota.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Сообщество «В смысле»

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| В смысле (сайт, ПОЛНАЯ афиша) | https://vsmysle.spb.ru/afisha/?w=all | HTML | webfetch первой попыткой | Недоступность → `availability_log.md`, кэши/CDP/ручной просмотр | **28.11.2026: брать только `?w=all` — 119 карточек; прежняя страница `?f=Лекция` отдавала только первую страницу (19 карточек), из-за чего обход был неполным.** Онлайн-трансляции Timepad не являются отдельными событиями — их приклеивать к очным карточкам (`tools/vsmysle_full_report.py`). |
| В смысле (Timepad) | https://soobshchestvo-vsmysle.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Oxta8

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Oxta8 (Timepad) | https://oxta8.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Планетарий/PlanetaliB (Timepad)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| planetalib.timepad.ru | https://planetalib.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Политвосток

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| politvostok.timepad.ru | https://politvostok.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Шпицберген

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| spitsbergen.timepad.ru | https://spitsbergen.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## "Истовый инженер" (Yadro Engineer)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| yadro-engineer.timepad.ru | https://yadro-engineer.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Твой сектор космоса

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| your-sector-of-space.timepad.ru | https://your-sector-of-space.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Библиотека им. Гагарина

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| zaobiblio.timepad.ru | https://zaobiblio.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Название организатора требует уточнения. `AGENTS.md`, `update-data` skill, `availability_log.md`. |

---

## Парк «Зарядье» (лектории «Естественно» и «Метафраза»)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Парк «Зарядье» (Timepad) | https://zaryadyepark.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Общая афиша парка «Зарядье». `AGENTS.md`, `update-data` skill, `availability_log.md` при сбоях. |
| Лекторий «Естественно» (парк «Зарядье») | https://welcome.zaryadyepark.ru/estestvenno | HTML | webfetch / HTTP | Недоступность → `availability_log.md`, повторы 1→5 мин; кэши/CDP/ручной просмотр | Афиша лектория «Естественно»: блок «Расписание» на странице лектория. `AGENTS.md`, `update-data` skill. |
| Лекторий «Метафраза» (парк «Зарядье») | https://welcome.zaryadyepark.ru/metaphase | HTML | webfetch / HTTP | Недоступность → `availability_log.md`, повторы 1→5 мин; кэши/CDP/ручной просмотр | Афиша лектория «Метафраза»: блок «Программа» на странице лектория. `AGENTS.md`, `update-data` skill. |

---

## Библиотека иностранной литературы

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Библиотека иностранной литературы (афиша) | https://libfl.ru/ru/events#{%22category%22:%225babc53c8c832a800e0a2889%22} | HTML/JS | **Edge+CDP** (`tools/cdp_read.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | JS-список; фильтр категории «Лекция». `AGENTS.md`, `availability_log.md`. |
| Франкотека (Библиотека иностранной литературы, Timepad) | https://frankoteka-libfl.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Пагинация до «второй границы». `AGENTS.md`, `availability_log.md`. |
| Информационно-культурный медиацентр БРИКС+ (Timepad) | https://mediacenter-brics.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Пагинация до «второй границы». `AGENTS.md`, `availability_log.md`. |
| Ибероамериканский культурный центр (Timepad) | https://iberoamerikanskiy-kulturn.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Пагинация до «второй границы». `AGENTS.md`, `availability_log.md`. |
| Центр культур англоязычных стран / Anglophone Cultural Centre (Timepad) | https://acc.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`) | Кэши `data/raw/cdp/`, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Пагинация до «второй границы». `AGENTS.md`, `availability_log.md`. |

**Критерии отбора.** Организатор добавлен пользователем 01.12.2026. СТРОГИЙ
ОТБОР (решение пользователя): много языковых занятий и других не-лекций, а
также лекций по литературе/музыке и т.п.; подходим строго.

**Берём:** лингвистику (НО НЕ практическое обучение языкам), археологию,
естественные науки, филологические и т.п. лекции, которые читают ученые.

**НЕ берём:** языковые занятия/разговорные клубы/«медленное чтение»/
встречи носителей; концерты, спектакли, кинопоказы, мастер-классы, семинары,
тренинги, книжные клубы/встречи с авторами; обычные лекции по литературе/
музыке/истории/философии вне указанных тем. Неоднозначное — «Сомнительные».
Если автор-чтец не назван — помечать «автор не найден».

---

## Процесс обзора источников (реестр и очереди)

При проверке источников из этого списка **не создавать сразу прототипы**. Рабочий процесс (по договорённости):

1. **Сформировать реестр кандидатов** (список найденных событий) по всем проверенным источникам, **объединяя дубли**, если одно и то же событие встречается в нескольких источниках (сверять по дате/названию/автору/ссылкам). **«Элементы»** использовать для **сверки** и контроля дублей (см. раздел выше), а также сверяться с уже имеющимися данными и прототипами в репозитории (`data/events.json`, `data/prototypes/*/prototype.json`).
2. **Разделить на очереди:** **«Нужно»**, **«Сомнительные»**, **«Не нужно»**.
3. **«Не нужно»** в диалог **не выводить**, но **записывать в отдельный файл для просмотра** (например отчёт обзора в `data/`, имя и формат согласовать с пользователем), чтобы решения можно было перепроверить.
4. **«Нужно» и «Сомнительные»** предъявлять пользователю для подтверждения (что добавлять, что нет). После подтверждения — создавать прототипы/данные по обычным правилам проекта.
5. **Критерии отбора по лекториям/организаторам** должны быть зафиксированы явно (в примечаниях к группам в этом файле или в отдельном документе). В репозитории эти критерии **сейчас не собраны в одном месте** (ранее обсуждались в диалоге); их нужно **восстановить у пользователя и записать**, иначе отбор будет непоследовательным. В примечаниях к группам ниже критериев, как правило, нет — при добавлении правил указывать их там.

---

## Бар «Бражник» (Санкт-Петербург)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Бар «Бражник» (сайт, афиша) | https://brajnikbar.ru/events | HTML/JS (Tilda) | webfetch / HTTP для страницы события; для афиши — **Edge+CDP** (`tools/cdp_read.py`) или ручной просмотр (список подгружается JS) | При недоступности → `availability_log.md`, повторы 1→5 мин; кэши `data/raw/cdp/` | Научно-просветительский лекторий в баре. Страницы событий: `https://brajnikbar.ru/tpost/<slug>` (появляются на главной `https://brajnikbar.ru/` незадолго до события). **Важно:** на `/events` анонсы публикуются заранее, но БЕЗ ссылок на страницы событий; ссылки появляются позже на главной. Поэтому мониторить нужно и `/events` (анонсы/даты), и главную (появление tpost-ссылок). Образцы на «Элементах»: 450487, 450464. Префикс прототипа: `BR-<YYMMDD>-<slug>`. `AGENTS.md`. |

---

## Как добавлять новые источники

1. Добавлять **только страницы-списки/афиши** (или явно помеченные ленты), не отдельные карточки событий, если иное не оговорено. **Группировать по организатору** (даже если источник один).
2. Для любых URL с доменом `timepad.ru` / поддоменами Timepad: основной способ **Edge + CDP** (`tools/cdp_read.py`, `tools/timepad_parse.py`), в примечаниях указывать ссылки: `AGENTS.md`, `.opencode/skills/update-data/SKILL.md`, `.opencode/skills/event-description/reference/availability_log.md`.
3. Для нестандартного обхода (JS, капча, API) — кратко описать и указать инструменты/кэши (`data/raw/`, `data/raw/cdp/`).
4. При недоступности: действовать по `AGENTS.md`, писать в `.opencode/skills/event-description/reference/availability_log.md`, повторы 1 мин → 5 мин, при необходимости дополнять `notes` прототипа.
5. **Идентификаторы в репозитории (соглашения, если применимо):** для событий с карточками Timepad часто используют префикс `TP-<id Timepad>` в `data/prototypes/` (по id события на Timepad). Для ВДНХ без Timepad — `VD-<id страницы vdnh.ru>`. Для «Живого города» — `ZG-<id>`. Для «Прямой речи» — префикс `PR-...` (по принятому правилу в проекте). Для Политеха — `PM-...`. Для Ельцин Центра единый префикс не зафиксирован в явном виде; при добавлении прототипов различать площадку/город в полях (Екатеринбург vs Москва) и при необходимости уточнять в `notes` прототипа. При добавлении нового организатора — фиксировать правило префикса в этом файле (в примечаниях группы).

## Институт физиологии им. И. П. Павлова РАН / «Павловские Колтуши»

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Павловские Колтуши (о проекте/афиша) | https://pavlov-koltushi.ru/about | HTML (Tilda) | webfetch / HTTP | Кэши/CDP/ручной просмотр; при недоступности — vailability_log.md, повторы 1→5 мин | Сайт проекта; события могут быть на отдельных страницах (напр. /mozg). AGENTS.md, update-data. |
| Популярный ArtSci (ИФ РАН), Timepad | https://populyarnyy-artsci.timepad.ru/events/ | Timepad (список) | **Edge + CDP** (	ools/cdp_read.py, 	ools/timepad_parse.py) | Кэши data/raw/cdp/, ручной просмотр в Edge | **Timepad — только Edge/CDP.** Сейчас может быть без актуальных событий. AGENTS.md, update-data, vailability_log.md. |


## «Математика добра» (harmful.online)

| Организатор/лента | URL страницы-списка | Тип | Основной способ | Запасные способы | Инструкции/примечания |
|---|---|---|---|---|---|
| Математика добра (расписание) | https://harmful.online/dobro/ | HTML (страница с JSON-данными лекций) | webfetch / HTTP | Кэши/CDP/ручной просмотр; при недоступности — `availability_log.md`, повторы 1→5 мин | Новый проект. Конкретная лекция: `?lecture=<id>`. Данные лекций (в т.ч. summary) встроены в `data-program` на странице. |

