import json,re
from pathlib import Path
TOPICS=[d['topic'] for d in json.loads(Path('metadata.json').read_text())[:14]]
KEYS=['логарифм','производн','тригонометр|синус','вероятност','планиметр|треугольник','стереометр|пирамид','квадратн.*уравнен|дискриминант','срез','списк|append','цикл|range','счислен|двоичн','импликац|логик','рекурси','таблиц.*excel|электронн.*таблиц|абсолютн.*ссылк']
def plan(db,q,topic,score,mode,count):
    if not topic:
        topic=next((t for t,k in zip(TOPICS,KEYS) if re.search(k,q.lower())),None)
    if topic not in TOPICS:return
    for rule in db.execute('select * from rules order by id'):
        if rule['term'].lower() in q.lower():
            if rule['topic']!=topic:return
            break
    row=db.execute("select * from docs where active=1 and access='public' and name=? and topic=?",(topic+'.txt',topic)).fetchone()
    if not row:return
    lines=row['raw'].decode().splitlines()
    if len(lines)!=8 or not all(' → Ответ: ' in s for s in lines[3:]):return
    indexed='\n'.join(r[0] for r in db.execute('select body from parts where doc=?',(row['id'],)))
    if not all(s in indexed for s in lines):return
    n=re.search(r'(\d+)\s*%',q)
    if n:score=int(n[1])
    score=max(0,min(100,score))
    n=re.search(r'(\d+)\s*(?:зада|упраж|пример)',q)
    if n:count=int(n[1])
    start=0 if score<50 else 1 if score<80 else 2
    if 'от прост' in q.lower():start,count=0,5
    if count:start=min(start,5-min(5,count))
    tasks=lines[3+start:3+start+(min(5,count) if count else (2 if score<50 else 3))]
    notes=['Восстановите базовые навыки','Разберите ошибку на примере','Проверьте перенос навыка на сложные задания']
    header=f'{topic} · {score}% · '+notes[0 if score<50 else 1 if score<80 else 2]
    if mode=='prep':return '\n'.join([header,*lines[1:3],lines[0]]),row
    return '\n'.join([header,*lines[:3],*tasks]),row
