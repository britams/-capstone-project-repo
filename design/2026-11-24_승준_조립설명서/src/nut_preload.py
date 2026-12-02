# -*- coding: utf-8 -*-
"""12/2 — 산 스프링너트가 '홈 끝에서 밀어 넣는' 식이라, 막대를 붙이기 전에 미리 넣을 개수를 CAD에서 셈.
재료: data/objects.json (FreeCAD 모델의 부품 상자 · 덩어리 상자). 결과: data/nut_preload.json"""
import json, os, sys
B = os.path.dirname(os.path.abspath(__file__))
O = {d["name"]: d for d in json.load(open(os.path.join(B, "data", "objects.json"), encoding="utf-8"))}
PROF = [n for n in O if n.startswith(("P100a_", "P100b_", "P100c_", "P100d_"))] + ["V3_P07"]
def bb(n): return O[n]["solids"][0][:6]
def is_tnut(s):
    d = sorted([s[3] - s[0], s[4] - s[1], s[5] - s[2]])
    return 3.8 <= d[0] <= 4.8 and (abs(d[1] - 9.6) < 0.7 or abs(d[1] - 6) < 0.6) and abs(d[2] - 10) < 0.7   # 6각 너트 [4, 8, 8]는 뺌
SRC = {"P100g_tnut_M5_slot6": "corner", "P100g2_tnut_M5_slot6_T이음": "tee", "P100k_tnut_M5_parts": "parts", "B1_112": "D13",
       "XH_bolts": "D15", "SJ11": "D16", "V3_P08": "C3", "V3_P10": "C1", "F144t_tnut_M5_dropin": "G"}
KEYS = json.load(open(os.path.join(B, "data", "keys_bb.json"), encoding="utf-8"))
def inside(c, b, m=0.5): return all(b[i] - m <= c[i] <= b[i + 3] + m for i in range(3))
STEP_OF_GROUP = {}
for n in ["P100b_rail_0_xm170", "P100b_rail_deck_xm170", "P100b_rail_gantry_xm170", "P100b_rail_top_xm170"]: STEP_OF_GROUP[n] = "A1"
for n in ["P100b_rail_0_xp170", "P100b_rail_deck_xp170", "P100b_rail_gantry_xp170", "P100b_rail_top_xp170"]: STEP_OF_GROUP[n] = "A2"
for n in PROF:
    if "_ym170" in n or "_yp170" in n: STEP_OF_GROUP[n] = "A3"
STEP_OF_GROUP.update({"P100c_cross_deck_ym80": "A4", "P100c_cross_deck_yp80": "A4", "P100d_gantry_rail_xm18": "A5",
                      "P100c_cross_top_ym80": "E1", "P100c_cross_top_yp80": "E1", "V3_P07": "C1"})
rows = []
for src, kind in SRC.items():
    for s in O[src]["solids"]:
        if not is_tnut(s): continue
        c = [(s[i] + s[i + 3]) / 2 for i in range(3)]
        d = [s[3] - s[0], s[4] - s[1], s[5] - s[2]]; ax = d.index(min(d))
        hits = [p for p in PROF if inside(c, bb(p))]
        assert len(hits) == 1, (src, c, hits)
        p = hits[0]; pb = bb(p); pc = (pb[ax] + pb[ax + 3]) / 2
        face = "xyz"[ax] + ("+" if c[ax] > pc else "-")
        if kind == "corner":
            if p.startswith("P100a_"):
                step = ("A1" if p in ("P100a_post_1", "P100a_post_2") else "A2") if ax == 0 else "A3"
            else: step = STEP_OF_GROUP[p]
        elif kind == "tee":
            z = c[2]; step = "A4" if z < 300 else ("A5" if z < 500 else "E1")
        elif kind == "parts":
            step = next(st for k, st in [("deck_bolts", "B1"), ("top_bolts", "E3"), ("pi_bolts", "E5"), ("estop_bolts", "B5")] if inside(c, KEYS[k]["bb"], 1.0))
        else: step = kind
        rows.append(dict(prof=p, face=face, step=step, kind=kind, c=[round(v, 1) for v in c]))
# D14: 217 판 M4 스프링너트 2 — objects.json에는 옛 M5 자리라 spec 기준으로 넣음 (오른쪽 갠트리 레일 바깥 +x 면)
rows += [dict(prof="P100b_rail_gantry_yp170", face="x+", step="D14", kind="M4", c=None)] * 2
json.dump(rows, open(os.path.join(B, "data", "nut_preload.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter, defaultdict
cnt = defaultdict(Counter)
for r in rows: cnt[(r["prof"], r["face"])][r["step"] + ("(M4)" if r["kind"] == "M4" else "")] += 1
for k in sorted(cnt): print(k, dict(cnt[k]), sum(cnt[k].values()))
print("total", len(rows), Counter(r["kind"] for r in rows))
