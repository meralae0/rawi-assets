import cv2,numpy as np,sys
n=sys.argv[1]
def sh(v,st,out,c,w,h):
    V=cv2.VideoCapture(v);d=V.get(7)/V.get(5);L=[]
    for t in np.arange(.8,d,st):
        V.set(0,t*1000);k,f=V.read();L.append(cv2.resize(f if k else np.zeros((h,w,3),np.uint8),(w,h)))
    while len(L)%c:L.append(L[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]))
sh(f'{n}/out/video.mp4',5,'/tmp/a.jpg',9,270,152);sh(f'{n}/out/short.mp4',3,'/tmp/b.jpg',8,190,338)
