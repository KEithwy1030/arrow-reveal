from playwright.sync_api import sync_playwright
from pathlib import Path
url=(Path.cwd()/'index.html').as_uri()+'?lang=zh&test=1'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2)
    pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    pg.goto(url); pg.wait_for_timeout(1600)
    print(pg.evaluate("({pics:PIC_IMGS.filter(i=>i.complete&&i.naturalWidth>0).length,state:window.gameState().level,arrows:window.gameState().arrowsLeft})"))
    pg.screenshot(path='shots/art-mobile-first.png')
    # clear level1 -> celebration full pic
    for _ in range(12):
        s=pg.evaluate("window.gameState()")
        if s['arrowsLeft']==0: break
        a=[x for x in s['arrows'] if x['id'] in s['removableIds']][0]
        r=pg.evaluate("(()=>{const r=document.getElementById('board').getBoundingClientRect();return{left:r.left,top:r.top}})()")
        pg.mouse.click(r['left']+(a['cells'][-1][0]+.5)*s['cellPx'],r['top']+(a['cells'][-1][1]+.5)*s['cellPx'])
        pg.wait_for_timeout(650)
    pg.wait_for_timeout(500); pg.screenshot(path='shots/art-mobile-revealed.png')
    pg.wait_for_timeout(1600); pg.screenshot(path='shots/art-mobile-win.png')
    pg.click('[data-action="map"]'); pg.wait_for_timeout(400)
    pg.evaluate("document.querySelector('#modalRoot .closeX').click()"); pg.wait_for_timeout(300)
    pg.click('#btnAlbum'); pg.wait_for_timeout(900); pg.screenshot(path='shots/art-mobile-album.png')
    print('errors',errs)
    b.close()
