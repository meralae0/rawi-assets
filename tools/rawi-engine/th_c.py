exec(open('/home/claude/ep/th_b.py').read().split("if __name__")[0])
import os
for n in(24,25):os.makedirs(f'/home/claude/ep/{n}/out',exist_ok=True)
os.chdir('/home/claude/ep')
f=pop(fr('rawi_zNkIvrmUiC0.mp4',122.3,(.15,0,.75,1)),1.15,1.08,2,up=2.6);c=cut(f);c=c.crop((int(c.width*.12),0,int(c.width*.80),int(c.height*.72)));c=c.crop(c.getbbox());print(c.size)
b=fr('rawi_FDHTK7d1mpo.mp4',546.5,(.05,0,.85,.85));B=vig(tint(pop(b,1.1,1.05,-10),(110,20,10),.30),.5)
two(24,fill(B,1280,720),c,-10,-14,720,'كانت','بينَهم!',1000,mw=500);cov(24,fill(B,1080,1920,1,.4),c,20,880,1040,'كانت','بينَهم!')
f=pop(fr('rawi_Zl6ZU9nBd0Y.mp4',342.5,(.1,0,.8,1)),1.15,1.1,2,up=1.4);c=cut(f);c=c.crop(c.getbbox());print(c.size)
b=fr('rawi_Zl6ZU9nBd0Y.mp4',1539.5,(0,.05,.6,.7));B=vig(tint(cv2.GaussianBlur(pop(b,1.1,1.05,-10),(0,0),14),(60,110,10),.25),.5)
two(25,fill(B,1280,720),c,-150,20,890,'ماذا في','الكأس؟',975,mw=560);cov(25,fill(B,1080,1920,1,.4),c,-60,960,1200,'ماذا في','الكأس؟')
for i in(24,):
    pass
show([24,25],'/tmp/th.jpg')
