import http.server, os, sys
ROOT=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def do_GET(s):
        p=s.path.split('?')[0]
        if not os.path.exists(ROOT+p) or p.endswith('/'):
            if '.' not in p.split('/')[-1]: s.path='/index.html'
        return super().do_GET()
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer(('127.0.0.1',5173),H).serve_forever()
