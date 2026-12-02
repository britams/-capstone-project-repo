# -*- coding: utf-8 -*-
"""12/2 — '스프링너트 미리 넣기' 조립설명서식 별책 (그림 + 번호 + 면별 개수).
산 스프링너트는 네모 몸통 + 스프링 판 = 막대 끝에서 밀어 넣는 식 → 막대를 붙이기 전에 면마다 미리.
재료: data/nut_preload.json (nut_preload.py가 CAD 너트 자리에서 셈), r/S_<단계>.png + .json (설명서 그림 · 카메라), r/T_springnut.png (도착 사진 자른 것).
사용: python3 nut_manual.py <출력 html>"""
import json, os, sys
from collections import OrderedDict, Counter
import build as B

ROWS = json.load(open(os.path.join(B.BASE, "data", "nut_preload.json"), encoding="utf-8"))
KB = json.load(open(os.path.join(B.BASE, "data", "keys_bb.json"), encoding="utf-8"))
OBJ = {d["name"]: d for d in json.load(open(os.path.join(B.BASE, "data", "objects.json"), encoding="utf-8"))}
# M4 (217 판) 자리: objects.json엔 옛 M5 자리라 PL_217_M4 상자에서 — 오른쪽 갠트리 막대 바깥 홈 안
m4 = [r for r in ROWS if r["kind"] == "M4"]
bb217 = KB["PL_217_M4"]["bb"]
for r, y in zip(m4, (bb217[1] + 4.5, bb217[4] - 4.5)):
    r["c"] = [177.0, round(y, 1), (bb217[2] + bb217[5]) / 2]

LV = {"0": "바닥", "deck": "데크 높이", "gantry": "갠트리 높이", "top": "맨 위"}
SD = {"xm170": "앞", "xp170": "뒤", "ym170": "왼쪽", "yp170": "오른쪽"}
def pname(p):
    if p.startswith("P100a_post_"): return {"1": "앞 왼쪽 기둥", "2": "앞 오른쪽 기둥", "3": "뒤 오른쪽 기둥", "4": "뒤 왼쪽 기둥"}[p[-1]] + " (610)"
    if p.startswith("P100b_rail_"):
        _, _, lv, sd = p.split("_"); return "%s · %s 막대" % (SD[sd], LV[lv])
    if p.startswith("P100c_cross_"):
        _, _, lv, sd = p.split("_"); return "%s 가로대 (%s쪽)" % ("데크" if lv == "deck" else "위", "앞" if sd == "ym80" else "뒤")
    if p == "P100d_gantry_rail_xm18": return "가운데 갠트리 레일 (100d)"
    return "세운 막대 156"
def fname(p, f):
    base = {"z+": "위", "z-": "아래", "y-": "앞", "y+": "뒤", "x-": "왼쪽", "x+": "오른쪽"}[f]
    if p.startswith("P100b_rail_"):
        inner = {"xm170": "y+", "xp170": "y-", "ym170": "x+", "yp170": "x-"}[p.split("_")[-1]]
        if f[0] == inner[0]: return base + (" (안쪽)" if f == inner else " (바깥)")
    if p.startswith("P100a_post_"): return base + " (안쪽)"
    return base
BRK = {"A1", "A2", "A3", "A4", "A5", "E1"}
USE = {"A1": "브래킷", "A2": "브래킷", "A3": "브래킷", "A4": "데크 가로대 브래킷", "A5": "가운데 레일 브래킷", "E1": "위 가로대 브래킷",
       "B1": "데크 판 (B1)", "B5": "비상 정지 판 (B5)", "C1": "막대 브래킷 (C1)", "C3": "마킹실 상자 (C3)", "D13": "SK08 · XY 덩어리 (D13)",
       "D14": "217 모터판 (D14)", "D15": "X 원점 팔 (D15)", "D16": "드라이버 받침 (D16)", "E3": "위판 (E3)", "E5": "파이 선반 (E5)", "G": "펌프 걸이 (G · 나중)"}
GROUPS = [("A1", "앞 사다리 — 붙이기 전에", "A", ["P100a_post_1", "P100a_post_2", "P100b_rail_0_xm170", "P100b_rail_deck_xm170", "P100b_rail_gantry_xm170", "P100b_rail_top_xm170"]),
          ("A2", "뒤 사다리 — 붙이기 전에", "A", ["P100a_post_4", "P100a_post_3", "P100b_rail_0_xp170", "P100b_rail_deck_xp170", "P100b_rail_gantry_xp170", "P100b_rail_top_xp170"]),
          ("A3", "옆 막대 8개 — 붙이기 전에", "A", ["P100b_rail_0_ym170", "P100b_rail_deck_ym170", "P100b_rail_gantry_ym170", "P100b_rail_top_ym170",
                                        "P100b_rail_0_yp170", "P100b_rail_deck_yp170", "P100b_rail_gantry_yp170", "P100b_rail_top_yp170"]),
          ("A4", "데크 가로대 2개 — 붙이기 전에", "A", ["P100c_cross_deck_ym80", "P100c_cross_deck_yp80"]),
          ("A5", "가운데 갠트리 레일 — 붙이기 전에", "A", ["P100d_gantry_rail_xm18"]),
          ("E1", "위 가로대 2개 — 붙이기 전에", "E", ["P100c_cross_top_ym80", "P100c_cross_top_yp80"]),
          ("C1", "세운 막대 156 — 세우기 전에", "C", ["V3_P07"])]
FORDER = ["z+", "z-", "y-", "y+", "x-", "x+"]
COL = {"brk": "#6a1b9a", "mount": "#ef6c00", "m4": "#c62828"}
def kind_of(r):
    return "m4" if r["kind"] == "M4" else ("brk" if r["step"] in BRK else "mount")

def faces_of(p):
    d = OrderedDict()
    for f in FORDER:
        rs = [r for r in ROWS if r["prof"] == p and r["face"] == f]
        if rs: d[f] = rs
    return d

def prof_center(p):
    b = OBJ[p]["solids"][0][:6]; return [(b[i] + b[i + 3]) / 2 for i in range(3)]

def overlay(gid, profs, cv):
    W, H = cv["W"], cv["H"]; off = {k: v for k, v in B.steps_by_id[gid]["off"].items()} if gid in B.steps_by_id else {}
    el = []
    for i, p in enumerate(profs):
        o = off.get(p, (0, 0, 0))
        for r in ROWS:
            if r["prof"] != p: continue
            x, y = B.proj(cv, [r["c"][j] + o[j] for j in range(3)])
            k = kind_of(r)
            el.append('<circle cx="%.0f" cy="%.0f" r="%d" fill="%s" stroke="#fff" stroke-width="4"/>' % (x, y, 13 if k == "brk" else 15, COL[k]))
    for i, p in enumerate(profs):
        o = off.get(p, (0, 0, 0)); c = prof_center(p)
        x, y = B.proj(cv, [c[j] + o[j] for j in range(3)])
        el.append('<circle cx="%.0f" cy="%.0f" r="30" fill="#1a237e" stroke="#fff" stroke-width="5"/>'
                  '<text x="%.0f" y="%.0f" font-size="36" font-weight="800" fill="#fff" text-anchor="middle" dominant-baseline="central">%d</text>' % (x, y, x, y, i + 1))
    return '<svg class="ov" viewBox="0 0 %d %d">%s</svg>' % (W, H, "".join(el))

def legend():
    return ('<div class="nlg"><span><i style="background:%s"></i>브래킷 너트 (이 장에서 바로 씀)</span>'
            '<span><i style="background:%s"></i>나중 부품 너트 (지금 넣어 두기)</span><span><i style="background:%s"></i>M4 너트 (217 모터판)</span>'
            '<span><i class="b">1</i>막대 번호 (오른쪽 목록)</span></div>') % (COL["brk"], COL["mount"], COL["m4"])

def group_page(gid, title, sec, profs):
    cv = B.load_cam("S_" + gid)
    items = []; tot = Counter()
    for i, p in enumerate(profs):
        lines = []
        for f, rs in faces_of(p).items():
            c = Counter((r["step"], kind_of(r)) for r in rs); parts = []; spare = False
            for (st, k), n in c.items():
                parts.append('<span class="nk" style="background:%s">%d</span> %s' % (COL[k], n, ("M4 · " if k == "m4" else "") + USE[st]))
                tot[k] += n
                spare = spare or k != "brk"
            lines.append('<div class="nf"><b>%s</b> %s%s</div>' % (fname(p, f), " · ".join(parts), ' <span class="nsp">+1 예비</span>' if spare else ""))
        n5 = sum(1 for r in ROWS if r["prof"] == p and r["kind"] != "M4")
        items.append('<div class="ni"><div class="nh"><span class="nb">%d</span><b>%s</b><span class="nt">M5 %d</span></div>%s</div>' % (i + 1, pname(p), n5, "".join(lines)))
    s = B.steps_by_id.get(gid)
    head = '%s %s<span class="chg nut">12/2 · 너트 미리 넣기</span>' % (gid, title) if gid != "C1" else "세운 막대 156 — 세우기 전에<span class=\"chg nut\">12/2 · 너트 미리 넣기</span>"
    sumtxt = "이 쪽 합계: M5 %d개" % (tot["brk"] + tot["mount"]) + (" + M4 %d개" % tot["m4"] if tot["m4"] else "") + (" (예비 따로)" if (tot["mount"] or tot["m4"]) else "")
    body = (B.header("N" + gid, head, "작업대", B.SEC[sec][1], "스프링너트 미리 넣기 · 설명서 %s (%s) 전에" % (gid, s["title"] if s else "")) +
            '<div class="sgrid"><div class="sleft"><div class="simg"><img src="r/S_%s.png">%s</div>%s</div>'
            '<div class="sside"><div class="pbox"><div class="pbt">막대별 · 면별로 미리 넣을 너트</div>%s<div class="nsum">%s</div></div></div></div>') % (
            gid, overlay(gid, profs, cv), legend(), "".join(items), sumtxt)
    B.page(body, "step")

def intro_page():
    # 도착 사진은 공개 레포에 안 올림 (제품 사진 규칙) — 사진 파일이 있을 때만 (승준 PC · 보낸 PDF)
    PHOTO = ('<div><img class="nphoto" src="r/T_springnut.png"> <span class="nphotocap">받은 너트 (디바이스마트 152개) — 네모 몸통 + 스프링 판</span></div>'
             if os.path.exists(os.path.join(B.R, "T_springnut.png")) and "--no-photo" not in sys.argv else "")
    cv = B.load_cam("S_A3"); W, H = cv["W"], cv["H"]
    lab = []
    # (화살표 시작 = 면 가운데, 끝 = 글씨 자리) — 글씨가 프레임 밖에 오게
    for a3, p3, t, col in (((0, -185, 150), (0, -300, 0), "앞 (Y 모터 · 드라이버 보드 쪽)", "#c62828"), ((0, 185, 460), (0, 300, 610), "뒤", "#455a64"),
                           ((-185, 0, 460), (-300, 0, 610), "왼쪽 (비상 정지)", "#455a64"), ((185, 0, 150), (300, 0, 0), "오른쪽", "#455a64"),
                           ((0, 0, 615), (0, 0, 740), "위", "#455a64")):
        x0, y0 = B.proj(cv, a3); x, y = B.proj(cv, p3)
        lab.append('<line x1="%.0f" y1="%.0f" x2="%.0f" y2="%.0f" stroke="%s" stroke-width="7" marker-end="url(#dh)"/>' % (x0, y0, x + (x0 - x) * 0.25, y + (y0 - y) * 0.25, col))
        lab.append('<text x="%.0f" y="%.0f" font-size="46" font-weight="800" fill="%s" text-anchor="middle" dominant-baseline="central" stroke="#fff" stroke-width="10" paint-order="stroke">%s</text>' % (x, y, col, t))
    lab.insert(0, '<defs><marker id="dh" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker></defs>')
    dirsvg = '<svg class="ov" viewBox="0 0 %d %d">%s</svg>' % (W, H, "".join(lab))
    # 밀어 넣는 그림 (옆에서 본 막대 끝 + 너트) — mm 단위 SVG
    how = ('<svg viewBox="0 0 160 70" class="nhow">'
           '<rect x="40" y="20" width="115" height="22" fill="#cfd8dc" stroke="#546e7a" stroke-width="0.6"/>'
           '<rect x="40" y="26" width="115" height="10" fill="#eceff1" stroke="#90a4ae" stroke-width="0.4" stroke-dasharray="1.5 1"/>'
           '<text x="98" y="17" font-size="5" text-anchor="middle" fill="#37474f">2020 막대 — 홈 (속이 빈 길)</text>'
           '<rect x="14" y="27.5" width="14" height="7" rx="0.8" fill="#9e9e9e" stroke="#424242" stroke-width="0.5"/>'
           '<path d="M12 27.5 Q21 21 30 27.5" fill="none" stroke="#6a1b9a" stroke-width="1.2"/>'
           '<circle cx="21" cy="31" r="1.6" fill="#fff" stroke="#424242" stroke-width="0.4"/>'
           '<path d="M31 31 H44" stroke="#6a1b9a" stroke-width="1.6" marker-end="url(#ah)"/>'
           '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="#6a1b9a"/></marker></defs>'
           '<text x="21" y="47" font-size="4.6" text-anchor="middle" fill="#4a148c" font-weight="700">끝에서 밀어 넣기</text>'
           '<text x="21" y="53" font-size="3.8" text-anchor="middle" fill="#37474f">스프링 판 = 홈 바닥 쪽</text>'
           '<rect x="62" y="28.5" width="12" height="5" rx="0.6" fill="#9e9e9e" stroke="#424242" stroke-width="0.4"/>'
           '<rect x="98" y="28.5" width="12" height="5" rx="0.6" fill="#9e9e9e" stroke="#424242" stroke-width="0.4"/>'
           '<path d="M77 31 H95" stroke="#78909c" stroke-width="0.8" stroke-dasharray="1.2 0.8" marker-end="url(#ah2)"/>'
           '<defs><marker id="ah2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="#78909c"/></marker></defs>'
           '<text x="86" y="52" font-size="4.2" text-anchor="middle" fill="#37474f">홈 안에서 밀면 움직인다 — 너트끼리는 못 지나감</text>'
           '<text x="155" y="62" font-size="4.2" text-anchor="end" fill="#b71c1c" font-weight="700">✕ 홈 앞에서 넣고 90° 돌리기 — 이 너트는 안 됨</text></svg>')
    rules = ["가로 막대 (320)는 프레임에 붙으면 <b>양 끝이 막혀서 더는 못 넣는다.</b> 빠뜨리면 그 막대를 빼야 한다 → 붙이기 전에 다음 쪽 그림대로 <b>모든 면에</b>.",
             "기둥 (610)은 위 끝이 열려 있어 나중에도 넣을 수 있지만, 이미 볼트를 조인 너트는 못 지나간다 — 기둥도 미리 넣는 게 편하다.",
             "보라 점 = 그 장에서 바로 쓰는 브래킷 너트, <b>주황 점 = 나중 부품 너트</b> (데크 판 · SK08 · 위판 · 파이 선반 …). 주황은 지금 안 써도 꼭 넣어 둔다 (+1 예비).",
             "너트는 세면서 넣고, 대략 점 자리로 밀어 둔다. 남는 예비는 가운데로 밀어 두면 걸리지 않는다.",
             "<b>XY 판 5장 (YA · YB · YM · XN · SV)은 스프링너트를 안 쓴다</b> — 종이 판이든 학교 판이든 이 표는 같다.",
             "<b style=\"color:#c62828\">M4 너트</b> (봉지 라벨 '30시리즈용')는 A3 전에 오른쪽 · 갠트리 막대 끝에서 하나 밀어 넣어 본다 — 안 들어가면 멈추고 서현에게."]
    tot5 = sum(1 for r in ROWS if r["kind"] != "M4"); tot4 = sum(1 for r in ROWS if r["kind"] == "M4")
    body = (B.header("N0", '스프링너트는 막대 끝에서 밀어 넣는다<span class="chg nut">12/2 · 너트 미리 넣기</span>', "작업대", B.SEC["A"][1], "스프링너트 미리 넣기 · 별책 (12/2) — 설명서 \'기본 기술\'의 \'90° 돌리기\' 대신") +
            '<div class="n0"><div><div class="simg n0img"><img src="r/S_A3.png">%s</div><div class="cap">면 이름 = 이 방향 (설명서 3쪽 \'방향\'과 같음). 막대의 안쪽 = 프레임 가운데를 보는 면.</div></div>'
            '<div><div class="n0top">' + PHOTO + '<div>%s</div></div>'
            '<ol class="nrules">%s</ol><div class="nsum">전체: M5 %d개 (+ 예비 12) — 산 것 152 · M4 %d개 (+ 예비 1) — 산 것 4. 개수는 FreeCAD 모델의 너트 자리에서 셈 · 단계별 합계가 설명서 부품 상자와 같음.</div></div></div>') % (
            dirsvg, how, "".join("<li>%s</li>" % x for x in rules), tot5, tot4)
    B.page(body, "step")

EXTRA = """
.nlg { display: flex; flex-wrap: wrap; gap: 2mm 5mm; font-size: 8.4pt; margin-top: 2mm; color: #37474f; }
.nlg i { display: inline-block; width: 3.4mm; height: 3.4mm; border-radius: 50%; vertical-align: -0.6mm; margin-right: 1.2mm; border: 0.4mm solid #fff; box-shadow: 0 0 0 0.2mm #90a4ae; }
.nlg i.b { background: #1a237e; color: #fff; font-style: normal; font-size: 6.5pt; font-weight: 800; text-align: center; line-height: 3.4mm; width: 4mm; height: 4mm; }
.ni { border-bottom: 0.2mm solid #e0e3e7; padding: 1.2mm 0; }
.ni:last-child { border-bottom: 0; }
.nh { display: flex; align-items: center; gap: 1.6mm; font-size: 9.4pt; }
.nh .nt { margin-left: auto; font-size: 8pt; color: #607d8b; font-weight: 700; }
.nb { background: #1a237e; color: #fff; border-radius: 50%; width: 5mm; height: 5mm; font-size: 8pt; display: inline-flex; align-items: center; justify-content: center; font-weight: 800; flex: none; }
.nf { font-size: 8.6pt; line-height: 1.35; padding-left: 6.6mm; }
.nk { display: inline-block; min-width: 4.2mm; text-align: center; color: #fff; font-weight: 800; border-radius: 0.8mm; padding: 0 0.8mm; font-size: 8pt; }
.nsp { color: #ef6c00; font-weight: 800; font-size: 8pt; }
.nsum { margin-top: 2mm; font-size: 8.6pt; font-weight: 700; color: #4a148c; background: #f3e5f5; border-radius: 1.2mm; padding: 1.4mm 2mm; }
.n0 { display: grid; grid-template-columns: 1.05fr 1fr; gap: 5mm; }
.n0img { width: 100%; height: 104mm; }
.n0top { display: grid; grid-template-columns: 1fr; gap: 2mm; }
.nphoto { width: 46%; border-radius: 1.5mm; border: 0.3mm solid #cfd8dc; }
.nphotocap { font-size: 8pt; color: #607d8b; }
.nhow { width: 100%; }
.nrules { font-size: 8.8pt; line-height: 1.35; padding-left: 5mm; margin: 1.5mm 0; }
.nrules li { margin-bottom: 1mm; }
"""

if __name__ == "__main__":
    B.steps_by_id = {s["id"]: s for s in B.steps}
    intro_page()
    for g in GROUPS:
        group_page(*g)
    doc = ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>스프링너트 미리 넣기</title><style>%s\n%s</style></head><body>%s</body></html>'
           % (B.CSS, EXTRA, "".join(B.PAGES)))
    open(sys.argv[1], "w", encoding="utf-8").write(doc)
    print("pages", len(B.PAGES))
