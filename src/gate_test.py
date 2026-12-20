import asyncio, pathlib, sys, time
from playwright.async_api import async_playwright
import os as _os
CHROME = {"executable_path": _os.environ["CHROME"]} if _os.environ.get("CHROME") else {}
OUT = pathlib.Path(__file__).resolve().parent.parent
SH = pathlib.Path(__file__).parent / 'shots'
URL = (OUT / 'dpo' / 'Musyang-ArRumi.html').as_uri()
PIN = (pathlib.Path(__file__).parent / '.pin').read_text().strip()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width': 1920, 'height': 1080})
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('PAGEERROR ' + str(e)))
        pg.on('console', lambda m: m.type == 'error' and 'ERR_FILE_NOT_FOUND' not in m.text and errs.append(m.text))
        await pg.goto(URL); await pg.wait_for_function('window.__ready===true')
        print('phase at load:', await pg.evaluate('__gate.G.phase'), '| D loaded?', await pg.evaluate('D!==null'))
        await pg.screenshot(path=str(SH / 'g-00-idle.png'))
        # keys before PIN must not open show
        await pg.keyboard.press('m'); await pg.keyboard.press('ArrowRight')
        print('after Right on idle:', await pg.evaluate('__gate.G.phase'))
        # trailer timeline screenshots
        t0 = time.time()
        for at, name in [(1.6, 'g-01'), (6.8, 'g-02'), (11.3, 'g-03'), (16.0, 'g-04'), (28.5, 'g-05'), (32.2, 'g-06'), (38.0, 'g-07'), (41.5, 'g-08')]:
            await pg.wait_for_timeout(max(0, int((t0 + at - time.time()) * 1000)))
            await pg.screenshot(path=str(SH / f'{name}.png'))
        await pg.wait_for_timeout(max(0, int((t0 + 46 - time.time()) * 1000)))
        print('after 46s phase:', await pg.evaluate('__gate.G.phase'))
        await pg.screenshot(path=str(SH / 'g-09-cd.png'))
        # simulate unlock time: force final 10s countdown
        print('cd shows (real time):', await pg.evaluate('[...document.querySelectorAll("#g-cd .u b")].map(b=>b.textContent).join(":")'))
        # simulate the laptop clock at 19:29:45 WIB on 23 Dec
        await pg.evaluate('''()=>{ const off=UNLOCK_AT-15000-Date.now(); const rn=Date.now.bind(Date); Date.now=()=>rn()+off; __gate.gClear(); __gate.startCountdown(); }''')
        await pg.wait_for_timeout(2500); await pg.screenshot(path=str(SH / 'g-09b-cd15s.png'))
        print('cd at 19:29:47:', await pg.evaluate('[...document.querySelectorAll("#g-cd .u b")].map(b=>b.textContent).join(":")'))
        await pg.wait_for_timeout(8000); await pg.screenshot(path=str(SH / 'g-10-cd10.png'))
        await pg.wait_for_timeout(6500)
        print('after final count:', await pg.evaluate('__gate.G.phase'))
        await pg.screenshot(path=str(SH / 'g-11-pin.png'))
        # wrong pin x2
        wrong = '000000' if PIN != '000000' else '111111'
        for _ in range(2):
            await pg.keyboard.type(wrong); await pg.wait_for_timeout(2500)
        print('msg after 2 wrong:', await pg.evaluate('document.querySelector("#g-pin .msg").textContent'), '| D?', await pg.evaluate('D!==null'))
        await pg.keyboard.type(wrong[:3]); await pg.wait_for_timeout(100); await pg.screenshot(path=str(SH / 'g-12-pin-typing.png'))
        await pg.keyboard.press('Escape')
        # correct pin via on-screen pad
        for ch in PIN:
            await pg.click(f'#g-pin .pad button[data-k="{ch}"]'); await pg.wait_for_timeout(60)
        await pg.wait_for_timeout(500); await pg.screenshot(path=str(SH / 'g-13-ok.png'))
        await pg.wait_for_function('window.__shown===true', timeout=15000)
        await pg.wait_for_timeout(2500)
        print('show started:', await pg.evaluate('curId'), 'gate display:', await pg.evaluate('getComputedStyle(document.querySelector("#gate")).display'))
        await pg.screenshot(path=str(SH / 'g-14-show.png'))
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(1500)
        print('after space:', await pg.evaluate('({curId, step})'))
        # reload: sessionStorage should skip gate
        await pg.reload(); await pg.wait_for_function('window.__ready===true')
        print('after reload shown:', await pg.evaluate('window.__shown===true'), await pg.evaluate('curId'))
        # new context (fresh browser): gate again; lockout test
        pg2 = await (await b.new_context(viewport={'width': 1920, 'height': 1080})).new_page()
        pg2.on('pageerror', lambda e: errs.append('PAGEERROR2 ' + str(e)))
        await pg2.goto(URL); await pg2.wait_for_function('window.__ready===true')
        print('fresh ctx phase:', await pg2.evaluate('__gate.G.phase'))
        await pg2.keyboard.press('Space'); await pg2.wait_for_timeout(2000); await pg2.keyboard.press('Escape'); await pg2.wait_for_timeout(800)
        print('esc skips trailer ->', await pg2.evaluate('__gate.G.phase'))
        await pg2.keyboard.press('Control+Shift+K'); await pg2.wait_for_timeout(400)
        print('ctrl+shift+k ->', await pg2.evaluate('__gate.G.phase'))
        for _ in range(5):
            await pg2.keyboard.type(wrong); await pg2.wait_for_timeout(2300)
        print('lockout msg:', await pg2.evaluate('document.querySelector("#g-pin .msg").textContent'))
        await pg2.keyboard.type(PIN); await pg2.wait_for_timeout(1500)
        print('typing during lock accepted?', await pg2.evaluate('window.__shown===true'))
        await pg2.screenshot(path=str(SH / 'g-15-lock.png'))
        print('errors:', errs or 'none')
        await b.close()
asyncio.run(main())
