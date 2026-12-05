# -*- coding: utf-8 -*-
"""Временный дамп прототипов для аудита (удалить после проверки)."""
import io
import json
import os
import sys

IDS = ["TP-4339080", "TP-4341765", "TP-4343690", "TP-4344392",
       "TP-4343502", "TP-4343728", "TP-4343604"]

out = []
for pid in IDS:
    p = os.path.join("data", "prototypes", pid, "prototype.json")
    d = json.load(io.open(p, encoding="utf-8"))
    out.append("=" * 100)
    out.append(pid)
    out.append("title: %s" % d.get("title"))
    out.append("dates: %s .. %s | time %s-%s" % (d.get("date_iso"), d.get("date_iso_end"),
                                                d.get("time_start"), d.get("time_end")))
    out.append("lecturer: %s | place: %s | org: %s" % (d.get("lecturer"), d.get("place"), d.get("organizer")))
    out.append("--- FIELDS ---")
    for f in d.get("fields") or []:
        out.append("%-5s %s = %s" % (f.get("n"), f.get("name"), f.get("value")))
    out.append("--- DESC ---")
    out.append(d.get("desc_html") or "")
    out.append("--- EXTRA ---")
    for x in d.get("extra_html") or []:
        out.append(x)
    out.append("--- ANNOT ---")
    out.append(d.get("annot") or "")
    out.append("--- AUTHORS ---")
    out.append(json.dumps(d.get("authors"), ensure_ascii=False, indent=1))
    out.append("--- NOTES ---")
    out.append(d.get("notes") or "")
    out.append("--- VERBATIM ---")
    out.append(json.dumps(d.get("verbatim_fragments"), ensure_ascii=False, indent=1))
    out.append("--- MODEL ---")
    out.append(str(d.get("created_by_model")))
    out.append("")

txt = "\n".join(out)
dest = os.path.join(os.environ.get("TEMP", "."), "proto_dump.txt")
io.open(dest, "w", encoding="utf-8").write(txt)
print(dest)
