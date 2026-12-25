import time
from playwright.sync_api import sync_playwright
from pathlib import Path
url=(Path.cwd()/'index.html').as_uri()+'?lang=zh&test=1'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=['--no-sandbox'])
    for i in range(3):
        pg=b.new_page(viewport={'width':390,'height':844})
        t0=time.time(); pg.goto(url)
        pg.wait_for_function("window.gameState && window.gameState().ready")
        print(i,'ready_s',round(time.time()-t0,2), pg.evaluate("Math.round(performance.now())"))
        pg.close()
    b.close()
