"""启动 代码研习室。Python 3.11+，完全使用标准库。"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, sys, argparse, webbrowser
from urllib.parse import urlparse
from engine import ROOT, catalog, evaluate, expected, TASKS

class Server(ThreadingHTTPServer):
    allow_reuse_address=False
    request_queue_size=32

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,data,mime='application/json',code=200):
        if not isinstance(data,bytes):
            data=json.dumps(data,ensure_ascii=False).encode('utf8')
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)
    def local(self):
        address=f'127.0.0.1:{self.server.server_port}'
        return self.headers.get('Host')==address and self.headers.get('Origin','http://'+address)=='http://'+address
    def do_GET(self):
        if not self.local():return self.send({},code=403)
        path=urlparse(self.path).path
        if path=='/catalog':return self.send(self.server.data)
        if path=='/status':return self.send({'app':'Code-Lab-v3'})
        if path=='/':path='/index.html'
        mime={'/index.html':'text/html','/projects.js':'text/javascript','/projects.css':'text/css','/reader.js':'text/javascript','/reader.css':'text/css','/app.js':'text/javascript','/style.css':'text/css','/logo.svg':'image/svg+xml'}.get(path)
        if not mime:return self.send({},code=404)
        self.send((ROOT/'web'/path[1:]).read_bytes(),mime)

    def do_POST(self):
        if not self.local() or self.headers.get_content_type()!='application/json':
            return self.send({},code=403)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=100000:raise ValueError
            data=json.loads(self.rfile.read(size))
            key=data['key']
            if key not in TASKS:raise ValueError
            if self.path=='/preview' and TASKS[key]['kind']!='quiz':
                cols,rows=expected(key)
                return self.send(dict(columns=cols,rows=rows))
            if self.path=='/run' and isinstance(data['sql'],str):
                return self.send(evaluate(key,data['sql'],bool(data.get('submit'))))
        except (ValueError,KeyError,TypeError):pass
        self.send(dict(message='无法识别请求，请刷新页面。'),code=400)

def main():
    ap=argparse.ArgumentParser(description='代码研习室')
    ap.add_argument('--port',type=int,default=8765)
    ap.add_argument('--no-browser',action='store_true')
    args=ap.parse_args()
    try:
        srv=Server(('127.0.0.1',args.port),Handler)
    except OSError:
        import http.client
        try:
            c=http.client.HTTPConnection('127.0.0.1',args.port,timeout=1)
            c.request('GET','/status')
            if json.loads(c.getresponse().read(100)).get('app')=='Code-Lab-v3':
                if not args.no_browser:webbrowser.open(f'http://127.0.0.1:{args.port}/')
                return
        except Exception:pass
        print('端口已被其他程序使用，请运行 python lab.py --port 8766')
        return 1
    srv.data=catalog()
    url=f'http://127.0.0.1:{srv.server_port}/'
    print('代码研习室已启动  '+url+'\n练习时请保留此窗口，退出可按 Ctrl+C。',flush=True)
    if not args.no_browser:webbrowser.open(url)
    try:srv.serve_forever()
    except KeyboardInterrupt:pass
    finally:srv.server_close()

if __name__=='__main__':sys.exit(main())
