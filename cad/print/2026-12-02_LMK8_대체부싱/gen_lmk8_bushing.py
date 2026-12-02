# LMK8UU 대신 3D 프린트 미끄럼 부싱 (승준, 2026-12-02, CAP-AI-SJ-68)
# 받은 베어링이 LMK12UU (안 12)라 Y 봉 Ø8에 못 씀 → LMK8UU와 바깥 모양을 같게 (날개 25 × 25 × 5, 구멍 4개 17 mm 정사각, 몸통 24 길이)
# → CP 아크릴판 · M3 × 12 나사 · 너트 그대로. 안은 볼 없이 플라스틱이 봉 위를 미끄러짐 (양 끝 7 mm만 닿고 가운데는 비움).
# 실행: python3 gen_lmk8_bushing.py  (manifold3d · trimesh 필요) → 같은 폴더에 STL 2개
import math, os
import numpy as np
import manifold3d as m3
import trimesh

FL, FT = 25.0, 5.0          # 날개 한 변, 두께 (LMK8UU 표준)
CH = 1.5                    # 날개 모서리 따기
HOLE_P = 24 / math.sqrt(2)  # PCD 24 → 정사각 16.97
HOLE_D = 3.7                # LMK 3.5 → FDM은 작게 나와서 0.2 크게
L = 24.0                    # 전체 길이 (LMK8UU)
BODY_D = 14.8               # 몸통 (CP 구멍 Ø15.2에 0.4 여유)
BORE_D = 8.3                # 봉 Ø8 → FDM 구멍은 0.1~0.3 작게 나옴 → 빡빡하면 Ø8 드릴로 손으로 훑기
RELIEF_D = 9.0              # 가운데 비움 (닿는 곳 = 양 끝 7 mm)
CONTACT = 7.0
SEG = 96

def cyl(h, d, z0=0, d2=None):
    c = m3.Manifold.cylinder(h, d / 2, (d2 if d2 else d) / 2, SEG)
    return c.translate((0, 0, z0))

def flange():
    sq = m3.CrossSection.square((FL, FL), center=True)
    cut = m3.CrossSection([[(-FL/2, -FL/2), (-FL/2 + CH, -FL/2), (-FL/2, -FL/2 + CH)]])
    for r in range(4):
        sq = sq - cut.rotate(90 * r)
    f = sq.extrude(FT)
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = f - cyl(FT + 2, HOLE_D, -1).translate((sx * HOLE_P / 2, sy * HOLE_P / 2, 0))
    return f

def bushing():
    b = flange() + cyl(L, BODY_D)
    b = b - cyl(L + 2, BORE_D, -1)
    # 가운데 비움 (45° 경사로 이어서 서포트 없이)
    tz = (RELIEF_D - BORE_D) / 2
    b = b - cyl(L - 2 * CONTACT - 2 * tz, RELIEF_D, CONTACT + tz)
    b = b - cyl(tz, BORE_D, CONTACT, RELIEF_D)
    b = b - cyl(tz, RELIEF_D, L - CONTACT - tz, BORE_D)
    # 구멍 입구 0.6 mm 모따기 (봉 넣기 쉽게 · 첫 층 퍼짐 깎기)
    b = b - cyl(0.6, BORE_D + 1.2, 0, BORE_D)
    b = b - cyl(0.6, BORE_D, L - 0.6, BORE_D + 1.2)
    return b

def to_trimesh(man):
    mesh = man.to_mesh()
    return trimesh.Trimesh(vertices=np.array(mesh.vert_properties)[:, :3], faces=np.array(mesh.tri_verts))

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    one = bushing()
    plate = m3.Manifold()
    pitch = FL + 8
    for i in range(2):
        for j in range(2):
            plate = plate + one.translate((i * pitch, j * pitch, 0))
    for name, man in [("LMK8_대체부싱_PLA_x1.stl", one), ("LMK8_대체부싱_PLA_x4.stl", plate)]:
        t = to_trimesh(man)
        assert t.is_watertight, name
        t.export(os.path.join(here, name))
        print(name, "부피 %.0f mm³" % t.volume, "크기", np.round(t.extents, 2), "물샐틈없음", t.is_watertight)
