# -*- coding: utf-8 -*-
"""12/2 임시 — 학교 프린트 XY 판 5장 (YA·YB·YM·XN·SV) 대신 종이박스로 자를 1:1 도안 (A4 세로 1쪽).
재료: data/xy_plates_2d.json (stl_slice.py로 cad/print/2026-11-23_XY판_프린트_아크릴/*.stl을 두께 가운데·위·아래에서 자른 것).
보는 방향 = STL 위 (+z)에서 내려다본 모습 (뒤집지 않음). ● = 접시머리가 이 면 (STL 위 면), ○ = 반대 면.
사용: python3 cardboard_tpl.py <출력 html>"""
import json, os, sys
B = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(B, "data", "xy_plates_2d.json"), encoding="utf-8"))
LAY = {"YA": (16, 40), "YB": (62, 40), "YM": (106, 40), "SV": (164, 40), "XN": (16, 174)}
FACE = {"YA": ["도안 면 = 안쪽", "(Y 봉 · 캐리지 쪽)"], "YB": ["도안 면 = 안쪽", "(Y 봉 · 캐리지 쪽)"], "YM": ["도안 면 = 앞", "(모터 붙는 면)"],
        "XN": ["면은 부품 (T8 너트 · L 브래킷)을", "대 보고 구멍이 맞는 쪽 — 안 맞으면 뒤집기"], "SV": ["면은 SG-90 · 기둥을 대 보고", "맞는 쪽 (안 맞으면 뒤집기)"]}
NOTE = {
 "YA": "● M4 접시 4 = SC08UU 블록 · ○ M4 접시 2 = Y 봉 끝 · 큰 구멍 Ø9.2 = Y 나사 지나감 (오려 냄) · Ø5.7 = L 브래킷 M5 · 작은 3 = YM 기둥 M3 × 6",
 "YB": "● M4 접시 4 = SC08UU 블록 (그중 2개는 판 끝에서 열림 — 정상) · ○ M4 접시 2 = Y 봉 끝",
 "YM": "● M3 접시 3 = 기둥 (모터 밑, 먼저) · 큰 구멍 Ø22.7 = 모터 둥근 턱 (오려 냄) · 나머지 3 = 모터 M3",
 "XN": "가운데 Ø10.7 = T8 너트 몸통 (오려 냄) · 그 옆 작은 2 = 플랜지 → M3 × 12 + 와셔 + 너트 · Ø5.7 = L 브래킷 M5 · 먼 작은 1 = Y 원점 스위치",
 "SV": "네모 창 = SG-90 몸통 (오려 냄) · 양 끝 작은 2 = 서보 귀 M2 · 나머지 3 = 기둥 M3 × 6",
}
def poly(pts, x0, y0, H, **a):
    d = " ".join("%.3f,%.3f" % (x0 + x, y0 + H - y) for x, y in pts)
    return '<polygon points="%s" %s/>' % (d, " ".join('%s="%s"' % (k.replace("_", "-"), v) for k, v in a.items()))
s = []
for n, (x0, y0) in LAY.items():
    p = P[n]; bx = p["bbox"]; H = bx[3]; ox = x0 - bx[0]
    s.append('<text x="%.1f" y="%.1f" class="nm">%s</text>' % (x0, y0 - 3.5, n))
    fy = y0 + bx[3] + 4.5
    s.append('<text x="%.1f" y="%.1f" class="fc"><tspan x="%.1f">%s</tspan><tspan x="%.1f" dy="3.2">%s</tspan></text>' % (x0, fy, x0, FACE[n][0], x0, FACE[n][1]))
    s.append(poly(p["outer"], ox, y0, H, fill="#fff8e1", stroke="#000", stroke_width="0.45"))
    for h in p["holes"]:
        cx, cy = ox + h["c"][0], y0 + H - h["c"][1]; r = h["d_mid"] / 2
        if not h["circ"]:
            s.append(poly(h["pts"], ox, y0, H, fill="url(#hat)", stroke="#000", stroke_width="0.35"))
            continue
        csk_top = (h["d_hi"] or 0) > h["d_mid"] + 1 or (h["d_hi"] is None and (h["d_lo"] or 99) < h["d_mid"])   # 판 끝에서 열린 접시 (YB)
        csk_bot = (h["d_lo"] or 0) > h["d_mid"] + 1
        if r >= 4.4:
            s.append('<circle cx="%.3f" cy="%.3f" r="%.3f" fill="url(#hat)" stroke="#000" stroke-width="0.35"/>' % (cx, cy, r))
        else:
            if csk_bot:
                s.append('<circle cx="%.3f" cy="%.3f" r="%.3f" fill="none" stroke="#1565c0" stroke-width="0.3" stroke-dasharray="0.8 0.6"/>' % (cx, cy, h["d_lo"] / 2))
            s.append('<circle cx="%.3f" cy="%.3f" r="%.3f" fill="none" stroke="#000" stroke-width="0.2"/>' % (cx, cy, r))
        k = r + 1.8
        s.append('<path d="M%.3f %.3fH%.3fM%.3f %.3fV%.3f" stroke="#d32f2f" stroke-width="0.18"/>' % (cx - k, cy, cx + k, cx, cy - k, cy + k))
        if csk_top:
            s.append('<circle cx="%.3f" cy="%.3f" r="0.9" fill="#d32f2f"/>' % (cx, cy))
        elif csk_bot:
            s.append('<circle cx="%.3f" cy="%.3f" r="0.9" fill="#fff" stroke="#1565c0" stroke-width="0.3"/>' % (cx, cy))
# 메모 (아래)
y = 214
for n in ["YA", "YB", "YM", "XN", "SV"]:
    s.append('<text x="16" y="%.1f" class="nt"><tspan class="b">%s</tspan>  %s</text>' % (y, n, NOTE[n])); y += 5.2
leg = ('<g transform="translate(110 172)"><text x="0" y="0" class="st b">보는 법</text>'
       '<circle cx="2" cy="5" r="0.9" fill="#d32f2f"/><text x="5" y="6.2" class="nt">접시머리가 도안 면 쪽</text>'
       '<circle cx="2" cy="10.5" r="0.9" fill="#fff" stroke="#1565c0" stroke-width="0.3"/><text x="5" y="11.7" class="nt">접시머리가 반대 면 쪽</text>'
       '<path d="M0 16H4M2 14V18" stroke="#d32f2f" stroke-width="0.25"/><text x="5" y="17.2" class="nt">십자 가운데를 송곳으로 뚫기</text>'
       '<rect x="0.3" y="20.5" width="3.4" height="3.4" fill="url(#hat)" stroke="#000" stroke-width="0.3"/><text x="5" y="23.2" class="nt">칼로 오려 내기</text></g>')
s.append(leg)
html = '''<!doctype html><html><head><meta charset="utf-8"><style>
@page { size: 210mm 297mm; margin: 0; } html,body { margin:0; padding:0; }
svg { display:block; width:210mm; height:297mm; font-family:"Noto Sans CJK KR",sans-serif; }
.tt { font-size:5.2px; font-weight:700; } .st { font-size:3.1px; } .nm { font-size:5px; font-weight:700; } .fc { font-size:2.5px; fill:#455a64; }
.nt { font-size:2.75px; } .b { font-weight:700; } .w { font-size:3.1px; fill:#b71c1c; font-weight:700; }
</style></head><body><svg viewBox="0 0 210 297" xmlns="http://www.w3.org/2000/svg">
<defs><pattern id="hat" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="1.6" height="1.6" fill="#eceff1"/><line x1="0" y1="0" x2="0" y2="1.6" stroke="#90a4ae" stroke-width="0.45"/></pattern></defs>
<text x="16" y="16" class="tt">종이박스 판 5장 — 1:1 도안 (12/2 임시, 학교 프린트가 오면 바꿈)</text>
<text x="16" y="22.5" class="st">인쇄는 <tspan class="b">실제 크기 (100 %%)</tspan> — 맨 아래 100 mm 자를 자로 재서 맞는지 먼저. 오려서 박스 (두께 3 mm 쯤, 한 겹)에 풀로 붙이고 함께 자른다.</text>
<text x="16" y="27.5" class="st">골 (주름) 방향은 판의 <tspan class="b">긴 쪽과 나란히</tspan>. 도안 종이는 떼지 말고 둔다 (그 면에 판 이름). 구멍은 십자 가운데를 송곳 · 드라이버로, 나사가 넓히게.</text>
%s
<text x="16" y="243" class="w">조심 ① 나사는 종이가 살짝 눌릴 때까지만 — 세게 조이면 찢어진다.</text>
<text x="16" y="248" class="w">조심 ② 둥근머리 나사 밑엔 와셔. 접시머리엔 와셔 없이 (머리가 튀어나오면 캐리지가 걸림).</text>
<text x="16" y="253" class="w">조심 ③ 5 mm처럼 두꺼운 박스는 쓰지 않는다 — 설명서 나사 길이는 판 3 mm 기준. 젖으면 바로 물러진다.</text>
<g transform="translate(16 268)"><path d="M0 0H100M0 -3V3M50 -2V2M100 -3V3" stroke="#000" stroke-width="0.4" fill="none"/>
<path d="M10 -1.2V1.2M20 -1.2V1.2M30 -1.2V1.2M40 -1.2V1.2M60 -1.2V1.2M70 -1.2V1.2M80 -1.2V1.2M90 -1.2V1.2" stroke="#000" stroke-width="0.25"/>
<text x="0" y="7" class="nt">0</text><text x="48.5" y="7" class="nt">50</text><text x="94" y="7" class="nt">100 mm</text>
<text x="108" y="1" class="nt">← 자로 재서 100 mm가 아니면 인쇄 배율을 고친다</text></g>
<text x="16" y="287" class="fc">말벌 자동 마킹 트랩 · 조립 설명서 12/2 판 부록 2 · 근거: cad/print/2026-11-23_XY판_프린트_아크릴/*.stl (두께 가운데 단면) · 팀 초벌</text>
</svg></body></html>''' % "\n".join(s)
open(sys.argv[1], "w", encoding="utf-8").write(html)
print("ok", sys.argv[1])
