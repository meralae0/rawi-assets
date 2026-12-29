"""python3 sheet.py out.jpg pas fichier... : planches (temps en s)"""
import sys,subprocess,cv2,numpy as np
o,st=sys.argv[1],float(sys.argv[2]);cols=14;R=[]
for f in sys.argv[3:]:
    p=subprocess.Popen(['ffmpeg','-v','quiet','-i',f,'-an','-vf',f'fps=1/{st}:round=up,scale=320:180','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE);T=[];i=0
    while True:
        b=p.stdout.read(320*180*3)
        if len(b)<172800:break
        a=np.frombuffer(b,np.uint8).reshape(180,320,3).copy();cv2.putText(a,f'{i*st:g}',(3,24),0,.8,(0,0,0),4);cv2.putText(a,f'{i*st:g}',(3,24),0,.8,(0,255,255),2);T.append(a);i+=1
    while len(T)%cols:T.append(T[0]*0)
    R+=[np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]+[np.full((8,320*cols,3),255,np.uint8)]
im=np.vstack(R);n=max(1,round(im.shape[0]/2300))
for k in range(n):cv2.imwrite(o.replace('.jpg',f'{k}.jpg'),im[k*im.shape[0]//n:(k+1)*im.shape[0]//n])
print(n,im.shape)
