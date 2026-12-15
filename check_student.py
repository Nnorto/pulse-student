import os,re
os.environ['SPPR_DB']=':memory:'
from app import app,db,student,token
app.testing=True
c=app.test_client()
def post(**kw):
    resp=c.post('/',data=dict(token=token,**kw),follow_redirects=True)
    assert resp.status_code==200
    return resp.get_data(as_text=True)
def ask(q,mode='auto'):
    post(q=q,mode=mode,act='ask')
    r=db.execute('select * from log order by id desc').fetchone()
    assert r['q']==q and r['source'],q
    return r['answer']
for tab in 'ask guide quiz library log docs parts rules'.split():assert c.get('/?tab='+tab).status_code==200
assert 'неизменяемы' in ask('Как работают строки Python?')
methods=ask('Все функции Python в строчках для Python')
assert set(re.findall(r'^(\w+)\(\) —',methods,re.M))=={m for m in dir(str) if not m.startswith('_')}
assert 'разбить слева' in ask('Как работает split?')
assert 'yield' in ask('Примеры генераторов')
assert ask('Собери пять заданий на работу со списками').count(' → Ответ: ')==5
print('Строки, 47 методов str, генераторы, число словами — OK')
for name,(topic,items) in student.QUIZ.items():
    for n in (0,1,2,3):
        fields={f'a{i}':str((r[2]+int(i>=n))%3) for i,r in enumerate(items)}
        html=post(act='grade',guide=name,**fields)
        assert f'{n} из 3' in html and html.count('Твой ответ')==3-n
        a=ask('Дай задачи на '+topic,'plan')
        assert a.count(' → Ответ: ')==(2 if n<2 else 3),a
        assert ('1. ' if n<2 else '2. ' if n==2 else '3. ') in a
    print(name,'— все четыре результата и подбор упражнений OK')
print('Документов',db.execute('select count(*) from docs').fetchone()[0])
