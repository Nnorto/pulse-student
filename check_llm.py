import os, re
os.environ['SPPR_DB']=':memory:'
from app import app,engine,db,token
import smart
app.testing=True
client=app.test_client()
for q,mode in [('собери 5 задач на квадратные уравнения','auto'),('Собери ученику домашку из 10 заданий на квадратные уравнения, первые три простые, остальные уровня ОГЭ','auto'),('формула приведения','auto'),('формула сокращенного умножения','auto'),('формулы производных','auto'),('Объясни срезы строк на примере','auto'),('Почему в квадратном уравнении коэффициент a не должен быть нулём?','chat')]:
    r=client.post('/',data=dict(token=token,q=q,mode=mode,act='ask'),follow_redirects=True)
    assert r.status_code==200
    log=db.execute('select * from log order by id desc').fetchone()
    print(q,log['trace'],log['answer'][:420],flush=True)
    if 'собери' in q.lower():
        n=int(re.search(r'\d+',q)[0])
        assert log['answer'].count(' → Ответ: ')==n
        assert r.data.count(b'class=task')==n
    elif 'формул' in q:assert 'дискриминант' not in log['answer'].lower() and log['source']
    else:assert 'Qwen3' in log['trace']
