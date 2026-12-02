import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle
for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc']: fm.fontManager.addfont(f)
plt.rcParams['font.family']='Noto Sans CJK JP'
C={'12':'#d62728','5':'#ff7f0e','7':'#9467bd','G':'#222222','S':'#1f77b4','D':'#2ca02c','E':'#c9a400','M':'#8c564b','U':'#e377c2','N':'#2563A8'}
W,H=297,210
def page(title,sub=None,num=None):
    f=plt.figure(figsize=(11.69,8.27));ax=f.add_axes([0,0,1,1]);ax.set_xlim(0,W);ax.set_ylim(0,H);ax.axis('off')
    ax.add_patch(Rectangle((0,H-16),W,16,fc='#2563A8',ec='none'))
    ax.text(8,H-8,title,fontsize=15,weight='bold',color='white',va='center')
    if num: ax.text(W-8,H-8,num,fontsize=10,color='white',va='center',ha='right')
    if sub: ax.text(8,H-22,sub,fontsize=9,color='#333',va='center')
    return f,ax
def rbox(ax,x,y,w,h,fc='#f4f6fa',ec='#2563A8',lw=1.5,r=1.5):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={r}',fc=fc,ec=ec,lw=lw))
def t(ax,x,y,s,fs=9,**k):
    k.setdefault('va','top');ax.text(x,y,s,fontsize=fs,**k)
def para(ax,x,y,lines,fs=9,lh=None,c='#111',bul=''):
    lh=lh or fs*0.55
    for l in lines:
        if l.startswith('!'): ax.text(x,y,l[1:],fontsize=fs,color='#b00020',va='top',weight='bold')
        elif l.startswith('#'): ax.text(x,y,l[1:],fontsize=fs+1.5,color='#2563A8',va='top',weight='bold');y-=1
        else: ax.text(x,y,bul+l,fontsize=fs,color=c,va='top')
        y-=lh
    return y
def wire(ax,pts,c,lw=2.2,ls='-',lab=None,lp=0,fs=7.5,off=1.2):
    xs,ys=zip(*pts);ax.plot(xs,ys,color=c,lw=lw,ls=ls,solid_capstyle='round',zorder=3)
    if lab:
        (x1,y1),(x2,y2)=pts[lp],pts[lp+1]
        ax.text((x1+x2)/2,(y1+y2)/2+off,lab,ha='center',va='bottom',fontsize=fs,color=c,weight='bold',zorder=4,bbox=dict(fc='white',ec='none',pad=0.3,alpha=0.85))
def dot(ax,x,y,c='#333',s=3.5): ax.plot(x,y,'o',ms=s,color=c,zorder=5)
def warn(ax,x,y,s,fs=8.5,c='#b00020',fc='#fff3f3'):
    ax.text(x,y,s,fontsize=fs,color=c,va='top',bbox=dict(fc=fc,ec=c,pad=3,boxstyle='round,pad=0.4'),zorder=6)
def ok(ax,x,y,s,fs=8.5): warn(ax,x,y,s,fs,c='#1b6e1b',fc='#effaef')
def legend(ax,y=8,x=8):
    items=[('12','+12 V 전원'),('5','+5V_B (강압 ①)'),('7','+7.4 V (강압 ②)'),('G','GND (접지)'),('S','신호선'),('U','UNO 5V')]
    for k,s in items:
        ax.plot([x,x+7],[y,y],color=C[k],lw=3);ax.text(x+8.5,y,s,va='center',fontsize=8);x+=40
# ---------- parts drawings
def uno(ax,x,y,label='UNO',w=70,h=48,shield=False):
    """returns dict pin->(x,y). top header: D13..D0 left->right reversed like real board; bottom: power + analog"""
    rbox(ax,x,y,w,h,fc='#2b7bb9' if not shield else '#3a6f3a',ec='#123',lw=1.5)
    ax.add_patch(Rectangle((x-6,y+h-16),10,9,fc='#bbb',ec='#555'));ax.text(x-1,y+h-11.5,'USB',fontsize=6,ha='center',va='center')
    ax.add_patch(Rectangle((x-5,y+5),8,8,fc='#222',ec='#555'));ax.text(x-1,y+4,'DC잭\n(안 씀)',fontsize=5.5,ha='center',va='top')
    ax.text(x+w/2,y+h/2,label,fontsize=11,color='white',ha='center',va='center',weight='bold')
    P={}
    top=['AREF','GND','D13','D12','D11','D10','D9','D8','D7','D6','D5','D4','D3','D2','D1','D0']
    sp=(w-8)/len(top)
    for i,n in enumerate(top):
        px=x+5+i*sp+sp/2;py=y+h-3;ax.add_patch(Rectangle((px-1.2,py-1.2),2.4,2.4,fc='#111'))
        ax.text(px,py-2.5,n.replace('D',''),fontsize=5.2,color='white',ha='center',va='top',rotation=90)
        P[n]=(px,py)
    bot=['IOREF','RST','3V3','5V','GND','GND2','VIN','','A0','A1','A2','A3','A4','A5']
    sp=(w-8)/len(bot)
    for i,n in enumerate(bot):
        if not n: continue
        px=x+5+i*sp+sp/2;py=y+3;ax.add_patch(Rectangle((px-1.2,py-1.2),2.4,2.4,fc='#111'))
        ax.text(px,py+2.5,n.replace('GND2','GND'),fontsize=5.2,color='white',ha='center',va='bottom',rotation=90)
        P[n]=(px,py)
    return P
def bb_rails(ax,x,y,w,label=True):
    ax.add_patch(Rectangle((x,y),w,10,fc='#fffaf0',ec='#aaa'))
    ax.plot([x+2,x+w-2],[y+7.5,y+7.5],color=C['5'],lw=1);ax.plot([x+2,x+w-2],[y+2.5,y+2.5],color=C['G'],lw=1)
    for i in range(int((w-4)/3)):
        ax.plot(x+3+i*3,y+7.5,'s',ms=1.6,color='#666');ax.plot(x+3+i*3,y+2.5,'s',ms=1.6,color='#666')
    if label:
        ax.text(x+1,y+7.5,'+',color=C['5'],fontsize=9,weight='bold',va='center',ha='right');ax.text(x+1,y+2.5,'−',fontsize=9,weight='bold',va='center',ha='right')
    return {'+':y+7.5,'-':y+2.5}
