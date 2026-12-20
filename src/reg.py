# regression: unlock then run existing show tests through the gate
import asyncio,pathlib
from playwright.async_api import async_playwright
import os as _os
CHROME = {"executable_path": _os.environ["CHROME"]} if _os.environ.get("CHROME") else {}
U=(pathlib.Path(__file__).resolve().parent.parent/'dpo/Musyang-ArRumi.html').as_uri()
PIN=open(pathlib.Path(__file__).parent/'.pin').read().strip()
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(**CHROME); pg=await b.new_page(viewport={'width':1920,'height':1080})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(U); await pg.wait_for_function('window.__ready===true'); await pg.wait_for_timeout(1200)
    await pg.screenshot(path='shots/r-idle.png')
    await pg.keyboard.press('Control+Shift+K'); await pg.wait_for_timeout(300); await pg.keyboard.type(PIN)
    await pg.wait_for_function('window.__shown===true',timeout=15000); await pg.wait_for_timeout(2000)
    await pg.screenshot(path='shots/r-open.png')
    seen=[]
    for i in range(400):
      s=await pg.evaluate('curId')
      if not seen or seen[-1]!=s: seen.append(s)
      if s=='penutup': break
      await pg.keyboard.press('Space'); await pg.wait_for_timeout(110)
    print('visited',len(seen),seen[-3:])
    bad=[]
    for sid in await pg.evaluate('D.stages.map(s=>s.id)'):
      await pg.evaluate(f'window.__go("{sid}",1)'); await pg.wait_for_timeout(250)
      bad+=await pg.evaluate('''()=>{const o=[];[...document.querySelectorAll(".scene")].pop().querySelectorAll(".card .front").forEach(f=>{const fr=f.getBoundingClientRect(),n=f.querySelector(".nm"),ul=f.querySelector("ul"),ur=ul.getBoundingClientRect(),s=fr.height/480;if(ur.bottom>fr.bottom-4*s||n.scrollHeight>n.clientHeight+2||[...ul.children].some(l=>l.getBoundingClientRect().height/s<18))o.push(n.textContent)});return o}''')
    print('bad cards',bad or 'none'); print('errors',errs or 'none'); await b.close()
asyncio.run(m())
