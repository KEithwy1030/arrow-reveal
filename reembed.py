#!/usr/bin/env python3
"""Re-embed PIC_ART/BG from art-data.js into index.html (after re-slicing)."""
import os, re
ROOT=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(ROOT,'index.html')).read()
art=open(os.path.join(ROOT,'art-data.js')).read()
pic=[l for l in art.splitlines() if l.startswith('const PIC_ART=')][0]
bg=re.search(r'const BG_ART="([^"]+)"',art).group(1)
s2,n=re.subn(r'const PIC_ART=\[.*?\];',pic,s,count=1,flags=re.S); assert n==1
s2,n=re.subn(r'url\("data:image/jpeg;base64,[^"]+"\)','url("'+bg+'")',s2,count=1); assert n==1
open(os.path.join(ROOT,'index.html'),'w').write(s2)
print('reembedded, index bytes',len(s2.encode()))
