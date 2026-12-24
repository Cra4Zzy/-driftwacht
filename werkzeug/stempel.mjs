// node werkzeug/stempel.mjs 101  – gives every module import the same version.
// One number per release: two versions of one module would run side by side.
import {readdirSync,readFileSync,writeFileSync} from 'node:fs';
const version=process.argv[2];
if(!/^\d+$/.test(version||''))throw Error('Versionsnummer angeben');
const root=new URL('../',import.meta.url);
const files=[...readdirSync(root).filter(f=>/\.(js|html)$/.test(f)),...readdirSync(new URL('hangar/',root)).map(f=>'hangar/'+f)];
for(const file of files){
 const url=new URL(file,root),old=readFileSync(url,'utf8');
 const text=old.replace(/((?:from\s*|import\()["'])(\.{1,2}\/[\w/-]+\.js)(?:\?v=\d+)?(["'])/g,(_,a,path,z)=>a+path+'?v='+version+z)
  .replace(/((?:src|href)=")([\w-]+\.(?:js|css))(?:\?v=\d+)?"/g,(_,a,path)=>a+path+'?v='+version+'"');
 if(text!==old)writeFileSync(url,text);
}
