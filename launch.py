"""Запуск локального приложения или открытие уже работающего экземпляра."""
import subprocess
import urllib.request
import socket
import sys
import threading

def open_page(url):
    print('Пульс запущен. Адрес в браузере —',url,flush=True)
    subprocess.run(['open',url],check=False)

def main():
    http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    free=None
    for port in range(5065,5075):
        url=f'http://127.0.0.1:{port}/'
        with socket.socket() as s:
            s.settimeout(.3)
            if s.connect_ex(('127.0.0.1',port)):
                if free is None:free=port
                continue
        try:
            with http.open(url+'pulse-status',timeout=3) as page:
                if 'pulse-v2' in page.read(2048).decode('utf8','ignore'):
                    open_page(url)
                    return
        except OSError:
            continue
    if free is None:sys.exit('Нет свободного порта в диапазоне 5065–5074')
    from app import app
    from werkzeug.serving import make_server
    server=make_server('127.0.0.1',free,app,threaded=True)
    print('Оставьте это окно открытым. Для остановки нажмите Ctrl+C.',flush=True)
    threading.Timer(.3,open_page,args=(f'http://127.0.0.1:{free}/',)).start()
    server.serve_forever()

if __name__=='__main__':main()
