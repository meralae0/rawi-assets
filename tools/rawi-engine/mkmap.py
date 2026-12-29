import cv2,glob,os,sys
f=max(glob.glob('/tmp/claude-tool-results/*/mcp-remote-browser-blob-*.jpg'),key=os.path.getmtime);im=cv2.imread(f);assert im.shape[1]>1400,im.shape
im=cv2.resize(im,(3840,1984),interpolation=cv2.INTER_CUBIC);cv2.imwrite(sys.argv[1],cv2.copyMakeBorder(im,88,88,0,0,cv2.BORDER_REFLECT));print(f[-30:],im.shape)
