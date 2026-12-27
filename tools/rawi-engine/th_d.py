exec(open('/home/claude/ep/th_b.py').read().split("if __name__")[0])
import os,sys
os.chdir('/home/claude/ep')
for n in(23,26,27):os.makedirs(f'{n}/out',exist_ok=True)
def go(n,src,t,crop,bsrc,bt,bcrop,col,w1,w2,x,y,h,cx,mw,x2,y2,h2,up=1.6,blur=10):
    f=pop(fr(src,t,crop),1.15,1.08,2,up=up);c=cut(f);c=c.crop(c.getbbox());print(n,c.size)
    b=fr(bsrc,bt,bcrop);B=vig(tint(cv2.GaussianBlur(pop(b,1.1,1.05,-10),(0,0),blur),col,.28),.5)
    two(n,fill(B,1280,720),c,x,y,h,w1,w2,cx,mw=mw);cov(n,fill(B,1080,1920,1,.4),c,x2,y2,h2,w1,w2)
go(23,'rawi_nQuO3Fikny0.mp4',69.5,(.0,0,.75,.82),'rawi_0l2n7xEQo9g.mp4',30,(0,.12,1,1),(110,20,10),'أينَ','كانت؟',-40,14,745,985,520,-40,885,1090)
go(26,'rawi_JOjjMLh4kJ4.mp4',100,(.48,.01,.86,.71),'rawi_UFGbmGQTPJg.mp4',200,(0,0,.4,.7),(20,40,110),'لمَن','الصوت؟',-150,14,890,1000,480,-120,820,1320)
go(27,'rawi_X9VPPuIDhjw.mp4',50.5,(.15,0,.73,1),'/home/claude/ep/px/p2876665.mp4',3,(0,0,1,1),(20,40,110),'ماذا','يُخفي؟',30,8,470,930,600,110,800,860)
show([23,26,27],'/tmp/th.jpg')
