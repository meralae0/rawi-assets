import sys,time,base64,asyncio
from playwright.sync_api import sync_playwright
def open_page(p):
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
  g=b.new_page(viewport={'width':1920,'height':1080});g.on('console',lambda m:print('JS',m.text[:300]) if m.type in('error',) else None);g.on('pageerror',lambda e:print('ERR',e))
  g.goto('http://127.0.0.1:8123/index.html');g.wait_for_function('window.ready',timeout=120000);g.set_default_timeout(0);return b,g
if __name__=='__main__':
  with sync_playwright() as p:
    b,g=open_page(p)
    for t in sys.argv[2:]:
      a=time.time();d=g.evaluate(f'frame({t},{sys.argv[1]})');open(f'shots/{t}.jpg','wb').write(base64.b64decode(d.split(',')[1]));print(t,round(time.time()-a,1),flush=True)
