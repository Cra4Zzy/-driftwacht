from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import os,webbrowser,sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
class Handler(SimpleHTTPRequestHandler):
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.css':'text/css','.glb':'model/gltf-binary','.webp':'image/webp'}
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()
class Server(ThreadingHTTPServer):
    allow_reuse_address=False
for port in range(8080,8100):
    try:
        server=Server(('127.0.0.1',port),Handler)
        break
    except OSError:
        continue
else:
    raise SystemExit('Kein freier Port 8080-8099.')
url=f'http://localhost:{port}/index.html?v=0918'
print('Driftwacht 0.9.18',url,flush=True)
if port!=8080: print('Port 8080 belegt. Spielstand kann abweichen.')
if '--test' in sys.argv:
    url+='&pilot=test-0917'
webbrowser.open(url)
server.serve_forever()
