import asyncio,pathlib
from playwright.async_api import async_playwright
import os as _os
CHROME = {"executable_path": _os.environ["CHROME"]} if _os.environ.get("CHROME") else {}
U=(pathlib.Path(__file__).resolve().parent.parent/'dpo/Musyang-ArRumi.html').as_uri()
PIN=open(pathlib.Path(__file__).parent/'.pin').read().strip()
# position of the number (and of its % / "/100" suffix) RELATIVE to its parent box, layout-only (offsetLeft/Top, ignores intended transforms)
REC='''(a)=>{const [sel,cond]=a; window.__r=[]; const id=(window.__id=(window.__id||0)+1); const f=()=>{ if(window.__id!==id) return;const els=[...document.querySelectorAll(sel)]; if(els.length){
  const ok=cond?!!document.querySelector(cond):true;
  if(ok) window.__r.push(els.map(e=>{const s=e.querySelector("small"); const pr=(e.closest(".prow")||e.parentElement).getBoundingClientRect(), r=e.getBoundingClientRect(), sr=s?s.getBoundingClientRect():r; return [Math.round(r.left-pr.left),Math.round(r.top-pr.top),Math.round(r.width),Math.round(r.height),Math.round(sr.left-r.left),Math.round(sr.top-r.top)].join(",")}).join("|"));}
  if(window.__r.length<400)requestAnimationFrame(f)};f()}'''
async def run(pg,label,go,sel,cond,wait):
    await pg.evaluate(go); await pg.wait_for_timeout(1300)
    await pg.evaluate(REC,[sel,cond]); await pg.keyboard.press('Space'); await pg.wait_for_timeout(wait)
    raw=await pg.evaluate('window.__r')
    def norm(x):
        out=[]
        for part in x.split('|'):
            a=list(map(float,part.split(','))); w=a[2] or 1
            out.append(','.join(f'{v/w:.2f}' for v in (a[0],a[1],a[3],a[4],a[5])))   # semua dibagi lebar → buang skala yang disengaja
        return '|'.join(out)
    r=[norm(x) for x in raw]; print(f'{label:26} frames={len(r):3} distinct layouts={len(set(r))}', '' if len(set(r))<=1 else list(set(r))[:3])
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(**CHROME);pg=await b.new_page(viewport={'width':1920,'height':1080})
    await pg.goto(U);await pg.wait_for_function('window.__ready===true')
    await pg.keyboard.press('Control+Shift+K');await pg.wait_for_timeout(300);await pg.keyboard.type(PIN)
    await pg.wait_for_function('window.__shown===true');await pg.wait_for_timeout(2500)
    for sid in ['kaderisasi','humas','ketum']:
      R=await pg.evaluate(f'(window.__go("{sid}",0), cur.max-1)')
      await run(pg,f'drumroll {sid}',f'window.__go("{sid}",{R-1})','#scenes .scene:last-child .result .num','#scenes .scene:last-child .result.rolling',2600)
      await run(pg,f'panel acak {sid}',f'window.__go("{sid}",{R})','#scenes .scene:last-child .prow .v.scr','#scenes .scene:last-child .panel.on',2500)
    await run(pg,'finale indikator','window.__go("finale",0)','#scenes .scene:last-child .ind.on .val .vn',None,2200)
    await run(pg,'finale total rolling','window.__go("finale",3)','#scenes .scene:last-child .total .num','#scenes .scene:last-child .total.rolling',3000)
    await b.close()
asyncio.run(m())
