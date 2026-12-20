"""Frame-by-frame transition audit.
Records every animation frame while walking the show and flags:
  CORNER  – a title/card/result visibly near the top-left corner (flying in from 0,0)
  SQUASH  – any logo / emblem whose rendered aspect ratio deviates >4% from its natural one
            (cards that are mid-flip are excluded: that rotation is intended)
  LEAK    – a card showing its FRONT face before its reveal step
"""
import asyncio, pathlib, json, sys
from playwright.async_api import async_playwright
import os as _os
CHROME = {"executable_path": _os.environ["CHROME"]} if _os.environ.get("CHROME") else {}
U = (pathlib.Path(__file__).resolve().parent.parent / 'dpo/Musyang-ArRumi.html').as_uri()
PIN = open(pathlib.Path(__file__).parent / '.pin').read().strip()

REC = r'''
window.__bad=[]; window.__frames=0;
(function f(){
  window.__frames++;
  const vis = e => { const cs=getComputedStyle(e); return cs.visibility!=="hidden" && parseFloat(cs.opacity)>0.05; };
  const op = e => { let o=1; for(let x=e;x&&x!==document.body;x=x.parentElement){ o*=parseFloat(getComputedStyle(x).opacity); } return o; };
  const st=document.querySelector("#stage").getBoundingClientRect(), k=1920/st.width;
  // CORNER
  document.querySelectorAll(".stitle,.card,.result,.panel,.ind,.total,.stamp,.tl .logos,.tl .ttl").forEach(e=>{
    const b=e.getBoundingClientRect(); if(b.width<2) return; if(op(e)<0.08) return;
    const x=(b.left-st.left)*k, y=(b.top-st.top)*k;
    if(x<25 && y<25 && !(e.classList.contains("panel"))) window.__bad.push(["CORNER",e.className.slice(0,30),Math.round(x),Math.round(y)]);
  });
  // SQUASH (logos only, skip anything inside a .flip that is rotating)
  document.querySelectorAll("img,.emblem").forEach(e=>{
    if(e.closest(".flip")||e.closest(".mosaic")||e.closest(".ph")) return;
    const b=e.getBoundingClientRect(); if(b.width<8||b.height<8) return; if(op(e)<0.08) return;
    const nat = e.naturalWidth ? e.naturalWidth/e.naturalHeight : 1;
    const r=(b.width/b.height)/nat; if(Math.abs(r-1)>0.04) window.__bad.push(["SQUASH",e.className||e.id||e.tagName,r.toFixed(3)]);
  });
  // LEAK: front face visible while scene step < its reveal step
  if(window.cur && window.curId && window.D){
    const S=D.stages.find(s=>s.id===curId);
    if(S){ const cards=[...document.querySelectorAll(".scene")].pop().querySelectorAll(".card");
      cards.forEach((c,j)=>{ const m=new DOMMatrix(getComputedStyle(c.firstChild).transform); const facing = m.m11>0.05 && op(c)>0.08;
        const b=c.getBoundingClientRect(); const onScreen=b.bottom>st.top && b.top<st.bottom;
        if(facing && onScreen && step<j) window.__bad.push(["LEAK",curId,j,step]); }); }
  }
  requestAnimationFrame(f);
})();'''

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U); await pg.wait_for_function('window.__ready===true')
        await pg.evaluate("Object.defineProperty(window,'cur',{get(){try{return eval('cur')}catch(e){return null}}})") if False else None
        await pg.add_script_tag(content="window.__expose=()=>{};")
        await pg.evaluate(REC.replace('window.cur && window.curId && window.D', 'typeof cur!=="undefined" && cur && typeof D!=="undefined" && D'))
        # gate phases
        await pg.keyboard.press("Control+Shift+K"); await pg.wait_for_timeout(300)
        pass
        print('trailer done -> phase', await pg.evaluate('__gate.G.phase'))
        pass
        pass
        await pg.keyboard.type(PIN)
        await pg.wait_for_function('window.__shown===true', timeout=15000)
        await pg.wait_for_timeout(2500)
        gate_bad = await pg.evaluate('window.__bad.splice(0)')
        # whole show, realistic pace
        n = 0
        while await pg.evaluate('curId') != 'penutup' and n < 300:
            await pg.keyboard.press('Space'); n += 1
            st = await pg.evaluate('({b:!!busy})')
            await pg.wait_for_timeout(3300 if st['b'] else 650)
        fwd_bad = await pg.evaluate('window.__bad.splice(0)')
        # backwards through a few stage boundaries
        for _ in range(40):
            await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(260)
        back_bad = await pg.evaluate('window.__bad.splice(0)')
        frames = await pg.evaluate('window.__frames')
        def summ(lst):
            out = {}
            for x in lst: out.setdefault(x[0] + ':' + str(x[1]), []).append(x)
            return {k: (len(v), v[0]) for k, v in out.items()}
        print('frames recorded:', frames, '| presses:', n)
        print('gate  issues:', summ(gate_bad) or 'none')
        print('fwd   issues:', summ(fwd_bad) or 'none')
        print('back  issues:', summ(back_bad) or 'none')
        print('errors:', errs or 'none')
        await b.close()
asyncio.run(main())
