import http.server,socketserver,sys,os
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
class S(socketserver.ThreadingMixIn,http.server.HTTPServer):daemon_threads=True;allow_reuse_address=True
os.chdir(sys.argv[2]);S(('',int(sys.argv[1])),H).serve_forever()
