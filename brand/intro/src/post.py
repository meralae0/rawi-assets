import cv2,numpy as np,subprocess,sys
W,H=1920,1080;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2));V=np.clip(1-.42*np.clip(r-.45,0,None)**1.6,0,1);V8=cv2.merge([(V*255).astype(np.uint8)]*3)
rng=np.random.default_rng(1);GR=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)*9 for _ in range(6)]
GP=[cv2.merge([np.clip(g,0,255).astype(np.uint8)]*3) for g in GR];GN=[cv2.merge([np.clip(-g,0,255).astype(np.uint8)]*3) for g in GR]
x=np.arange(256)/255.;s=x*x*(3-2*x);mk=lambda a,lift:np.clip((x*(1-a)+s*a+lift*(1-x)**4)*255,0,255).astype(np.uint8);LUT=np.dstack([mk(.12,.018),mk(.12,.008),mk(.15,.0)])
mp=[(cv2.convertMaps((xx-W/2)*(1+k)+W/2,(yy-H/2)*(1+k)+H/2,cv2.CV_16SC2)) for k in(.0011,-.0011)]
def g(i):
  im=cv2.imread(f'fr/{i:04d}.jpg');b=cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA);b=cv2.subtract(b,(205,)*3+(0,));b=cv2.addWeighted(cv2.GaussianBlur(b,(0,0),7),.45,cv2.GaussianBlur(b,(0,0),24),.55,0)
  im=cv2.add(im,cv2.resize(b,(W,H)));bb,gg,rr=cv2.split(im);bb=cv2.remap(bb,*mp[0],cv2.INTER_LINEAR,borderMode=1);rr=cv2.remap(rr,*mp[1],cv2.INTER_LINEAR,borderMode=1);im=cv2.LUT(cv2.merge([bb,gg,rr]),LUT.reshape(1,256,3))
  im=cv2.multiply(im,V8,scale=1/255);k=i%6;im=cv2.subtract(cv2.add(im,GP[k]),GN[k])
  f=min(1,(248-i)/8);return im if f>=1 else cv2.convertScaleAbs(im,alpha=f)
if __name__=='__main__':
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-maxrate','30M','-bufsize','40M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','v.tmp.mp4'],stdin=subprocess.PIPE)
  for i in range(249):p.stdin.write(g(i).tobytes())
  p.stdin.close();sys.exit(p.wait())
