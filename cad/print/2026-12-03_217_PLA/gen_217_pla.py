# 217 X 모터판을 PLA로 (승준, 2026-12-03, CAP-AI-SJ-68)
# 알루미늄 217은 옛 모터 구멍 (23 mm)뿐이라 NEMA17 (31 mm)에 안 맞음 → 준비 작업 1 (손 드릴) 대신 프린트.
# 바깥 44 × 59, 구멍 자리는 cad/print/xy/217_X모터판_알루미늄3T_44x59.dxf + design/2026-11-23_XY모터_NEMA17/plates_2d.json '217' new 그대로.
# 두께만 3 → 5 mm (PLA가 알루미늄보다 약 20배 무르고, 모터 열에 약해서). 옛 23 mm 구멍은 뺌.
# 실행: python3 gen_217_pla.py  (manifold3d · trimesh) → STL 2개 (한글 · 영어 이름)
import os
import numpy as np
import manifold3d as m3
import trimesh

W, H, T = 44.0, 59.0, 5.0
SEG = 96
BOSS = (22.0, 25.0, 22.8)            # 모터 턱 Ø22 → 도면 22.5, 프린트는 0.3 크게
M4 = [(13.0, 50.0), (31.0, 50.0)]    # 레일 M4 (Ø5.5, 도면 그대로)
MOT_D = 3.6                          # M3 (도면 3.4 → 프린트 0.2 크게)
MOT_LOW = [(6.5, 9.5), (37.5, 9.5)]  # 아래 2개 = 둥근머리
MOT_TOP = [(6.5, 40.5), (37.5, 40.5)]  # 위 2개 = 접시머리 (레일 쪽 면 = 출력 때 윗면)
CSK_D = 6.8                          # M3 접시 머리 지름 (90°)

def cyl(x, y, d, h=T + 2, z0=-1, d2=None):
    return m3.Manifold.cylinder(h, d / 2, (d2 if d2 else d) / 2, SEG).translate((x, y, z0))

def plate():
    p = m3.Manifold.cube((W, H, T))
    p = p - cyl(*BOSS[:2], BOSS[2])
    for x, y in M4:
        p = p - cyl(x, y, 5.5)
    for x, y in MOT_LOW + MOT_TOP:
        p = p - cyl(x, y, MOT_D)
    depth = (CSK_D - MOT_D) / 2          # 90° → 깊이 = 반지름 차
    for x, y in MOT_TOP:
        p = p - cyl(x, y, MOT_D, h=depth + 0.01, z0=T - depth, d2=CSK_D + 0.02)
    return p

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    m = plate().to_mesh()
    t = trimesh.Trimesh(vertices=np.array(m.vert_properties)[:, :3], faces=np.array(m.tri_verts))
    assert t.is_watertight
    for name in ("217_X모터판_PLA_5T.stl", "plate217_PLA_5T.stl"):
        t.export(os.path.join(here, name))
    print("부피 %.0f mm³, 크기" % t.volume, np.round(t.extents, 2))
