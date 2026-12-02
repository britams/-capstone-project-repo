# -*- coding: utf-8 -*-
"""12/2 — 프레임 조립 (A장 + E1)만 따로 뽑은 별책. 막대마다 '어느 면에 몇 개' 스프링너트를 미리 넣는지 크게 그린 카드
(끝에서 본 단면 + 면별 띠 + 작은 프레임 그림) 다음에 설명서 단계 쪽.
나중에 3D 프린트 판 (XY 판 덩어리 · 마킹실) · 전자부품 판 (데크 판 · 드라이버 받침 · 파이 선반 · 위판)을 프레임을 풀지 않고 달 수 있게 그 너트까지 넣는다.
재료: data/nut_preload.json (nut_preload.py), data/objects.json, 설명서 spec · 그림. 사용: python3 frame_booklet.py <출력 html> [--no-photo]"""
import os, sys, math
from collections import Counter
import build as B
import nut_manual as NM

ROWS = NM.ROWS
USE = dict(NM.USE)
USE.update({"B1": "데크 판 — 전자부품 올리는 판 (B1)", "B5": "비상 정지 판 (B5)", "D13": "SK08 — XY 판 덩어리 (D13)", "D14": "217 X 모터판 (D14)",
            "D15": "X 원점 팔 (D15)", "D16": "드라이버 보드 받침 (D16)", "E3": "위판 · 카메라 (E3)", "E5": "파이 선반 (E5)", "G": "펌프 걸이 (나중)"})
FRAME = [n for n in NM.OBJ if n.startswith(("P100a_", "P100b_", "P100c_", "P100d_"))]
GROUPS = [g for g in NM.GROUPS if g[0] != "C1"]
COL = NM.COL
WORD = {"z+": "위", "z-": "아래", "y-": "앞", "y+": "뒤", "x-": "왼쪽", "x+": "오른쪽"}

def bbox(p): return NM.OBJ[p]["solids"][0][:6]
def axis(p):
    b = bbox(p); d = [b[3] - b[0], b[4] - b[1], b[5] - b[2]]; return d.index(max(d))

def iso(x, y, z):  # 설명서 그림과 같은 방향 (앞 · 오른쪽이 보임)
    return (0.7071 * x + 0.7071 * y, -(-0.3482 * x + 0.3482 * y + 0.8704 * z))

def mini_frame(cur, group, X0, Y0, Wd, Ht):
    segs = []
    for p in FRAME:
        b = bbox(p); a = axis(p); c = [(b[i] + b[i + 3]) / 2 for i in range(3)]
        e1 = list(c); e2 = list(c); e1[a] = b[a]; e2[a] = b[a + 3]
        segs.append((p, iso(*e1), iso(*e2)))
    xs = [q[0] for _, a1, a2 in segs for q in (a1, a2)]; ys = [q[1] for _, a1, a2 in segs for q in (a1, a2)]
    k = min(Wd / (max(xs) - min(xs)), Ht / (max(ys) - min(ys))) * 0.92
    ox = X0 + Wd / 2 - k * (max(xs) + min(xs)) / 2; oy = Y0 + Ht / 2 - k * (max(ys) + min(ys)) / 2
    out = []
    for p, a1, a2 in sorted(segs, key=lambda s: (s[0] == cur, s[0] in group)):
        col, w = ("#e65100", 1.5) if p == cur else (("#ffcc80", 0.9) if p in group else ("#b0bec5", 0.6))
        out.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%.2f" stroke-linecap="round"/>' % (
            ox + k * a1[0], oy + k * a1[1], ox + k * a2[0], oy + k * a2[1], col, w))
    fx, fy = iso(0, -260, 0)
    out.append('<text x="%.1f" y="%.1f" font-size="2.6" fill="#c62828" font-weight="700" text-anchor="middle">앞</text>' % (ox + k * fx, oy + k * fy))
    return "".join(out)

def faces4(p):
    a = axis(p)
    if a == 0: return dict(top="z+", bot="z-", left="y+", right="y-"), "왼쪽 끝에서 본 모습", ("왼쪽 끝", "오른쪽 끝")
    if a == 1: return dict(top="z+", bot="z-", left="x-", right="x+"), "앞 끝에서 본 모습", ("앞 끝", "뒤 끝")
    return dict(top="y+", bot="y-", left="x-", right="x+"), "위에서 본 모습 (아래 = 앞)", ("아래 끝 (바닥)", "위 끝")

def face_rows(p, f): return [r for r in ROWS if r["prof"] == p and r["face"] == f]

def fname(p, f):
    if p.startswith("P100a_post_"):
        b = bbox(p); c = [(b[i] + b[i + 3]) / 2 for i in range(3)]
        sgn = 1 if c["xyz".index(f[0])] > 0 else -1          # 기둥이 있는 쪽
        inner = (f[1] == "+") != (sgn > 0)                    # 가운데를 보는 면
        return WORD[f] + (" (안쪽)" if inner else " (바깥)")
    return NM.fname(p, f)

def card(no, p, group):
    lay, cap, ends = faces4(p)
    s = ['<svg viewBox="0 0 268 52" class="fcard">', mini_frame(p, group, 0, 1, 44, 50)]
    # 단면 (가운데 x=80)
    cx, cy, h = 80, 27, 9
    s.append('<text x="%d" y="3.6" font-size="2.5" fill="#607d8b" text-anchor="middle">%s</text>' % (cx, cap))
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="#cfd8dc" stroke="#546e7a" stroke-width="0.4"/>' % (cx - h, cy - h, 2 * h, 2 * h))
    for side, f in lay.items():
        rs = face_rows(p, f); n = len(rs)
        kinds = Counter(NM.kind_of(r) for r in rs)
        col = COL["m4"] if kinds.get("m4") else (COL["mount"] if kinds.get("mount") else (COL["brk"] if n else "#b0bec5"))
        sw, sd = 5.4, 3.0
        if side == "top": sx, sy, w_, h_ = cx - sw / 2, cy - h, sw, sd
        elif side == "bot": sx, sy, w_, h_ = cx - sw / 2, cy + h - sd, sw, sd
        elif side == "left": sx, sy, w_, h_ = cx - h, cy - sw / 2, sd, sw
        else: sx, sy, w_, h_ = cx + h - sd, cy - sw / 2, sd, sw
        s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (sx, sy, w_, h_, col if n else "#fff"))
        word = fname(p, f)
        cnt = ("%d개" % n) if n else "0"
        tcol = col if n else "#9e9e9e"
        if side == "top": tx, ty, anc = cx, cy - h - 5.6, "middle"
        elif side == "bot": tx, ty, anc = cx, cy + h + 4.6, "middle"
        elif side == "left": tx, ty, anc = cx - h - 1.8, cy - 0.6, "end"
        else: tx, ty, anc = cx + h + 1.8, cy - 0.6, "start"
        s.append('<text x="%.1f" y="%.1f" text-anchor="%s"><tspan font-size="4.4" font-weight="900" fill="%s">%s</tspan>'
                 '<tspan x="%.1f" dy="3.4" font-size="2.6" fill="#37474f" font-weight="700">%s</tspan></text>' % (tx, ty, anc, tcol, cnt, tx, word))
    # 면별 띠
    a = axis(p); b = bbox(p); L = b[a + 3] - b[a]
    X1, BX0, BX1 = 116, 166, 265; sc = (BX1 - BX0) / L
    order = [lay["top"], lay["bot"], lay["left"], lay["right"]]
    for i, f in enumerate(order):
        y0 = 2 + i * 11.2; rs = face_rows(p, f); n = len(rs)
        c = Counter((r["step"], NM.kind_of(r)) for r in rs)
        spare = any(k != "brk" for (_, k) in c)
        s.append('<rect x="%d" y="%.1f" width="%d" height="9.4" rx="1" fill="%s"/>' % (X1, y0, BX1 - X1 + 1, "#f3e5f5" if n else "#fafafa"))
        s.append('<text x="%.1f" y="%.1f" font-size="3.4" font-weight="900" fill="%s">%s %s</text>' % (X1 + 1.5, y0 + 4.0, "#4a148c" if n else "#9e9e9e",
                 fname(p, f), ("%d개" % n) if n else "— 안 넣음"))
        if n:
            sub = " · ".join(("M4 " if k == "m4" else "") + ("브래킷" if st in NM.BRK else USE[st].split(" (")[0].split(" — ")[0]) + " %d" % m for (st, k), m in c.items())
            s.append('<text x="%.1f" y="%.1f" font-size="2.25" fill="#455a64">%s%s</text>' % (X1 + 1.5, y0 + 7.6, sub, ' <tspan fill="#ef6c00" font-weight="800">+1 예비</tspan>' if spare else ""))
        s.append('<rect x="%d" y="%.1f" width="%d" height="5.4" fill="#cfd8dc" stroke="#90a4ae" stroke-width="0.25"/>' % (BX0, y0 + 2, BX1 - BX0))
        for r in rs:
            t = (r["c"][a] - b[a]) * sc; wdt = max(2.4, 10 * sc)
            s.append('<rect x="%.2f" y="%.1f" width="%.2f" height="4.2" rx="0.5" fill="%s" stroke="#fff" stroke-width="0.3"/>' % (BX0 + t - wdt / 2, y0 + 2.6, wdt, COL[NM.kind_of(r)]))
    s.append('<text x="%d" y="50.6" font-size="2.5" fill="#607d8b">← %s</text><text x="%d" y="50.6" font-size="2.5" fill="#607d8b" text-anchor="end">%s →</text>' % (BX0, ends[0], BX1, ends[1]))
    s.append('</svg>')
    n5 = sum(1 for r in ROWS if r["prof"] == p and r["kind"] != "M4"); n4 = sum(1 for r in ROWS if r["prof"] == p and r["kind"] == "M4")
    sp = sum(1 for f in order if any(NM.kind_of(r) != "brk" for r in face_rows(p, f)))
    head = ('<div class="fch"><span class="nb">%d</span><b>%s</b><span class="fct">M5 %d개%s%s</span></div>' % (
        no, NM.pname(p), n5, (" + M4 %d개" % n4) if n4 else "", (" · 예비 +%d" % sp) if sp else ""))
    return '<div class="fc">%s%s</div>' % (head, "".join(s))

def legend():
    return ('<div class="nlg"><span><i style="background:%s"></i>브래킷 너트 (이 단계에서 바로 씀)</span>'
            '<span><i style="background:%s"></i>나중 부품 너트 — 3D 프린트 판 · 전자부품 판 (지금 넣어 두기)</span><span><i style="background:%s"></i>M4 너트</span>'
            '<span>회색 띠 = 막대 길이, 네모 = 너트 자리</span></div>') % (COL["brk"], COL["mount"], COL["m4"])

def cards_pages(gid, title, sec, profs):
    s = B.steps_by_id[gid]
    for k in range(0, len(profs), 2):
        chunk = profs[k:k + 2]
        part = "" if len(profs) <= 2 else " (%d/%d)" % (k // 2 + 1, math.ceil(len(profs) / 2))
        later = ' — <b style="color:#c62828">XY 덩어리 (D13)를 넣은 뒤</b>' if gid == "E1" else ""
        body = (B.header("N" + gid, "%s 전 — 너트 미리 넣기%s<span class=\"chg nut\">12/2 · 너트 미리 넣기</span>" % (gid, part), "작업대", B.SEC[sec][1],
                         "프레임 조립 별책 · 다음 쪽 설명서 %s (%s)를 하기 전에, 아래 막대마다 면별 개수대로%s" % (gid, s["title"], later)) +
                "".join(card(k + i + 1, p, profs) for i, p in enumerate(chunk)) + legend())
        B.page(body, "step")

def step_page(gid):
    s = dict(B.steps_by_id[gid]); s["warns"] = list(s["warns"]); s["chg"] = "nut"
    s["warns"].insert(0, "#막대를 붙이기 <b>전에</b> 앞 쪽 카드대로 면마다 너트를 넣었는지 센다. 글의 '스프링너트를 홈에 넣어'는 이미 넣어 둔 너트를 볼트 구멍 밑으로 <b>밀어 맞추라</b>는 뜻 (이 너트는 홈 앞에서 넣고 돌리는 식이 아님).")
    B.step_page(s)

def intro():
    PHOTO = ('<div><img class="nphoto" src="r/T_springnut.png"> <span class="nphotocap">받은 너트 — 네모 몸통 + 스프링 판</span></div>'
             if os.path.exists(os.path.join(B.R, "T_springnut.png")) and "--no-photo" not in sys.argv else "")
    # 카드 보는 법 — 예시 카드 (앞 · 갠트리 높이 막대)
    ex = card(5, "P100b_rail_gantry_xm170", NM.GROUPS[0][3])
    rules = ["이 별책 = 설명서 A장 (프레임) + E1 (위 가로대)만. 단계마다 <b>너트 카드 → 설명서 쪽</b> 순서.",
             "산 스프링너트는 <b>막대 끝에서 홈으로 밀어 넣는</b> 식. 가로 막대 (320)는 붙이면 양 끝이 막혀 더는 못 넣는다 → 붙이기 전에 카드의 <b>네 면 모두</b> 센다.",
             "<b>주황 = 나중 부품 너트</b>: XY 판 덩어리 (SK08) · 데크 판 (전자부품) · 드라이버 받침 · 파이 선반 · 위판 · 비상 정지 · X 원점 팔. 지금 안 써도 넣어 둬야 나중에 프레임을 안 푼다 (+1 예비).",
             "XY 판 5장 (YA · YB · YM · XN · SV) 자체는 스프링너트를 안 쓴다 — 종이 판이든 학교 판이든 같다.",
             "너트는 세면서 넣고 띠의 네모 자리로 대략 밀어 둔다. 같은 면 너트끼리는 서로 못 지나간다. 남는 예비는 가운데로.",
             "<b style=\"color:#c62828\">M4 너트</b> (라벨 '30시리즈용')는 A3 전에 오른쪽 · 갠트리 막대 끝에서 하나 밀어 넣어 본다 — 안 들어가면 멈추고 서현에게."]
    tot5 = sum(1 for r in ROWS if r["kind"] != "M4")
    cv = B.load_cam("S_A3"); W, H = cv["W"], cv["H"]
    lab = ['<defs><marker id="dh" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker></defs>']
    for a3, p3, t, col in (((0, -185, 150), (0, -300, 0), "앞 (Y 모터 · 드라이버 보드 쪽)", "#c62828"), ((0, 185, 460), (0, 300, 610), "뒤", "#455a64"),
                           ((-185, 0, 460), (-300, 0, 610), "왼쪽 (비상 정지)", "#455a64"), ((185, 0, 150), (300, 0, 0), "오른쪽 (X 모터)", "#455a64"),
                           ((0, 0, 615), (0, 0, 740), "위", "#455a64")):
        x0, y0 = B.proj(cv, a3); x, y = B.proj(cv, p3)
        lab.append('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f" stroke="%s" stroke-width="7" marker-end="url(#dh)"/>' % (x0, y0, x + (x0 - x) * 0.25, y + (y0 - y) * 0.25, col))
        lab.append('<text x="%.0f" y="%.0f" font-size="46" font-weight="800" fill="%s" text-anchor="middle" dominant-baseline="central" stroke="#fff" stroke-width="10" paint-order="stroke">%s</text>' % (x, y, col, t))
    DIR = '<div class="simg f0img"><img src="r/S_A3.png"><svg class="ov" viewBox="0 0 %d %d">%s</svg></div><div class="cap">면 이름 = 이 방향. 안쪽 = 프레임 가운데를 보는 면.</div>' % (W, H, "".join(lab))
    body = (B.header("F0", '프레임 조립 따로 보기 — 너트를 어느 면에 몇 개<span class="chg nut">12/2 · 너트 미리 넣기</span>', "작업대", B.SEC["A"][1],
                     "조립 설명서 12/2 판에서 프레임 부분 (A1 ~ A5 · E1)만 · 스프링너트 미리 넣기 카드 포함") +
            '<div class="f0"><div><ol class="nrules">%s</ol><div class="f0r">%s%s</div><div class="nsum">전체 M5 %d개 (+ 예비 12) / 산 152 · M4 2개 (+1) / 산 4 — 개수는 FreeCAD 모델의 너트 자리에서 셈, 단계별 합계 = 설명서 부품 상자.</div></div>'
            '<div><div class="exh">카드 보는 법 (예: 앞 · 갠트리 높이 막대)</div>%s'
            '<div class="exn"><b>①</b> 작은 프레임 그림: 주황 굵은 선 = 이 막대. <b>②</b> 단면: 막대를 끝에서 본 모습 — 네 면에 <b>몇 개</b>인지 큰 숫자. '
            '<b>③</b> 면별 띠: 왼쪽에 면 이름 · 개수 · 쓰는 곳, 오른쪽 회색 띠 위 네모 = 너트 자리 (막대 길이 비율 그대로).</div></div></div>') % (
            "".join("<li>%s</li>" % x for x in rules), "<div>" + DIR + "</div>", PHOTO, tot5, ex)
    B.page(body, "step")

EXTRA = NM.EXTRA + """
.fc { border: 0.3mm solid #d1c4e9; border-radius: 1.6mm; padding: 1mm 2mm 0.6mm; margin-bottom: 2mm; background: #fff; }
.fch { display: flex; align-items: center; gap: 1.8mm; font-size: 10.5pt; margin-bottom: 0.4mm; }
.fct { margin-left: auto; font-size: 9pt; color: #4a148c; font-weight: 800; }
.fcard { width: 100%; display: block; }
.f0 { display: grid; grid-template-columns: 0.9fr 1.1fr; gap: 5mm; }
.exh { font-size: 9.5pt; font-weight: 800; color: #4a148c; margin-bottom: 1mm; }
.exn { font-size: 8.6pt; line-height: 1.4; color: #37474f; }
.nphoto { width: 100%; }
.f0r { display: grid; grid-template-columns: 1.5fr 1fr; gap: 3mm; align-items: start; }
.f0img { width: 100%; height: 62mm; }
"""

if __name__ == "__main__":
    B.steps_by_id = {s["id"]: s for s in B.steps}
    intro()
    for gid, title, sec, profs in GROUPS:
        cards_pages(gid, title, sec, profs)
        step_page(gid)
    doc = ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>프레임 조립 따로 보기</title><style>%s\n%s</style></head><body>%s</body></html>'
           % (B.CSS, EXTRA, "".join(B.PAGES)))
    open(sys.argv[1], "w", encoding="utf-8").write(doc)
    print("pages", len(B.PAGES))
