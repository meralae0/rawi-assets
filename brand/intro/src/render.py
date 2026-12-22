import sys,base64,os,time
from playwright.sync_api import sync_playwright
from shot import open_page
def ns(t):
  if t<2.95: return 22 if any(a-.45<t<a+.12 for a in(.98,1.86,2.66)) else 14
  return 22 if t<5.0 else 18 if t<7.6 else 12
o,k=int(sys.argv[1]),int(sys.argv[2])
with sync_playwright() as p:
  b,g=open_page(p)
  for i in range(o,249,k):
    f=f'fr/{i:04d}.jpg'
    if os.path.exists(f):continue
    d=g.evaluate(f'frame({i/30},{ns(i/30)},.97)');open(f+'.t','wb').write(base64.b64decode(d.split(',')[1]));os.rename(f+'.t',f)
