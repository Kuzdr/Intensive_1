import sys,os,time,json
sys.path.insert(0,'tools')
from cdp_vdnh_collect import Browser
ids = ['4353791','4349322','4344384','4351217','4351364','4351397','4354497','4337155','4344694','4337556']
out = {}
b = Browser('https://istorichka.timepad.ru/events/', needle='istorichka.timepad.ru', wait=10)
try:
    for i,eid in enumerate(ids,1):
        url=f'https://istorichka.timepad.ru/event/{eid}/'
        path=f'data/raw/cdp/ist_{eid}.html'
        try:
            b.evaljs("location.href='%s'" % url)
            time.sleep(5)
            html=b.evaljs('document.documentElement.outerHTML')
            title=b.evaljs('document.title')
            open(path,'w',encoding='utf-8').write(html)
            out[eid]={'ok':True,'title':title,'size':len(html),'path':path}
            print(i, eid, 'ok', len(html), title[:80])
        except Exception as e:
            out[eid]={'ok':False,'err':str(e)[:120]}
            print(i, eid, 'ERR', e)
finally:
    try: b.close()
    except: pass
open('data/monitor/_ist_detail.json','w',encoding='utf-8').write(json.dumps(out,ensure_ascii=False,indent=2))
print('done')
