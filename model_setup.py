from pathlib import Path
import subprocess,hashlib,concurrent.futures,os,time
ROOT=Path.home()/'.cache/sppr5/llm'
MODEL=ROOT/'qwen3.gguf'
URL='https://huggingface.co/unsloth/Qwen3-1.7B-GGUF/resolve/d7f544eead698dbd1f15126ef60b45a1e1933222/Qwen3-1.7B-Q4_K_M.gguf'
SIZE=1107409472
SHA='b139949c5bd74937ad8ed8c8cf3d9ffb1e99c866c823204dc42c0d91fa181897'
STEP=4000000
def part(a):
    p=ROOT/f'{a}.part'
    b=min(a+STEP,SIZE)
    if p.exists() and p.stat().st_size==b-a:return p
    for i in range(12):
        start=a+(p.stat().st_size if p.exists() else 0)
        tmp=p.with_suffix('.tmp')
        r=subprocess.run(['curl','-fsSL','--connect-timeout','12','--max-time','90','-r',f'{start}-{b-1}',URL,'-o',str(tmp)])
        if tmp.exists() and 0<tmp.stat().st_size<=b-start:
            with p.open('ab') as f:f.write(tmp.read_bytes())
            tmp.unlink()
            if p.stat().st_size==b-a:return p
        time.sleep(i+1)
    raise RuntimeError(a)
if __name__=='__main__':
    ROOT.mkdir(exist_ok=True,parents=True)
    if not MODEL.exists():
        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            parts=list(pool.map(part,range(0,SIZE,STEP)))
        h=hashlib.sha256()
        with MODEL.with_suffix('.new').open('wb') as out:
            for p in parts:
                data=p.read_bytes();h.update(data);out.write(data)
        if h.hexdigest()!=SHA:raise ValueError('SHA256')
        MODEL.with_suffix('.new').replace(MODEL)
        for p in parts:p.unlink()
    if not (ROOT/'llama-b13327/llama-server').exists():
        archive=ROOT/'llama.tgz'
        subprocess.run(['curl','-fsSL','--retry','5','--retry-all-errors','https://github.com/ggml-org/llama.cpp/releases/download/b13327/llama-b13327-bin-macos-arm64.tar.gz','-o',str(archive)],check=True)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!='362037b54d1471682ce5fc1c5fdeaaa63862ea0036c444ee2fdaf38370260a18':raise ValueError('SHA256 llama.cpp')
        subprocess.run(['tar','xzf',str(archive),'-C',str(ROOT)],check=True)
