# 2단계: 사진마다 흰 바닥 원판(원)을 찾음. 잘못 찾은 원은 앞뒤 6장 중앙값으로 바꿈 → circles.json
import cv2, numpy as np, glob, os, json
fs=sorted(glob.glob('crop/img_*.jpg'))
s=512
C={}
for f in fs:
    n=int(f[-7:-4]); sm=cv2.resize(cv2.imread(f),(s,s)); gs=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY)
    gb=cv2.medianBlur(gs,9)
    cs=cv2.HoughCircles(gb,cv2.HOUGH_GRADIENT,dp=1.5,minDist=200,param1=60,param2=30,minRadius=110,maxRadius=200)
    best=None;bv=-1
    if cs is not None:
        for (x,y,r) in cs[0][:8]:
            m=np.zeros_like(gs);cv2.circle(m,(int(x),int(y)),int(r*0.9),1,-1)
            v=np.percentile(gs[m>0],75)
            if v>bv: bv=v;best=(float(x),float(y),float(r))
    C[n]=best
ns=sorted(C)
good={n:c for n,c in C.items() if c}
# robust: compare to median of window
fixed={}
for n in ns:
    win=[good[m] for m in ns if abs(m-n)<=6 and m in good]
    med=np.median(np.array(win),0)
    c=C[n]
    if c is None or np.hypot(c[0]-med[0],c[1]-med[1])>25 or abs(c[2]-med[2])>18: fixed[n]=tuple(med);print('fix',n,c and [round(v) for v in c],[round(v) for v in med])
    else: fixed[n]=c
json.dump({str(k):v for k,v in fixed.items()},open('circles.json','w'))
