import json, datetime
d=json.load(open('data/monitor/pending.json',encoding='utf-8'))
items=d.get('items',[])
today=datetime.date.today().isoformat()
cands=[x for x in items if isinstance(x,dict) and x.get('status') in ('Нужно','Сомнительные')]
print('TODAY', today)
print('COUNT', len(cands))
for x in cands:
    print('===ITEM===')
    for k in ['status','title','date','date_text','time','place','city','source','source_name','url','links','external_id','lecturer','author','note','comment','reason','why','decision','id']:
        v=x.get(k)
        if v not in (None,'',[],{}):
            print(f'{k}: {v}')
