"""Локальная генерация. Один экземпляр, выгрузка после простоя."""
import atexit, json, os, secrets, socket, subprocess, threading, time, urllib.request
from model_setup import ROOT, MODEL

_http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
_lock=threading.RLock()
_proc=None
_timer=None
_key=secrets.token_hex(24)
_url=None

def binary():
    return next(ROOT.glob('*/llama-server'),ROOT/'llama-server')

def ready():
    return MODEL.is_file() and binary().is_file()

def stop():
    global _proc
    with _lock:
        if _proc and _proc.poll() is None:
            _proc.terminate()
            try:_proc.wait(timeout=4)
            except subprocess.TimeoutExpired:_proc.kill()
        _proc=None
atexit.register(stop)

def request(path,payload=None,timeout=2):
    req=urllib.request.Request(_url+path,headers={'Authorization':'Bearer '+_key,'Content-Type':'application/json'},
        data=json.dumps(payload).encode() if payload is not None else None)
    with _http.open(req,timeout=timeout) as r:return json.load(r)

def start():
    global _proc,_url
    if _proc and _proc.poll() is None:return
    if not ready():raise RuntimeError('Сначала установите модель')
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    _url='http://127.0.0.1:'+str(port)
    with (ROOT/'server.log').open('w') as log:
        _proc=subprocess.Popen([str(binary()),'-m',str(MODEL),'--host','127.0.0.1','--port',str(port),
            '-c','4096','-np','1','-t','4','--jinja','--reasoning','off','--no-webui','--api-key',_key],
            stdout=log,stderr=log)
    for _ in range(140):
        if _proc.poll() is not None:break
        try:
            if request('/health').get('status')=='ok':return
        except OSError:time.sleep(.25)
    stop()
    raise RuntimeError('Движок не запустился')

def generate(system,user,limit=450):
    global _timer
    with _lock:
        if _timer:_timer.cancel()
        try:
            start()
            args=dict(messages=[dict(role='system',content=system),dict(role='user',content=user+' /no_think')],
                temperature=.15,seed=42,max_tokens=limit,chat_template_kwargs={'enable_thinking':False})
            choice=request('/v1/chat/completions',args,timeout=100)['choices'][0]
            text=choice['message']['content'].split('</think>')[-1].strip()
            if not text or '<think>' in text:raise ValueError('Пустой ответ')
            if choice.get('finish_reason')=='length':text+='\n[Достигнут лимит ответа]'
            return text
        finally:
            _timer=threading.Timer(300,stop)
            _timer.daemon=True
            _timer.start()
