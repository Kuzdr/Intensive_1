# -*- coding: utf-8 -*-
"""Поиск потенциальных пропусков «ё» и nbsp в прототипах (временный скрипт)."""
import io
import json
import re

IDS = ["TP-4339080", "TP-4341765", "TP-4343690", "TP-4344392",
       "TP-4343502", "TP-4343728", "TP-4343604"]

YO = re.compile(r"(?i)\b(ее|еще|учен\w*|ученым|разберем\w*|пройдет\w*|идет|придет|"
                r"найдем\w*|поймем\w*|все|чем|нем|звезды|весны|пчелы|осел|зерна|весла)\b")
NUM = re.compile(r"\d\s+(год\w*|руб|класс\w*|век\w*|том\w*|курс\w*|лекци\w*|месяц\w*)")

for pid in IDS:
    d = json.load(io.open("data/prototypes/%s/prototype.json" % pid, encoding="utf-8"))
    parts = [("desc", d.get("desc_html") or "")]
    for f in d.get("fields") or []:
        parts.append(("field %s" % f["n"], f.get("value") or ""))
    for i, x in enumerate(d.get("extra_html") or []):
        parts.append(("extra %d" % i, x))
    parts.append(("annot", d.get("annot") or ""))
    verb = d.get("verbatim_fragments") or []
    print("=" * 90)
    print(pid)
    for label, txt in parts:
        for frag in verb:
            txt = txt.replace(frag, " ")
        for m in YO.finditer(txt):
            print("  YO? %-10s %s  :: %s" % (label, m.group(0), txt[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")))
        for m in NUM.finditer(txt):
            print("  NBSP? %-10s %s  :: %s" % (label, m.group(0), txt[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")))
