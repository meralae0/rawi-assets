import sys,cv2,subprocess,glob
o,st=sys.argv[1:3];subprocess.run(['python3','/home/claude/ep/core/sheet.py',o,st]+sys.argv[3:],stdout=subprocess.DEVNULL)
for f in sorted(glob.glob(o.replace('.jpg','?.jpg'))):
    im=cv2.imread(f);s=2000/im.shape[1];cv2.imwrite('v_'+f,cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,80]);print('v_'+f)
