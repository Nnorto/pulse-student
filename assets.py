from pathlib import Path
import hashlib, subprocess, concurrent.futures
CACHE=Path.home()/'.cache/sppr5'
VERSION='Xenova/paraphrase-multilingual-MiniLM-L12-v2@2c4055b12046f11709e9df2c122e59ffbdc2f900'
URL='https://huggingface.co/'+VERSION.replace('@','/resolve/')+'/'
def fetch(url,*args):
    import tempfile
    with tempfile.NamedTemporaryFile() as tmp:
        subprocess.run(['curl','-o',tmp.name,'--http1.1','-fsSL','--retry','4','--retry-all-errors','--max-time','180',*args,url],check=True)
        return tmp.read()
def part(i):
    a=i*2000000
    b=min(a+2000000,118308126)
    p=CACHE/f'{i}.part'
    if not p.exists() or p.stat().st_size!=b-a:
        data=fetch(URL+'onnx/model_quantized.onnx','-r',f'{a}-{b-1}')
        if len(data)!=b-a: raise ValueError('Ошибка загрузки модели')
        p.write_bytes(data)
    return p.read_bytes()
if __name__=='__main__':
    CACHE.mkdir(parents=True,exist_ok=True)
    for name,url,digest in [
        ('mini.onnx',None,'66fc00f5f29afcaff34092e1bdd20008ca3918265a82fb9695a551e510cc4ebc'),
        ('tokenizer.json',URL+'tokenizer.json','b60b6b43406a48bf3638526314f3d232d97058bc93472ff2de930d43686fa441'),
        ('rus.traineddata','https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/rus.traineddata','e16e5e036cce1d9ec2b00063cf8b54472625b9e14d893a169e2b0dedeb4df225')]:
        p=CACHE/name
        if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==digest: continue
        print('Загрузка',name,flush=True)
        data=fetch(url) if url else b''.join(concurrent.futures.ThreadPoolExecutor(4).map(part,range(60)))
        if hashlib.sha256(data).hexdigest()!=digest: raise ValueError(name)
        p.write_bytes(data)
    for i in range(60): (CACHE/f'{i}.part').unlink(missing_ok=True)
