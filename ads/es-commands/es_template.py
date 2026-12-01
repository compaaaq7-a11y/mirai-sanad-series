# قالب مشترك لأوامر es.igner: مسرح 1080×1920، خطوط مضمّنة (بلا إنترنت)، تكرار تلقائي، زر ↻، و window.seek للإخراج إلى فيديو
import base64
F='/home/user/mirai-sanad-series/.claude/skills/salam-skill/engine/fonts/'
def font(fam, file, w):
    return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(F+file,'rb').read()).decode()}) format('woff2')}}"
FONTS='\n'.join([font('Head','Tajawal-800-arabic.woff2',800),font('Head','Tajawal-800-latin.woff2',800),
                 font('Body','IBMPlexSansArabic-700-arabic.woff2',700),font('Body','IBMPlexSansArabic-700-latin.woff2',700),
                 font('Body','IBMPlexSansArabic-500-arabic.woff2',500),font('Body','IBMPlexSansArabic-500-latin.woff2',500)])
def page(title, css, body, js, anim=4.6, hold=2.0, extra_fonts=''):
    cycle=anim+hold+0.6
    return f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{FONTS}{extra_fonts}
html,body{{margin:0;height:100%;background:#000;overflow:hidden}}
#wrap{{position:fixed;inset:0;display:flex;align-items:center;justify-content:center}}
#stage{{position:relative;width:1080px;height:1920px;flex:none;overflow:hidden;color:#F4F3EE;font-family:Body,sans-serif;direction:rtl}}
#replay{{position:fixed;right:18px;bottom:18px;width:44px;height:44px;border-radius:50%;border:1px solid #444;background:rgba(20,20,22,.75);color:#F4F3EE;font:22px sans-serif;cursor:pointer;z-index:9}}
{css}</style></head><body><div id="wrap"><div id="stage">{body}</div></div><button id="replay" title="إعادة">↻</button>
<script>
(()=>{{
const st=document.getElementById('stage');function fit(){{st.style.transform=`scale(${{Math.min(innerWidth/1080,innerHeight/1920)}})`;}}addEventListener('resize',fit);fit();
const $=id=>document.getElementById(id), clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), seg=(t,a,b)=>clamp((t-a)/(b-a));
const p3=p=>1-Math.pow(1-clamp(p),3), expo=p=>{{p=clamp(p);return p===1?1:1-Math.pow(2,-10*p)}}, back=p=>{{p=clamp(p);const c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}}, io=p=>{{p=clamp(p);return p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2}};
let s=11;const R=()=>((s=(s*1664525+1013904223)>>>0)/4294967296);
const CYCLE={cycle}, FADE={anim+hold};
{js}
function render(T){{const t=T%CYCLE; st.style.opacity=1-seg(t,FADE,CYCLE); frame(t,T);}}
let t0=null,live=true;function loop(ts){{if(!live)return;if(t0===null)t0=ts;render((ts-t0)/1000);requestAnimationFrame(loop);}}
document.fonts.ready.then(()=>requestAnimationFrame(loop)); $('replay').onclick=()=>{{t0=null;}};
window.seek=T=>{{live=false;render(T);return true;}}; window.engineReady=document.fonts.ready.then(()=>true); window.CYCLE=CYCLE;
}})();
</script></body></html>'''
