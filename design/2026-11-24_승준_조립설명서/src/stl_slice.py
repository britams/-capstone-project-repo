import numpy as np, struct, json, sys, glob, os
def load(p):
    b=open(p,'rb').read()
    if b[:5]==b'solid' and b'facet' in b[:300]:
        v=[list(map(float,l.split()[1:4])) for l in b.decode().splitlines() if l.strip().startswith('vertex')]
        return np.array(v).reshape(-1,3,3)
    n=struct.unpack('<I',b[80:84])[0]
    a=np.frombuffer(b[84:84+n*50],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return a['v'].reshape(-1,3,3).astype(float)
def section(T,z):
    segs=[]
    for t in T:
        d=t[:,2]-z; pts=[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3]; da,db=d[i],d[(i+1)%3]
            if (da<0)!=(db<0):
                s=da/(da-db); pts.append(a[:2]+s*(b[:2]-a[:2]))
        if len(pts)==2: segs.append(pts)
    # chain
    key=lambda p:(round(p[0],4),round(p[1],4))
    adj={}
    for i,(p,q) in enumerate(segs):
        adj.setdefault(key(p),[]).append((i,1)); adj.setdefault(key(q),[]).append((i,0))
    used=set(); loops=[]
    for i in range(len(segs)):
        if i in used: continue
        used.add(i); loop=[segs[i][0],segs[i][1]]
        while True:
            k=key(loop[-1]); nxt=None
            for j,e in adj.get(k,[]):
                if j not in used: nxt=(j,e); break
            if nxt is None: break
            j,e=nxt; used.add(j); loop.append(segs[j][e])
        loops.append(np.array(loop))
    return loops
def area(L):
    x,y=L[:,0],L[:,1]; return 0.5*abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))
out={}
for p in sorted(glob.glob(sys.argv[1]+'/*.stl')):
    T=load(p); zmin,zmax=T[:,:,2].min(),T[:,:,2].max(); h=zmax-zmin
    res={}
    for tag,f in [('mid',0.5),('lo',0.08),('hi',0.92)]:
        L=section(T,zmin+f*h); L=sorted(L,key=area,reverse=True)
        res[tag]=L
    outer=res['mid'][0]
    holes=[]
    for L in res['mid'][1:]:
        c=L.mean(0); r=np.sqrt(((L-c)**2).sum(1)); 
        circ = r.std()<0.15
        def dia(tag):
            best=None
            for M in res[tag][1:]:
                cc=M.mean(0)
                if np.hypot(*(cc-c))<1.0: best=2*np.sqrt(((M-cc)**2).sum(1)).mean()
            return best
        holes.append(dict(c=[round(float(c[0]),3),round(float(c[1]),3)], d_mid=round(float(2*r.mean()),2), circ=bool(circ),
                          d_lo=dia('lo'), d_hi=dia('hi'), pts=None if circ else [[round(float(a),3),round(float(b),3)] for a,b in L]))
    name=os.path.basename(p).split('_')[0]
    out[name]=dict(file=os.path.basename(p), h=round(float(h),2),
                   bbox=[round(float(v),2) for v in [outer[:,0].min(),outer[:,1].min(),outer[:,0].max(),outer[:,1].max()]],
                   outer=[[round(float(a),3),round(float(b),3)] for a,b in outer], holes=holes)
    print(name, out[name]['bbox'], 'h',out[name]['h'], 'outer pts',len(outer))
    for hh in holes: print('   ', hh['c'], 'mid',hh['d_mid'], 'lo',hh['d_lo'] and round(hh['d_lo'],2), 'hi',hh['d_hi'] and round(hh['d_hi'],2), '' if hh['circ'] else 'NONCIRC')
json.dump(out,open(sys.argv[2],'w'))
