import sys; sys.path.insert(0,'/tmp/wd2')
from lib import *
from matplotlib.backends.backend_pdf import PdfPages
pdf=PdfPages('/tmp/wd2/guide.pdf')
N=[0]
def save(f): pdf.savefig(f);plt.close(f)
def num(): N[0]+=1; return f'{N[0]}쪽'

# ===== 표지/보는 법
f,ax=page('말벌트랩 배선 따라하기 — 처음 하는 사람용 (12/2 조립)',None,num())
para(ax,12,180,[
'#이 문서는 이렇게 씀',
'1) 2~3쪽: 전기 기초와 연결 도구 사용법 (처음이면 꼭 읽기)',
'2) 4~5쪽: 부품마다 "무슨 일을 하는 보드인지" 카드',
'3) 6쪽: 전체 지도 — 누가 누구에게 명령하고 전기를 주는지',
'4) 7~15쪽: STEP 1~9 — 한 단계씩, 그림 그대로 꽂고 "끝나면 확인"을 꼭 하고 다음으로',
'5) 16~18쪽: 완성 배선 한눈에 보기 (선 번호 P01·S02 등은 11/17 배선표와 같음)',
'',
'#지켜야 할 3가지',
'!① 전선을 꽂거나 뺄 때는 항상 12 V 어댑터를 뽑고, Pi USB도 뺀 상태에서',
'!② 처음 켤 때는 비상 정지 버튼을 손 닿는 곳에 두고, 타는 냄새·뜨거움이 있으면 바로 누름',
'!③ UNO의 5V 핀과 강압기 5 V(+5V_B)는 절대 잇지 않음 — 두 전원이 싸우면 보드가 망가짐',
'',
'#오늘 부품 상태 (승준 12/2 기록)',
'• 센서 쉴드는 실습실 것 1장뿐 (전원 나사 단자 없음) → UNO ②에만 꽂음, UNO ①은 점퍼선으로 직접',
'• ARD200928 드라이버 보드 왔음 → DRV8825 두 개를 이 보드에 꽂아 씀',
'• 학교 3D 프린트 XY 판은 아직 → 배선은 부품을 책상 위에 펼쳐 놓고 먼저 해도 됨 (선 길이는 넉넉히)',
'',
'#[받고 확인] 표시',
'실물 보드의 글씨(실크)를 보고 맞춰야 하는 곳. 그림의 핀 순서와 다르면 실물 글씨가 맞음.',
],fs=10.5,lh=7.2)
legend(ax,y=14,x=12)
t(ax,12,24,'근거: design/2026-11-17_회로_배선표_서현.md · 인터페이스 정의서 (11/30 이력) · 승준 조립설명서 12/2 판 (B2·D16·F1·F2)',fs=7.5,color='#666')
save(f)

# ===== 기초 1
f,ax=page('기초 1 — 전기를 물로 생각하기','회로가 처음이면 이 쪽만 이해해도 실수의 대부분을 막을 수 있음',num())
rbox(ax,10,110,135,75,fc='#f7fbff')
para(ax,15,180,['#전압(V) = 물의 높이',
'• 12 V는 높은 물탱크, 5 V는 낮은 물탱크라고 생각',
'• 모터·LED·펌프처럼 힘쓰는 부품은 12 V',
'• 아두이노·서보·센서는 5 V (12 V를 주면 탐)',
'• 그래서 "강압기(XL4015)"로 12 V를 5 V, 7.4 V로 낮춤',
'',
'#GND(접지, −) = 물이 돌아가는 바닥',
'• 전기는 + 에서 나가서 부품을 지나 GND로 돌아와야 흐름',
'• 서로 대화하는 보드끼리는 GND를 반드시 이어야 함',
'!  → 이 트랩의 모든 GND는 와고 GND 하나로 모임'],fs=9.5,lh=6.6)
rbox(ax,152,110,135,75,fc='#f7fbff')
para(ax,157,180,['#전원선과 신호선은 다름',
'• 전원선(굵은 빨강·검정): 일할 힘(전기)을 줌',
'• 신호선(가는 파랑·초록 등): "지금 움직여" 같은 명령만 보냄',
'  — 신호선에는 전기가 아주 조금만 흐름',
'• 예: 서보 선 3가닥 = 빨강(+전원) · 갈색(GND) · 주황(신호)',
'',
'#왜 서보 전원을 아두이노에서 안 받나',
'• 아두이노 5V 핀은 Pi USB에서 오는 작은 전기',
'• 서보 여러 개가 한꺼번에 움직이면 전기가 모자라',
'  아두이노가 꺼졌다 켜짐(리셋) → 그래서 강압기 5 V(+5V_B)에서 받음'],fs=9.5,lh=6.6)
# water diagram
rbox(ax,10,18,277,85,fc='#ffffff',ec='#bbb')
t(ax,15,99,'이 트랩의 전기 흐름 (물탱크 그림)',fs=10.5,weight='bold',color='#2563A8')
def tank(x,y,h,c,lab):
    ax.add_patch(Rectangle((x,y),26,h,fc=c,alpha=0.25,ec=c,lw=1.5));ax.text(x+13,y+h+2,lab,ha='center',fontsize=8.5,weight='bold',color=c)
tank(25,30,50,C['12'],'12 V')
tank(95,30,22,C['5'],'5.0 V (+5V_B)');tank(135,30,31,C['7'],'7.4 V')
ax.annotate('',xy=(95,62),xytext=(52,72),arrowprops=dict(arrowstyle='->',color='#555',lw=1.5));ax.text(70,72,'강압 ①',fontsize=8)
ax.annotate('',xy=(135,64),xytext=(52,76),arrowprops=dict(arrowstyle='->',color='#555',lw=1.5));ax.text(98,77,'강압 ②',fontsize=8)
para(ax,175,92,['12 V → 스테핑 모터 드라이버, LED, 펌프 (MOSFET 거쳐)',
'5.0 V → 서보 4개 (SG90 1 · MG90S 3), 원점 스위치, 레일 감지',
'7.4 V → 바닥 mightyZAP 하나만',
'UNO 두 개 → Pi의 USB 전기 (따로)',
'',
'바닥(GND)은 전부 하나로 이어짐 ─────'],fs=9,lh=6.8)
ax.plot([20,170],[27,27],color=C['G'],lw=3);ax.text(95,23,'공통 GND (와고 GND)',ha='center',fontsize=8.5,weight='bold')
save(f)

# ===== 기초 2: 도구
f,ax=page('기초 2 — 연결 도구 쓰는 법','브레드보드 · 와고 · 나사 단자 · 듀폰선 · 멀티미터',num())
# breadboard
rbox(ax,8,100,140,88,fc='#fff')
t(ax,12,185,'브레드보드: 구멍끼리 안에서 이어진 판',fs=10.5,weight='bold',color='#2563A8')
bx,by=14,118
ax.add_patch(Rectangle((bx,by),120,52,fc='#fbf6ea',ec='#999'))
for r,(yy,c) in enumerate([(by+48,C['5']),(by+44,C['G'])]):
    ax.plot([bx+3,bx+117],[yy,yy],color=c,lw=4,alpha=0.35)
    for i in range(38): ax.plot(bx+4+i*3,yy,'s',ms=1.8,color='#555')
ax.text(bx-2,by+48,'+',color=C['5'],weight='bold',ha='right',va='center');ax.text(bx-2,by+44,'−',weight='bold',ha='right',va='center')
for col in range(38):
    for row in range(5): ax.plot(bx+4+col*3,by+36-row*3,'s',ms=1.6,color='#777')
ax.plot([bx+4+5*3]*2,[by+36,by+24],color=C['S'],lw=4,alpha=0.4)
ax.text(bx+20,by+21,'세로 5칸 한 줄이\n서로 이어짐',fontsize=7.5,color=C['S'],va='top')
ax.text(bx+60,by+40.5,'← 가로 긴 줄(+, −)은 끝까지 이어짐',fontsize=7.5,va='center')
para(ax,12,113,['• 이 트랩에서는 가장자리 + · − 긴 줄만 씀 (전원 나눠 주기용)',
'• + 줄 = 강압 ① 5.0 V (+5V_B), − 줄 = GND',
'!• 반대쪽 가장자리 줄과는 안 이어진 보드도 있음 → 한쪽만 씀'],fs=8.5,lh=5.8)
# wago
rbox(ax,154,100,135,88,fc='#fff')
t(ax,158,185,'와고(221-415): 레버로 선 여러 개를 하나로 묶음',fs=10.5,weight='bold',color='#2563A8')
for i in range(5):
    ax.add_patch(Rectangle((170+i*12,140),10,22,fc='#ddd',ec='#666'));ax.add_patch(Rectangle((170+i*12,162),10,8,fc='#f39c12',ec='#a66'))
ax.text(200,174,'주황 레버',fontsize=8,ha='center')
para(ax,158,135,['① 전선 끝 피복을 8~9 mm 벗김 (와이어 스트리퍼)',
'② 레버를 위로 올림 → 선을 끝까지 넣음 → 레버 내림',
'③ 살짝 당겨 봐서 안 빠지면 성공',
'• 한 와고 안의 구멍 5개는 모두 이어져 있음',
'• 와고는 3개 씀: 12 V 하나 · 5 V 하나 · GND 두 개',
'!• 12 V 와고와 GND 와고를 헷갈리지 않게 테이프로 이름 붙이기'],fs=8.5,lh=5.8)
# screw terminal / dupont / multimeter
rbox(ax,8,10,90,85,fc='#fff')
para(ax,12,92,['#나사 단자 (강압기·드라이버 보드)',
'① 작은 일자 드라이버로 나사를 풂',
'② 벗긴 선(5~6 mm)을 넣음',
'③ 나사를 조임 → 당겨서 확인',
'• 피복이 단자 안에 물리면 안 됨',
'• 가닥이 삐져나와 옆 단자에 닿으면 합선'],fs=8.5,lh=5.8)
rbox(ax,103,10,90,85,fc='#fff')
para(ax,107,92,['#듀폰 점퍼선 (핀에 꽂는 선)',
'• 수(M): 끝에 핀이 있음 → 구멍에 꽂음',
'• 암(F): 끝이 구멍 → 핀에 씌움',
'• UNO 헤더(구멍) ← 수 끝',
'• 쉴드·드라이버 보드 핀 ← 암 끝',
'• 브레드보드 구멍 ← 수 끝',
'• 길이가 모자라면 수-암을 이어 늘림',
'!• 이음부는 빠지기 쉬움 → 테이프로 감기'],fs=8.5,lh=5.8)
rbox(ax,198,10,91,85,fc='#fff')
para(ax,202,92,['#멀티미터 두 가지만 씀',
'1) 통전(삐) 모드: 두 점이 이어졌나',
'  • 전원 끄고 씀',
'  • 12 V ↔ GND가 삐 하면 합선 → 고침',
'2) DC 전압(V⎓) 모드: 몇 V인가',
'  • 검정 봉 = GND, 빨강 봉 = 재는 곳',
'  • 강압기 출력 5.0 / 7.4 V 맞출 때',
'  • DRV8825 Vref 잴 때'],fs=8.5,lh=5.8)
save(f)

# ===== 부품 카드 1,2
cards=[
('12 V 5 A 어댑터','전기의 출발점','벽 콘센트 전기를 12 V로 바꿔 줌. 최대 5 A까지 줄 수 있음.','잭 변환에 꽂음'),
('잭 변환 SZH-LC002','동그란 잭 → 나사 단자','어댑터의 동그란 플러그를 받아 + · − 나사 단자로 바꿔 줌. 여기서부터 선으로 나눔.','+ → 퓨즈, − → 와고 GND'),
('퓨즈 FHAM1 5 A','과전류 차단','합선 등으로 전기가 너무 많이 흐르면 끊어져서 불·고장을 막음.','잭 + 와 비상 정지 사이'),
('비상 정지 (NC)','빨간 버튼 = 전체 정지','평소엔 이어져 있다가(NC) 누르면 끊김. 12 V가 모두 끊겨 모터·서보가 멈춤.','퓨즈 → 와고 12 V 사이'),
('와고 221-415','전선 묶는 통','한 통의 구멍 5개가 안에서 모두 이어짐. 한 줄의 전기를 여러 부품에 나눠 줌.','12 V · 5 V · GND용'),
('강압기 XL4015 ① ②','높은 전압 → 낮은 전압','12 V를 받아 더 낮은 전압으로 바꿈. 파란 가변저항(작은 나사)을 돌려 출력 전압을 맞춤. 화면에 전압이 나옴.','① 5.0 V = 서보·센서, ② 7.4 V = mightyZAP'),
('Raspberry Pi 5','두뇌 (판단)','카메라 사진을 YOLO로 보고 "들여보내·누르고·찍어·내보내"를 결정. USB로 UNO 두 개에 명령을 보냄.','USB A–B 선 두 개, 카메라 FPC'),
('Arduino UNO ① trap_motion','손발 담당 ① (움직임)','Pi의 명령을 받아 바닥 서보, XY 모터, 펜 서보를 움직이고 원점 스위치를 읽음.','D2·D6~D11·A0·A4·A5'),
('Arduino UNO ② trap_doors','손발 담당 ② (문·센서)','문 서보 3개를 열고 닫고, 빛 게이트로 말벌이 지나갔는지 보고, 조명·펌프를 켬.','D2·D3·D4·D6·D9~D11·A0~A5'),
('센서 쉴드 V5 (실습실)','UNO 위에 끼우는 콘센트판','UNO 핀마다 G·V·S 3핀을 만들어 줘 3선 부품을 바로 꽂게 함. 이 판은 V = UNO 5V (전원 단자 없음).','UNO ②에만 꽂음'),
]
cards2=[
('ARD200928 + DRV8825 ×2','스테핑 모터 운전기사','UNO의 STEP 펄스 하나마다 모터를 한 칸 돌림. DIR = 방향, EN = 켜고 끄기. 12 V 큰 전기를 모터에 대신 넣어 줌.','VMOT 12 V · 점퍼 M1 · Vref'),
('NEMA17 모터 ×2 (X·Y)','펜을 앞뒤·좌우로 옮김','나사(T8 리드 8)가 달린 스테핑 모터. 한 바퀴 = 8 mm 이동. 선 4가닥(코일 2개).','드라이버 A1 A2 B1 B2'),
('mightyZAP 리니어 서보','바닥을 위아래로','PWM 신호의 길이로 위치를 정함 (0~26 mm). 안에 위치 센서가 있어 스스로 맞춤. 7.4 V 전용.','신호 D2, 전원 강압 ②'),
('서보: SG90 1 (펜) · MG90S 3 (문)','펜 들기 · 문 3개 여닫기','PWM 신호로 각도를 정하는 작은 모터. MG90S는 기어가 금속. 선 색은 같음: 빨강 + · 갈색 − · 주황 신호.','신호만 UNO, 전원은 브레드보드'),
('원점 스위치 VLT-SM006 ×2','XY의 출발점 알림','캐리지가 끝에 닿으면 눌려 신호가 바뀜. 켤 때마다 여기서 0점을 잡음.','S → A4(X) · A5(Y)'),
('빛 게이트 2167 ×3쌍','말벌이 지나갔나','송신이 적외선을 쏘고 수신이 받음. 사이를 무언가 가리면 수신 신호가 바뀜.','수신 3선 · 송신 2선'),
('MOSFET 4채널 SZH-AT021','5 V 신호로 12 V 켜고 끄는 스위치','UNO가 TRIG에 신호를 주면 OUT 단자에 연결된 LED·펌프 등에 12 V를 흘려 줌.','Q1 LED · Q3 펌프 · Q4 게이트 송신'),
('LED 3구 모듈 ×2','카메라 조명','마킹실을 밝혀 YOLO가 말벌을 잘 보게 함. 12 V.','MOSFET Q1 OUT'),
('펌프 Kamoer','먹이 주기','12 V 작은 펌프. 끌 때 생기는 역전압을 다이오드 1N5819가 막음.','MOSFET Q3 OUT'),
('콘덴서 100 µF · 저항 10 kΩ','작은 보조 부품','콘덴서: 모터 전원을 순간순간 받쳐 줌(방향 있음, 띠 = −). 저항: 레일 감지 신호용.','VMOT 옆 · D2'),
]
def cardpage(cs,title):
    f,ax=page(title,'부품마다: 이름 · 한 줄 역할 · 설명 · 어디에 연결',num())
    for i,(n,r,d,w) in enumerate(cs):
        col=i%2;row=i//2;x=8+col*145;y=150-row*34.5
        rbox(ax,x,y,140,32,fc='#fbfcff')
        t(ax,x+3,y+30,n,fs=10,weight='bold');t(ax,x+3,y+24,'▶ '+r,fs=8.8,color='#b35c00',weight='bold')
        import textwrap
        t(ax,x+3,y+18,'\n'.join(textwrap.wrap(d,44)),fs=7.8,linespacing=1.25)
        t(ax,x+3,y+5.5,'연결: '+w,fs=7.6,color='#2563A8')
    return f
save(cardpage(cards,'부품 카드 1 — 전원과 두뇌'))
save(cardpage(cards2,'부품 카드 2 — 움직이는 것과 센서'))

# ===== 전체 지도
f,ax=page('전체 지도 — 명령은 위에서 아래로, 전기는 왼쪽에서','파란 화살표 = 명령(데이터), 빨강/주황/보라 = 전원',num())
def blk(x,y,w,h,n,s,fc,ec):
    rbox(ax,x,y,w,h,fc=fc,ec=ec);t(ax,x+w/2,y+h-3,n,fs=10,weight='bold',ha='center');t(ax,x+w/2,y+h-10,s,fs=7.8,ha='center',color='#444')
blk(110,160,80,24,'Raspberry Pi 5','카메라 + YOLO → 판단','#fdeef7',C['U'])
blk(60,108,80,26,'UNO ① trap_motion','움직임 담당','#eef7ee',C['D'])
blk(160,108,80,26,'UNO ② trap_doors (+쉴드)','문·센서 담당','#eef7ee',C['D'])
ax.annotate('',xy=(100,134),xytext=(140,160),arrowprops=dict(arrowstyle='->',color=C['N'],lw=2));ax.text(105,150,'USB 명령',fontsize=8,color=C['N'])
ax.annotate('',xy=(200,134),xytext=(160,160),arrowprops=dict(arrowstyle='->',color=C['N'],lw=2));ax.text(180,150,'USB 명령',fontsize=8,color=C['N'])
blk(240,165,50,20,'카메라 모듈 3','FPC 선','#fdeef7',C['U']);wire(ax,[(190,172),(240,175)],C['U'])
outs1=[('바닥\nmightyZAP',20),('XY 드라이버\n→ 모터 2',47),('펜 서보',74),('원점\n스위치 2',101)]
for n,x in outs1: blk(x-5,62,26,22,'','','#f4f6fa',C['N']);t(ax,x+8,79,n,fs=7.5,ha='center',weight='bold');wire(ax,[(100,108),(x+8,84)],C['S'],lw=1.4)
outs2=[('문 서보 3',150),('빛 게이트\n3쌍',177),('MOSFET',204),('LED·펌프',231),('레일 감지',258)]
for n,x in outs2: blk(x-5,62,26,22,'','','#f4f6fa',C['N']);t(ax,x+8,79,n,fs=7.5,ha='center',weight='bold');wire(ax,[(200,108),(x+8,84)],C['S'],lw=1.4)
wire(ax,[(212,62),(243,62)],C['12'],lw=2)
rbox(ax,8,10,280,44,fc='#fff8f8',ec=C['12'])
t(ax,12,51,'전원 줄기',fs=10,weight='bold',color=C['12'])
chain=['어댑터 12 V','잭 변환','퓨즈 5 A','비상 정지','와고 12 V']
for i,c in enumerate(chain):
    rbox(ax,14+i*36,26,30,12,fc='#fff',ec=C['12']);t(ax,29+i*36,35,c,fs=7.8,ha='center')
    if i: ax.annotate('',xy=(14+i*36,32),xytext=(8+i*36,32),arrowprops=dict(arrowstyle='->',color=C['12']))
for i,(c,cc) in enumerate([('DRV 보드 12 V',C['12']),('MOSFET 12 V',C['12']),('강압 ① → 5.0 V',C['5']),('강압 ② → 7.4 V',C['7'])]):
    rbox(ax,200+ (i%2)*44,32-(i//2)*14,40,11,fc='#fff',ec=cc);t(ax,220+(i%2)*44,41-(i//2)*14,c,fs=7.5,ha='center')
ax.annotate('',xy=(200,32),xytext=(194,32),arrowprops=dict(arrowstyle='->',color=C['12']))
t(ax,14,20,'UNO 두 개의 전원은 Pi USB에서 따로 옴.  GND는 전부 와고 GND로 모음.',fs=8.5)
save(f)
pdf_obj=pdf
import steps; steps.run(pdf,page,num,save)
pdf.close()
