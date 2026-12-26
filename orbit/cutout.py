import sys,os,glob,json; os.environ['OMP_NUM_THREADS']='1'
import cv2,numpy as np; from PIL import Image; from rembg import remove,new_session
d,part=sys.argv[1],int(sys.argv[2]); ss=new_session('isnet-general-use')
for k,f in enumerate(sorted(glob.glob(d+'/hi/*.jpg'))):
    if k%4!=part: continue
    n=os.path.basename(f)[:-4]; im=Image.open(f).convert('RGB'); im.thumbnail((2000,2000))
    o=remove(im,session=ss); o.save(f'{d}/cut/{n}.png',compress_level=1)
    g=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2GRAY); s=600/max(g.shape); q=cv2.medianBlur(cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),5)
    c=cv2.HoughCircles(q,cv2.HOUGH_GRADIENT_ALT,1.5,60,param1=200,param2=.6,minRadius=50,maxRadius=300)
    c=[] if c is None else [[round(float(v)/s,1) for v in x[:3]] for x in c[0][:4]]
    a=np.array(o)[...,3]; ct,_=cv2.findContours((a>128).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); m=max(ct,key=cv2.contourArea) if ct else None
    box=[int(v) for v in cv2.boundingRect(m)] if m is not None else None
    json.dump(dict(size=im.size,hough=c,box=box),open(f'{d}/cut/{n}.json','w'))
