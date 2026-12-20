from pathlib import Path as P
import re,base64,json,mimetypes,sys
def data(b,t):return 'data:'+t+';base64,'+base64.b64encode(b).decode()
assets={str(p.relative_to('assets').as_posix()):data(p.read_bytes(),mimetypes.guess_type(p.name)[0] or 'application/octet-stream') for p in P('assets').rglob('*') if p.is_file()}
html=P('index.html').read_text()
test='--test' in sys.argv
if test:html=html.replace('<html lang="de">','<html lang="de" data-test-flight="0917">')
css=P('style.css').read_text()
for k,v in assets.items():css=css.replace('assets/'+k,v)
html=html.replace('<link rel="stylesheet" href="style.css?v=0918">','<style>'+css+'</style>')
for name in ['babylon','loaders']:
 js=P('vendor/'+name+'.js').read_text()
 html=html.replace('<script src="vendor/'+name+'.js"></script>','<script>'+js.replace('</script','<\\/script')+'\n</script>')
imports={}
for p in P('.').glob('*.js'):
 s=p.read_text()
 s=re.sub(r"""new URL\(['"]\./assets/(.*?)['"],import.meta.url\)""",r"window.pack['\1']",s)
 s=s.replace("await fetch('./assets/catalog.json?v=096').then(r=>r.json())",P('assets/catalog.json').read_text())
 s=s.replace("'./assets/',modelFile(id),scene,undefined,'.glb'","'',window.pack[id+'.glb'],scene,undefined,'.glb'")
 s=s.replace('assets/backgrounds/${i===0?"orion":i===1?"crimson":"viridian"}.webp','${window.pack["backgrounds/"+["orion","crimson","viridian"][i]+".webp"]}')
 s=s.replace("'assets/'+t+i+'.png'","window.pack[t+i+'.png']")
 for key,val in [("assets/'+id+'.png","id"),("assets/ore'+i+'.png","'ore'+i"),("assets/'+type+(item?n:'')+'.png","type+(item?n:'')")]:
  s=s.replace(key,"'+window.pack["+val+"+'.png']+'")
 s=s.replace("'assets/'+type+index+'.png'", "window.pack[type+index+'.png']")
 s=s.replace("'assets/bay-'+id+'.jpg'", "window.pack['bay-'+id+'.jpg']")
 s=s.replace("from './","from 'game-")
 imports['game-'+p.name]=data(s.encode(),'text/javascript')
html=html[:html.index('<script type="importmap"')]+ '<script>window.pack='+json.dumps(assets)+'</script><script type="importmap">'+json.dumps(dict(imports=imports))+'</script><script type="module">import "game-main.js";</script></body></html>'
P('Space-Engine-Testflug.html' if test else 'Space-Engine-0918.html').write_text(html+'\n<!-- Babylon.js\n'+P('vendor/LICENSE.txt').read_text()+'-->')
