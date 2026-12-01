# -*- coding: utf-8 -*-
"""D5g 동작 애니메이션 준비 (승준 PC FreeCAD 안, CAP-AI-SJ-67, 2026-12-01)
순서: exec 이 파일 → exec D5g_animate_timeline.py → F0·F1·MW·MH·IW·IH 정하고 exec D5g_render_part.py
      → CW 정하고 exec D5g_render_cam.py → 프레임을 Claude 작업 공간으로 → D5g_compose_video.py
원본 FCStd는 열기만 하고 저장·수정 안 함. 사본 문서 'ANIM'에 모양만 복사해서 그 사본만 움직인다.
"""
from pivy import coin
import FreeCAD as App, FreeCADGui as Gui, Part, math, os, builtins

V = App.Vector
SRC_PATH = r"C:\Users\user\Desktop\창의적종합설계\FreeCAD_2026-11-18\D5g_full_SJ1123_플라스틱판_NEMA17.FCStd"
SRC_NAME = "D5g_full_SJ1123_플라스틱판_NEMA17"
OUT = r"C:\Users\user\Desktop\창의적종합설계\애니메이션_2026-12-01"
os.makedirs(OUT, exist_ok=True)
App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("UseNavigationAnimations", False)
SRC = App.getDocument(SRC_NAME) if SRC_NAME in App.listDocuments() else App.openDocument(SRC_PATH)
EXCL_PREFIX = ("G_S1", "G_S2", "G_S3", "F144", "FEED_", "PK_", "LM_", "N11_", "PREF_camera_view", "E00")
EXCL = {"B1b_113", "B1b_114", "B2_111", "B2_114", "B3_112", "B3_113", "P225_x_nut_T8", "XYn101", "XYn102", "B3_116"}
if "ANIM" in App.listDocuments():
    App.closeDocument("ANIM")
A = App.newDocument("ANIM")
for o in SRC.Objects:
    if o.Name in EXCL or o.Name.startswith(EXCL_PREFIX) or not hasattr(o, "Shape") or o.Shape.isNull():
        continue
    f = A.addObject("Part::Feature", o.Name); f.Shape = o.Shape.copy(); f.Label = o.Label
    try:
        so = o.ViewObject; fo = f.ViewObject
        fo.ShapeColor = so.ShapeColor; fo.Transparency = so.Transparency; fo.Visibility = so.Visibility
    except Exception:
        pass
GA = Gui.getDocument("ANIM"); Gui.ActiveDocument = GA

# 움직이는 묶음 (모델 이름 — 그림으로 확인함)
XB = ["PL_YA_PETG", "PL_YB_PETG", "PL_XN_PETG", "B2_110", "B2_112", "B2_113", "B2_115", "PL_YM_PETG", "PL_Ymotor_N17", "PL_Yscrew_T8",
      "PL_Xnut_T8", "PL_XN_M3x6", "XYn114", "PL_Ymotor_M3", "HS_227y_home_switch_Y", "HS_227ys_switch_screws_Y"]          # X 빔 (x)
YC = ["PL_CP_acryl", "B2_116", "PL_Ynut_T8", "PL_CP_M3_nut", "PL_SP_metal", "PL_SV_PETG", "B3_114", "B3_117", "S202s_spacer",
      "XYn99", "XYn100", "P205_z_servo_SG90", "P205s_z_servo_spline"]                                                     # Y 캐리지 (x+y)
PEN = ["B3_115", "P201_marker"]; HORN = ["P205h_z_servo_horn"]
FLOOR = ["V3_P04", "V3_P05", "V3_P06"]
D112 = ["P112_entry_gate_flap", "P112_entry_gate_horn", "P112_entry_gate_servo_spline"]
D176 = ["P176_release_gate_flap", "P176_release_gate_horn", "P176_release_gate_servo_spline"]


def ell(a, b, c, cx):
    s = Part.makeSphere(1.0); m = App.Matrix(); m.scale(a, b, c); s = s.transformGeometry(m); s.translate(V(cx, 0, 0)); return s


# 말벌 (모델에 없음 → 타원체 3개 + 표시 점, 몸길이 약 25 mm, 원점 = 가슴 1 mm 뒤, 머리 −x)
A.addObject("Part::Feature", "HN_head").Shape = ell(2.6, 3.0, 2.6, -6.6)
A.addObject("Part::Feature", "HN_thorax").Shape = ell(4.2, 3.2, 3.0, -1.0)
A.addObject("Part::Feature", "HN_abdomen").Shape = ell(6.5, 3.6, 3.0, 9.2)
A.addObject("Part::Feature", "HN_dot").Shape = Part.makeCylinder(1.4, 0.6, V(-1.0, 0, 2.6))
HN = ["HN_head", "HN_thorax", "HN_abdomen", "HN_dot"]
for nm, c in (("HN_head", (0.55, 0.28, 0.06)), ("HN_thorax", (0.20, 0.13, 0.08)), ("HN_abdomen", (1.0, 0.6, 0.0)), ("HN_dot", (1.0, 1.0, 0.0))):
    GA.getObject(nm).ShapeColor = c
A.recompute()
P0 = {o.Name: o.Placement for o in A.Objects}

HIDE_PREFIX = ("P100", "PREF_", "SJR_", "SJ53C", "SJX", "SJW", "SH1", "SH2", "SJ1", "SJ2", "E01", "E03", "XL1", "XL2", "JK1", "FU1", "SJ_",
               "P101", "P102", "P105", "P104", "P190", "P191", "SJ10", "SJ11", "P173", "DRV", "B2_001", "B2_97", "B2_96")
TRANSP = {"B1_housing": 78, "P176_release_gate_housing": 78, "V3_P00": 86, "V3_P01": 60, "P110_entry_duct": 60, "SW_117": 60,
          "P111_entry_funnel": 50, "P219_cap_cup": 40}
for o in A.Objects:
    vo = GA.getObject(o.Name); vo.Visibility = not o.Name.startswith(HIDE_PREFIX); vo.Transparency = TRANSP.get(o.Name, 0)
for nm, c in (("B1_housing", (0.72, 0.80, 0.90)), ("P176_release_gate_housing", (0.72, 0.80, 0.90)), ("V3_P00", (0.80, 0.85, 0.92)),
              ("P111_entry_funnel", (0.72, 0.80, 0.90)), ("P110_entry_duct", (0.85, 0.9, 0.95)),
              ("P112_entry_gate_flap", (0.95, 0.45, 0.1)), ("P176_release_gate_flap", (0.95, 0.45, 0.1)), ("SW_103", (0.95, 0.45, 0.1)),
              ("P201_marker", (0.95, 0.85, 0.1)), ("V3_P05", (0.97, 0.97, 0.97)), ("CAM_LED", (0.6, 0.6, 0.6))):
    GA.getObject(nm).ShapeColor = c


def rotabout(name, axis, ctr, deg):
    r = App.Rotation(V(*axis), deg); c = V(*ctr)
    return App.Placement(c - r.multVec(c), r).multiply(P0[name])


def set_pose(J):
    """dx·dy = 마커 이동 (대기 자리 75, −40 기준), pz = 펜 높이, horn = 펜 서보 각, fz = 바닥, d112·d176 = 문 각 (0 = 닫힘, −90 = 열림)"""
    dx, dy, pz, hdeg, fz = J["dx"], J["dy"], J["pz"], J["horn"], J["fz"]
    for n in XB: A.getObject(n).Placement = App.Placement(V(dx, 0, 0), App.Rotation()).multiply(P0[n])
    for n in YC: A.getObject(n).Placement = App.Placement(V(dx, dy, 0), App.Rotation()).multiply(P0[n])
    for n in PEN: A.getObject(n).Placement = App.Placement(V(dx, dy, pz), App.Rotation()).multiply(P0[n])
    for n in HORN:
        A.getObject(n).Placement = App.Placement(V(dx, dy, 0), App.Rotation()).multiply(rotabout(n, (1, 0, 0), (85.5, -18.9, 417.9), hdeg))
    for n in FLOOR: A.getObject(n).Placement = App.Placement(V(0, 0, fz), App.Rotation()).multiply(P0[n])
    for n in D112: A.getObject(n).Placement = rotabout(n, (1, 0, 0), (24.75, 29.0, 376.5), J["d112"])
    for n in D176: A.getObject(n).Placement = rotabout(n, (1, 0, 0), (85.25, 20.0, 377.0), J["d176"])
    hx, hy, hz, pitch, yaw, vis, dot = J["hn"]
    r = App.Rotation(V(0, 0, 1), yaw).multiply(App.Rotation(V(0, 1, 0), pitch))
    for n in HN:
        A.getObject(n).Placement = App.Placement(V(hx, hy, hz), r)
        GA.getObject(n).Visibility = bool(vis) and (n != "HN_dot" or bool(dot))
    GA.getObject("CAM_LED").ShapeColor = (1.0, 1.0, 0.75) if J.get("led") else (0.6, 0.6, 0.6)


# 카메라 (정투영, 상자에 맞춤 — 조립 설명서 freecad_asm_setup.py와 같은 방식)
def _norm(v):
    l = math.sqrt(sum(c * c for c in v)); return [c / l for c in v]


def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def _dot(a, b): return sum(x * y for x, y in zip(a, b))


def view_for(d, box, W, H, margin=1.06, up=(0, 0, 1)):
    d = _norm(d); u = _norm([up[i] - _dot(up, d) * d[i] for i in range(3)]); b = [-c for c in d]; r = _cross(u, b)
    xs = []; ys = []; zs = []
    for X in (box[0], box[3]):
        for Y in (box[1], box[4]):
            for Z in (box[2], box[5]):
                p = (X, Y, Z); xs.append(_dot(p, r)); ys.append(_dot(p, u)); zs.append(_dot(p, d))
    cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2; cz = (min(zs) + max(zs)) / 2
    h = max(max(ys) - min(ys), (max(xs) - min(xs)) / (W / H)) * margin
    return {"r": r, "u": u, "d": d, "c": [r[i] * cx + u[i] * cy + d[i] * cz for i in range(3)], "height": h}


def apply_cam(cv):
    v = GA.ActiveView; v.setCameraType("Orthographic")
    r, u, dd = cv["r"], cv["u"], cv["d"]; b = [-x for x in dd]
    M = App.Matrix(r[0], u[0], b[0], 0, r[1], u[1], b[1], 0, r[2], u[2], b[2], 0, 0, 0, 0, 1)
    q = App.Rotation(M).Q; cam = v.getCameraNode()
    cam.orientation.setValue(q[0], q[1], q[2], q[3]); cam.position.setValue(*[cv["c"][i] - dd[i] * 4000 for i in range(3)])
    cam.height.setValue(cv["height"]); cam.focalDistance.setValue(4000); cam.nearDistance.setValue(100.0); cam.farDistance.setValue(9000.0)


builtins.AN = dict(set_pose=set_pose, P0=P0, rotabout=rotabout, view_for=view_for, apply_cam=apply_cam, OUT=OUT)
print("ANIM ready:", len(A.Objects), "objects")
