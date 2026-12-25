from playwright.sync_api import sync_playwright
from pathlib import Path
url=(Path.cwd()/'index.html').as_uri()+'?lang=en&test=1'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2)
    pg=ctx.new_page(); pg.goto(url); pg.wait_for_timeout(1400)
    if pg.is_visible('#streakClaim'): pg.click('#streakClaim'); pg.wait_for_timeout(400)
    pg.screenshot(path='shots/cover-game.png'); b.close(); print('en cover shot')
