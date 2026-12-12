import sys,os,time
sys.path.insert(0,'tools')
from cdp_vdnh_collect import Browser
b = Browser('https://istorichka.timepad.ru/events/', needle='istorichka.timepad.ru', wait=10)
try:
    b.evaljs("location.href='https://istorichka.timepad.ru/events/'")
    time.sleep(6)
    title=b.evaljs('document.title')
    url=b.evaljs('location.href')
    html=b.evaljs('document.documentElement.outerHTML')
    print('title=',title)
    print('url=',url)
    print('size=',len(html))
    open('data/raw/cdp/istorichka_events_live.html','w',encoding='utf-8').write(html)
finally:
    try: b.close()
    except: pass
