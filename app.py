import io, os, secrets, threading, functools
from pathlib import Path
from flask import Flask, request, render_template, redirect, send_file, abort, flash
from engine import Engine, parse, guard, MODEL

import student, library, smart, local_llm
from tutor import TOPICS
app=Flask(__name__)
app.secret_key=secrets.token_hex()
app.config.update(MAX_CONTENT_LENGTH=300*1024*1024,TRUSTED_HOSTS=['127.0.0.1','localhost'])
engine=Engine(os.getenv('SPPR_DB','pulse.sqlite'))
smart.install(engine)
student.install(engine)
db=engine.db
token=secrets.token_urlsafe()

# Браузер может заранее открыть несколько соединений. Сериализуем
# только обработчики с общей БД, а не ожидание данных из сокета.
lock=threading.RLock()
def serial(fn):
    @functools.wraps(fn)
    def run(*args,**kwargs):
        with lock:return fn(*args,**kwargs)
    return run

@app.get('/pulse-status')
def pulse_status():
    return 'pulse-v2'

@app.get('/book/<int:key>')
def book(key):
    c=library.connect()
    if not c:abort(404)
    r=c.execute('select * from files where id=?',(key,)).fetchone()
    if not r or r['exam']=='Notion' or not Path(r['path']).is_file() or Path(r['path']).stat().st_mtime!=r['modified']:abort(404)
    return send_file(r['path'])

@app.get('/file/<int:key>')
@serial
def file(key):
    d=db.execute('select * from docs where id=?',(key,)).fetchone()
    if not d: abort(404)
    return send_file(io.BytesIO(d['raw']),download_name=d['name'],as_attachment=not d['name'].lower().endswith('.pdf'))

@app.route('/',methods=['GET','POST'])
@serial
def home():
    tab=request.args.get('tab','ask')
    if request.method=='POST':
        f=request.form
        if f.get('token')!=token: abort(403)
        act=f['act']
        key=int(f.get('key',0))
        try:
            with db:
                if act=='grade':
                    attempt=student.grade(db,f)
                    return redirect('/?tab=quiz&attempt='+str(attempt))
                if act=='ask':
                    q=f['q'].strip() or f.get('topic','')
                    if q:
                        student.ask(engine,smart,q,f.get('topic',''),f.get('mode','auto'),int(f.get('count') or 0))
                    else:flash('Введите вопрос или выберите тему')
                elif act=='notion':
                    from export_import import load
                    flash('Обновлено страниц Notion — '+str(load(request.files['zip'].read())))
                    return redirect('/?tab=library')
                elif act=='rebuild': engine.rebuild()
                elif act=='upload':
                    file=request.files['file']
                    if key: db.execute('delete from docs where id=?',(key,))
                    engine.add(dict(f,name=Path(file.filename).name,active=int(f['active'])),file.read())
                elif act=='part':
                    doc,page=int(f['doc']),int(f['page'])
                    d=db.execute('select * from docs where id=?',(doc,)).fetchone()
                    pages=parse(d['name'],d['raw'])
                    s=f['body'].strip()
                    guard(s)
                    if not s or not 1<=page<=len(pages) or ' '.join(s.split()) not in ' '.join(pages[page-1].split()):
                        raise ValueError('Нужна точная выдержка с указанной страницы')
                    if key: db.execute('delete from parts where id=?',(key,))
                    db.execute('insert into parts(doc,page,body,model) values(?,?,?,?)',(doc,page,s,MODEL))
                elif act=='rule':
                    term,topic=f['term'].strip(),f['topic'].strip()
                    guard(term+' '+topic)
                    if not term or not topic: raise ValueError('Заполните оба поля')
                    if key: db.execute('delete from rules where id=?',(key,))
                    db.execute('insert into rules(term,topic) values(?,?)',(term,topic))
                elif act in ('docs','parts','rules'):
                    db.execute(f'delete from {act} where id=?',(key,))
                else: raise ValueError('Неизвестная операция')
                if act not in ('ask','rules','rule'): engine.index()
            if act!='ask': flash('Изменения сохранены')
        except Exception as e:
            flash('Операция отклонена. '+str(e))
        return redirect('/?tab='+tab)
    c=library.connect()
    stats=c.execute("select count(*) filter(where exam!='Notion'),coalesce(sum(size) filter(where exam!='Notion'),0),(select count(*) from passages),count(*) filter(where exam='Notion') from files where model=?",(MODEL,)).fetchone() if c else (0,0,0,0)
    query=request.args.get('q','').strip()
    results=library.search(c,query,request.args.get('subject',''),request.args.get('exam','')) if tab=='library' else []
    log=list(db.execute('select log.*,refs.title,refs.url from log left join refs on log.id=refs.logid order by log.id desc'))
    if tab=='ask' and log and not log[0]['url'] and 'свободный' not in log[0]['trace']:
        last=log[0]
        term=last['source'][:-4] if last['source'] and last['source'].endswith('.txt') else last['q']
        results=library.search(c,term,exam='Notion' if last['source'] else '')[:3]
    attempts=list(db.execute('select * from attempts order by id desc'))
    attempt=next((a for a in attempts if str(a['id'])==request.args.get('attempt')),None)
    guide=request.args.get('guide')
    if guide not in student.QUIZ:guide=None
    return render_template('home.html',guides=student.GUIDES,quizzes=student.QUIZ,guide=guide,attempt=attempt,attempts=attempts,llm=local_llm.ready(),notes=__import__('json').loads(Path('notion.json').read_text()),topics=TOPICS,stats=stats,query=query,results=results,tab=tab,token=token,docs=list(db.execute('select id,name,topic,author,date,active,access from docs')),
        parts=list(db.execute('select * from parts order by doc,page,id')),rules=list(db.execute('select * from rules')),
        log=log,model=MODEL)

if __name__=='__main__':
    app.run(port=5065,threaded=True)
