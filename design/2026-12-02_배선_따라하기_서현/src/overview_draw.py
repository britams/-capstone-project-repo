import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib import font_manager as fm
fp='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fm.fontManager.addfont(fp)
fb='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
fm.fontManager.addfont(fb)
plt.rcParams['font.family']='Noto Sans CJK JP'
C={'12':'#d62728','5':'#ff7f0e','7':'#9467bd','G':'#222222','S':'#1f77b4','D':'#2ca02c','E':'#bcbd22','M':'#8c564b','U':'#e377c2'}
def page(title,sub):
    f,ax=plt.subplots(figsize=(16.54,11.69));ax.set_xlim(0,420);ax.set_ylim(0,297);ax.axis('off');f.subplots_adjust(0.02,0.02,0.98,0.98)
    ax.text(10,286,title,fontsize=20,weight='bold')
    ax.text(10,278,sub,fontsize=10.5,color='#444')
    return f,ax
def box(ax,x,y,w,h,t,sub=None,fc='#f4f6fa',ec='#2563A8',fs=11):
    ax.add_patch(plt.Rectangle((x,y),w,h,fc=fc,ec=ec,lw=1.8))
    ax.text(x+w/2,y+h-5,t,ha='center',va='top',fontsize=fs,weight='bold')
    if sub: ax.text(x+w/2,y+h-11.5,sub,ha='center',va='top',fontsize=8.5,color='#555')
def pin(ax,x,y,t,side='r',fs=9):
    ax.plot(x,y,'o',ms=5,color='#333')
    ax.text(x+(-2 if side=='r' else 2),y,t,ha='right' if side=='r' else 'left',va='center',fontsize=fs)
def wire(ax,pts,c,lab=None,lw=2.4,lp=None,ls='-',fs=8.5):
    xs,ys=zip(*pts);ax.plot(xs,ys,color=c,lw=lw,ls=ls,solid_capstyle='round')
    if lab:
        i=lp if lp is not None else len(pts)//2-1
        (x1,y1),(x2,y2)=pts[i],pts[i+1]
        ax.text((x1+x2)/2,(y1+y2)/2+1.6,lab,ha='center',va='bottom',fontsize=fs,color=c,weight='bold',bbox=dict(fc='white',ec='none',pad=0.5))
def note(ax,x,y,t,c='#b00020',fs=9.5,w=None):
    ax.text(x,y,t,fontsize=fs,color=c,va='top',bbox=dict(fc='#fff5f5',ec=c,pad=4))
def legend(ax):
    items=[('12','+12 V'),('5','+5V_B (강압 ① 5.0 V)'),('7','+7.4 V (강압 ②)'),('G','GND'),('S','신호'),('U','UNO 5V (쉴드 V)')]
    x=12
    for k,t in items:
        ax.plot([x,x+8],[270,270],color=C[k],lw=3);ax.text(x+10,270,t,va='center',fontsize=9);x+=30 if len(t)<8 else 48
pdf=PdfPages('/tmp/wd/out.pdf')

# ---------- page 0: 순서·규칙
f,ax=page('말벌트랩 배선도 (12/2 조립용) — 0. 먼저 읽기','근거: design/2026-11-17_회로_배선표_서현.md · 인터페이스 정의서 11/30 이력 · 승준 조립설명서 12/2 판 (B2·D16·F1·F2) · 오늘 상태: 센서 쉴드 1장(실습실, 전원 단자 없음) · ARD200928 보드 있음')
txt=[
('오늘 구성 (11/17 설계와 다른 점)',[
 '센서 쉴드는 1장뿐 → UNO ②(문·게이트·MOSFET)에만 꽂음. UNO ①은 쉴드 없이 핀에 점퍼선(듀폰)으로 바로 꽂음',
 '빌린 쉴드는 전원 나사 단자가 없음 → 쉴드의 V 핀 = UNO 5V. 그래서 서보·원점 스위치의 빨강(V)·갈색(G)은 쉴드가 아니라 브레드보드 + · − 줄(= +5V_B)에 꽂음',
 'XY 드라이버는 ARD200928 보드 + DRV8825 2개 (11/30 브레드보드 직접 배선은 안 씀). 핀 D6~D11은 그대로',
 '레일 감지(UNO ② D2): 쉴드 V가 아니라 브레드보드 + 줄에서 10 kΩ → D2 S. 쉴드 V(UNO 5V)에 꽂으면 비상 정지를 눌러도 HIGH로 남아 감지가 안 됨']),
('전원 넣기 전 (순서대로)',[
 '① 강압기 XL4015 두 개를 부하 없이 먼저 켜서 멀티미터로 맞춤: ① = 5.0 V, ② = 7.4 V. 맞춘 뒤 끄고 연결',
 '② 12 V 와고 ↔ GND 와고 사이 통전(삐 소리) 없음 확인 — 있으면 합선',
 '③ 브레드보드 + 줄 ↔ 쉴드 V 핀 통전 없음 확인 (UNO 5V와 +5V_B는 절대 잇지 않음)',
 '④ 100 µF 콘덴서 방향: 흰 띠(−) 쪽이 GND. VMOT 옆에 꽂음',
 '⑤ ARD200928 마이크로스텝 점퍼: M1만 꽂음 (1/4 스텝, 펌웨어 100 걸음/mm). EN 선은 반드시 D8(X)·D11(Y)에 — 비우면 코일이 늘 켜져 뜨거워짐',
 '⑥ DRV8825 Vref = 모터 라벨 정격 전류 ÷ 2 (모터 연결 전, 12 V 켠 상태에서 드라이버 나사와 GND 사이를 재며 돌림)',
 '⑦ 펌프 다이오드 1N5819: 띠(캐소드) 쪽 = +12 V(OUT+), 반대쪽 = OUT−']),
('켜는 순서',[
 'Pi USB로 UNO 두 개 먼저 연결 (UNO 전원은 Pi USB) → 12 V 어댑터 켬 → 비상 정지 풀림 확인 → 시리얼로 PING',
 '서보는 한 번에 하나씩 움직임 (펌웨어 규칙). 처음엔 모터 하나씩 시험']),
('확인 안 된 것 [받고 확인]',[
 'ARD200928 헤더 이름 순서(STEP·DIR·EN·GND) — 보드 실크 글씨를 보고 꽂음',
 'MOSFET SZH-AT021의 TRIG·GND 핀 위치, OUT+ = V+인지',
 '원점 스위치 VLT-SM006: 누르면 S가 LOW인지 (HIGH면 펌웨어에서 뒤집음)',
 '쉴드를 UNO ②에 쓰는 것은 승준 설명서의 AI 판단 안 — 서현 확인 후 꽂기 (이 그림은 그 안대로 그림)']),
]
y=262
for h,ls in txt:
    ax.text(12,y,h,fontsize=13.5,weight='bold',color='#2563A8',va='top');y-=11
    for l in ls:
        ax.text(16,y,'• '+l,fontsize=10.5,va='top');y-=9.5
    y-=6
pdf.savefig(f);plt.close(f)

# ---------- page 1: 전원
f,ax=page('1. 전원 배선','12 V 하나 → 퓨즈 → 비상 정지 → 와고에서 나눔. 강압 ①(5.0 V) = 서보·스위치용 +5V_B, 강압 ②(7.4 V) = mightyZAP 전용. GND는 모두 하나로');legend(ax)
box(ax,10,200,40,30,'12 V 5 A 어댑터','벽 콘센트')
box(ax,62,200,40,30,'잭 변환','SZH-LC002')
pin(ax,102,220,'+','l');pin(ax,102,208,'−','l')
wire(ax,[(50,215),(62,215)],C['12'])
box(ax,120,212,34,22,'퓨즈 5 A','FHAM1')
box(ax,170,208,40,30,'비상 정지','NC 접점 (누르면 끊김)',fc='#fff0f0',ec='#d62728')
wire(ax,[(104,220),(120,222)],C['12'],'P01 빨강 100')
wire(ax,[(154,222),(170,222)],C['12'],'P02 490')
box(ax,232,200,44,40,'와고 12 V','221-415 5구 (꽉 참)',fc='#fff3f3',ec='#d62728')
wire(ax,[(210,222),(232,222)],C['12'],'P03 400')
box(ax,232,120,44,58,'와고 GND','221-415 5구 × 2',fc='#f2f2f2',ec='#222')
wire(ax,[(104,208),(112,208),(112,150),(232,150)],C['G'],'P04 검정 180',lp=2)
# loads
loads=[('DRV 보드 ARD200928','VMOT · GND (+100 µF)',250),('MOSFET 4채널','SZH-AT021  V+ · GND',212),('강압 XL4015 ①','IN+ · IN−  → 5.0 V',174),('강압 XL4015 ②','IN+ · IN−  → 7.4 V',136)]
for i,(t,s,yy) in enumerate(loads):
    box(ax,318,yy-12,62,26,t,sub=s)
    wire(ax,[(276,236-i*9),(296,236-i*9),(296,yy+5),(318,yy+5)],C['12'],None)
    wire(ax,[(276,170-i*9),(304,170-i*9),(304,yy-5),(318,yy-5)],C['G'],None)
ax.text(290,250,'P05~P08\n빨강·검정 한 쌍씩',fontsize=8.5,color='#d62728',ha='center')
ax.text(383,252,'← 100 µF: 흰 띠(−)가 GND',fontsize=8.5,color='#b00020')
# XL outputs
box(ax,318,60,62,30,'와고 5 V = +5V_B','221-415',fc='#fff6ea',ec='#ff7f0e')
wire(ax,[(380,172),(398,172),(398,80),(380,80)],C['5'],'P09 OUT+',lp=1)
wire(ax,[(380,166),(392,166),(392,108),(290,108),(290,140),(276,140)],C['G'],'OUT− → GND',lp=3)
box(ax,200,20,90,40,'브레드보드 + · − 줄','+ = +5V_B,  − = GND  (서보·원점 스위치·레일 감지 전원)',fc='#fff6ea',ec='#ff7f0e',fs=10)
wire(ax,[(318,70),(300,70),(300,50),(290,50)],C['5'],'P10 +',lp=1)
wire(ax,[(232,125),(222,125),(222,60)],C['G'],'P10 −',lp=0)
box(ax,318,10,62,30,'mightyZAP 전원','IR-EW06 빨강·검정',fc='#f5efff',ec='#9467bd')
wire(ax,[(380,134),(410,134),(410,30),(380,30)],C['7'],'P12 7.4 V',lp=1)
wire(ax,[(380,128),(404,128),(404,20),(380,20)],C['G'],None)
box(ax,20,60,120,50,'UNO ① · UNO ②','전원은 Pi USB (USB A–B 1 m 두 개)',fc='#eef7ee',ec='#2ca02c')
wire(ax,[(140,95),(170,95),(170,140),(232,140)],C['G'],'UNO ①② GND → 와고 GND (P11)',lp=1)
note(ax,22,52,'UNO의 5V 핀은 어디에도 잇지 않음\n(+5V_B·와고 5 V와 연결 금지)')
note(ax,20,185,'처음에: 강압기 둘을 부하 없이 켜서\n① 5.0 V · ② 7.4 V로 맞춘 뒤 연결',c='#2563A8')
pdf.savefig(f);plt.close(f)

# ---------- page 2: UNO 1
f,ax=page('2. UNO ① trap_motion — 쉴드 없음, 핀에 점퍼선으로 바로','바닥 mightyZAP · XY 스테핑(ARD200928 + DRV8825 × 2) · 펜 서보 · 원점 스위치 X·Y. 서보·스위치의 빨강/갈색은 브레드보드 + · − 줄');legend(ax)
box(ax,20,40,70,220,'UNO ①','trap_motion v0.4',fc='#eef7ee',ec='#2ca02c',fs=13)
P={'D2':240,'D6':215,'D7':205,'D8':195,'D9':180,'D10':170,'D11':160,'GND':145,'A0':120,'A4':95,'A5':80,'USB':55}
for k,v in P.items(): pin(ax,90,v,k,'r')
# mightyZAP
box(ax,300,228,95,26,'바닥 mightyZAP D7-6PT-3','IR-EW06 흰 = 신호 (전원은 1쪽 P12)',fc='#f5efff',ec='#9467bd')
wire(ax,[(90,240),(300,240)],C['S'],'S01  D2 → 흰선 (PWM)')
# ARD
box(ax,170,140,90,85,'ARD200928 + DRV8825 ×2','점퍼 M1만 (1/4 스텝)\nVMOT·GND = 1쪽 P05 + 100 µF',fc='#fbfbe9',ec='#bcbd22')
lab=[('D6','X STEP',215,C['S']),('D7','X DIR',205,C['D']),('D8','X EN',195,C['E']),('D9','Y STEP',180,C['S']),('D10','Y DIR',170,C['D']),('D11','Y EN',160,C['E'])]
for p,t,yy,c in lab:
    wire(ax,[(90,yy),(170,yy)],c,None,lw=2)
    ax.text(166,yy+1.2,t,ha='right',va='bottom',fontsize=8,color=c,weight='bold')
wire(ax,[(90,145),(170,145)],C['G'],'GND (신호 기준)',lw=2)
ax.text(130,228,'S02: 파랑 STEP · 초록 DIR · 노랑 EN',fontsize=9,ha='center',color='#333')
box(ax,300,180,95,30,'X 모터 215','NEMA17 23 mm, 4선',fc='#f7f0ea',ec='#8c564b')
box(ax,300,140,95,30,'Y 모터 209','NEMA17 23 mm, 4선 (움직임 → 휨 고리)',fc='#f7f0ea',ec='#8c564b')
wire(ax,[(260,200),(300,195)],C['M'],'M01  X A1 A2 B1 B2',lw=3)
wire(ax,[(260,160),(300,155)],C['M'],'M02  Y A1 A2 B1 B2',lw=3)
note(ax,175,132,'EN 비우지 말 것 · Vref = 정격 ÷ 2 먼저',fs=8.5)
# breadboard rail
ax.add_patch(plt.Rectangle((160,22),240,14,fc='#fff6ea',ec='#ff7f0e',lw=1.5))
ax.text(280,33,'브레드보드  + 줄 (+5V_B)',ha='center',fontsize=9,color='#ff7f0e',weight='bold')
ax.text(280,25,'브레드보드  − 줄 (GND)',ha='center',fontsize=9,color='#222',weight='bold')
# pen servo
box(ax,300,105,95,26,'펜 서보 SG90 205','주황 S · 빨강 V · 갈색 G (움직임 → 휨 고리)')
wire(ax,[(90,120),(300,120)],C['S'],'V01  A0 → 주황(신호)만')
wire(ax,[(330,105),(330,36)],C['5'],None);ax.text(332,70,'빨강 → +',fontsize=8,color=C['5'])
wire(ax,[(345,105),(345,29)],C['G'],None);ax.text(347,62,'갈색 → −',fontsize=8)
# limit switches
box(ax,170,70,55,24,'원점 X (VLT-SM006)','S · V · G')
box(ax,235,70,55,24,'원점 Y (VLT-SM006)','S · V · G (움직임)')
wire(ax,[(90,95),(150,95),(150,82),(170,82)],C['S'],'S03 A4 → S',lp=0)
wire(ax,[(90,80),(140,80),(140,62),(262,62),(262,70)],C['S'],'S04 A5 → S',lp=1)
for xx in (190,255): wire(ax,[(xx,70),(xx,36)],C['5'],None,lw=1.8)
for xx in (205,270): wire(ax,[(xx,70),(xx,29)],C['G'],None,lw=1.8)
ax.text(192,45,'V→+',fontsize=7.5,color=C['5']);ax.text(207,40,'G→−',fontsize=7.5)
wire(ax,[(90,145),(110,145),(110,29),(160,29)],C['G'],'UNO GND → − 줄',lp=1,lw=2)
box(ax,20,8,70,22,'Pi 5 USB','USB A–B (UNO 전원 + 시리얼)',fc='#fdeef7',ec='#e377c2')
wire(ax,[(90,55),(100,55),(100,30),(90,30)],C['U'],None,lw=2)
note(ax,300,92,'서보·스위치 빨강을 UNO 5V에 꽂지 말 것\n→ 브레드보드 + 줄(+5V_B)',fs=8.5)
pdf.savefig(f);plt.close(f)

# ---------- page 3: UNO 2
f,ax=page('3. UNO ② trap_doors — 센서 쉴드 V5 (실습실 1장) 꽂음','문 서보 3 · 빛 게이트 3쌍 · MOSFET(LED·게이트 송신·펌프) · 레일 감지. 쉴드 V 핀 = UNO 5V → 빛 게이트만 쉴드 V를 씀, 서보 전원은 브레드보드');legend(ax)
box(ax,20,30,80,235,'UNO ② + 센서 쉴드','trap_doors v0.3\n(쉴드 3핀 = G · V · S)',fc='#eef7ee',ec='#2ca02c',fs=13)
P={'D2 S':245,'D3 S':228,'D4 S':218,'D6 S':208,'G':196,'D9 S':178,'D10 S':166,'D11 S':154,'A0 S·V·G':132,'A1 V':120,'A3 S·V·G':106,'A2 V':94,'A4 S·V·G':80,'A5 V':68,'GND':50}
for k,v in P.items(): pin(ax,100,v,k,'r')
# rail detect
ax.add_patch(plt.Rectangle((150,240),22,8,fc='#fff',ec='#333'));ax.text(161,244,'10 kΩ',ha='center',va='center',fontsize=8)
wire(ax,[(100,245),(150,245)],C['S'],None,lw=2);wire(ax,[(172,245),(395,245),(395,30)],C['5'],'레일 감지: 브레드보드 + → 10 kΩ → D2 S',lp=0)
# mosfet
box(ax,200,190,90,45,'MOSFET 4채널 SZH-AT021','Q1 LED · Q4 게이트 송신 · Q3 펌프 (Q2 비움)\nV+ · GND = 1쪽 P06',fc='#fff3f3',ec='#d62728',fs=10)
for (yy,t,c) in [(228,'Q1 TRIG',C['S']),(218,'Q4 TRIG','#7b3fb0'),(208,'Q3 TRIG',C['5'])]:
    wire(ax,[(100,yy),(200,yy)],c,None,lw=2);ax.text(196,yy+1,t,ha='right',va='bottom',fontsize=8,color=c,weight='bold')
wire(ax,[(100,196),(200,196)],C['G'],'쉴드 G → 신호 GND (S05)',lw=2)
box(ax,315,215,75,22,'LED 3구 모듈 × 2','카메라 판 양옆')
wire(ax,[(290,228),(315,228)],C['12'],'L01 Q1 OUT+/−',fs=7.5)
box(ax,315,185,75,24,'펌프 Kamoer','+ / −  (1N5819: 띠 = OUT+)')
wire(ax,[(290,200),(315,200)],C['12'],'L02 Q3 OUT+/−',fs=7.5)
# servos
for i,(p,t,yy) in enumerate([('D9','입구 문 서보 112',178),('D10','격리 문 서보 170',166),('D11','방생 문 서보 176',154)]):
    box(ax,215,yy-5,85,10,t,fs=8.5)
    wire(ax,[(100,yy),(215,yy)],C['S'],None,lw=2)
ax.text(160,181,'V02~V04 주황(신호)만 쉴드 S',fontsize=8,color=C['S'],ha='center')
for i,yy in enumerate((178,166,154)):
    wire(ax,[(300,yy+1),(330+i*6,yy+1),(330+i*6,36)],C['5'],None,lw=1.4)
    wire(ax,[(300,yy-2),(355+i*6,yy-2),(355+i*6,29)],C['G'],None,lw=1.4)
ax.text(332,140,'빨강 → +',fontsize=8,color=C['5']);ax.text(357,135,'갈색 → −',fontsize=8)
# gates
gy=[('G2 (통로 입구)',132,120),('G3b (통로 안)',106,94),('G5 (방생 문)',80,68)]
for i,(t,ry,ty) in enumerate(gy):
    box(ax,150,ry-9,70,14,'수신 '+t,fs=8.5,fc='#eef4fb')
    wire(ax,[(100,ry),(150,ry)],C['S'],'흰 S·빨강 V·검정 G',fs=7,lw=2.2)
    box(ax,240,ty-6,70,12,'송신 '+t.split(' ')[0],fs=8.5,fc='#eef4fb')
    wire(ax,[(100,ty),(240,ty)],C['U'],'송신 빨강 → V',fs=7,lw=1.8,lp=0)
    wire(ax,[(310,ty),(318+i*5,ty),(318+i*5,190)],C['G'],None,lw=1.3,ls='--')
ax.text(320,120,'송신 검정 3개\n→ Q4 OUT−\n(G04~G06, 점선)',fontsize=8)
ax.add_patch(plt.Rectangle((150,22),250,14,fc='#fff6ea',ec='#ff7f0e',lw=1.5))
ax.text(275,33,'브레드보드  + 줄 (+5V_B)',ha='center',fontsize=9,color='#ff7f0e',weight='bold')
ax.text(275,25,'브레드보드  − 줄 (GND)',ha='center',fontsize=9,weight='bold')
wire(ax,[(100,50),(125,50),(125,29),(150,29)],C['G'],'UNO GND → − 줄',lp=1,lw=2)
note(ax,22,24,'서보 3핀을 쉴드에 통째로 꽂지 말 것 (쉴드 V = UNO 5V → 리셋 위험)\n쉴드 V 핀 ↔ 브레드보드 + 줄은 절대 잇지 않음',fs=8.5)
pdf.savefig(f);plt.close(f)
pdf.close()
