"""Локальный индекс PDF. Оригиналы остаются на диске."""
import sqlite3, json, hashlib, re
from pathlib import Path
import numpy as np
import pymupdf
from engine import embed, words, MODEL, CACHE, rrf, guard
DB=Path.home()/'.cache/sppr5/pulse-library.db'

def build(files):
    con=sqlite3.connect(DB)
    con.executescript('''create table if not exists files(id integer primary key,path unique,subject,exam,size,modified,model,author);
    create table if not exists passages(doc,page,body,terms,vec);''')
    for i,p in enumerate(files):
        p=Path(p).resolve()
        stat=p.stat()
        if con.execute('select 1 from files where path=? and modified=? and model=?',(str(p),stat.st_mtime,MODEL)).fetchone(): continue
        with con,pymupdf.open(p) as pdf:
            subject='Математика' if 'математика' in p.parts else 'Информатика'
            exam=next((v for v in p.parts if v in ('ЕГЭ','ОГЭ')),'Python')
            con.execute('delete from passages where doc in (select id from files where path=?)',(str(p),))
            doc=con.execute('insert or replace into files(path,subject,exam,size,modified,model,author) values(?,?,?,?,?,?,?)',(str(p),subject,exam,stat.st_size,stat.st_mtime,MODEL,pdf.metadata.get('author') or 'Не указан')).lastrowid
            for page in pdf:
                s=page.get_text()
                if len(s.strip())<24:
                    try:s=page.get_text(textpage=page.get_textpage_ocr(full=True,dpi=140,language='rus',tessdata=str(CACHE)))
                    except Exception:continue
                try: guard(s)
                except ValueError:continue
                w=s.split()
                for a in range(0,len(w),44):
                    body=' '.join(w[a:a+56])
                    if len(body)<20:break
                    con.execute('insert into passages values(?,?,?,?,?)',(doc,page.number+1,body,' '.join(words(body)),embed(body).astype('f').tobytes()))
                    if a+56>=len(w):break
            print(i,p.name,flush=True)
    print(con.execute('select count(*),sum(size) from files').fetchone(),con.execute('select count(*) from passages').fetchone())

if __name__=='__main__':
    import sys
    build(json.loads(Path(sys.argv[1]).read_text()))

def connect():
    if not DB.exists():return None
    c=sqlite3.connect(DB)
    c.row_factory=sqlite3.Row
    return c

def search(c,q,subject='',exam=''):
    if not c or not q:return []
    rows=list(c.execute("""select doc,page,body,terms,vec,path,subject,exam,modified from passages join files on doc=id
        where model=? and (?='' or subject=?) and (?='' or exam=?)""",(MODEL,subject,subject,exam,exam)))
    if not rows:return []
    terms=set(words(q))
    if not terms:return []
    sim=np.frombuffer(b''.join(r['vec'] for r in rows),dtype='f').reshape(-1,384)@embed(q)
    from collections import Counter
    bags=[Counter(r['terms'].split()) for r in rows]
    scores=np.zeros(len(rows))
    avg=np.mean([sum(b.values()) for b in bags]) or 1
    for t in terms:
        df=sum(t in b for b in bags)
        for i,b in enumerate(bags):
            if b[t]:scores[i]+=np.log((len(rows)+1)/(df+.5))*b[t]*2.5/(b[t]+1.5*(.25+.75*sum(b.values())/avg))
    ranks=rrf(np.argsort(-sim)[:100],[i for i in np.argsort(-scores)[:100] if scores[i]])
    out=[];seen=set()
    titles=json.loads(Path('notion.json').read_text())
    for i,_ in ranks.most_common():
        r=rows[i];key=r['doc'],r['page']
        if key in seen or not scores[i] or sim[i]<.18:continue
        seen.add(key)
        is_note=r['exam']=='Notion'
        name=titles[r['path']][1] if is_note else Path(r['path']).name
        out.append(dict(name=name,url=r['path'] if is_note else '',doc=r['doc'],page=r['page'],body=r['body'],subject=r['subject'],exam=r['exam']))
        if len(out)==6:break
    return out
