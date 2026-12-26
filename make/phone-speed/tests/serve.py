# like GitHub Pages: gzip for text and .bin, short cache
import http.server,gzip,os,functools,socketserver
Z={}
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*a):pass
    def do_GET(self):
        p=self.translate_path(self.path)
        if os.path.isdir(p):p+='/index.html'
        if not os.path.isfile(p):self.send_response(404);self.send_header('Content-Length','0');self.end_headers();return
        t=self.guess_type(p);z=p.endswith(('.html','.js','.json','.bin'));k=(p,os.path.getmtime(p))
        if z:
            if k not in Z:Z[k]=gzip.compress(open(p,'rb').read(),6)
            b=Z[k]
        else:b=open(p,'rb').read()
        self.send_response(200);self.send_header('Content-Type',t);self.send_header('Content-Length',str(len(b)))
        if z:self.send_header('Content-Encoding','gzip')
        self.send_header('Cache-Control','max-age=600');self.end_headers()
        try:self.wfile.write(b)
        except Exception:pass
class S(socketserver.ThreadingMixIn,http.server.HTTPServer):daemon_threads=True
os.chdir('/home/user/hc/site');S(('',8199),H).serve_forever()
