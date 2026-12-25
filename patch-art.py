#!/usr/bin/env python3
"""One-shot art upgrade patch: embed generated pics/bg, SVG icons, de-emoji main UI.
Run after slice-art.py. Fails loudly if anchors drift (do not re-run blindly)."""
import os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(ROOT, "index.html")).read()
art = open(os.path.join(ROOT, "art-data.js")).read()
pic_line = [l for l in art.splitlines() if l.startswith("const PIC_ART=")][0]
bg_uri = re.search(r'const BG_ART="([^"]+)"', art).group(1)
assert "PIC_ART" not in s, "already patched"

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, f"anchor missing: {old[:80]!r} count={s.count(old)}"
    s = s.replace(old, new, n)

# --- CSS: generated bg, glass pills, svg icon sizing, album cover ---
rep(' background:linear-gradient(160deg,#1b1f4b 0%,#2a1e5c 45%,#123a5e 100%);color:#fff;',
    ' background:#141233 url("' + bg_uri + '") center/cover no-repeat fixed;color:#fff;')
rep('.pill{background:rgba(255,255,255,.13);',
    '.pill{background:rgba(18,22,58,.62);backdrop-filter:blur(6px);')
rep('#board{border-radius:20px;box-shadow:0 12px 40px rgba(0,0,0,.5),inset 0 0 0 3px rgba(255,255,255,.25);',
    '#board{border-radius:20px;box-shadow:0 16px 48px rgba(0,0,0,.65),0 0 0 3px rgba(255,217,77,.55),inset 0 0 0 3px rgba(255,255,255,.25);')
rep('@media (max-height:700px)',
    '.icSvg{width:19px;height:19px;vertical-align:-4px}.navBtn svg{width:24px;height:24px;vertical-align:-6px}'
    '.propBtn .ic svg{width:27px;height:27px}#hearts svg{width:17px;height:17px;vertical-align:-3px}'
    '.albumCover{width:36px;height:36px;object-fit:cover;border-radius:10px;vertical-align:-12px;margin-right:8px;border:2px solid #ffd94d}'
    '.bigIcon svg{width:64px;height:64px}#finger svg{width:56px;height:56px;display:block}'
    '@media (max-height:700px)')

# --- static HTML icons (SVG, no emoji main UI) ---
HEART = '<svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.9-10-9.3C.4 8.6 2.2 5 5.7 5c2 0 3.4 1.1 4.3 2.4h4C15 6.1 16.3 5 18.3 5c3.5 0 5.3 3.6 3.7 6.7C19.5 16.1 12 21 12 21z" fill="#ff5e7a" transform="scale(.92) translate(1,0)"/></svg>'
# simpler heart path
HEART = '<svg viewBox="0 0 24 24"><path d="M12 21C7 16.5 3 13.2 3 9.3 3 6.4 5.2 4.5 7.7 4.5c1.7 0 3.3.9 4.3 2.3 1-1.4 2.6-2.3 4.3-2.3 2.5 0 4.7 1.9 4.7 4.8 0 3.9-4 7.2-9 11.7z" fill="#ff5e7a" stroke="#ffd0da" stroke-width="1.2"/></svg>'
COIN = '<svg class="icSvg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="#ffd94d" stroke="#e8a020" stroke-width="2"/><circle cx="12" cy="12" r="6" fill="none" stroke="#e8a020" stroke-width="2"/></svg>'
rep('<div class="pill" id="hearts">❤️❤️❤️</div>', '<div class="pill" id="hearts"></div>')
rep('<div class="pill" id="coins">🪙 0</div>', '<div class="pill" id="coins">' + COIN + ' 0</div>')
rep('<button class="navBtn" id="btnAlbum" aria-label="album">🖼️</button>',
    '<button class="navBtn" id="btnAlbum" aria-label="album"><svg viewBox="0 0 24 24" fill="none" stroke="#ffd94d" stroke-width="2"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="2" fill="#ffd94d"/><path d="M4 18l5-5 4 4 3-3 4 4" stroke-linecap="round"/></svg></button>')
rep('<button class="navBtn" id="btnMap" aria-label="map">🗺️</button>',
    '<button class="navBtn" id="btnMap" aria-label="map"><svg viewBox="0 0 24 24" fill="none" stroke="#7ae0a3" stroke-width="2" stroke-linejoin="round"><path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/></svg></button>')
rep('<button class="navBtn" id="btnDaily" aria-label="daily">📅<span class="badge" id="dailyBadge">!</span></button>',
    '<button class="navBtn" id="btnDaily" aria-label="daily"><svg viewBox="0 0 24 24" fill="none" stroke="#8ac8ff" stroke-width="2"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4" stroke-linecap="round"/><circle cx="12" cy="15" r="2.4" fill="#8ac8ff"/></svg><span class="badge" id="dailyBadge">!</span></button>')
rep('<button class="navBtn" id="btnSettings" aria-label="settings">⚙️</button>',
    '<button class="navBtn" id="btnSettings" aria-label="settings"><svg viewBox="0 0 24 24" fill="none" stroke="#d8dcf5" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="3.2"/><path d="M12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3M5.5 5.5l2.1 2.1M16.4 16.4l2.1 2.1M18.5 5.5l-2.1 2.1M7.6 16.4l-2.1 2.1"/></svg></button>')
rep('<div id="finger">👆</div>',
    '<div id="finger"><svg viewBox="0 0 56 56"><circle cx="28" cy="28" r="20" fill="none" stroke="#ffd94d" stroke-width="4"/><circle cx="28" cy="28" r="7" fill="#fff"/></svg></div>')
rep('<span class="ic">💡</span>',
    '<span class="ic"><svg viewBox="0 0 24 24"><path d="M9 18h6M10 21h4" stroke="#ffd94d" stroke-width="2.4" stroke-linecap="round"/><path d="M12 3a6 6 0 0 1 3.5 10.9c-.7.5-1 1.2-1 2.1h-5c0-.9-.3-1.6-1-2.1A6 6 0 0 1 12 3z" fill="#ffe97a" stroke="#e8a020" stroke-width="1.6"/></svg></span>')
rep('<span class="ic">↩️</span>',
    '<span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="#8ac8ff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M8 5L4 9l4 4"/><path d="M4 9h9a7 7 0 0 1 0 14h-3" transform="translate(0,-3)"/></svg></span>')
rep('<span class="ic">💣</span>',
    '<span class="ic"><svg viewBox="0 0 24 24"><circle cx="11" cy="14" r="8" fill="#2e3358" stroke="#9aa2c8" stroke-width="1.8"/><path d="M15 7c1-2 3-3 5-3" fill="none" stroke="#ffb340" stroke-width="2.2" stroke-linecap="round"/><circle cx="21" cy="4" r="1.8" fill="#ffd94d"/><ellipse cx="8" cy="11" rx="2.4" ry="1.6" fill="rgba(255,255,255,.5)" transform="rotate(-30 8 11)"/></svg></span>')
for cost in ("hintCost", "undoCost", "bombCost"):
    s = re.sub(r'(id="%s">)🪙' % cost, r'\1', s)
rep('<div class="pill" id="scorePill">⭐ 0</div>', '<div class="pill" id="scorePill">★ 0</div>')

# --- embed art + preload + drawPicture generated branch ---
rep('function picForLevel(lv){return PIC_ORDER[(lv-1)%36]}',
    pic_line + '\n'
    'const PIC_IMGS=PIC_ART.map((src,i)=>{const im=new Image();im.onload=()=>{'
    'if(typeof G!=="undefined"&&G&&G.pic===i&&typeof resize==="function")resize()};im.src=src;return im});\n'
    'const ICON_COIN=\'' + COIN + '\';\n'
    'const ICON_HEART=\'' + HEART + '\';\n'
    'const ICON_HEART_OFF=\'<svg viewBox="0 0 24 24"><path d="M12 21C7 16.5 3 13.2 3 9.3 3 6.4 5.2 4.5 7.7 4.5c1.7 0 3.3.9 4.3 2.3 1-1.4 2.6-2.3 4.3-2.3 2.5 0 4.7 1.9 4.7 4.8 0 3.9-4 7.2-9 11.7z" fill="#454a7a"/></svg>\';\n'
    'function picForLevel(lv){return PIC_ORDER[(lv-1)%36]}')
rep('function drawPicture(ctx,x,y,w,h,picIdx,silhouette){\n',
    'function drawPicture(ctx,x,y,w,h,picIdx,silhouette){\n'
    '  const _im=PIC_IMGS[picIdx];\n'
    '  if(_im&&_im.complete&&_im.naturalWidth){ctx.save();ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip();\n'
    '    const sc=Math.max(w/_im.naturalWidth,h/_im.naturalHeight);\n'
    '    ctx.drawImage(_im,x+(w-_im.naturalWidth*sc)/2,y+(h-_im.naturalHeight*sc)/2,_im.naturalWidth*sc,_im.naturalHeight*sc);\n'
    '    if(silhouette){ctx.fillStyle="rgba(16,20,54,.88)";ctx.fillRect(x,y,w,h);'
    'ctx.fillStyle="rgba(255,255,255,.9)";ctx.font="900 "+Math.round(Math.min(w,h)*0.3)+"px sans-serif";'
    'ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText("?",x+w/2,y+h/2)}\n'
    '    ctx.restore();return}\n')
# picCanvasEl: redraw when image arrives late
rep('  drawPicture(x,0,0,w,h,picIdx,silhouette);\n  return c;',
    '  drawPicture(x,0,0,w,h,picIdx,silhouette);\n'
    '  const im=PIC_IMGS[picIdx];if(im&&!im.complete)im.addEventListener("load",()=>drawPicture(x,0,0,w,h,picIdx,silhouette),{once:true});\n'
    '  return c;')

# --- frosted tiles: generated art glows through ---
rep('ctx.fillStyle=(x+y)%2?"rgba(34,40,92,.94)":"rgba(42,48,108,.94)";',
    'ctx.fillStyle=(x+y)%2?"rgba(30,36,88,.86)":"rgba(40,46,106,.82)";')

# --- HUD dynamic icons ---
rep('$("hearts").textContent="❤️".repeat(Math.max(0,G.hearts))+"🖤".repeat(Math.max(0,maxH-G.hearts));',
    '$("hearts").innerHTML=ICON_HEART.repeat(Math.max(0,G.hearts))+ICON_HEART_OFF.repeat(Math.max(0,maxH-G.hearts));')
rep('$("coins").textContent="🪙 "+save.coins;', '$("coins").innerHTML=ICON_COIN+" "+save.coins;')
rep('$("levelLabel").textContent=G.mode==="daily"?"📅":t("level",{n:G.level});',
    '$("levelLabel").textContent=G.mode==="daily"?t("daily"):t("level",{n:G.level});')
rep('$("scorePill").textContent="⭐ "+G.score;', '$("scorePill").textContent="★ "+G.score;')
rep('$("hintCost").textContent="🪙"+costOf("hint");', '$("hintCost").innerHTML=ICON_COIN+costOf("hint");')
rep('$("bombCost").textContent="🪙"+costOf("bomb");', '$("bombCost").innerHTML=ICON_COIN+costOf("bomb");')
rep('$("undoCost").textContent="🪙"+costOf("undo")+" · "+G.undosLeft;',
    '$("undoCost").innerHTML=ICON_COIN+costOf("undo")+" · "+G.undosLeft;')

# --- key/lock on arrows: vector instead of emoji ---
rep('''  ctx.font=Math.round(cellPx*0.52)+"px sans-serif";ctx.textAlign="center";ctx.textBaseline="middle";
  const mid=a.cells[Math.floor(a.cells.length/2)];
  const mx=(mid[0]+0.5)*cellPx+offsetX,my=(mid[1]+0.5)*cellPx+offsetY;
  if(a.type==="key")ctx.fillText("🔑",mx,my);
  if(a.type==="lock")ctx.fillText("🔒",mx,my);''',
    '''  const mid=a.cells[Math.floor(a.cells.length/2)];
  const mx=(mid[0]+0.5)*cellPx+offsetX,my=(mid[1]+0.5)*cellPx+offsetY,r=cellPx*0.21;
  if(a.type==="key"){ctx.strokeStyle="#fff3c4";ctx.lineWidth=cellPx*0.09;ctx.lineCap="round";
    ctx.beginPath();ctx.arc(mx-r*0.5,my-r*0.5,r*0.72,0,7);ctx.stroke();
    ctx.beginPath();ctx.moveTo(mx,my);ctx.lineTo(mx+r*1.15,my+r*1.15);
    ctx.moveTo(mx+r*0.65,my+r*0.65);ctx.lineTo(mx+r*1.15,my+r*0.35);ctx.stroke()}
  if(a.type==="lock"){ctx.strokeStyle="#e8ebff";ctx.lineWidth=cellPx*0.08;
    ctx.beginPath();ctx.arc(mx,my-r*0.25,r*0.62,Math.PI,0);ctx.stroke();
    ctx.fillStyle="#39406e";ctx.beginPath();ctx.roundRect(mx-r*0.85,my-r*0.25,r*1.7,r*1.45,r*0.3);ctx.fill();
    ctx.strokeStyle="#e8ebff";ctx.stroke();
    ctx.fillStyle="#ffd94d";ctx.beginPath();ctx.arc(mx,my+r*0.42,r*0.24,0,7);ctx.fill()}''')

# --- album cover thumbs + de-emoji modals ---
rep("html+='<div class=\"albumSec\"><h3>'+ALBUMS[al].icon+\" \"+albumName(al)+\" · \"+got+\"/6</h3>\"+",
    "html+='<div class=\"albumSec\"><h3><img class=\"albumCover\" src=\"'+PIC_ART[al*6]+'\" alt=\"\">'+albumName(al)+\" · \"+got+\"/6</h3>\"+")
rep('nm.textContent=unlocked?picName(idx):"🔒 🪙"+picPrice(idx);',
    'nm.textContent=unlocked?picName(idx):"🔒 "+picPrice(idx);')
rep("'<p class=\"sub\">'+ALBUMS[Math.floor(idx/6)].icon+\" \"+albumName(Math.floor(idx/6))+\"</p>\"+",
    "'<p class=\"sub\">'+albumName(Math.floor(idx/6))+\"</p>\"+")
for old, new in [
    ('"<h2>🎉 "+t("win")+"</h2>"', '"<h2>"+t("win")+"</h2>"'),
    ('btn("next","green","▶️ "+t("next"))', 'btn("next","green","▶ "+t("next"))'),
    ('btn("double","orange","📺 "+t("doubleCoins"))', 'btn("double","orange",t("doubleCoins"))'),
    ('btn("share","pink","📤 "+t("share"))', 'btn("share","pink",t("share"))'),
    ('btn("map","gray","🗺️ "+t("toMap"))', 'btn("map","gray",t("toMap"))'),
    ('b.textContent="✅ 🪙×2"', 'b.textContent="✓ ×2"'),
    ('btn("reviveShare","pink","📤 "+t("revive"))', 'btn("reviveShare","pink",t("revive"))'),
    ('btn("reviveAd","orange","📺 "+t("revive"))', 'btn("reviveAd","orange",t("revive"))'),
    ('btn("ad","orange","📺 "+t("adCoins"))', 'btn("ad","orange",t("adCoins"))'),
    ('btn("share","pink","📤 "+t("shareCoins"))', 'btn("share","pink",t("shareCoins"))'),
    ('"<h2>🖼️ "+t("album")+"</h2>"', '"<h2>"+t("album")+"</h2>"'),
    ('btn("back","gray","🖼️ "+t("album"))', 'btn("back","gray",t("album"))'),
    ('"<h2>⚙️ "+t("settings")+"</h2>"', '"<h2>"+t("settings")+"</h2>"'),
    ('<span>🔊 ', '<span>'), ('<span>📳 ', '<span>'), ('<span>🌐 ', '<span>'),
    ('btn("reset","gray","🗑️ "+t("reset"))', 'btn("reset","gray",t("reset"))'),
    ("'<div class=\"bigIcon\">🗑️</div>'", "'<div class=\"bigIcon\">⚠</div>'"),
    ('btn("play","green","▶️ "+t("playDaily"))', 'btn("play","green","▶ "+t("playDaily"))'),
    ("'<p class=\"sub\" style=\"margin:0\">📺 '+t(\"adLabel\")+\"</p>\"+", "'<p class=\"sub\" style=\"margin:0\">'+t(\"adLabel\")+\"</p>\"+"),
    ('<div id="adArrows">➡️⬆️⬇️⬅️</div>', '<div id="adArrows">→↑↓←</div>'),
    ('goal3:"🎯 ', 'goal3:"'), ('challengeTag:"⚔️ ', 'challengeTag:"'),
    ('reliefTag:"🌿 ', 'reliefTag:"'), ('dailyTag:"📅 ', 'dailyTag:"'),
    ('goal3:"🎯 ', 'goal3:"'),
]:
    if old in s:
        s = s.replace(old, new)
s = s.replace('btn("back","gray","🖼️ "+t("album"))', 'btn("back","gray",t("album"))')
# fail modal: show the (partially revealed) generated pic instead of emoji
rep('''  const icon=["🌱","🌤️","🔥","💔"][tier];
  const modal=openModal("fail",
    '<div class="bigIcon">'+icon+'</div><h2>'+t("failTiers")[tier]+"</h2>"+''',
    '''  const modal=openModal("fail",
    '<div id="failPic"></div><h2 style="margin-top:10px">'+t("failTiers")[tier]+"</h2>"+''')
rep('''    '<p class="sub">🖼️ '+pct+"% · "+t("arrowsLeft",{n:G.present.size})+''',
    '''    '<p class="sub">'+pct+"% · "+t("arrowsLeft",{n:G.present.size})+''')
rep('''      btn("map","gray",t("toMap"))+"</div>",false);
  wireButtons(modal,{
    reviveShare:''',
    '''      btn("map","gray",t("toMap"))+"</div>",false);
  const fp=picCanvasEl(G.pic,150,200,false);fp.className="bigPic";
  modal.querySelector("#failPic").appendChild(fp);
  wireButtons(modal,{
    reviveShare:''')
# earn modal coin svg, daily modal today's pic
rep("'<div class=\"bigIcon\">🪙</div><h2>'+t(\"earnCoins\")+\"</h2>\"+",
    "'<div class=\"bigIcon\">'+ICON_COIN+'</div><h2>'+t(\"earnCoins\")+\"</h2>\"+")
rep("'<div class=\"bigIcon\">📅</div><h2>'+t(\"daily\")+\"</h2>\"+",
    "'<div id=\"dailyPic\"></div><h2 style=\"margin-top:10px\">'+t(\"daily\")+\"</h2>\"+")
rep('''  const shareBtn=modal.querySelector('[data-action="share"]');''',
    '''  const shareBtn=modal.querySelector('[data-action="share"]');''')
# inject daily pic after openDaily modal creation
rep('''  wireButtons(modal,{close:()=>{SFX.click();closeModal()},
    play:()=>{SFX.click();startDaily()}});''',
    '''  const dp=picCanvasEl(hashSeed("daily-pic-"+ds)%36,150,200,true);dp.className="bigPic";
  modal.querySelector("#dailyPic").appendChild(dp);
  wireButtons(modal,{close:()=>{SFX.click();closeModal()},
    play:()=>{SFX.click();startDaily()}});''')

open(os.path.join(ROOT, "index.html"), "w").write(s)
print("patched, index.html bytes:", len(s.encode()))
