from lib import *
def frame(page,num,k,title,sub):
    f,ax=page(f'STEP {k} — {title}',sub,num())
    rbox(ax,6,10,108,172,fc='#fbfcff',ec='#c9d6ea')
    rbox(ax,118,10,173,172,fc='#ffffff',ec='#c9d6ea')
    return f,ax
def todo(ax,lines,check):
    y=para(ax,10,178,['#할 일']+lines,fs=8.6,lh=5.9)
    y-=2
    para(ax,10,y,['#끝나면 확인']+check,fs=8.6,lh=5.9,c='#1b6e1b')
def part(ax,x,y,w,h,n,s='',fc='#f4f6fa',ec='#2563A8',fs=8.5):
    rbox(ax,x,y,w,h,fc=fc,ec=ec);t(ax,x+w/2,y+h-2,n,fs=fs,ha='center',weight='bold')
    if s: t(ax,x+w/2,y+h-7.5,s,fs=6.8,ha='center',color='#555')
def term(ax,x,y,lab,side='l',c='#333'):
    ax.add_patch(Rectangle((x-1.6,y-1.6),3.2,3.2,fc='#cfd8e3',ec='#556'))
    ax.text(x+(2.6 if side=='r' else -2.6),y,lab,fontsize=6.8,va='center',ha='left' if side=='r' else 'right',color=c,weight='bold')
    return (x,y)
def run(pdf,page,num,save):
    # ---------- STEP 1
    f,ax=frame(page,num,1,'전원 줄기 만들기','어댑터 → 잭 변환 → 퓨즈 → 비상 정지 → 와고 12 V, 그리고 GND 와고')
    todo(ax,['어댑터는 아직 콘센트에 꽂지 않음',
     '① 빨강 22 AWG 선 3개를 자름: 100 · 490 · 400 mm',
     '   (P01 · P02 · P03, 길이는 넉넉히 자르고 나중에 정리)',
     '② P01: 잭 변환 + 단자 → 퓨즈 한쪽',
     '③ P02: 퓨즈 다른 쪽 → 비상 정지 NC 단자 하나',
     '   (NC = 평소 붙어 있는 접점. 단자 옆 글씨 확인)',
     '④ P03: 비상 정지 NC 다른 단자 → 와고 12 V',
     '⑤ 검정 선 P04 (180 mm): 잭 변환 − → 와고 GND',
     '⑥ 와고에 "12V", "GND" 이름 테이프 붙이기',
     '• GND 와고는 2개를 짧은 검정 선으로 이어',
     '  구멍을 10개로 늘림 (다리 선)'],
     ['□ 통전 모드: 와고 12 V ↔ 와고 GND → 삐 소리 없음',
      '□ 어댑터 꽂고 전압 모드: 12 V ↔ GND ≈ 12 V',
      '□ 비상 정지 누르면 0 V, 돌려 풀면 다시 12 V',
      '□ 확인 끝나면 어댑터 다시 뽑기'])
    part(ax,124,120,32,24,'어댑터','12 V 5 A',fc='#fff')
    part(ax,166,118,30,30,'잭 변환','SZH-LC002')
    a=term(ax,196,138,'+','r',C['12']);b=term(ax,196,126,'−','r')
    wire(ax,[(156,132),(166,132)],'#555',lw=3)
    part(ax,210,148,26,16,'퓨즈 5 A','FHAM1',fc='#fff7e6',ec='#d68a00')
    part(ax,246,140,38,28,'비상 정지','NC (누르면 끊김)',fc='#fff0f0',ec=C['12'])
    wire(ax,[(198,138),(204,138),(204,156),(210,156)],C['12'],lab='P01',lp=1)
    wire(ax,[(236,156),(246,156)],C['12'],lab='P02')
    part(ax,246,70,38,30,'와고 12 V','5구',fc='#fff3f3',ec=C['12'])
    wire(ax,[(284,150),(288,150),(288,92),(284,92)],C['12'],lab='P03',lp=1)
    part(ax,150,40,70,30,'와고 GND × 2','짧은 다리 선으로 이어 10구',fc='#f2f2f2',ec='#222')
    wire(ax,[(198,126),(204,126),(204,70)],C['G'],lab='P04',lp=1)
    warn(ax,124,32,'NC/NO 확인: 버튼을 안 누른 상태에서\n두 단자가 통전(삐)되는 쪽이 NC',fs=8)
    save(f)
    # ---------- STEP 2
    f,ax=frame(page,num,2,'강압기 두 개 입력 연결 + 전압 맞추기','출력에는 아직 아무것도 연결하지 않음 (맞추기 전에 연결하면 12 V가 그대로 갈 수 있음)')
    todo(ax,['① P07: 와고 12 V → XL4015 ① IN+, 와고 GND → IN−',
     '② P08: 와고 12 V → XL4015 ② IN+, 와고 GND → IN−',
     '   (빨강·검정 한 쌍씩, 280 · 330 mm)',
     '③ 어댑터 꽂음 → 강압기 화면이 켜짐',
     '④ 화면 옆 버튼으로 "OUT(출력)" 전압 표시로 바꿈',
     '⑤ 파란 가변저항의 작은 나사를 드라이버로 돌림',
     '   ① = 5.0 V,  ② = 7.4 V 가 될 때까지',
     '   (많이 돌려야 변함, 수십 바퀴일 수 있음)',
     '⑥ 화면 말고 멀티미터로도 OUT+ ↔ OUT− 재서 확인',
     '⑦ 어댑터 뽑기'],
     ['□ ① 출력 4.9~5.1 V',
      '□ ② 출력 7.3~7.5 V',
      '□ 두 강압기에 "5V", "7.4V" 이름 테이프',
      '!□ 이 전에는 서보·mightyZAP을 연결하지 않음'])
    part(ax,128,120,36,40,'와고 12 V','',fc='#fff3f3',ec=C['12'])
    part(ax,128,40,36,40,'와고 GND','',fc='#f2f2f2',ec='#222')
    for i,(yy,lab,v) in enumerate([(128,'XL4015 ①','→ 5.0 V'),(60,'XL4015 ②','→ 7.4 V')]):
        part(ax,200,yy,56,42,lab,'화면 · 버튼 · 파란 나사',fc='#eef4fb')
        ip=term(ax,200,yy+30,'IN+','l',C['12']);im=term(ax,200,yy+14,'IN−','l')
        term(ax,256,yy+30,'OUT+','r');term(ax,256,yy+14,'OUT−','r')
        wire(ax,[(164,140-i*4),(185,140-i*4),(185,yy+30),(198,yy+30)],C['12'],lab='P07' if i==0 else 'P08',lp=1)
        wire(ax,[(164,60-i*4),(190-i*3,60-i*4),(190-i*3,yy+14),(198,yy+14)],C['G'])
        ax.add_patch(Rectangle((236,yy+6),12,9,fc='#1f4fa0',ec='#123'));ax.text(242,yy+4,'파란 나사',fontsize=6,ha='center',va='top')
        t(ax,262,yy+26,v,fs=10,weight='bold',color=C['5'] if i==0 else C['7'])
    part(ax,262,16,26,24,'멀티미터','V⎓ 모드',fc='#fff')
    ax.annotate('',xy=(258,138),xytext=(275,40),arrowprops=dict(arrowstyle='->',color='#777',ls='--'))
    save(f)
    # ---------- STEP 3
    f,ax=frame(page,num,3,'5 V · 7.4 V 나눠 주기','강압 ① → 와고 5 V → 브레드보드 + 줄 / 강압 ② → mightyZAP 전원')
    todo(ax,['① P09: XL4015 ① OUT+ → 와고 5 V (빨강)',
     '   XL4015 ① OUT− → 와고 GND (검정)',
     '② P10: 와고 5 V → 브레드보드 + 줄 (빨강)',
     '   와고 GND → 브레드보드 − 줄 (검정)',
     '③ P12: XL4015 ② OUT+ → mightyZAP 선 IR-EW06 빨강',
     '   XL4015 ② OUT− → IR-EW06 검정',
     '   (흰 선 = 신호, STEP 5에서 UNO ①에 꽂음)',
     '④ 브레드보드 + 줄에 "5V_B" 이름 테이프',
     '!• UNO의 5V 핀은 여기 어디에도 연결하지 않음'],
     ['□ 어댑터 꽂고: 브레드보드 + ↔ − ≈ 5.0 V',
      '□ mightyZAP 빨강 ↔ 검정 ≈ 7.4 V (꽂기 전 커넥터에서)',
      '□ 비상 정지 누르면 둘 다 0 V',
      '□ 어댑터 뽑기'])
    part(ax,126,128,50,36,'XL4015 ①','5.0 V')
    term(ax,176,152,'OUT+','r');term(ax,176,138,'OUT−','r')
    part(ax,126,62,50,36,'XL4015 ②','7.4 V')
    term(ax,176,86,'OUT+','r');term(ax,176,72,'OUT−','r')
    part(ax,208,140,34,22,'와고 5 V','+5V_B',fc='#fff6ea',ec=C['5'])
    part(ax,250,110,36,20,'와고 GND','',fc='#f2f2f2',ec='#222')
    wire(ax,[(190,152),(208,152)],C['5'],lab='P09 +')
    wire(ax,[(190,138),(198,138),(198,120),(250,120)],C['G'],lab='P09 −',lp=2)
    bb=bb_rails(ax,150,18,130)
    wire(ax,[(225,140),(225,25.5)],C['5'],lab='P10 +',lp=0)
    wire(ax,[(268,110),(268,20.5)],C['G'],lab='P10 −',lp=0)
    t(ax,215,12,'브레드보드 + · − 줄',fs=8,ha='center')
    part(ax,215,64,60,26,'mightyZAP','선 IR-EW06: 빨강 · 검정 · 흰',fc='#f5efff',ec=C['7'])
    wire(ax,[(190,86),(215,84)],C['7'],lab='P12 빨강')
    wire(ax,[(190,72),(215,70)],C['G'],lab='P12 검정',off=-5)
    save(f)
    # ---------- STEP 4
    f,ax=frame(page,num,4,'XY 드라이버 보드 (ARD200928 + DRV8825)','12 V를 받아 스테핑 모터 2개를 돌리는 보드. 모터는 Vref를 맞춘 뒤에 연결')
    todo(ax,['① DRV8825 두 개를 보드에 꽂음 — 방향 주의',
     '   드라이버의 EN 글씨 ↔ 보드 실크 EN 글씨를 맞춤',
     '   (반대로 꽂으면 바로 탐) [받고 확인]',
     '② 마이크로스텝 점퍼: 축마다 M1만 꽂음 (1/4 스텝)',
     '③ P05: 와고 12 V → 보드 VMOT, 와고 GND → 보드 GND',
     '④ 100 µF 콘덴서: VMOT · GND 바로 옆에',
     '   긴 다리 = +(VMOT), 흰 띠 쪽 짧은 다리 = GND',
     '   (보드에 이미 있으면 생략)',
     '⑤ Vref 맞추기 — 모터 빼고, 12 V 켠 상태에서',
     '   멀티미터 검정 = GND, 빨강 = 드라이버 위 작은 나사',
     '   Vref = 모터 라벨 정격 전류(A) ÷ 2',
     '   예) 1.0 A 모터 → 0.5 V. 세라믹 드라이버로 살살',
     '⑥ 어댑터 뽑고 모터 연결 (M01 X, M02 Y)',
     '   모터 선 4개 중 통전되는 두 가닥 = 코일 하나',
     '   한 코일 → A1·A2, 다른 코일 → B1·B2'],
     ['□ 드라이버 방향 두 번 확인 (EN 글씨)',
      '□ Vref X·Y 둘 다 맞춤 (값 메모)',
      '□ 코일 짝이 맞음 (짝이 틀리면 모터가 떨기만 함)',
      '□ 방향이 반대면 A1↔A2만 바꿈'])
    part(ax,140,60,100,100,'ARD200928','듀얼 스텝 드라이버 보드',fc='#fbfbe9',ec=C['E'])
    for i,(nm,xx) in enumerate([('X 드라이버',150),('Y 드라이버',195)]):
        rbox(ax,xx,92,38,48,fc='#7a3fb0',ec='#333');t(ax,xx+19,138,nm,fs=7.5,ha='center',color='white',weight='bold')
        ax.add_patch(Circle((xx+19,124),3.5,fc='#ddd',ec='#555'));t(ax,xx+19,118,'Vref 나사',fs=6,ha='center',color='white')
        L=['EN','M0','M1','M2','RST','SLP','STEP','DIR'];R=['VMOT','GND','B2','B1','A1','A2','FLT','GND']
        for j in range(8):
            ax.text(xx+2,113-j*2.6,L[j],fontsize=4.8,color='white');ax.text(xx+36,113-j*2.6,R[j],fontsize=4.8,color='white',ha='right')
        for j,on in enumerate([0,1,0]):
            ax.add_patch(Rectangle((xx+6+j*9,72),6,6,fc='#222' if on else '#eee',ec='#555'));t(ax,xx+9+j*9,70,['M0','M1','M2'][j],fs=6,ha='center')
    t(ax,190,82,'점퍼: M1만 꽂음 (검은 칸)',fs=7.5,ha='center',color='#b35c00',weight='bold')
    term(ax,140,150,'VMOT','l',C['12']);term(ax,140,142,'GND','l')
    wire(ax,[(122,150),(138,150)],C['12'],lab='P05')
    wire(ax,[(122,142),(138,142)],C['G'])
    t(ax,121,152,'와고\n12V',fs=6.5,ha='right');t(ax,121,140,'와고\nGND',fs=6.5,ha='right')
    ax.add_patch(Rectangle((126,126),6,10,fc='#1a1a5e',ec='#000'));ax.add_patch(Rectangle((130,126),2,10,fc='#fff'));t(ax,129,124,'100 µF\n흰 띠 = −',fs=6,ha='center')
    for i,(yy,n) in enumerate([(130,'X 모터 (M01)'),(80,'Y 모터 (M02)')]):
        part(ax,258,yy-14,30,28,n.split(' (')[0],'NEMA17 4선',fc='#f7f0ea',ec=C['M'])
        for j,cc in enumerate(['#000','#2a7','#c22','#24c']):
            wire(ax,[(240,yy+6-j*3),(258,yy+6-j*3)],cc,lw=1.6)
        t(ax,249,yy+10,'A1 A2 B1 B2',fs=6.2,ha='center')
    warn(ax,122,36,'Vref를 잴 때 드라이버가 뜨거우면 바로 전원 뽑기\n모터 연결·분리는 반드시 전원 끈 상태에서',fs=7.8)
    save(f)
    # ---------- STEP 5
    f,ax=frame(page,num,5,'UNO ① — 드라이버·바닥 서보 신호선','UNO ①은 쉴드 없이 핀 구멍에 수(M) 점퍼선을 바로 꽂음')
    todo(ax,['UNO ① 윗줄 구멍(디지털)에 꽂음',
     '① S02 (드라이버 보드 핀은 암 끝으로):',
     '   D6 → X STEP (파랑)   D7 → X DIR (초록)',
     '   D8 → X EN (노랑)',
     '   D9 → Y STEP (파랑)   D10 → Y DIR (초록)',
     '   D11 → Y EN (노랑)',
     '   UNO GND → 보드 GND (신호 기준, 검정)',
     '   [받고 확인] 보드의 STEP·DIR·EN 글씨 위치',
     '② S01: D2 → mightyZAP 흰 선 (신호)',
     '③ UNO 아래줄 GND → 브레드보드 − 줄 (검정)',
     '   = UNO와 나머지 전원의 GND를 하나로',
     '!• EN을 비우면 모터 코일이 계속 켜져 뜨거워짐'],
     ['□ 선 7가닥 색이 그림과 같음 (파랑·초록·노랑)',
      '□ D6~D11 꽂은 자리가 한 칸씩 밀리지 않음',
      '   (윗줄 글씨 13 12 11 10 9 8 | 7 6 … 로 셈)',
      '□ UNO 5V 핀은 비어 있음'])
    P=uno(ax,140,104,'UNO ①')
    part(ax,232,112,56,46,'ARD200928','STEP · DIR · EN · GND',fc='#fbfbe9',ec=C['E'])
    rows=[('D6','X STEP',C['S']),('D7','X DIR',C['D']),('D8','X EN',C['E']),('D9','Y STEP',C['S']),('D10','Y DIR',C['D']),('D11','Y EN',C['E'])]
    for i,(p,n,c) in enumerate(rows):
        px,py=P[p];ty=150-i*5.6
        wire(ax,[(px,py),(px,py+4+i*1.6),(226,py+4+i*1.6),(226,ty),(232,ty)],c,lw=1.6)
        ax.text(234,ty,n,fontsize=6.5,va='center',color=c,weight='bold')
    gx,gy=P['GND']
    wire(ax,[(gx,gy),(gx,gy+16),(222,gy+16),(222,116),(232,116)],C['G'],lw=1.6);ax.text(234,116,'GND',fontsize=6.5,va='center',weight='bold')
    part(ax,232,70,56,26,'mightyZAP','흰 선 = 신호',fc='#f5efff',ec=C['7'])
    px,py=P['D2'];wire(ax,[(px,py),(px,py+20),(292,py+20),(292,84),(288,84)],C['S'],lab='S01  D2 → 흰',lp=1)
    bb=bb_rails(ax,140,40,140)
    gx,gy=P['GND'];
    g2=P['GND2'];wire(ax,[(g2[0],g2[1]),(g2[0],42.5)],C['G'],lab='GND → − 줄',lp=0,off=-6)
    t(ax,210,36,'브레드보드 + · − 줄 (STEP 3에서 만든 것)',fs=7.5,ha='center')
    save(f)
    # ---------- STEP 6
    f,ax=frame(page,num,6,'UNO ① — 펜 서보 · 원점 스위치','신호선만 UNO, 빨강(+)·갈색/검정(−)은 브레드보드')
    todo(ax,['① V01 펜 서보 SG90 (선 3가닥):',
     '   주황(신호) → UNO ① A0',
     '   빨강(+) → 브레드보드 + 줄',
     '   갈색(−) → 브레드보드 − 줄',
     '   서보 커넥터에 수-수 점퍼 3개를 꽂아 나눔',
     '② S03 원점 X 스위치 모듈 (S · V · G):',
     '   S → A4,  V → + 줄,  G → − 줄',
     '③ S04 원점 Y 스위치 모듈: S → A5, V·G 같음',
     '   Y는 움직이므로 선을 고리 모양으로 여유 있게',
     '   [받고 확인] 모듈 핀 글씨 S · V · G 순서'],
     ['□ 서보 빨강이 UNO 5V에 안 꽂혀 있음',
      '□ A0 · A4 · A5는 아래줄 오른쪽 끝 쪽 구멍',
      '□ 원점 스위치를 손으로 눌렀다 뗄 때 모듈 LED가',
      '   켜졌다 꺼짐 (전원 넣고 확인)'])
    P=uno(ax,128,110,'UNO ①')
    bb=bb_rails(ax,128,30,160)
    part(ax,218,132,40,26,'펜 서보 SG90','주황 · 빨강 · 갈색')
    part(ax,200,62,36,24,'원점 X','S · V · G')
    part(ax,248,62,36,24,'원점 Y','S · V · G (움직임)')
    a0=P['A0'];wire(ax,[a0,(a0[0],a0[1]-10),(212,a0[1]-10),(212,145),(218,145)],C['S'],lab='A0 → 주황',lp=1)
    wire(ax,[(250,132),(250,37.5)],C['5'],lw=1.6);wire(ax,[(255,132),(255,32.5)],C['G'],lw=1.6)
    t(ax,251,100,'빨강',fs=6.5,color=C['5']);t(ax,256,95,'갈색',fs=6.5)
    a4=P['A4'];wire(ax,[a4,(a4[0],96),(208,96),(208,86)],C['S'],lab='A4 → S',lp=1,off=0.5)
    a5=P['A5'];wire(ax,[a5,(a5[0],92),(258,92),(258,86)],C['S'],lab='A5 → S',lp=1,off=-5)
    for xx in (218,266): wire(ax,[(xx,62),(xx,37.5)],C['5'],lw=1.4)
    for xx in (226,274): wire(ax,[(xx,62),(xx,32.5)],C['G'],lw=1.4)
    t(ax,213,26,'V → + 줄   G → − 줄',fs=7.5)
    save(f)
    # ---------- STEP 7
    f,ax=frame(page,num,7,'UNO ② — 센서 쉴드 꽂기 · 문 서보 3개 · 레일 감지','쉴드의 3핀 줄 = G(−) · V(+) · S(신호). 이 쉴드의 V는 UNO 5V라서 서보 전원은 브레드보드')
    todo(ax,['① 센서 쉴드를 UNO ② 위에 핀을 맞춰 꾹 끼움',
     '   (핀이 휘지 않게, 한 칸 밀리지 않게)',
     '② 문 서보 MG90S 3개 (V02~V04): 주황(신호)만 쉴드 S 핀',
     '   D9 S → 입구 문 112,  D10 S → 격리 문 170',
     '   D11 S → 방생 문 176',
     '   빨강 → 브레드보드 + 줄,  갈색 → − 줄',
     '!   서보 커넥터를 쉴드 3핀에 통째로 꽂지 말 것',
     '③ 레일 감지 (D2):',
     '   브레드보드 + 줄 → 10 kΩ 저항 → 쉴드 D2 S 핀',
     '   (비상 정지를 누르면 + 줄이 꺼져 D2가 LOW',
     '    → 펌웨어가 "레일 꺼짐"을 앎)',
     '!   쉴드 V 핀(UNO 5V)에서 받으면 감지가 안 됨',
     '④ UNO ② GND → 브레드보드 − 줄'],
     ['□ 쉴드 V 핀 ↔ 브레드보드 + 줄: 통전 없음',
      '□ 10 kΩ 색띠: 갈 · 검 · 주 (· 금)',
      '□ 서보 3개 빨강이 모두 + 줄에'])
    rbox(ax,126,96,80,66,fc='#3a6f3a',ec='#123');t(ax,166,160,'UNO ② + 센서 쉴드',fs=9,color='white',ha='center',weight='bold')
    t(ax,166,153,'핀마다 G · V · S 세 줄',fs=7,color='white',ha='center')
    rows=['D2','D9','D10','D11']
    for i,r in enumerate(rows):
        yy=140-i*10
        for j,l in enumerate(['G','V','S']):
            ax.add_patch(Rectangle((186+j*5,yy-1.2),2.4,2.4,fc='#111'));ax.text(187+j*5,yy+2.5,l,fontsize=5,color='white',ha='center')
        ax.text(184,yy,r,fontsize=7,color='white',ha='right',va='center',weight='bold')
    sx=197.2
    ax.add_patch(Rectangle((222,137),14,6,fc='#f5deb3',ec='#555'));t(ax,229,136,'10 kΩ',fs=6.5,ha='center')
    wire(ax,[(sx,140),(222,140)],C['S'],lw=1.6);wire(ax,[(236,140),(284,140),(284,47.5)],C['5'],lw=1.6)
    t(ax,286,120,'+ 줄에서',fs=6.5,color=C['5'])
    for i,n in enumerate(['입구 문 112','격리 문 170','방생 문 176']):
        yy=130-i*10;part(ax,232,yy-14-i*4,40,9,n,fs=7)
        wire(ax,[(sx,yy),(214,yy),(214,yy-9.5-i*4),(232,yy-9.5-i*4)],C['S'],lw=1.6)
        wire(ax,[(252+i*5,yy-14-i*4),(252+i*5,47.5)],C['5'],lw=1.2)
        wire(ax,[(262+i*5,yy-14-i*4),(262+i*5,42.5)],C['G'],lw=1.2)
    t(ax,236,74,'빨강→+  갈색→−',fs=6.8)
    bb=bb_rails(ax,126,40,160)
    wire(ax,[(140,96),(140,42.5)],C['G'],lab='UNO ② GND → −',lp=0,off=-8)
    warn(ax,126,30,'D2: 쉴드 S 핀에 저항 한쪽, 저항 다른 쪽은 + 줄',fs=7.8)
    save(f)
    # ---------- STEP 8
    f,ax=frame(page,num,8,'UNO ② — 빛 게이트 3쌍 · MOSFET · LED · 펌프','빛 게이트는 쉴드 V를 써도 됨(전기 적게 씀). LED·펌프는 MOSFET이 12 V로 켬')
    todo(ax,['① 빛 게이트 수신(선 3가닥) — 쉴드 3핀 그대로:',
     '   G2 → A0줄, G3b → A3줄, G5 → A4줄',
     '   흰 → S,  빨강 → V,  검정 → G',
     '② 빛 게이트 송신(선 2가닥):',
     '   빨강 → 쉴드 A1 · A2 · A5의 V 핀 (G2 · G3b · G5)',
     '   검정 3개 → MOSFET Q4 OUT− 단자에 함께 조임',
     '③ MOSFET 보드 전원 P06: 와고 12 V → V+, GND → GND',
     '④ 명령선 S05 (쉴드 S → MOSFET TRIG):',
     '   D3 → Q1 (LED),  D4 → Q4 (게이트 송신)',
     '   D6 → Q3 (펌프),  쉴드 G → 보드 신호 GND',
     '⑤ L01: Q1 OUT+ · OUT− → LED 모듈 2개 (빨강·검정)',
     '⑥ L02: Q3 OUT+ · OUT− → 펌프 + · −',
     '   다이오드 1N5819를 Q3 OUT+·OUT−에 함께 조임',
     '   띠 쪽 = OUT+ (+12 V)',
     '   [받고 확인] TRIG·GND 핀 자리, OUT+ = V+인지'],
     ['□ 송신 빨강은 V 핀, 수신 흰선은 S 핀',
      '□ 다이오드 방향 (띠 = +)',
      '□ Q2 채널과 D5는 비워 둠'])
    rbox(ax,124,60,52,110,fc='#3a6f3a',ec='#123');t(ax,150,168,'UNO ② 쉴드',fs=8.5,color='white',ha='center',weight='bold')
    pins=[('D3 S',156),('D4 S',150),('D6 S',144),('G',138),('A0 SVG',118),('A1 V',110),('A3 SVG',98),('A2 V',90),('A4 SVG',78),('A5 V',70)]
    Y={}
    for n,yy in pins:
        ax.add_patch(Rectangle((174,yy-1.2),2.4,2.4,fc='#111'));ax.text(172,yy,n,fontsize=6.3,color='white',ha='right',va='center');Y[n]=yy
    part(ax,206,132,48,32,'MOSFET 4채널','Q1 · Q2(비움) · Q3 · Q4\nV+ · GND = P06',fc='#fff3f3',ec=C['12'],fs=8)
    for n,c,yy in [('D3 S',C['S'],156),('D4 S','#7b3fb0',150),('D6 S',C['5'],144),('G',C['G'],138)]:
        wire(ax,[(176,yy),(206,yy)],c,lw=1.5)
    for n,yy in [('Q1 TRIG',156),('Q4 TRIG',150),('Q3 TRIG',144),('신호 GND',138)]: ax.text(204,yy+1.6,n,fontsize=5.8,ha='right')
    part(ax,262,152,28,14,'LED × 2','',fs=7.5);wire(ax,[(254,158),(262,158)],C['12'],lab='Q1 OUT',fs=6)
    part(ax,262,132,28,14,'펌프','+ 다이오드',fs=7.5);wire(ax,[(254,140),(262,140)],C['12'],lab='Q3 OUT',fs=6)
    for i,(g,sv,tv) in enumerate([('G2','A0 SVG','A1 V'),('G3b','A3 SVG','A2 V'),('G5','A4 SVG','A5 V')]):
        part(ax,200,Y[sv]-5,30,10,'수신 '+g,fs=7)
        wire(ax,[(176,Y[sv]),(200,Y[sv])],C['S'],lw=2.2)
        part(ax,240,Y[tv]-5,30,10,'송신 '+g,fs=7)
        wire(ax,[(176,Y[tv]),(240,Y[tv])],C['U'],lw=1.4)
        wire(ax,[(270,Y[tv]),(278+i*3,Y[tv]),(278+i*3,132)],C['G'],lw=1.2,ls='--')
    t(ax,232,124,'흰→S 빨강→V 검정→G',fs=6.3)
    t(ax,250,60,'송신 검정 3개 → Q4 OUT− (점선)',fs=6.8,ha='center')
    warn(ax,124,40,'송신·수신은 마주 보게 설치. 사이를 손으로 가리면\n수신 모듈의 작은 LED가 바뀌는지로 확인',fs=7.8,c='#2563A8',fc='#eef4fb')
    save(f)
    # ---------- STEP 9
    f,ax=frame(page,num,9,'Pi 연결과 첫 시험','처음엔 하나씩 — 문제가 생기면 그 단계만 되돌아가면 됨')
    todo(ax,['① 모든 선을 한 번 더 눈으로 확인 (0쪽 규칙)',
     '② 통전 모드 마지막 검사:',
     '   와고 12 V ↔ GND, + 줄 ↔ − 줄 — 삐 없어야',
     '③ Pi 5 USB → UNO ① · UNO ② (USB A–B 선)',
     '   → UNO 불이 켜짐 (12 V는 아직 끔)',
     '④ Pi에서 시리얼로 PING → 둘 다 OK 응답',
     '   켤 때 "EVT READY trap_motion" / "trap_doors"',
     '⑤ 비상 정지를 손에 쥐고 어댑터 꽂음',
     '⑥ 하나씩 시험 (서현 펌웨어 명령):',
     '   STATUS → HOME X / HOME Y → MOVE X 5',
     '   PEN UP / PEN DOWN → MOVE F 5',
     '   DOOR IN OPEN/CLOSE → GATES → LIGHT TOP 100',
     '⑦ 이상하면 비상 정지 → 어댑터 뽑기 → 그 STEP 확인'],
     ['□ 타는 냄새·연기 없음, 드라이버·강압기 손으로',
      '   잠깐 대도 참을 만한 온도',
      '□ 모터가 떨기만 하면 → STEP 4 코일 짝',
      '□ UNO가 계속 꺼졌다 켜지면 → 서보 전원 위치',
      '□ 스위치가 반대로 읽히면 → 펌웨어에서 뒤집음'])
    part(ax,170,140,60,26,'Raspberry Pi 5','USB 포트 4개',fc='#fdeef7',ec=C['U'])
    part(ax,130,90,50,26,'UNO ①','trap_motion',fc='#eef7ee',ec=C['D'])
    part(ax,220,90,50,26,'UNO ②','trap_doors',fc='#eef7ee',ec=C['D'])
    wire(ax,[(185,140),(155,116)],C['U'],lab='USB A–B',lw=2.5)
    wire(ax,[(215,140),(245,116)],C['U'],lab='USB A–B',lw=2.5)
    rbox(ax,130,24,140,52,fc='#fff',ec='#999')
    para(ax,134,73,['#문제가 생기면 먼저 볼 곳',
     '모터 안 돎 → EN 선, Vref, VMOT 12 V',
     '서보 안 돎 → 신호선 핀, + · − 줄 5 V',
     'mightyZAP 안 돎 → 7.4 V, 흰 선 D2',
     '게이트 반응 없음 → 송신 빨강 V, Q4, D4',
     'LED·펌프 안 켜짐 → MOSFET V+ 12 V, TRIG'],fs=7.8,lh=5.4)
    save(f)
