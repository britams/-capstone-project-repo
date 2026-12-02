# -*- coding: utf-8 -*-
"""12/2 — 'A0 스프링너트 미리 넣기' 쪽만 따로 1장 PDF용 HTML로 (글씨 조금 크게). 사용: python3 nut_sheet.py <출력 html>"""
import sys
import build as B
B.nut_page()
EXTRA = ".np table { font-size: 8.2pt; } .nphow { font-size: 8.6pt; line-height: 1.3; } .np th, .np td { padding: 0.5mm 1.2mm; }"
doc = ('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>스프링너트 미리 넣기</title><style>%s\n%s</style></head><body>%s</body></html>'
       % (B.CSS, EXTRA, "".join(B.PAGES)))
open(sys.argv[1], "w", encoding="utf-8").write(doc)
print("ok", len(B.PAGES))
