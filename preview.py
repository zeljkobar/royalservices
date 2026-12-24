"""Run with python3 preview.py. Only serve public site files on loopback."""
import json, io, os, subprocess, sys
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit, unquote
os.chdir(Path(__file__).parent)
subprocess.run([sys.executable,'site/build.py'],check=True)
sys.path.insert(0,str(Path('site').resolve()))
import office
office.init()
class Handler(SimpleHTTPRequestHandler):
    def local(self):
        return self.headers.get('Host') in (f'127.0.0.1:{port}',f'localhost:{port}')
    def respond(self,payload,code=200):
        data=json.dumps(payload).encode()
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_POST(self):
        if not self.local() or self.headers.get('Origin')!='http://'+self.headers['Host'] or self.headers.get_content_type()!='application/json':
            return self.send_error(403)
        actions={'/local/enquiry':office.enquiry,'/local/update':office.update,'/local/edit':office.edit}
        if self.path not in actions:return self.send_error(404)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<8192:raise ValueError()
            payload=json.loads(self.rfile.read(n))
            if not isinstance(payload,dict):raise ValueError()
            self.respond(actions[self.path](payload))
        except (TypeError,ValueError,KeyError,AttributeError):
            self.respond({'error':'Check the details and try again.'},400)
    def send_head(self):
        if not self.local():return self.send_error(403)
        if self.path=='/office':
            data=office.dashboard().encode()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(data)))
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            return io.BytesIO(data)
        path=unquote(urlsplit(self.path).path)
        if path in ('/index.html','/thank-you.html'):
            self.send_response(301)
            self.send_header('Location','/' if path=='/index.html' else '/contact.html')
            self.end_headers()
            return
        file=Path(self.translate_path(self.path)).resolve()
        root=Path.cwd()
        if path!='/' and (not file.is_file() or not (file.parent==root and file.suffix=='.html' or file.parent==root/'assets' or path in ('/robots.txt','/sitemap.xml','/js/trips.js','/js/royal.js','/css/royal.css'))):
            self.send_error(404)
            return
        return super().send_head()
    def end_headers(self):
        self.send_header('X-Frame-Options','DENY')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-cache')
        self.send_header('Referrer-Policy','no-referrer')
        super().end_headers()
    def log_message(self,*args):pass
port=int(sys.argv[1]) if len(sys.argv)>1 else 8088
httpd=ThreadingHTTPServer(('127.0.0.1',port),Handler)
print(f'Royal Services preview   http://127.0.0.1:{port}/',flush=True)
httpd.serve_forever()
