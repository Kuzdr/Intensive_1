# -*- coding: utf-8 -*-
import io
import re
import sys

sys.path.insert(0, "tools")
import protolib as P

t = io.open("tools/arhe_data.py", encoding="utf-8").read()
i = t.find('"TP-4339080"')
j = t.find('"TP-4341765"')
seg = t[i:j]
print("--- YO_INVARIANTS with ё in TP-4339080 ---")
for w in P.YO_INVARIANTS:
    for m in re.finditer(re.escape(w), seg):
        print(w, "::", seg[max(0, m.start() - 70):m.end() + 70].replace("\n", " | "))
print("--- all ё in segment ---")
for m in re.finditer("ё", seg):
    print(seg[max(0, m.start() - 25):m.end() + 25].replace("\n", " | "))
print("--- YO_INVARIANTS with ё in all 7 configs ---")
ids = ["TP-4339080", "TP-4341765", "TP-4343690", "TP-4344392",
       "TP-4343502", "TP-4343728", "TP-4343604"]
for k, pid in enumerate(ids):
    a = t.find('"%s"' % pid)
    b = t.find('"%s"' % ids[k + 1]) if k + 1 < len(ids) else t.find('"notes":', a + 10)
    sub = t[a:b]
    for w in P.YO_INVARIANTS:
        for m in re.finditer(re.escape(w), sub):
            print(pid, w, "::", sub[max(0, m.start() - 50):m.end() + 50].replace("\n", " | "))
