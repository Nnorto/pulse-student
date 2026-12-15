"""Карточки для самостоятельной работы и диагностика по навыкам."""
import re
from tutor import TOPICS,KEYS
GUIDES={
'Строки Python':"""Как работают строки в Python
Строка (str) хранит последовательность символов. Создай её в кавычках. Индексы начинаются с нуля, а −1 означает последний символ.
>>> s = 'Python'
>>> print(s[0], s[-1], len(s))  # P n 6
Срез s[1:4] берёт символы с индексами 1, 2 и 3. Правая граница не входит. Третье число задаёт шаг.
>>> print(s[1:4], s[::-1])  # yth nohtyP
Строки неизменяемы. Метод возвращает результат, а исходная строка остаётся прежней.
>>> print(s.upper(), s)  # PYTHON Python
Для соединения используй +, для повторения *, для проверки вхождения in. В f-строку можно вставить переменную.
>>> print(f'Я изучаю {s}')  # Я изучаю Python
Попробуй спросить «Все методы строк» или «Как работает split?».""",
'Методы строк Python':"""Все публичные методы str в Python 3.11
Строка неизменяема. Вызывай методы через точку. Функции len(s), str(x), ord(c) и chr(n) вызываются отдельно.
Регистр
upper() — перевести в верхний регистр
lower() — перевести в нижний регистр
capitalize() — первая буква в заглавной форме, остальные в нижнем регистре
title() — заглавные буквы в начале слов
casefold() — привести к форме для сравнения без учёта регистра
swapcase() — поменять регистр букв
Поиск
find() — первый индекс подстроки или −1
rfind() — последний индекс подстроки или −1
index() — первый индекс, при отсутствии возникает ValueError
rindex() — последний индекс, при отсутствии возникает ValueError
count() — число непересекающихся вхождений
startswith() — проверить начало
endswith() — проверить конец
Разбиение и сборка
split() — разбить слева по разделителю. Без аргументов объединяет серии пробельных символов.
rsplit() — разбить справа, отличие заметно при ограничении числа разбиений
splitlines() — разделить текст на строки
join() — соединить строки, используя исходную строку как разделитель
partition() — разбить на три части по первому вхождению разделителя
rpartition() — разбить на три части по последнему вхождению
Очистка и замена
strip() — убрать с обоих краёв пробельные символы или символы из заданного набора
lstrip() — убрать символы слева
rstrip() — убрать символы справа
removeprefix() — убрать точный префикс один раз
removesuffix() — убрать точный суффикс один раз
replace() — заменить вхождения подстроки
translate() — заменить или удалить символы по таблице
maketrans() — создать таблицу для translate
Проверки
isalnum() — только буквы и числовые символы
isalpha() — только буквы
isascii() — только ASCII, включая пустую строку
isdecimal() — только десятичные цифры
isdigit() — только цифры, включая надстрочные
isnumeric() — только числовые символы, включая некоторые дроби
isidentifier() — допустимая форма идентификатора без проверки ключевых слов
islower() — все символы с регистром строчные, есть хотя бы один такой символ
isupper() — все символы с регистром заглавные, есть хотя бы один такой символ
isprintable() — все символы печатаемые или строка пустая
isspace() — только пробельные символы
istitle() — проверить заглавную форму слов
Форматирование и кодировка
center() — выровнять по центру
ljust() — выровнять по левому краю
rjust() — выровнять по правому краю
zfill() — дополнить нулями слева с учётом знака
expandtabs() — заменить табуляции пробелами до следующей позиции табуляции
format() — подставить значения в шаблон
format_map() — подставить значения из отображения
encode() — преобразовать строку в байты
>>> 'кот пёс'.split()  # ['кот', 'пёс']
>>> '-'.join(['а', 'б'])  # 'а-б'
>>> '  мир  '.strip()  # 'мир'
>>> 'молоко'.replace('о', 'а')  # 'малака'
>>> 'банан'.find('н')  # 2
>>> 'банан'.count('а')  # 2
>>> '123'.isdigit()  # True""",
'Генераторы Python':"""Генераторы и списковые включения в Python
Списковое включение часто называют генератором списка. Квадратные скобки создают готовый список сразу.
>>> squares = [x*x for x in range(6) if x % 2]
>>> print(squares)  # [1, 9, 25]
Сначала перебираем числа от 0 до 5. У нечётных остаток от деления на 2 равен 1, поэтому остаются 1, 3 и 5. Возводим их в квадрат.
Генераторное выражение в круглых скобках выдаёт значения по одному. После исчерпания нужно создать новый генератор.
>>> g = (x*x for x in range(4))
>>> print(next(g))  # 0
>>> print(list(g))  # [1, 4, 9]
>>> print(list(g))  # []
Функция с yield сохраняет место остановки. Следующий вызов next продолжает выполнение.
>>> def numbers():
>>>     yield 10
>>>     yield 20
>>> print(list(numbers()))  # [10, 20]
Если нужен доступ по индексу, удобнее список. Для одного прохода по большой последовательности подойдёт генератор.""",
'Первые шаги в логарифмах':"""Как понять логарифмы
Логарифм показывает, в какую степень нужно возвести основание, чтобы получить число. Основание должно быть положительным и не равным единице. Аргумент строго больше нуля.
2³ = 8, поэтому log₂ 8 = 3. Проверка — возведи 2 в найденную степень.
Если log₂(x − 3) = 4, сначала проверь, что x − 3 > 0. Далее x − 3 = 2⁴ = 16, значит x = 19. Проверка — 19 − 3 = 16 > 0.
При положительных u и v верно logₐ(uv) = logₐ u + logₐ v. Для суммы u + v такого правила нет."""}
GUIDES['Практика генераторов'] = '''Генераторы Python
Определи, какие значения создаются и какие уже прочитаны.
Сначала повтори range и условие if.
После вызова next первый элемент уже получен.
1. Что вернёт [x + 1 for x in range(3)]? → Ответ: [1, 2, 3]
2. Что вернёт [x for x in range(6) if x % 2 == 0]? → Ответ: [0, 2, 4]
3. Чему равно sum(x*x for x in range(4))? → Ответ: 14
4. g = (2*x for x in range(4)). Что даст list(g) после next(g)? → Ответ: [2, 4, 6]
5. g = (x for x in range(3)). Чему равно sum(g) + sum(g)? → Ответ: 3'''
QUIZ={
'Строки Python':('Срезы строк',[
("Какой символ вернёт 'Python'[1]?",['P','y','t'],1,'Индексы начинаются с нуля. P стоит на позиции 0, y на позиции 1.'),
("Чему равно 'Python'[1:4]?",['yth','ytho','Pyt'],0,'Правая граница среза не входит. Возьми индексы 1, 2 и 3.'),
("Что выведет s = 'cat'; s.upper(); print(s)?",['CAT','ошибку','cat'],2,'Метод upper создаёт новую строку. Чтобы её сохранить, нужно присвоить результат переменной.')]),
'Генераторы Python':('Генераторы Python',[
('Какие числа отберёт условие if x % 2 в range(6)?',['0, 2, 4','1, 3, 5','1, 2, 3'],1,'Нулевой остаток в условии означает ложь. Остаются нечётные числа.'),
('Что вернёт [x*x for x in range(3)]?',['[1, 4, 9]','[0, 2, 4]','[0, 1, 4]'],2,'range(3) даёт 0, 1 и 2. Возведи каждое число в квадрат.'),
('g = (x for x in range(3)). Что даст list(g) после одного next(g)?',['[1, 2]','[0, 1, 2]','[]'],0,'Первый элемент уже получен через next. Генератор продолжит со второго.')]),
'Первые шаги в логарифмах':('Логарифмы',[
('Чему равно 2³?',['6','8','9'],1,'Повтори степени. Умножь три двойки друг на друга.'),
('Чему равен log₂ 8?',['3','4','16'],0,'Логарифм — это показатель степени. Двойку нужно возвести в третью степень.'),
('Когда определён log₂(x − 3)?',['x ≥ 3','x > 0','x > 3'],2,'Аргумент строго положителен. Реши x − 3 > 0, равенство нулю недопустимо.')])}

def install(engine):
    with engine.db as db:
        db.execute('create table if not exists attempts(id integer primary key,guide,topic,score,feedback,stamp default CURRENT_TIMESTAMP)')
        if db.execute("select 1 from addons where id='student-v1'").fetchone():return
        for name,body in GUIDES.items():
            engine.add(dict(name=name+'.txt',topic='Логарифмы' if 'логарифм' in name else name,author='Пульс',date='2026-12-15',access='public',active=1),body.encode())
        db.execute("insert into addons values('student-v1')")
        engine.index()

def guide(q):
    s=q.lower()
    if re.search(r'генератор|yield|списков.*включен|comprehension',s):return 'Генераторы Python'
    if re.search(r'\b('+'|'.join(x for x in dir(str) if not x.startswith('_'))+r')\b',s) or (re.search('строк|строч|стринг',s) and re.search('функц|метод|возможност',s)):return 'Методы строк Python'
    if re.search('строк|строч',s) and 'срез' not in s:return 'Строки Python'
    if 'логарифм' in s and re.search('объясни|понять|разбер|с нуля|простыми',s):return 'Первые шаги в логарифмах'

def ask(engine,smart,q,topic,mode,count):
    db=engine.db
    norm=q.lower()
    for i,num in enumerate('одну две три четыре пять шесть семь восемь девять десять'.split(),1):
        norm=re.sub(r'\b'+num+r'\b(?=\s+(?:зад|упраж|пример|уравнен))',str(i),norm)
    if mode=='auto' and 'генератор' in norm and 'пример' in norm and not re.search('зада|упраж',norm):mode='theory'
    if mode=='auto' and re.search(r'\d+\s*(зад|упраж|пример)|подбери|дай задач|собери|потренир',norm):mode='plan'
    topic=topic or next((t for t,k in zip(TOPICS,KEYS) if re.search(k,norm)), '')
    if mode=='plan' and not topic and re.search('строк|строч',norm):topic='Срезы строк'
    if mode=='plan' and 'генератор' in norm:
        r=db.execute("select * from docs where name='Практика генераторов.txt' and active=1 and access='public'").fetchone()
        rule=next((x['topic'] for x in db.execute('select * from rules order by id') if x['term'].lower() in norm),None)
        if r and (not rule or rule==r['topic']):
            score=db.execute("select score from attempts where topic='Генераторы Python' order by id desc").fetchone()
            score=score[0] if score else 0
            start=0 if score<50 else 1 if score<80 else 2
            n=re.search(r'(\d+)\s*(?:зад|упраж|пример)',norm)
            count=max(1,min(5,int(n[1]) if n else count or (2 if score<50 else 3)))
            start=min(start,5-count)
            items=list(dict.fromkeys(s for p in db.execute('select body from parts where doc=? order by id',(r['id'],)) for s in p[0].splitlines() if ' → Ответ: ' in s))
            if len(items)==5:
                db.execute('insert into log(q,answer,source,page,doc,trace) values(?,?,?,?,?,?)',(q,'\n'.join(['Генераторы Python · найди результат',*items[start:start+count]]),r['name'],1,r['id'],'Практика по результату самопроверки'))
                return
    key=guide(q)
    if mode in ('auto','theory') and key:
        r=db.execute("select * from docs where name=? and access='public' and active=1",(key+'.txt',)).fetchone()
        rule=next((x['topic'] for x in db.execute('select * from rules order by id') if x['term'].lower() in norm),None)
        if r and (not rule or r['topic']==rule):
            indexed=' '.join(' '.join(p[0].split()) for p in db.execute('select body from parts where doc=?',(r['id'],)))
            lines=[s for s in r['raw'].decode().splitlines() if ' '.join(s.split()) in indexed]
            if key=='Методы строк Python':
                methods=[s for s in lines if '() — ' in s and re.search(r'\b'+s.split('(')[0]+r'\b',norm)]
                if methods:
                    lines=['Методы строк Python',*methods]+[s for s in lines if s.startswith('>>>') and any('.'+m.split('(')[0]+'(' in s for m in methods)]
            if lines:
                db.execute('insert into log(q,answer,source,page,doc,trace) values(?,?,?,?,?,?)',(q,'\n'.join(lines),r['name'],1,r['id'],'Справочник · проверенные примеры'))
                return
    last=db.execute('select score from attempts where topic=? order by id desc',(topic,)).fetchone()
    score=last[0] if last else 35
    smart.ask(engine,norm if mode=='plan' else q,topic if mode in ('plan','prep') else '',score,mode,count)
    row=db.execute('select id,answer from log order by id desc').fetchone()
    ans=re.sub(r' · \d+% · ', ' · ',row['answer'],count=1)
    db.execute('update log set q=?,answer=? where id=?',(q,ans,row['id']))

def grade(db,form):
    key=form['guide']
    topic,items=QUIZ[key]
    errors=[]
    for i,(question,choices,correct,hint) in enumerate(items):
        value=int(form['a'+str(i)])
        if value not in range(len(choices)):raise ValueError('Выбери вариант')
        if value!=correct:errors.append(f'{question} Твой ответ — {choices[value]}. Верно — {choices[correct]}. {hint}')
    score=round(100*(len(items)-len(errors))/len(items))
    summary=['Повтори основу и реши две простые задачи.' if score<50 else 'Разбери ошибку и попробуй три задачи среднего уровня.' if errors else 'Все ответы верны. Переходи к трём задачам посложнее.',*errors]
    return db.execute('insert into attempts(guide,topic,score,feedback) values(?,?,?,?)',(key,topic,score,'\n'.join(summary))).lastrowid
