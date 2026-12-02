# -*- coding: utf-8 -*-
"""12/2 — '나중 부품 너트'만 (승준: 알루미늄 프로파일 연결 = 브래킷 너트는 직접 함).
막대를 프레임에 붙이기 전에 넣어 둬야 나중에 3D 프린트 판 (XY 덩어리 SK08 · 마킹실 상자) · 전자부품 판 (데크 판 · 드라이버 받침 · 파이 선반 · 위판) ·
비상 정지 · X 원점 팔 · 217 모터판을 프레임을 안 풀고 단다. 브래킷 너트는 그리지 않는다 (같은 면에 같이 들어가는 곳만 글로 알림).
사용: python3 mount_booklet.py <출력 html> [--no-photo]"""
import os, sys
from collections import Counter
import build as B
import nut_manual as NM
import frame_booklet as FB

ROWS = NM.ROWS
def is_mount(r): return NM.kind_of(r) != "brk" and r["step"] != "C1"   # C1 = 세운 막대 브래킷 (프로파일 연결)
LIST = [("A1 전", "P100b_rail_gantry_xm170"), ("A2 전", "P100b_rail_deck_xp170"), ("A3 전", "P100b_rail_deck_ym170"), ("A3 전", "P100b_rail_gantry_yp170"),
        ("A4 전", "P100c_cross_deck_ym80"), ("A4 전", "P100c_cross_deck_yp80"), ("A5 전", "P100d_gantry_rail_xm18"),
        ("E1 전", "P100c_cross_top_ym80"), ("E1 전", "P100c_cross_top_yp80"), ("언제든 (위 끝 열림)", "V3_P07")]
BARS = [p for _, p in LIST]
COL = NM.COL
NOTE = {"G": "펌프 걸이 144b는 아직 안 삼 — 나중에 달 거면 넣어 둠 (선택)"}

def mrows(p, f=None): return [r for r in ROWS if r["prof"] == p and is_mount(r) and (f is None or r["face"] == f)]
def brk_same_face(p, f): return [r for r in ROWS if r["prof"] == p and r["face"] == f and not is_mount(r)]

def card(no, when, p):
    lay, cap, ends = FB.faces4(p)
    faces = [f for f in (lay["top"], lay["bot"], lay["left"], lay["right"]) if mrows(p, f)]
    H = max(46, 6 + len(faces) * 13.5 + 6)
    s = ['<svg viewBox="0 0 268 %.1f" class="fcard">' % H, FB.mini_frame(p, BARS, 0, 1, 44, 40) if p != "V3_P07" else
         '<text x="22" y="22" font-size="3" text-anchor="middle" fill="#607d8b">데크 위 세운 막대</text>']
    cx, cy, h = 80, 25.5, 9
    s.append('<text x="%d" y="3.6" font-size="2.5" fill="#607d8b" text-anchor="middle">%s</text>' % (cx, cap))
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="#cfd8dc" stroke="#546e7a" stroke-width="0.4"/>' % (cx - h, cy - h, 2 * h, 2 * h))
    for side, f in lay.items():
        rs = mrows(p, f); n = len(rs); m4 = any(r["kind"] == "M4" for r in rs)
        col = COL["m4"] if m4 else (COL["mount"] if n else "#b0bec5")
        sw, sd = 5.4, 3.0
        geo = {"top": (cx - sw / 2, cy - h, sw, sd), "bot": (cx - sw / 2, cy + h - sd, sw, sd), "left": (cx - h, cy - sw / 2, sd, sw), "right": (cx + h - sd, cy - sw / 2, sd, sw)}[side]
        s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (geo + (col if n else "#fff",)))
        tx, ty, anc = {"top": (cx, cy - h - 5.6, "middle"), "bot": (cx, cy + h + 4.6, "middle"), "left": (cx - h - 1.8, cy - 0.6, "end"), "right": (cx + h + 1.8, cy - 0.6, "start")}[side]
        cnt = ("%s%d개" % ("M4 " if m4 else "", n)) if n else "–"
        s.append('<text x="%.1f" y="%.1f" text-anchor="%s"><tspan font-size="%s" font-weight="900" fill="%s">%s</tspan>'
                 '<tspan x="%.1f" dy="3.4" font-size="2.6" fill="#37474f" font-weight="700">%s</tspan></text>' % (
                     tx, ty, anc, "4.6" if n else "3.4", col if n else "#bdbdbd", cnt, tx, FB.fname(p, f)))
    a = FB.axis(p); b = FB.bbox(p); L = b[a + 3] - b[a]
    X1, BX0, BX1 = 112, 172, 265; sc = (BX1 - BX0) / L
    for i, f in enumerate(faces):
        y0 = 4 + i * 13.5; rs = mrows(p, f); n = len(rs); m4 = any(r["kind"] == "M4" for r in rs)
        c = Counter(r["step"] for r in rs)
        s.append('<rect x="%d" y="%.1f" width="%d" height="11.6" rx="1" fill="#fff3e0"/>' % (X1, y0, BX1 - X1 + 1))
        s.append('<text x="%.1f" y="%.1f" font-size="3.8" font-weight="900" fill="#bf360c">%s %s%d개 <tspan fill="#ef6c00" font-size="3">+1 예비</tspan></text>' % (
            X1 + 1.5, y0 + 4.4, FB.fname(p, f), "M4 " if m4 else "", n))
        SHORT = {"D13": "SK08 (XY 덩어리)", "D16": "드라이버 받침", "B1": "데크 판 (전자부품)", "E3": "위판 · 카메라", "E5": "파이 선반", "B5": "비상 정지 판",
                 "D15": "X 원점 팔", "D14": "217 X 모터판", "G": "펌프 걸이 (나중)", "C3": "마킹실 상자"}
        sub = " · ".join("%s %d" % (SHORT[st], k) for st, k in c.items())
        s.append('<text x="%.1f" y="%.1f" font-size="2.4" fill="#455a64">%s</text>' % (X1 + 1.5, y0 + 8.0, sub))
        extra = brk_same_face(p, f)
        if extra:
            s.append('<text x="%.1f" y="%.1f" font-size="2.3" fill="#6a1b9a" font-weight="700">이 면엔 프로파일 연결 브래킷 너트 %d개도 같이 (끝 쪽)</text>' % (X1 + 1.5, y0 + 10.9, len(extra)))
        s.append('<rect x="%d" y="%.1f" width="%d" height="6" fill="#cfd8dc" stroke="#90a4ae" stroke-width="0.25"/>' % (BX0, y0 + 2.8, BX1 - BX0))
        pos = sorted((r["c"][a] - b[a], r) for r in rs)
        for d, r in pos:
            t = d * sc; wdt = max(2.6, 10 * sc)
            s.append('<rect x="%.2f" y="%.1f" width="%.2f" height="4.6" rx="0.5" fill="%s" stroke="#fff" stroke-width="0.3"/>' % (BX0 + t - wdt / 2, y0 + 3.5, wdt, COL[NM.kind_of(r)]))
        cl = []                                   # 가까운 너트끼리 묶어 mm 글씨 (겹치지 않게)
        for d, _ in pos:
            if cl and (d - cl[-1][-1]) * sc < 11: cl[-1].append(d)
            else: cl.append([d])
        for g in cl:
            s.append('<text x="%.2f" y="%.1f" font-size="2.3" text-anchor="middle" fill="#455a64">%s</text>' % (BX0 + sum(g) / len(g) * sc, y0 + 11.6, " · ".join("%d" % round(d) for d in g)))
    yl = 4 + len(faces) * 13.5 + 2.6
    s.append('<text x="%d" y="%.1f" font-size="2.5" fill="#607d8b">← %s (0)</text><text x="%d" y="%.1f" font-size="2.5" fill="#607d8b" text-anchor="end">%s (%d) →</text>' % (
        BX0, yl, ends[0], BX1, yl, ends[1], round(L)))
    s.append('</svg>')
    n5 = sum(1 for r in mrows(p) if r["kind"] != "M4"); n4 = sum(1 for r in mrows(p) if r["kind"] == "M4")
    note = " ".join(NOTE[r] for r in set(x["step"] for x in mrows(p)) if r in NOTE)
    head = ('<div class="fch"><span class="nb">%d</span><b>%s</b><span class="when">%s</span><span class="fct">%s%s</span></div>' % (
        no, NM.pname(p), when, ("M5 %d개" % n5) if n5 else "", (" M4 %d개" % n4) if n4 else ""))
    return '<div class="fc">%s%s%s</div>' % (head, "".join(s), ('<div class="fnote">%s</div>' % note) if note else "")

def intro(num="P0", photo=True):
    PHOTO = ('<img class="nphoto" src="r/T_springnut.png">' if photo and os.path.exists(os.path.join(B.R, "T_springnut.png")) and "--no-photo" not in sys.argv else "")
    rows = []
    for i, (when, p) in enumerate(LIST):
        lay, _, _ = FB.faces4(p)
        for f in (lay["top"], lay["bot"], lay["left"], lay["right"]):
            rs = mrows(p, f)
            if not rs: continue
            m4 = any(r["kind"] == "M4" for r in rs); c = Counter(r["step"] for r in rs)
            rows.append('<tr><td class="n">%d</td><td>%s</td><td><b>%s</b></td><td class="n"><b>%s%d</b> +1</td><td>%s</td><td>%s</td></tr>' % (
                i + 1, NM.pname(p), FB.fname(p, f), "M4 " if m4 else "", len(rs), " · ".join(FB.USE[st] for st in c), when))
    t = ('<table class="mt"><tr><th>#</th><th>막대</th><th>면</th><th>개수</th><th>나중에 다는 것</th><th>넣는 때</th></tr>%s</table>' % "".join(rows))
    tot5 = sum(1 for r in ROWS if is_mount(r) and r["kind"] != "M4"); tot4 = sum(1 for r in ROWS if r["kind"] == "M4")
    rules = ["프로파일끼리 잇는 <b>브래킷 너트는 직접</b> — 이 쪽엔 없다. 여기는 <b>나중 부품 너트만</b>.",
             "산 스프링너트는 막대 끝에서 밀어 넣는 식 → 가로 막대는 프레임에 붙이면 끝이 막힌다. 표의 막대는 <b>붙이기 전에</b> 이 너트까지 넣는다 (+1 예비).",
             "나중 부품 = <b>3D 프린트 판</b> (XY 판 덩어리를 받치는 SK08 · 마킹실 상자) · <b>전자부품 판</b> (데크 판 · 드라이버 받침 · 파이 선반 · 위판) · 비상 정지 · X 원점 팔 · 217 X 모터판 (M4).",
             "XY 판 5장 (YA · YB · YM · XN · SV) 자체는 스프링너트를 안 쓴다.",
             "카드의 띠 아래 숫자 = 막대 끝에서 너트 가운데까지 mm (대략 자리)."]
    body = (B.header(num, '나중 부품 너트 — 막대 붙이기 전에<span class="chg nut">12/2 · 너트 미리 넣기</span>', "작업대", B.SEC["A"][1],
                     "나중에 3D 프린트 판 · 전자부품 판을 프레임을 안 풀고 달기 위한 스프링너트 (브래킷 너트는 따로)") +
            '<div class="p0"><div><ol class="nrules">%s</ol><div class="nsum">합계: M5 %d개 (+ 예비 1개씩) · M4 %d개 (+1) — 막대 %d개</div>%s</div><div>%s</div></div>') % (
            "".join("<li>%s</li>" % x for x in rules), tot5, tot4, len(LIST), PHOTO, t)
    B.page(body, "step")

EXTRA = FB.EXTRA + """
.when { font-size: 8.5pt; font-weight: 800; color: #fff; background: #6a1b9a; border-radius: 1mm; padding: 0.2mm 1.6mm; }
.fnote { font-size: 8pt; color: #bf360c; margin: -0.5mm 0 0.5mm 2mm; }
.p0 { display: grid; grid-template-columns: 0.85fr 1.15fr; gap: 5mm; }
.mt { width: 100%; border-collapse: collapse; font-size: 8.8pt; }
.mt th, .mt td { border: 0.2mm solid #e0e0e0; padding: 0.9mm 1.4mm; text-align: left; vertical-align: top; }
.mt th { background: #fff3e0; }
.mt td.n { text-align: center; white-space: nowrap; }
.nphoto { width: 60%; margin-top: 2mm; border-radius: 1.5mm; }
"""

def make_pages(prefix="P", photo=True):
    intro(prefix + "0", photo)
    per = 3
    for k in range(0, len(LIST), per):
        chunk = LIST[k:k + per]
        body = (B.header("%s%d" % (prefix, k // per + 1), '나중 부품 너트 — 막대별 (%d/%d)<span class="chg nut">12/2 · 너트 미리 넣기</span>' % (k // per + 1, (len(LIST) + per - 1) // per),
                         "작업대", B.SEC["A"][1], "주황 = 나중 부품 너트 · 빨강 = M4 · 브래킷 너트는 안 그림") +
                "".join(card(k + i + 1, w, p) for i, (w, p) in enumerate(chunk)))
        B.page(body, "step")

if __name__ == "__main__":
    B.steps_by_id = {s["id"]: s for s in B.steps}
    make_pages("P")
    doc = ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>나중 부품 너트</title><style>%s\n%s</style></head><body>%s</body></html>'
           % (B.CSS, EXTRA, "".join(B.PAGES)))
    open(sys.argv[1], "w", encoding="utf-8").write(doc)
    print("pages", len(B.PAGES))
