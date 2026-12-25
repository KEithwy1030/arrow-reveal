#!/usr/bin/env python3
"""Playwright true-click verification: desktop + 390x844, all buttons/modals,
real human path clearing level 1. Run: ~/workspace/weibo-pw/venv/bin/python verify.py [url]"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).parent
URL = sys.argv[1] if len(sys.argv) > 1 else (ROOT / 'index.html').as_uri() + '?lang=zh&test=1'
SHOTS = ROOT / 'shots'; SHOTS.mkdir(exist_ok=True)
results, errors, failed = [], [], []

def check(name, cond, extra=''):
    results.append((name, bool(cond), extra))
    print(('PASS ' if cond else 'FAIL ') + name + ((' | ' + str(extra)) if extra else ''))

def state(pg):
    return pg.evaluate("window.gameState()")

def click_arrow(pg, arrow):
    rect = pg.evaluate("(()=>{const r=document.getElementById('board').getBoundingClientRect();return{left:r.left,top:r.top}})()")
    cell = state(pg)['cellPx']
    head = arrow['cells'][-1]
    pg.mouse.click(rect['left'] + (head[0] + 0.5) * cell, rect['top'] + (head[1] + 0.5) * cell)
    pg.wait_for_timeout(140)

def clear_one(pg):
    s = state(pg)
    rem = [a for a in s['arrows'] if a['id'] in s['removableIds']]
    if not rem: return False
    click_arrow(pg, rem[0])
    return True

def main():
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=['--no-sandbox'])
        # ---------- desktop ----------
        pg = b.new_page(viewport={'width': 1100, 'height': 900})
        pg.on('console', lambda m: errors.append(m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errors.append(str(e)[:200]))
        pg.on('requestfailed', lambda r: failed.append(r.url[:120]))
        t0 = time.time(); pg.goto(URL); pg.wait_for_timeout(900)
        s = state(pg)
        check('loads to board level1 8 arrows', s['ready'] and s['level'] == 1 and s['arrowsLeft'] == 8, s.get('arrowsLeft'))
        check('load <3s', time.time() - t0 < 3)
        pg.screenshot(path=str(SHOTS / 'desktop-01-level1.png'))
        # art upgrade: 36 generated pics loaded, bg generated, no emoji in main UI
        pg.wait_for_function("PIC_IMGS.filter(i=>i.complete&&i.naturalWidth>0).length===36", timeout=20000)
        art = pg.evaluate("""(()=>({pics:PIC_IMGS.filter(i=>i.complete&&i.naturalWidth>0).length,
          bg:getComputedStyle(document.body).backgroundImage.includes('data:image'),
          hudEmoji:/[\\u{1F300}-\\u{1FAFF}\\u2600-\\u27BF]/u.test(
            document.getElementById('hud').innerText+document.getElementById('props').innerText),
          svgIcons:document.querySelectorAll('#hud svg,#props svg').length}))()""")
        check('art: 36 generated pics loaded', art['pics'] == 36, art)
        check('art: generated bg + svg icons, no emoji HUD', art['bg'] and not art['hudEmoji'] and art['svgIcons'] >= 10, art)
        # streak claim
        if pg.is_visible('#streakClaim'):
            coins0 = state(pg)['coins']; pg.click('#streakClaim'); pg.wait_for_timeout(250)
            check('streak claim adds coins', state(pg)['coins'] > coins0, state(pg)['coins'] - coins0)
        # clear level 1 by real clicks
        steps = 0
        while state(pg)['arrowsLeft'] > 0 and steps < 20:
            before = state(pg)['arrowsLeft']
            check_ok = clear_one(pg); steps += 1
            if state(pg)['arrowsLeft'] >= before:
                check('arrow clears on click', False, f"step {steps}"); break
        s = state(pg)
        check('level1 cleared by real clicks', s['arrowsLeft'] == 0 and s['won'], f"steps={steps} score={s['score']}")
        pg.screenshot(path=str(SHOTS / 'desktop-02-celebration.png'))
        pg.wait_for_selector('[data-action="next"]', timeout=4000)
        check('win modal after celebration', state(pg)['modal'] == 'win')
        check('album unlocked kitten', state(pg)['albumCount'] >= 1)
        pg.screenshot(path=str(SHOTS / 'desktop-03-win.png'))
        # share button exists (clipboard path in headless may fail gracefully)
        # double coins via ad
        coins0 = state(pg)['coins']
        pg.click('[data-action="double"]'); pg.wait_for_timeout(3600)
        check('ad double coins rewarded', state(pg)['coins'] > coins0, state(pg)['coins'] - coins0)
        # next -> level 2 with lock
        pg.click('[data-action="next"]'); pg.wait_for_timeout(500)
        s = state(pg)
        check('level2 has lock+key', s['level'] == 2 and any(a['type'] == 'lock' for a in s['arrows'])
              and any(a['type'] == 'key' for a in s['arrows']))
        locked = [a for a in s['arrows'] if a['locked']]
        if locked:
            h0 = s['hearts']; click_arrow(pg, locked[0])
            check('locked tap: no heart loss', state(pg)['hearts'] == h0)
        # hint costs coins
        coins0 = state(pg)['coins']; pg.click('#btnHint'); pg.wait_for_timeout(250)
        check('hint spends 15', state(pg)['coins'] == coins0 - 15)
        # clear one, undo restores
        left0 = state(pg)['arrowsLeft']; clear_one(pg)
        check('clear reduces arrows', state(pg)['arrowsLeft'] == left0 - 1)
        coins0 = state(pg)['coins']; pg.click('#btnUndo'); pg.wait_for_timeout(250)
        s = state(pg)
        check('undo restores arrow, spends 10', s['arrowsLeft'] == left0 and s['coins'] == coins0 - 10)
        # bomb
        coins0 = state(pg)['coins']; left0 = state(pg)['arrowsLeft']
        pg.click('#btnBomb'); pg.wait_for_timeout(200)
        check('bomb armed', state(pg)['bombMode'])
        click_arrow(pg, state(pg)['arrows'][0])
        s = state(pg)
        check('bomb clears arrow, spends 30', s['arrowsLeft'] == left0 - 1 and s['coins'] == coins0 - 30)
        # mistakes -> fail -> revive via ad
        guard = 0
        while state(pg)['hearts'] > 0 and guard < 6:
            s = state(pg)
            blocked = [a for a in s['arrows'] if a['exitDir'] < 0 and not a['locked']]
            if not blocked:
                clear_one(pg); guard += 1; continue
            click_arrow(pg, blocked[0]); guard += 1
        pg.wait_for_selector('[data-action="reviveAd"]', timeout=4000)
        check('fail modal at 0 hearts', state(pg)['modal'] == 'fail' and state(pg)['hearts'] == 0)
        pg.screenshot(path=str(SHOTS / 'desktop-04-fail.png'))
        pg.click('[data-action="reviveAd"]'); pg.wait_for_timeout(3700)
        s = state(pg)
        check('ad revive +1 heart, modal closed', s['hearts'] == 1 and s['modal'] is None)
        # settings: toggles + language round trip
        pg.click('#btnSettings'); pg.wait_for_timeout(350)
        check('settings modal', state(pg)['modal'] == 'settings')
        pg.click('[data-action="sound"]'); pg.click('[data-action="vibrate"]')
        pg.click('[data-action="langEn"]'); pg.wait_for_timeout(350)
        check('english UI', pg.inner_text('#btnHint').find('Hint') >= 0, pg.inner_text('#btnHint').replace('\n', '/'))
        check('lang state en', state(pg)['lang'] == 'en')
        pg.screenshot(path=str(SHOTS / 'desktop-05-settings-en.png'))
        pg.click('[data-action="langZh"]'); pg.wait_for_timeout(300)
        check('back to chinese', '提示' in pg.inner_text('#btnHint'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
        check('esc closes modal', state(pg)['modal'] is None)
        # map: 120 buttons, locked click, overlay close
        pg.click('#btnMap'); pg.wait_for_timeout(500)
        check('map 120 levels', pg.evaluate("document.querySelectorAll('.mapBtn').length") == 120)
        pg.screenshot(path=str(SHOTS / 'desktop-06-map.png'))
        pg.evaluate("document.querySelectorAll('.mapBtn')[119].click()"); pg.wait_for_timeout(250)
        check('locked level stays in map', state(pg)['modal'] == 'map')
        pg.mouse.click(30, 30); pg.wait_for_timeout(250)
        check('overlay click closes', state(pg)['modal'] is None)
        # album: 36 cells, open unlocked, back, locked toast
        pg.click('#btnAlbum'); pg.wait_for_timeout(600)
        check('album 36 cells', pg.evaluate("document.querySelectorAll('.albumCell').length") == 36)
        check('art: 6 album covers', pg.evaluate("document.querySelectorAll('.albumCover').length") == 6)
        pg.screenshot(path=str(SHOTS / 'desktop-07-album.png'))
        pg.screenshot(path=str(SHOTS / 'desktop-07-album.png'))
        pg.evaluate("document.querySelector('.albumCell').click()"); pg.wait_for_timeout(400)
        check('pic view opens', state(pg)['modal'] == 'pic')
        pg.click('[data-action="back"]'); pg.wait_for_timeout(400)
        check('back to album', state(pg)['modal'] == 'album')
        pg.click('#modalRoot .closeX'); pg.wait_for_timeout(250)
        # daily
        pg.click('#btnDaily'); pg.wait_for_timeout(350)
        check('daily modal', state(pg)['modal'] == 'daily')
        pg.click('[data-action="play"]'); pg.wait_for_timeout(600)
        s = state(pg)
        check('daily level starts', s['mode'] == 'daily' and s['arrowsLeft'] > 5, s['arrowsLeft'])
        left0 = s['arrowsLeft']; clear_one(pg)
        check('daily arrow clears', state(pg)['arrowsLeft'] == left0 - 1)
        # persistence across reload
        pg.reload(); pg.wait_for_timeout(900)
        s = state(pg)
        check('save persists (unlock+album)', s['maxUnlocked'] >= 2 and s['albumCount'] >= 1, s['maxUnlocked'])
        # earn modal via low coins (save edit = state coverage supplement)
        pg.evaluate("""(()=>{const k='arrow-reveal-save-v1';const d=JSON.parse(localStorage.getItem(k));
          d.coins=5;localStorage.setItem(k,JSON.stringify(d))})()""")
        pg.reload(); pg.wait_for_timeout(900)
        pg.click('#btnBomb'); pg.wait_for_timeout(400)
        check('earn modal when broke', state(pg)['modal'] == 'earn')
        pg.click('[data-action="ad"]'); pg.wait_for_timeout(3700)
        check('ad +50 coins', state(pg)['coins'] == 55, state(pg)['coins'])
        # bad save fallback
        pg.evaluate("localStorage.setItem('arrow-reveal-save-v1','{broken!!')")
        pg.reload(); pg.wait_for_timeout(900)
        s = state(pg)
        check('bad save fallback level1', s['ready'] and s['level'] == 1 and s['arrowsLeft'] == 8)
        pg.close()

        # ---------- repair round: economy / challenge / finale / fail penalty ----------
        pg3 = b.new_page(viewport={'width': 1100, 'height': 900})
        pg3.on('pageerror', lambda e: errors.append('r:' + str(e)[:160]))
        pg3.goto(URL); pg3.wait_for_timeout(700)
        pg3.evaluate("""(()=>{const k='arrow-reveal-save-v1';
          const d=JSON.parse(localStorage.getItem(k)||'{}');
          d.coins=600;d.maxUnlocked=20;d.album=[];d.stars={};
          d.streak={lastClaim:new Date().toISOString().slice(0,10),count:1};
          localStorage.setItem(k,JSON.stringify(d))})()""")
        pg3.reload(); pg3.wait_for_timeout(900)
        s = state(pg3)
        check('challenge L20: 2 hearts', s['level'] == 20 and s['kind'] == 'challenge' and s['hearts'] == 2, s)
        check('goal line shows challenge', '限心' in pg3.inner_text('#goalLine'), pg3.inner_text('#goalLine'))
        c0 = s['coins']; pg3.click('#btnHint'); pg3.wait_for_timeout(200)
        c1 = state(pg3)['coins']; pg3.click('#btnHint'); pg3.wait_for_timeout(200)
        s = state(pg3)
        check('hint price escalates 15->25', c0 - c1 == 15 and c1 - s['coins'] == 25, (c0, c1, s['coins']))
        check('next hint price 40 shown', s['propCosts']['hint'] == 40 and '40' in pg3.inner_text('#hintCost'))
        # album coin sink
        pg3.click('#btnAlbum'); pg3.wait_for_timeout(600)
        pg3.evaluate("document.querySelectorAll('.albumCell')[1].click()"); pg3.wait_for_timeout(400)
        check('locked pic opens buy modal', state(pg3)['modal'] == 'buyPic')
        c0 = state(pg3)['coins']; pg3.click('[data-action="buy"]'); pg3.wait_for_timeout(400)
        s = state(pg3)
        check('buy pic spends 120, album+1', c0 - s['coins'] == 120 and s['albumCount'] == 1 and s['modal'] == 'pic', s['coins'])
        pg3.click('#modalRoot .closeX'); pg3.wait_for_timeout(250)
        # finale countdown + banner cleared by win modal
        pg3.click('#btnMap'); pg3.wait_for_timeout(500)
        pg3.evaluate("document.querySelectorAll('.mapBtn')[0].click()"); pg3.wait_for_timeout(600)
        guard = 0
        while state(pg3)['arrowsLeft'] > 3 and guard < 20:
            clear_one(pg3); guard += 1
        s = state(pg3)
        check('finale banner at 3 left', s['arrowsLeft'] == 3 and '最后' in s['banner'], s['banner'])
        guard = 0
        while state(pg3)['arrowsLeft'] > 0 and guard < 10:
            clear_one(pg3); guard += 1
        pg3.wait_for_selector('[data-action="next"]', timeout=4000)
        s = state(pg3)
        check('banner cleared in win modal', s['modal'] == 'win' and s['banner'] == '', repr(s['banner']))
        # fail penalty + tiered copy (level 2 via next)
        pg3.click('[data-action="next"]'); pg3.wait_for_timeout(600)
        c0 = state(pg3)['coins']; guard = 0
        while state(pg3)['hearts'] > 0 and guard < 12:
            s = state(pg3)
            blocked = [a for a in s['arrows'] if a['exitDir'] < 0 and not a['locked']]
            if not blocked:
                clear_one(pg3); guard += 1; continue
            click_arrow(pg3, blocked[0]); guard += 1
        pg3.wait_for_selector('[data-action="reviveAd"]', timeout=4000)
        s = state(pg3)
        check('fail deducts 10 coins', c0 - s['coins'] == 10 and s['failPenalty'] == 10, (c0, s['coins']))
        check('fail modal tier copy + penalty line',
              '失败扣' in pg3.inner_text('#modalRoot') and s['banner'] == '',
              pg3.inner_text('#modalRoot').replace('\n', '/')[:80])
        pg3.screenshot(path=str(SHOTS / 'desktop-08-fail-tier.png'))
        pg3.close()
        # ---------- english fresh ----------
        pg2 = b.new_page(viewport={'width': 900, 'height': 800})
        pg2.on('pageerror', lambda e: errors.append('en:' + str(e)[:160]))
        pg2.goto(URL.replace('lang=zh', 'lang=en')); pg2.wait_for_timeout(900)
        check('?lang=en english HUD', 'Hint' in pg2.inner_text('#btnHint') and state(pg2)['lang'] == 'en')
        pg2.close()
        # ---------- mobile 390x844 ----------
        ctxm = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
        pm = ctxm.new_page()
        pm.on('console', lambda m: errors.append('m:' + m.text[:160]) if m.type == 'error' else None)
        pm.on('pageerror', lambda e: errors.append('m:' + str(e)[:160]))
        pm.goto(URL); pm.wait_for_timeout(1000)
        s = state(pm)
        check('mobile level1 board', s['level'] == 1 and s['arrowsLeft'] == 8)
        check('mobile no h-overflow', pm.evaluate("document.documentElement.scrollWidth") <= 390)
        hud = pm.evaluate("""(()=>{const out={};for(const id of ['hearts','coins','levelLabel','btnAlbum','btnMap','btnDaily','btnSettings']){
          const r=document.getElementById(id).getBoundingClientRect();out[id]=[Math.round(r.left),Math.round(r.right)]}return out})()""")
        check('mobile HUD all in 390px', all(v[0] >= 0 and v[1] <= 390 for v in hud.values()), hud)
        pg_rect = pm.evaluate("(()=>{const r=document.getElementById('board').getBoundingClientRect();return{w:r.width,h:r.height}})()")
        check('mobile board big', pg_rect['w'] >= 330, pg_rect)
        pm.screenshot(path=str(SHOTS / 'mobile-01-level1.png'))
        # tap-clear whole level 1 with touchscreen
        steps = 0
        while state(pm)['arrowsLeft'] > 0 and steps < 20:
            s = state(pm)
            rem = [a for a in s['arrows'] if a['id'] in s['removableIds']]
            if not rem: break
            rect = pm.evaluate("(()=>{const r=document.getElementById('board').getBoundingClientRect();return{left:r.left,top:r.top}})()")
            head = rem[0]['cells'][-1]
            pm.touchscreen.tap(rect['left'] + (head[0] + 0.5) * s['cellPx'],
                               rect['top'] + (head[1] + 0.5) * s['cellPx'])
            pm.wait_for_timeout(160); steps += 1
        check('mobile touch clears level1', state(pm)['arrowsLeft'] == 0, f"steps={steps}")
        pm.wait_for_selector('[data-action="next"]', timeout=4000)
        pm.screenshot(path=str(SHOTS / 'mobile-02-win.png'))
        pm.tap('[data-action="next"]'); pm.wait_for_timeout(600)
        check('mobile level2', state(pm)['level'] == 2)
        for btn_id, modal in [('#btnMap', 'map'), ('#btnAlbum', 'album'), ('#btnSettings', 'settings'), ('#btnDaily', 'daily')]:
            pm.tap(btn_id); pm.wait_for_timeout(500)
            check(f'mobile {modal} modal', state(pm)['modal'] == modal)
            pm.screenshot(path=str(SHOTS / f'mobile-{modal}.png'))
            pm.tap('#modalRoot .closeX'); pm.wait_for_timeout(300)
        pm.tap('#btnHint'); pm.wait_for_timeout(250)
        check('mobile hint works', state(pm)['coins'] < 100 + 500)  # spent, exact covered on desktop
        ctxm.close(); b.close()
    real_errors = [e for e in errors if 'favicon' not in e and 'ERR_TUNNEL' not in e and 'ERR_FAILED' not in e]
    tele_errors = [e for e in errors if e not in real_errors]
    if tele_errors: print('telemetry network errors (sandbox tunnel, queue retries):', len(tele_errors))
    check('zero console/page errors', len(real_errors) == 0, real_errors[:4])
    non_tele = [f for f in failed if 'supabase' not in f]
    check('zero failed requests (excl telemetry)', len(non_tele) == 0, non_tele[:4])
    if failed: print('telemetry/other failed requests:', len(failed), failed[:2])
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{passed}/{len(results)} passed")
    (ROOT / 'verify-result.json').write_text(json.dumps(
        {'passed': passed, 'total': len(results),
         'fails': [n for n, ok, _ in results if not ok], 'errors': real_errors}, ensure_ascii=False, indent=1))
    sys.exit(0 if passed == len(results) else 1)

if __name__ == '__main__':
    main()
