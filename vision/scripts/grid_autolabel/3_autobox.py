# 3단계: 원 안에서 어두운 덩어리(격자 칸 사이로 보이는 말벌) → 네모. 097~116 은 빈 격자 → boxes4.json, vis4/ 확인 그림
import cv2, numpy as np, glob, os, json
C={int(k):v for k,v in json.load(open('circles.json')).items()}
fs=sorted(glob.glob('crop/img_*.jpg')); s=512; out={}
os.makedirs('vis4',exist_ok=True)
for f in fs:
    n=int(f[-7:-4]); im=cv2.imread(f); sm=cv2.resize(im,(s,s)); gs=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY)
    x,y,r=C[n]
    disc=np.zeros_like(gs);cv2.circle(disc,(int(x),int(y)),int(r*0.93),1,-1)
    loc=cv2.dilate(cv2.GaussianBlur(gs,(5,5),0),np.ones((31,31),np.uint8))
    dark=((gs.astype(np.float32)<loc*0.6)&(disc>0)).astype(np.uint8)
    dark=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    dark=cv2.morphologyEx(dark,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
    num,lab,st,_=cv2.connectedComponentsWithStats(dark)
    comps=sorted([(st[i,4],i) for i in range(1,num)],reverse=True)
    box=None
    if comps and comps[0][0]>600:
        big=comps[0][0]; keep=[i for a,i in comps if a>0.2*big]
        ys,xs=np.where(np.isin(lab,keep))
        p=8
        box=[max(0,xs.min()-p)*2,max(0,ys.min()-p)*2,min(s-1,xs.max()+p)*2,min(s-1,ys.max()+p)*2]
    if n>=97: box=None
    out[n]=[int(t) for t in box] if box else None
    v=im.copy()
    cv2.circle(v,(int(x*2),int(y*2)),int(r*2),(255,0,0),3)
    if box: cv2.rectangle(v,(box[0],box[1]),(box[2],box[3]),(0,0,255),6)
    cv2.putText(v,f'{n:03d}',(20,70),cv2.FONT_HERSHEY_SIMPLEX,2.5,(0,0,255),6)
    cv2.imwrite(f'vis4/{n:03d}.jpg',cv2.resize(v,(320,320)))
json.dump(out,open('boxes4.json','w'))
fs=sorted(glob.glob('vis4/*.jpg'))
def sheet(sub,name):
    W=8;rows=(len(sub)+W-1)//W;T=320
    S=np.full((rows*T,W*T,3),255,np.uint8)
    for i,f in enumerate(sub): S[(i//W)*T:(i//W+1)*T,(i%W)*T:(i%W+1)*T]=cv2.imread(f)
    cv2.imwrite(name,S)
sheet(fs[:32],'x1.jpg');sheet(fs[32:64],'x2.jpg');sheet(fs[64:96],'x3.jpg')
print(sum(1 for k,v in out.items() if k<97 and v is None))
