# 펜 서보 SG-90 작동 영상 (승준 요청, 2026-12-03) — 1080 × 1350, 30 fps
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, SS, FPS = 1080, 1350, 2, 30
OUT = os.path.dirname(os.path.abspath(__file__))
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FM = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
def font(path, size): return ImageFont.truetype(path, size * SS, index=1)   # 1 = KR
F_T, F_S, F_L, F_C, F_B = font(FB, 52), font(FM, 30), font(FM, 27), font(FB, 33), font(FB, 44)

BG = (247, 246, 242); INK = (40, 40, 38); MUTED = (110, 110, 104)
SP_C, SP_E = (200, 203, 208), (120, 124, 130)
HV_C, HV_E = (159, 225, 203), (15, 110, 86)
HORN = (232, 150, 40); SHAFT = (255, 255, 255); SERVO = (55, 110, 210)
MARK = (30, 30, 30); RED = (226, 75, 74); TEAL = (15, 110, 86)

SHX, SHY, R = 360, 860, 100          # 서보 축 · 혼 길이 (px, 7 px/mm 정도)
TH_C = 6.0                            # 이 각도에서 마커가 말벌에 닿음

def lift(th):                         # HV · 마커가 올라간 양 (px)
    return max(0.0, R * (math.sin(math.radians(th)) - math.sin(math.radians(TH_C))))

REST = R * math.sin(math.radians(TH_C))
def S(v): return v * SS

def draw_scene(th, labels=0.0, hornet_x=635, dot=0.0, gap_note=0.0, arrow=None, caption=None, state=None):
    im = Image.new("RGB", (S(W), S(H)), BG); d = ImageDraw.Draw(im)
    L = lift(th)
    # 제목 띠
    d.text((S(60), S(40)), "펜 서보 SG-90 — 펜 올리기 · 내리기", font=F_T, fill=INK)
    d.text((S(60), S(112)), "설명서 D4 · D6  |  옆에서 본 모습 (HV 쪽)", font=F_S, fill=MUTED)
    # SP (고정)
    d.rounded_rectangle([S(250), S(230), S(640), S(990)], radius=S(6), fill=SP_C, outline=SP_E, width=S(3))
    for sx in (330, 470):             # 세로 홈
        d.rounded_rectangle([S(sx - 16), S(600), S(sx + 16), S(780)], radius=S(16), fill=(150, 154, 160))
    # 서보 창 + 서보 몸 + 축
    d.rectangle([S(295), S(800), S(425), S(930)], fill=(70, 74, 80))
    d.rounded_rectangle([S(305), S(808), S(415), S(922)], radius=S(6), fill=SERVO)
    # HV (움직임)
    y0 = -L - REST
    hv = [(280, 540), (600, 540), (600, 930), (480, 930), (480, 850), (280, 850)]
    d.polygon([(S(x), S(y + y0)) for x, y in hv], fill=HV_C, outline=HV_E, width=S(3))
    # 어깨 볼트 (HV와 같이, SP 홈 안)
    for sx in (330, 470):
        cy = 760 + y0
        d.ellipse([S(sx - 15), S(cy - 15), S(sx + 15), S(cy + 15)], fill=(225, 225, 225), outline=(90, 90, 90), width=S(3))
        d.regular_polygon((S(sx), S(cy), S(6)), 6, fill=(90, 90, 90))
    # 마커 + 클립
    mx0, mx1 = 612, 660
    my = y0 + REST + 6
    d.rounded_rectangle([S(mx0), S(260 + my), S(mx1), S(1040 + my)], radius=S(10), fill=MARK)
    d.polygon([(S(mx0 + 8), S(1040 + my)), (S(mx1 - 8), S(1040 + my)), (S(636), S(1078 + my))], fill=MARK)
    for cy in (600, 680):
        d.rounded_rectangle([S(596), S(cy - 22 + my), S(676), S(cy + 22 + my)], radius=S(10), outline=(20, 20, 20), width=S(6))
    # 혼 (축을 중심으로 돌기)
    a = math.radians(th); tx, ty = SHX + R * math.cos(a), SHY - R * math.sin(a)
    d.line([S(SHX), S(SHY), S(tx), S(ty)], fill=HORN, width=S(20))
    d.ellipse([S(tx - 10), S(ty - 10), S(tx + 10), S(ty + 10)], fill=HORN)
    d.ellipse([S(SHX - 20), S(SHY - 20), S(SHX + 20), S(SHY + 20)], fill=HORN)
    d.ellipse([S(SHX - 9), S(SHY - 9), S(SHX + 9), S(SHY + 9)], fill=SHAFT, outline=(120, 120, 120), width=S(2))
    # 바닥 · 말벌
    d.line([S(430), S(1122), S(1030), S(1122)], fill=(160, 160, 155), width=S(3))
    hx = hornet_x
    d.ellipse([S(hx - 46), S(1084), S(hx + 46), S(1120)], fill=(240, 190, 40), outline=(40, 30, 10), width=S(3))
    for k in (-20, 0, 20):
        d.line([S(hx + k), S(1086), S(hx + k), S(1118)], fill=(40, 30, 10), width=S(5))
    if dot > 0:
        r = 9 * dot
        d.ellipse([S(hx - r), S(1080 - r * 0.6), S(hx + r), S(1080 + r * 0.6)], fill=(40, 160, 220))
    # 각도 계기 (오른쪽 위)
    gx, gy = 880, 340
    d.arc([S(gx - 90), S(gy - 90), S(gx + 90), S(gy + 90)], 300, 360, fill=(200, 200, 195), width=S(10))
    d.line([S(gx), S(gy), S(gx + 80 * math.cos(a)), S(gy - 80 * math.sin(a))], fill=HORN, width=S(10))
    d.ellipse([S(gx - 12), S(gy - 12), S(gx + 12), S(gy + 12)], fill=HORN)
    d.text((S(gx + 20), S(gy + 60)), "서보 %d°" % round(th), font=F_B, fill=INK, anchor="mm")
    if state:
        col = TEAL if state == "펜 올림" else RED
        d.rounded_rectangle([S(780), S(450), S(1020), S(520)], radius=S(12), fill=col)
        d.text((S(900), S(485)), state, font=F_C, fill=(255, 255, 255), anchor="mm")
    # 이름표
    tags = [("SP 판 (고정)", (262, 186), None, "L"),
            ("HV 판 (위아래로)", (40, 600), (282, 620 + y0 + REST), "L"),
            ("어깨 볼트", (60, 740), (314, 760 + y0), "L"),
            ("SG-90 축 + 혼", (40, 1000), (345, 878), "L"),
            ("마커", (720, 720), (662, 720 + my), "R"),
            ("말벌", (hx + 58, 1082), None, "L")]
    n = len(tags)
    for i, (txt, pos, tgt, side) in enumerate(tags):
        al = min(1.0, max(0.0, labels * n - i))
        if al <= 0: continue
        c = tuple(int(BG[k] + (INK[k] - BG[k]) * al) for k in range(3))
        d.text((S(pos[0]), S(pos[1])), txt, font=F_L, fill=c)
        if tgt:
            bb = d.textbbox((S(pos[0]), S(pos[1])), txt, font=F_L)
            sx = bb[2] + S(8) if side == "L" else bb[0] - S(8)
            sy = (bb[1] + bb[3]) // 2
            d.line([sx, sy, S(tgt[0]), S(tgt[1])], fill=c, width=S(2))
    if arrow == "up":
        d.line([S(830), S(860), S(830), S(760)], fill=TEAL, width=S(8))
        d.polygon([(S(812), S(770)), (S(848), S(770)), (S(830), S(735))], fill=TEAL)
    if arrow == "down":
        d.line([S(830), S(760), S(830), S(860)], fill=RED, width=S(8))
        d.polygon([(S(812), S(850)), (S(848), S(850)), (S(830), S(885))], fill=RED)
    if gap_note > 0:
        c = tuple(int(BG[k] + (RED[k] - BG[k]) * gap_note) for k in range(3))
        d.text((S(700), S(985)), "콕! 펜 무게로 찍음", font=F_C, fill=c)
    if caption:
        d.rounded_rectangle([S(40), S(1180), S(1040), S(1320)], radius=S(16), fill=(255, 255, 255), outline=(220, 220, 214), width=S(2))
        lines = caption.split("\n")
        for i, ln in enumerate(lines):
            d.text((S(70), S(1200 + i * 44)), ln, font=F_S, fill=INK)
    return im.resize((W, H), Image.LANCZOS)

def ease(t): return 0.5 - 0.5 * math.cos(math.pi * min(1, max(0, t)))

def encode(name, frames):
    tmp = os.path.join(OUT, "_tmp_" + name + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp],
                         stdin=subprocess.PIPE)
    for im in frames: p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, os.path.join(OUT, name + ".mp4"))
    else: sys.exit("ffmpeg 실패 " + name)

def title_card(big, small):
    im = Image.new("RGB", (S(W), S(H)), BG); d = ImageDraw.Draw(im)
    y = 520
    for ln in big.split("\n"):
        d.text((S(W // 2), S(y)), ln, font=font(FB, 62), fill=INK, anchor="mm"); y += 90
    y += 30
    for ln in small.split("\n"):
        d.text((S(W // 2), S(y)), ln, font=F_S, fill=MUTED, anchor="mm"); y += 50
    return im.resize((W, H), Image.LANCZOS)

def scenes():
    n = lambda s: int(s * FPS)
    # 1 제목
    yield "s1", [title_card("펜 서보 SG-90\n펜을 어떻게 드나?", "말벌 자동 마킹 트랩 · 설명서 D4 · D6")] * n(2.5)
    # 2 부품 이름
    yield "s2", [draw_scene(0, labels=ease(i / n(3.2)), state="펜 내림",
                            caption="지금은 펜 내림 (서보 0°). 혼(주황 날개)이 HV 판의\n파인 홈 모서리 바로 밑에 있어요.") for i in range(n(4.5))]
    # 3 펜 올리기
    fr = []
    for i in range(n(4.5)):
        t = i / FPS; th = 60 * ease((t - 0.5) / 1.4)
        fr.append(draw_scene(th, labels=1, state="펜 올림" if th > 30 else "펜 내림", arrow="up" if 0.3 < t < 2.4 else None,
                             caption="① 서보가 60° 돌면 날개 끝이 HV 모서리를 밀어 올려요.\n   HV · 마커가 SP 홈을 따라 약 11 mm 위로."))
    yield "s3", fr
    # 4 X · Y 이동 (말벌이 펜 밑으로 오는 것처럼)
    fr = []
    for i in range(n(3.5)):
        t = i / FPS; hx = 960 - (960 - 635) * ease((t - 0.3) / 2.0)
        fr.append(draw_scene(60, labels=1, hornet_x=hx, state="펜 올림",
                             caption="② 펜이 떠 있을 때만 X · Y가 움직여요.\n   펜을 말벌 가슴 바로 위로 가져가요."))
    yield "s4", fr
    # 5 찍기: 60 → 12 빠르게, 12 → 0 천천히 (마지막 2 mm)
    fr = []
    for i in range(n(5.5)):
        t = i / FPS
        if t < 0.4: th = 60
        elif t < 1.0: th = 60 - 48 * ease((t - 0.4) / 0.6)
        elif t < 2.8: th = 12 - 12 * ((t - 1.0) / 1.8)
        else: th = 0
        touched = th <= TH_C
        tc = 1.0 + (12 - TH_C) / 12 * 1.8
        dot = min(1, max(0, (t - tc) / 0.3)) if touched else 0
        fr.append(draw_scene(th, labels=1, state="펜 내림" if th < 30 else "펜 올림", arrow="down" if 0.4 < t < 2.8 else None,
                             dot=dot, gap_note=min(1, max(0, (t - tc) / 0.4)) if touched else 0,
                             caption="③ 서보가 내려가면 HV · 마커가 자기 무게로 따라 내려와요.\n   마지막 2 mm는 천천히 → 펜 무게(약 0.31 N)로 콕!"))
    yield "s5", fr
    # 6 다시 올림
    fr = []
    for i in range(n(2.5)):
        t = i / FPS; th = 60 * ease((t - 0.3) / 1.2)
        fr.append(draw_scene(th, labels=1, dot=1, state="펜 올림" if th > 30 else "펜 내림", arrow="up" if 0.2 < t < 1.6 else None,
                             caption="④ 다시 펜을 올려서 원래 자리로 돌아가요."))
    yield "s6", fr
    # 7 정리
    yield "s7", [title_card("정리", "서보 0° = 펜 내림 · 60° = 펜 올림\n혼(날개)이 HV 모서리를 밀어 올리고\n내릴 때는 펜이 자기 무게로 찍어요\n\n⚠ 60° 넘게 들면 마커가 카메라 렌즈에 닿아요 (틈 9.5 mm)\n⚠ 서보를 손으로 억지로 돌리지 마세요")] * n(4.5)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for th, nm, kw in [(0, "p0", dict(labels=1, state="펜 내림", caption="① 테스트 캡션 한 줄\n   두 줄")),
                           (60, "p60", dict(labels=1, state="펜 올림", arrow="up")),
                           (0, "pdot", dict(labels=1, dot=1, gap_note=1, state="펜 내림", arrow="down", caption="③ 서보가 내려가면 HV · 마커가 자기 무게로 따라 내려와요.\n   마지막 2 mm는 천천히 → 펜 무게(약 0.31 N)로 콕!"))]:
            draw_scene(th, **kw).save(os.path.join(OUT, nm + ".png"))
        sys.exit()
    names = []
    for name, frames in scenes():
        encode(name, frames); names.append(name)
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        for nm in names: f.write("file '%s.mp4'\n" % nm)
    tmp = os.path.join(OUT, "_tmp_final.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "list.txt"),
                    "-c", "copy", tmp], check=True)
    os.replace(tmp, os.path.join(OUT, "펜서보_SG90_작동.mp4"))
    print("ok")
