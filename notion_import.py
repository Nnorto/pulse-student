"""Загрузка локального экспорта видимого текста страниц в поисковую библиотеку."""
import json,sys,re,sqlite3
from pathlib import Path
from library import DB,MODEL,words,guard,embed,build
build([])
c=sqlite3.connect(DB)
c.execute('create table if not exists notes(path primary key,title,body)')
for url,(subject,title) in json.loads(Path('notion.json').read_text()).items():
    p=Path(sys.argv[1])/(re.search('[0-9a-f]{32}',url)[0]+'.json')
    if not p.exists():continue
    s=json.loads(p.read_text())['text'].replace('Skip to content','').strip()
    if len(s)<100 or 'Page not found' in s or 'This page is private' in s:continue
    if c.execute('select 1 from notes where path=? and body=?',(url,s)).fetchone():continue
    with c:
        c.execute('delete from passages where doc in (select id from files where path=?)',(url,))
        c.execute('insert or replace into notes values(?,?,?)',(url,title,s))
        doc=c.execute('insert or replace into files(path,subject,exam,size,modified,model,author) values(?,?,?,?,?,?,?)',(url,subject,'Notion',len(s.encode()),p.stat().st_mtime,MODEL,'Notion')).lastrowid
        w=s.split()
        for a in range(0,len(w),44):
            part=' '.join(w[a:a+56])
            try:guard(part)
            except ValueError:continue
            key=title+' '+part
            c.execute('insert into passages values(?,?,?,?,?)',(doc,1,part,' '.join(words(key)),embed(key).astype('f').tobytes()))
            if a+56>=len(w):break
        print(title,len(s))
