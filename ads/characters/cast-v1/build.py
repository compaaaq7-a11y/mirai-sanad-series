# يولّد sheet.html (يدمج سند وميراي v2 للمقارنة) ثم يلتقط الأوراق: python3 build.py
import subprocess,os
part=open('../chars-v2.part.svg').read(); d,c=part.split('<!-- CHARS -->')
open('sheet.html','w').write(open('sheet.src.html').read().replace('<!--SDEFS-->',d.replace('<!-- DEFS -->','')).replace('<!--SANAD-->',c))
js='''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
p.on('pageerror',e=>console.log('ERR',e.message));
for(const k of ['nabil','yusuf','salma','lineup']){await p.goto('file://'+process.cwd()+'/sheet.html?c='+k);await p.evaluate(()=>window.ready);await p.screenshot({path:'sheet-'+k+'.png'});}
await b.close();})();'''
open('.shot.cjs','w').write(js); subprocess.run(['node','.shot.cjs'],check=True); os.remove('.shot.cjs'); print('ok')
