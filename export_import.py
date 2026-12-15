"""Импорт выгрузки Notion Markdown & CSV. Файлы читаются из ZIP без распаковки на диск."""
import io,zipfile,json,re,tempfile,subprocess,sys
from pathlib import Path

def load(raw):
    ids={re.search('[a-f0-9]{32}',u)[0] for u in json.loads(Path('notion.json').read_text())}
    with tempfile.TemporaryDirectory() as tmp:
        def visit(data,depth=0):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for f in z.infolist():
                    if f.filename.lower().endswith('.zip') and depth==0 and f.file_size<300_000_000:
                        visit(z.read(f),1)
                    m=re.search(r'([a-f0-9]{32})\.md$',f.filename,re.I)
                    if m and m[1] in ids and f.file_size<2_000_000:
                        txt=z.read(f).decode('utf-8-sig')
                        Path(tmp,m[1]+'.json').write_text(json.dumps(dict(text=txt)))
        visit(raw)
        if not list(Path(tmp).glob('*.json')):raise ValueError('Нет Markdown-страниц из двух баз. Включите вложенные страницы при экспорте.')
        result=subprocess.run([sys.executable,'notion_import.py',tmp],capture_output=True,text=True,check=True)
        return max(0,len(result.stdout.strip().splitlines())-1)
