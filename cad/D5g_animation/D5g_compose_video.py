# -*- coding: utf-8 -*-
"""D5g 애니메이션 프레임(main_*.png, inset_*.png, frames_*.json) → 글자·진행 막대를 붙인 mp4·GIF·정지 그림 (CAP-AI-SJ-67)
실행 (PIL + ffmpeg): python3 D5g_compose_video.py <프레임 폴더> <출력 폴더>
"""
import glob, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
comp = os.path.join(dst, "comp"); os.makedirs(comp, exist_ok=True)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONTB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
f_title = ImageFont.truetype(FONTB, 30, index=1)
f_step = ImageFont.truetype(FONTB, 30, index=1)
f_real = ImageFont.truetype(FONT, 22, index=1)
f_small = ImageFont.truetype(FONT, 18, index=1)
f_lab = ImageFont.truetype(FONTB, 20, index=1)

meta = []
for f in sorted(glob.glob(os.path.join(src, "frames_*.json"))):
    meta += json.load(open(f, encoding="utf-8"))
meta.sort(key=lambda m: m["i"])
N = len(meta); T = meta[-1]["t"]

# 전체 그림: 흰 바탕을 뺀 고정 자르기
box = None
for m in meta[::10]:
    im = Image.open(os.path.join(src, "main_%04d.png" % m["i"])).convert("L")
    bb = im.point(lambda p: 255 if p < 248 else 0).getbbox()
    if bb:
        box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
pad = 10
box = (max(0, box[0] - pad), max(0, box[1] - pad), box[2] + pad, box[3] + pad)

W, H = 1440, 810
LW = 560
IW, IH = 820, 615
steps = []
for m in meta:
    if not steps or steps[-1][0] != m["step"]:
        steps.append([m["step"], m["t"], m["t"]])
    steps[-1][2] = m["t"]

STILLS = {}
for m in meta:
    i = m["i"]
    can = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(can)
    d.text((24, 14), "말벌 자동 마킹 트랩 — 말벌 한 마리 처리 순서 (FreeCAD 설계 모델, 시간은 줄여서 보임)", font=f_title, fill=(25, 25, 25))
    mi = Image.open(os.path.join(src, "main_%04d.png" % i)).convert("RGB").crop(box)
    sc = min(LW / mi.width, (H - 110) / mi.height)
    mi = mi.resize((int(mi.width * sc), int(mi.height * sc)), Image.LANCZOS)
    can.paste(mi, (20 + (LW - mi.width) // 2, 62 + (H - 110 - mi.height) // 2))
    d.text((28, 66), "전체", font=f_lab, fill=(90, 90, 90))
    x0 = W - IW - 24; y0 = 62
    ii = Image.open(os.path.join(src, "inset_%04d.png" % i)).convert("RGB").resize((IW, IH), Image.LANCZOS)
    can.paste(ii, (x0, y0))
    d.rectangle((x0, y0, x0 + IW, y0 + IH), outline=(150, 150, 150), width=2)
    cp = os.path.join(src, "cam_%04d.png" % i)
    if os.path.exists(cp):
        CS = 250
        ci = Image.open(cp).convert("RGB").resize((CS, CS), Image.LANCZOS)
        cx0, cy0 = x0 + IW - CS - 8, y0 + 40
        d.rectangle((cx0 - 3, cy0 - 30, cx0 + CS + 3, cy0 + CS + 3), fill=(40, 40, 40))
        can.paste(ci, (cx0, cy0))
        d.text((cx0 + 6, cy0 - 27), "카메라 화면 (위에서)", font=f_lab, fill="white")
    d.rectangle((x0 + 2, y0 + 2, x0 + 150, y0 + 32), fill="white")
    d.text((x0 + 10, y0 + 4), "마킹실 확대", font=f_lab, fill=(70, 70, 70))
    ty = y0 + IH + 12
    d.text((x0, ty), m["step"], font=f_step, fill=(20, 60, 140))
    if m["real"]:
        d.text((x0, ty + 42), m["real"], font=f_real, fill=(170, 60, 30))
    by = H - 34
    bx0, bx1 = x0, x0 + IW
    d.rectangle((bx0, by, bx1, by + 14), fill=(232, 232, 232))
    for nm, a, b in steps:
        xa = bx0 + (bx1 - bx0) * a / T
        d.line((xa, by - 3, xa, by + 17), fill=(170, 170, 170), width=1)
    xt = bx0 + (bx1 - bx0) * m["t"] / T
    d.rectangle((bx0, by, xt, by + 14), fill=(40, 100, 200))
    d.text((24, H - 34), "노랑 = 마커 · 주황 판 = 문 · 주황 몸 = 말벌 · 노란 점 = 표시", font=f_small, fill=(100, 100, 100))
    p = os.path.join(comp, "c_%04d.png" % i)
    can.save(p)
    key = m["step"][:1]
    STILLS.setdefault(m["step"], (p, i))

FPS = 12
mp4 = os.path.join(dst, "말벌트랩_동작_한마리처리.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(comp, "c_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", mp4], check=True)
gif = os.path.join(dst, "말벌트랩_동작_한마리처리.gif")
pal = os.path.join(dst, "pal.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf", "fps=8,scale=800:-1:flags=lanczos,palettegen=stats_mode=diff", pal], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-i", pal, "-lavfi",
                "fps=8,scale=800:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4", gif], check=True)
os.remove(pal)
# 단계별 정지 그림: 각 단계 가운데 프레임
sd = os.path.join(dst, "단계별_정지그림"); os.makedirs(sd, exist_ok=True)
k = 0
seen = set()
for nm, a, b in steps:
    if nm in seen:
        continue
    seen.add(nm)
    tm = (a + b) / 2
    mm = min(meta, key=lambda m: abs(m["t"] - tm))
    k += 1
    safe = nm.split(" — ")[0].split(" (")[0].replace(" ", "_").replace(":", "").replace("→", "-").replace("·", "")
    Image.open(os.path.join(comp, "c_%04d.png" % mm["i"])).save(os.path.join(sd, "%02d_%s.png" % (k, safe[:30])))
print(N, "frames", os.path.getsize(mp4) // 1024, "KB mp4", os.path.getsize(gif) // 1024, "KB gif", k, "stills")
