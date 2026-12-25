#!/usr/bin/env python3
"""Compose CrazyGames covers from real gameplay screenshots."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).parent
SHOTS = ROOT / 'shots'; COVERS = ROOT / 'covers'; COVERS.mkdir(exist_ok=True)
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

def font(size): return ImageFont.truetype(FONT, size)
def gradient(w, h, top=(27,31,75), mid=(42,30,92), bot=(18,58,94)):
    img = Image.new('RGB', (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        if t < 0.5:
            c = tuple(int(top[i] + (mid[i]-top[i]) * t*2) for i in range(3))
        else:
            c = tuple(int(mid[i] + (bot[i]-mid[i]) * (t-0.5)*2) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img
def rounded(img, rad):
    mask = Image.new('L', img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0,0,img.size[0],img.size[1]], rad, fill=255)
    out = Image.new('RGBA', img.size); out.paste(img, (0,0)); out.putalpha(mask); return out
def paste_shadow(base, img, xy, rad=36):
    sh = Image.new('RGBA', base.size, (0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle([xy[0]+10, xy[1]+18, xy[0]+img.size[0]+10, xy[1]+img.size[1]+18], rad, fill=(0,0,0,150))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    base.alpha_composite(rounded(img.convert('RGBA'), rad), xy)
def title(d, cx, y, size, lines=('ARROW', 'REVEAL')):
    f = font(size)
    for i, ln in enumerate(lines):
        col = (255,255,255) if i == 0 else (255,217,77)
        d.text((cx+4, y+i*size*1.02+5), ln, font=f, fill=(10,12,40), anchor='ma')
        d.text((cx, y+i*size*1.02), ln, font=f, fill=col, anchor='ma')
    return y + len(lines)*size*1.02
def arrow_deco(d, x, y, s, color, direction=0):
    # chunky arrow: shaft + head
    import math
    a = math.radians(direction)
    dx, dy = math.cos(a), math.sin(a); px, py = -dy, dx
    tail = (x-dx*s, y-dy*s); tip = (x+dx*s, y+dy*s)
    d.line([tail, (x+dx*s*0.35, y+dy*s*0.35)], fill=color, width=int(s*0.52))
    d.polygon([tip, (x+px*s*0.62, y+py*s*0.62), (x-px*s*0.62, y-py*s*0.62)], fill=color)

game = Image.open(SHOTS/'cover-game.png').convert('RGB')   # 1040x1840
board = Image.open(SHOTS/'cover-board.png').convert('RGB')

# 1920x1080 landscape: title left, gameplay right
W,H = 1920,1080
img = gradient(W,H).convert('RGBA'); d = ImageDraw.Draw(img)
arrow_deco(d, 150, 150, 62, (255,107,129), 0); arrow_deco(d, 1010, 950, 54, (55,200,224), -90)
arrow_deco(d, 300, 960, 48, (75,227,138), 180); arrow_deco(d, 1120, 130, 44, (255,165,61), 90)
y = title(d, 560, 250, 168)
d.text((560, y+34), 'Tap the arrows. Reveal the picture!', font=font(52), fill=(200,220,255), anchor='ma')
d.text((560, y+116), '120 levels · 36 pictures to collect', font=font(46), fill=(255,179,200), anchor='ma')
gh = 980; gw = int(game.size[0]*gh/game.size[1])
paste_shadow(img, game.resize((gw,gh), Image.LANCZOS), (W-gw-90, 50), 40)
img.convert('RGB').save(COVERS/'cover-1920x1080.png')

# 800x1200 portrait: title top, gameplay below
W,H = 800,1200
img = gradient(W,H).convert('RGBA'); d = ImageDraw.Draw(img)
arrow_deco(d, 92, 96, 44, (255,107,129), 0); arrow_deco(d, 708, 96, 44, (55,200,224), 180)
y = title(d, W//2, 56, 104)
d.text((W//2, y+12), 'Tap the arrows. Reveal the picture!', font=font(35), fill=(200,220,255), anchor='ma')
gh = H - int(y) - 108; gw = int(game.size[0]*gh/game.size[1])
paste_shadow(img, game.resize((gw,gh), Image.LANCZOS), ((W-gw)//2, int(y)+76), 34)
img.convert('RGB').save(COVERS/'cover-800x1200.png')

# 512x512 square: board fills, title band bottom
W=H=512
img = gradient(W,H).convert('RGBA')
bw = 452; bh = int(board.size[1]*bw/board.size[0])
if bh > 392: bh = 392; bw = int(board.size[0]*bh/board.size[1])
paste_shadow(img, board.resize((bw,bh), Image.LANCZOS), ((W-bw)//2, 18), 28)
d = ImageDraw.Draw(img)
arrow_deco(d, 56, 462, 30, (255,107,129), 0); arrow_deco(d, 456, 462, 30, (75,227,138), 180)
d.text((W//2+3, 424), 'ARROW REVEAL', font=font(56), fill=(10,12,40), anchor='ma')
d.text((W//2, 421), 'ARROW REVEAL', font=font(56), fill=(255,217,77), anchor='ma')
img.convert('RGB').save(COVERS/'cover-512x512.png')
print('covers done')
