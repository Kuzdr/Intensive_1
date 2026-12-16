import re
h=open('data/raw/cdp/anuka_4356920.html',encoding='utf-8',errors='ignore').read()
for m in re.finditer(r'(\d[\d\s]*)\s*(?:руб|₽|RUB)', h, re.I):
    ctx=h[max(0,m.start()-30):m.end()+30]
    print('PRICE:', m.group(0)[:60], '|||', ctx[:100])
for m in re.finditer(r'"price"[^,}]{0,80}', h):
    print('JSON:', m.group(0)[:100])
# look for "бесплат"
for m in re.finditer(r'бесплат[^<"\n]{0,40}', h, re.I):
    print('FREE:', m.group(0)[:60])
