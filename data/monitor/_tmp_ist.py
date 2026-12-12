import re
html=open('data/raw/cdp/istorichka_events.html',encoding='utf-8').read()
links = re.findall(r'href="(https://[^"]*timepad\.ru/event/\d+/?)"', html)
links = list(dict.fromkeys(links))
print('event links', len(links))
for l in links[:30]: print(l)
links2 = re.findall(r'href="(/event/\d+/?)"', html)
print('rel', len(set(links2)))
# also look for titles
# find around event links
for m in re.finditer(r'/event/(\d+)', html):
    pass
ids = list(dict.fromkeys(re.findall(r'/event/(\d+)', html)))
print('ids', len(ids), ids[:20])
