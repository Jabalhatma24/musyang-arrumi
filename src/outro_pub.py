import asyncio,pathlib,time
from playwright.async_api import async_playwright
import os as _os
CHROME = {"executable_path": _os.environ["CHROME"]} if _os.environ.get("CHROME") else {}
W=pathlib.Path(__file__).resolve().parent.parent
PIN=open(pathlib.Path(__file__).parent/'.pin').read().strip()
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(**CHROME)
    # ---- DPO: outro ----
    pg=await b.new_page(viewport={'width':1920,'height':1080}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto((W/'dpo/Musyang-ArRumi.html').as_uri()); await pg.wait_for_function('window.__ready===true')
    await pg.keyboard.press('Control+Shift+K'); await pg.wait_for_timeout(300); await pg.keyboard.type(PIN)
    await pg.wait_for_function('window.__shown===true'); await pg.wait_for_timeout(2000)
    print('order tail:', await pg.evaluate('visible().slice(-3)'), '| momen photos:', await pg.evaluate('MOMEN.length'))
    await pg.evaluate('window.__go("penutup",0)'); await pg.wait_for_timeout(1500); await pg.keyboard.press('Space'); 
    for t,n in [(2500,'o1'),(6000,'o2'),(12000,'o3')]:
      await pg.wait_for_timeout(t if n=='o1' else t-(2500 if n=='o2' else 8500)); await pg.screenshot(path=f'shots/{n}.png')
    print('outro state:', await pg.evaluate('({curId,step,ph:document.querySelectorAll(".outro .frame .ph").length})'))
    rh=await pg.evaluate('getComputedStyle(document.querySelector(".outro .roll")).getPropertyValue("--rh")'); print('credits height', rh)
    credits=await pg.evaluate('document.querySelector(".outro .roll").innerText'); print('credits has Pak Yusuf:', 'Pak Yusuf' in credits, '| DPO line:', 'Dewan Pengawas Organisasi' in credits, '| Izzat:', 'Izzat Al Haq' in credits, '| Nazmi:', 'Nazmi' in credits)
    await pg.keyboard.press('Escape'); await pg.wait_for_timeout(4000); await pg.screenshot(path='shots/o4.png')
    print('after esc:', await pg.evaluate('({curId,step})'), 'timers', await pg.evaluate('T.size'))
    await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(2500)
    print('back into outro, photos cycling:', await pg.evaluate('document.querySelectorAll(".outro .frame .ph").length'))
    print('dpo errors', errs or 'none')
    # ---- PUBLIK ----
    pg2=await b.new_page(viewport={'width':1920,'height':1080}); e2=[]; pg2.on('pageerror',lambda e:e2.append(str(e)))
    await pg2.goto((W/'publik/index.html').as_uri()); await pg2.wait_for_function('window.__ready===true')
    await pg2.keyboard.press('Control+Shift+K'); await pg2.wait_for_timeout(300); print('publik ctrl+shift+k ->', await pg2.evaluate('__gate.G.phase'))
    await pg2.keyboard.press('Space'); await pg2.wait_for_timeout(1500); await pg2.keyboard.press('Escape'); await pg2.wait_for_timeout(800)
    await pg2.evaluate('''()=>{ const off=UNLOCK_AT-12000-Date.now(); const rn=Date.now.bind(Date); Date.now=()=>rn()+off; __gate.gClear(); __gate.startCountdown(); }''')
    await pg2.wait_for_timeout(15000); await pg2.screenshot(path='shots/pub-join.png')
    print('publik final phase:', await pg2.evaluate('__gate.G.phase'), '| keys do nothing:', end=' ')
    for k in ['Space','m','Control+Shift+K','1','2','3','4','5','6']: await pg2.keyboard.press(k)
    await pg2.wait_for_timeout(800); print(await pg2.evaluate('__gate.G.phase'), '| shown?', await pg2.evaluate('window.__shown===true'))
    print('publik errors', e2 or 'none'); await b.close()
asyncio.run(m())
