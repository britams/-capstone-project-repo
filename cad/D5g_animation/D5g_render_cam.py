
# 카메라 화면 (위에서 내려다봄) 프레임만 — 위 단계표 exec 뒤 실행 (CAP-AI-SJ-67)
import FreeCADGui as Gui
OUT = AN["OUT"]; FR = OUT + "\\frames"
GAx = Gui.getDocument("ANIM"); v = GAx.ActiveView
CAMHIDE = ["P180_camera", "CAM_PLATE", "CAM_LED", "SJ53_cam_m2", "B2_96", "V3_P02"]
CAMBOX = (30, -26, 366, 84, 26, 392)
cvc = AN["view_for"]((0, 0, -1), CAMBOX, CW, CW, 1.0, (0, 1, 0))
for n in CAMHIDE:
    GAx.getObject(n).Visibility = False
for i in range(F0, F1):
    AN["set_pose"](pose_at(i / FPS))
    AN["apply_cam"](cvc); v.saveImage(FR + "\\cam_%04d.png" % i, CW, CW, "White")
for n in CAMHIDE:
    GAx.getObject(n).Visibility = True
print("cam", F0, F1)
