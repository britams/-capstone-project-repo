
# 렌더 (FreeCAD 안): 위 단계표 exec 뒤 실행. F0, F1, W 등은 호출 때 바꿈.
import FreeCADGui as Gui
OUT = AN["OUT"]; FR = OUT + "\\frames"
os.makedirs(FR, exist_ok=True)
MAIN = (-35, -130, 240, 210, 65, 520); DMAIN = (0.9, -1.5, -0.9)
CH = (28, -24, 362, 92, 28, 420); DCH = (0.3, -1.6, -0.35)
cvm = AN["view_for"](DMAIN, MAIN, MW, MH, 1.02); cvi = AN["view_for"](DCH, CH, IW, IH, 1.0)
v = Gui.getDocument("ANIM").ActiveView
meta = []
for i in range(F0, F1):
    t = i / FPS
    J = pose_at(t); AN["set_pose"](J)
    AN["apply_cam"](cvm); v.saveImage(FR + "\\main_%04d.png" % i, MW, MH, "White")
    AN["apply_cam"](cvi); v.saveImage(FR + "\\inset_%04d.png" % i, IW, IH, "White")
    name, real = step_at(t)
    meta.append(dict(i=i, t=round(t, 3), step=name, real=real,
                     J={k: round(J[k], 2) for k in ("dx", "dy", "pz", "fz", "d112", "d176")}))
json.dump(meta, open(FR + "\\frames_%04d_%04d.json" % (F0, F1), "w", encoding="utf-8"), ensure_ascii=False)
print("rendered", F0, F1)
