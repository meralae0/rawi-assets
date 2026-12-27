exec(open('/home/claude/ep/th_a.py').read().split('# 19')[0])
import cv2,numpy as np
def show(L,o):
    R=[np.hstack([cv2.resize(cv2.imread(f'{n}/out/mini.jpg'),(960,540)),cv2.resize(cv2.imread(f'{n}/out/cover.jpg'),(304,540))]) for n in L];cv2.imwrite(o,np.vstack(R))
if __name__=='__main__':
    # 22
    f=pop(fr('rawi_mTvTcqWUGlY.mp4',518.5,(.28,0,.50,.72)),1.2,1.1,0,up=1.6);c=cut(f);c=c.crop(c.getbbox());print(c.size)
    b=fr('rawi_mTvTcqWUGlY.mp4',2178,(.05,0,.7,.8));B=vig(tint(pop(cv2.GaussianBlur(b,(0,0),2),.9,1.0,-30),(10,10,130),.30),.6)
    two(22,fill(B,1280,720),c,-30,36,690,'زوجتان…','وحادثان',930,mw=620);cov(22,fill(B,1080,1920,1,.4),c,40,890,1000,'زوجتان…','وحادثان')
    # 28
    f=pop(fr('rawi_Q0zT9ARfsT4.mp4',2135.5,(.03,.05,.94,.9)),1.35,1.2,4,up=1.5);c=cut(f);c=c.crop(c.getbbox());print(c.size)
    b=fr('rawi_Q0zT9ARfsT4.mp4',1440.5,(.03,.05,.94,.9));B=vig(tint(pop(b,.9,1.15,-15),(0,120,60),.38),.5)
    two(28,fill(B,1280,720),c,-50,-14,760,'لماذا','رفعَه؟',980,mw=520);cov(28,fill(B,1080,1920,1,.4),c,20,880,1040,'لماذا','رفعَه؟')
    show([22,28],'/tmp/th.jpg')
