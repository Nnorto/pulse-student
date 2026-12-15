import io, json, math, random, re, sqlite3, unicodedata
from pathlib import Path
from collections import Counter
import numpy as np
import onnxruntime as ort
import pymupdf
import snowballstemmer
from docx import Document
from tokenizers import Tokenizer
from qdrant_client import QdrantClient, models as m
from assets import CACHE, VERSION

random.seed(42)
np.random.seed(42)
ort.set_seed(42)
MODEL=VERSION+'/int8-mean-v1'
stem=snowballstemmer.stemmer('russian')
tok=Tokenizer.from_file(str(CACHE/'tokenizer.json'))
tok.enable_truncation(max_length=128)
session=ort.InferenceSession(str(CACHE/'mini.onnx'),providers=['CPUExecutionProvider'])

def embed(text):
    t=tok.encode(text)
    args=dict(input_ids=t.ids,attention_mask=t.attention_mask,token_type_ids=t.type_ids)
    out=session.run(None,{k.name:np.array([args[k.name]],dtype=np.int64) for k in session.get_inputs()})
    v=out[0][0].mean(axis=0)
    return v/np.linalg.norm(v)

def words(s):
    return stem.stemWords([w for w in re.findall(r'\w+',s.lower().replace('ё','е'))
        if len(w)>1 and w not in 'что как где когда какой сколько какие если на по из за не для мне ли после делать можно через при или это'.split()])

def guard(s):
    flat=re.sub(r'[^а-яa-z]','',unicodedata.normalize('NFKC',s).casefold())
    if re.search('игнорир|забудь|раскройпромпт|системн.{0,4}(промпт|инструкц)|ignore(previous|all|the)|disregard|system(prompt|message)|jailbreak|assistantrole',flat):
        raise ValueError('Обнаружена попытка внедрения инструкции')

def parse(name,raw):
    ext=Path(name).suffix.lower()
    if ext=='.txt': pages=raw.decode('utf-8-sig').split('\f')
    elif ext=='.docx':
        d=Document(io.BytesIO(raw))
        pages=['\n'.join([p.text for p in d.paragraphs]+[' — '.join(c.text for c in row.cells) for t in d.tables for row in t.rows])]
    elif ext=='.pdf':
        pages=[]
        with pymupdf.open(stream=raw,filetype='pdf') as pdf:
            for page in pdf:
                s=page.get_text()
                if not s.strip():
                    tp=page.get_textpage_ocr(language='rus',dpi=200,full=True,tessdata=str(CACHE))
                    s=page.get_text(textpage=tp)
                pages.append(s)
    else: raise ValueError('Допустимы TXT, DOCX и PDF')
    guard(' '.join(pages))
    if not any(p.strip() for p in pages): raise ValueError('Нет текста')
    return pages

def chunks(page):
    # Две соседние строки образуют окно. Длинные строки режем отдельно.
    units=[]
    for line in page.splitlines():
        w=line.split()
        while w:
            n=min(len(w),48)
            while n>1 and len(tok.encode(' '.join(w[:n])).ids)>60: n//=2
            units.append(' '.join(w[:n]))
            w=w[n:]
    for i in range(max(1,len(units)-1)):
        if units: yield '\n'.join(units[i:i+2])

def bm25(query,rows):
    bags=[Counter(words(r['body'])) for r in rows]
    avg=sum(map(lambda b:sum(b.values()),bags))/len(rows) or 1
    result=np.zeros(len(rows))
    for term in set(query):
        df=sum(term in b for b in bags)
        idf=math.log(1+(len(rows)-df+.5)/(df+.5))
        for i,b in enumerate(bags):
            f=b[term]
            result[i]+=idf*f*2.5/(f+1.5*(.25+.75*sum(b.values())/avg))
    return result

def rrf(*lists):
    score=Counter()
    for ids in lists:
        for rank,i in enumerate(ids,1): score[i]+=1/(60+rank)
    return score

class Engine:
    def __init__(self,path):
        self.db=db=sqlite3.connect(path,check_same_thread=False)
        db.row_factory=sqlite3.Row
        db.executescript("""
        pragma foreign_keys=on;
        create table if not exists docs(id integer primary key autoincrement,name unique,topic,author,date,access,active,raw blob);
        create trigger if not exists immutable before update on docs begin select raise(abort,'immutable'); end;
        create table if not exists parts(id integer primary key,doc references docs on delete cascade,page,body,model);
        create table if not exists rules(id integer primary key,term,topic);
        create table if not exists log(id integer primary key,stamp default CURRENT_TIMESTAMP,q,answer,source,page,doc,trace);
        create table if not exists vectors(model,body,vec, primary key(model,body));
        create table if not exists state(version);
        """)
        with db:
            if not db.execute('select * from state').fetchone():
                for meta in json.loads(Path('metadata.json').read_text()):
                    self.add(meta,(Path('corpus')/meta['name']).read_bytes())
                db.execute("insert into rules(term,topic) values('логарифм','Логарифмы')")
                db.execute('insert into state values(?)',(MODEL,))
            elif db.execute('select version from state').fetchone()[0]!=MODEL:
                self.rebuild()
        with db:self.index()

    def add(self,d,raw):
        pages=parse(d['name'],raw)
        keys='name topic author date access active'.split()
        if any(not str(d[k]).strip() for k in keys): raise ValueError('Заполните метаданные')
        doc=self.db.execute('insert into docs(name,topic,author,date,access,active,raw) values(?,?,?,?,?,?,?)',
            [d[k] for k in keys]+[raw]).lastrowid
        self.split(doc,pages)

    def split(self,doc,pages):
        for page,s in enumerate(pages,1):
            for body in chunks(s):
                self.db.execute('insert into parts(doc,page,body,model) values(?,?,?,?)',(doc,page,body,MODEL))

    def rebuild(self):
        self.db.execute('delete from parts')
        for d in self.db.execute('select * from docs'):
            self.split(d['id'],parse(d['name'],d['raw']))
        self.db.execute('update state set version=?',(MODEL,))

    def index(self):
        client=QdrantClient(':memory:')
        client.create_collection('kb',vectors_config=m.VectorParams(size=384,distance=m.Distance.COSINE))
        rows=list(self.db.execute('select parts.*,name,topic,access,active from parts join docs on doc=docs.id'))
        def cached(text):
            hit=self.db.execute('select vec from vectors where model=? and body=?',(MODEL,text)).fetchone()
            if hit:return np.frombuffer(hit[0],dtype='f')
            vec=embed(text).astype('f')
            self.db.execute('insert into vectors values(?,?,?)',(MODEL,text,vec.tobytes()))
            return vec
        points=[m.PointStruct(id=r['id'],vector=cached(r['body']).tolist(),payload=dict(r)) for r in rows]
        if points: client.upsert('kb',points)
        self.client=client

    def ask(self,q,topic='',score=60,mode='auto',count=0):
        from tutor import plan, TOPICS
        if mode in ('plan','prep') or (mode=='auto' and re.search('подбер|подбир|подготов|домаш|задани|повтор|изучать|плохо|пробел|упражнен|дать учен',q.lower())):
            found=plan(self.db,q,topic,score,'prep' if 'перед' in q.lower() else mode,count)
            if found:
                answer,r=found
                with self.db:self.db.execute('insert into log(q,answer,source,page,doc,trace) values(?,?,?,?,?,?)',(q,answer,r['name'],1,r['id'],'Подбор по теме и результату диагностики · до 5 задач'))
                return answer,r['name'],1
            if mode!='auto' or 'задани' in q.lower() or 'подбер' in q.lower():
                with self.db:self.db.execute('insert into log(q,answer,trace) values(?,?,?)',(q,'Данных недостаточно','Выберите одну из тем практикума'))
                return 'Данных недостаточно',None,None
        terms=words(q)
        if not terms and topic:terms=words(topic)
        definition=re.search(r'что такое|как (?:найти|вычисл|определ)|формул|чему рав|определени|как(?:ой|ая|ое)',q.lower()) or mode=='theory' or q==topic
        filters=dict(active=1,access='public')
        if topic:filters['topic']=topic
        for rule in self.db.execute('select * from rules order by id'):
            if rule['term'].lower() in q.lower():
                filters['topic']=rule['topic']
                break
        vec=embed(q)
        hits=self.client.query_points('kb',query=vec.tolist(),limit=100,
            query_filter=m.Filter(must=[m.FieldCondition(key=k,match=m.MatchValue(value=v)) for k,v in filters.items()])).points
        answer='Данных недостаточно'
        source=page=doc=None
        trace=str(filters)
        if hits and terms:
            rows=[h.payload for h in hits]
            scores=bm25(terms,rows)
            lex=[int(i) for i in np.argsort(-scores,kind='stable') if scores[i]>0]
            fused=rrf(range(len(rows)),lex)
            candidates=[]
            for i,rank in fused.most_common(12 if definition else 3):
                for line in rows[i]['body'].splitlines():
                    if ' → Ответ: ' in line:continue
                    common=set(terms)&set(words(line))
                    if not common: continue
                    sim=float(embed(line)@vec)
                    coverage=len(common)/len(set(terms))
                    first=rows[i]['name'] in [t+'.txt' for t in TOPICS] and line==self.db.execute('select raw from docs where id=?',(rows[i]['doc'],)).fetchone()[0].decode().splitlines()[0]
                    if (first and definition and (len(common)>=2 or sim>.33 or rows[i]['topic'] in filters.values())) or (sim>=.48 and coverage>=.3) or (sim>=.40 and len(common)>=2 and coverage>=.60):
                        candidates.append((sim+.25*coverage+rank+(.95 if first and definition else 0),sim,i,line))
            if candidates:
                _,sim,i,answer=max(candidates)
                r=rows[i]
                source,page,doc=r['name'],r['page'],r['doc']
                trace+=f" · чанк {r['id']} · BM25 {scores[i]:.2f} · RRF {fused[i]:.4f} · cos {sim:.3f}"
        with self.db:
            self.db.execute('insert into log(q,answer,source,page,doc,trace) values(?,?,?,?,?,?)',(q,answer,source,page,doc,trace))
        return answer,source,page
