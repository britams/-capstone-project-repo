# -*- coding: utf-8 -*-
"""
demo_hornet.py — 12/4 시연용: Z 올림 → Pi 카메라 사진 → YOLO 말벌 찾기 → XY 이동
작성: 서현 (Claude), 2026-12-04 새벽.  실행은 반드시 `py` 로 (python 은 다른 버전이라 torch 없음)

[쓰는 법]
  1) 보정(처음 한 번):  py demo_hornet.py calib
  2) 시연:              py demo_hornet.py run
  3) 사진만 시험:        py demo_hornet.py detect     (모터 안 움직임)

[지켜야 할 것]
  - 프로그램을 켜기 전에 XY 판을 손으로 '원점 표시 자리'에 둔다.
    (아두이노는 연결될 때마다 다시 켜지면서 X=0, Y=0, Z=0 으로 센다. 원점이 매번 같아야 보정이 맞음)
  - 아두이노 IDE 의 시리얼 모니터는 닫는다. (같은 COM 포트를 두 프로그램이 같이 못 씀)
  - UNO ① 에는 motor_test.ino 가 올라가 있어야 한다. (x+ x- y+ y- z+ z- ? 0 명령, 한 번 2 mm)
"""
import argparse, json, os, subprocess, sys, time

import cv2
import numpy as np

# ───────── 설정값 (여기만 바꾸면 됨) ─────────
HERE      = os.path.dirname(os.path.abspath(__file__))
PI_HOST   = "chobeol@10.139.111.8"           # 라즈베리파이 SSH 주소
WEIGHTS   = os.path.join(HERE, "best_hornet_v2.pt")   # 학습한 AI 파일 (없으면 v1)
CALIB     = os.path.join(HERE, "calib.json")          # 보정 결과 저장 파일
CROP_BOX  = (1827, 823, 3309, 2305)          # 카메라 1.5 cm 올린 뒤(12/4 04:09) 격자가 학습 사진과 같은 크기·자리로 잘리게 맞춘 상자. 카메라 움직이면 다시 맞춰야 함
# (학습 사진 찍을 때 상자: 1945, 750, 3475, 2280 — 자르기_정보.txt)
CROP_SIZE = 1024                             # 자른 뒤 크기 (학습 사진과 같게)
STEP_MM   = 2.0                              # 펌웨어 명령 한 번에 움직이는 거리
Z_PRESS   = 4                                # 시연 때 z+ 횟수 (4번 = 8 mm, 서현 확인값)
CONF_MIN  = 0.40                             # 이 점수보다 낮은 네모는 무시
MARGIN_MM = 6.0                              # 보정한 범위 밖으로 이만큼 넘어가면 이동 거부 (부딪힘 방지)


# ═════════ 1. 아두이노(UNO ①)와 이야기하는 부분 ═════════
def find_port():
    """아두이노가 꽂힌 COM 포트 이름을 찾아 돌려준다. (예: 'COM5')
    이름에 Arduino / CH340 / USB Serial 이 들어간 포트를 고르고, 없으면 첫 번째 포트."""
    from serial.tools import list_ports
    ports = list(list_ports.comports())
    for p in ports:
        if any(k in (p.description or "") for k in ("Arduino", "CH340", "USB Serial", "USB-SERIAL")):
            return p.device
    if ports:
        return ports[0].device
    sys.exit("❌ 아두이노 포트를 못 찾음. USB 연결과 IDE 시리얼 모니터 닫힘을 확인.")


def open_arduino(port):
    """아두이노와 연결하고 'READY' 인사가 올 때까지 기다린 뒤 연결 통로(ser)를 돌려준다.
    연결하는 순간 아두이노가 다시 켜지므로 X·Y·Z 숫자가 모두 0 이 된다(Z 는 맨 아래로 감)."""
    import serial
    ser = serial.Serial(port, 115200, timeout=0.2)
    t0 = time.time()
    while time.time() - t0 < 6:
        line = ser.readline().decode("utf-8", "replace").strip()
        if line.startswith("READY"):
            print("✅ 아두이노 연결:", port)
            ser.readline()            # 처음 POS 줄은 버림
            return ser
    print("⚠️ READY 인사를 못 받았지만 계속 진행 (이미 켜져 있었을 수 있음)")
    return ser


def send(ser, cmd, timeout=6.0):
    """명령 한 줄(예: 'x+')을 보내고, 아두이노가 'DONE…' / 'ERR…' / 'OK…' 로 답할 때까지 기다린다.
    받은 답 줄을 돌려준다. 시간 안에 답이 없으면 프로그램을 멈춘다(모터 상태를 모르는 채 계속하지 않기 위해)."""
    ser.reset_input_buffer()
    ser.write((cmd + "\n").encode())
    t0 = time.time()
    while time.time() - t0 < timeout:
        line = ser.readline().decode("utf-8", "replace").strip()
        if line.startswith(("DONE", "ERR", "OK")):
            return line
    sys.exit(f"❌ '{cmd}' 명령에 답이 없음. 12 V·비상정지 버튼·USB 확인.")


def read_pos(ser):
    """'?' 를 보내 지금 위치를 묻고 (x_mm, y_mm, z_mm) 숫자 3개로 돌려준다."""
    line = send(ser, "?")
    vals = dict(part.split("=") for part in line.replace("DONE POS", "").split())
    return float(vals["X"]), float(vals["Y"]), float(vals["Z"])


def move_axis(ser, axis, delta_mm):
    """한 축(axis='x' 또는 'y')을 delta_mm 만큼 움직인다.
    펌웨어는 한 번에 2 mm 씩만 가므로, 가장 가까운 2 mm 배수로 반올림해서 x+ / x- 를 여러 번 보낸다."""
    n = int(round(delta_mm / STEP_MM))
    cmd = f"{axis}+" if n > 0 else f"{axis}-"
    for _ in range(abs(n)):
        ans = send(ser, cmd)
        if ans.startswith("ERR"):
            sys.exit(f"❌ {cmd} 거부됨: {ans}")
    return n * STEP_MM


def move_to(ser, x_mm, y_mm):
    """XY 판을 원점 기준 (x_mm, y_mm) 자리로 보낸다. 지금 위치를 읽고 모자란 만큼만 움직인다."""
    cx, cy, _ = read_pos(ser)
    move_axis(ser, "x", x_mm - cx)
    move_axis(ser, "y", y_mm - cy)
    return read_pos(ser)


def z_press(ser, times=Z_PRESS):
    """바닥판(Z)을 z+ 로 times 번 올려 말벌을 격자에 누른다. (4번 = 8 mm)"""
    for _ in range(times):
        send(ser, "z+")
    print(f"⬆️  Z 올림: {read_pos(ser)[2]:.1f} mm")


def z_release(ser):
    """바닥판(Z)을 맨 아래(0 mm)까지 내린다."""
    while read_pos(ser)[2] > 0:
        send(ser, "z-")


# ═════════ 2. 라즈베리파이 카메라로 사진 찍는 부분 ═════════
def capture(out_path):
    """Pi 에 SSH 로 접속해 사진 1장을 찍고, 그 사진을 노트북 out_path 로 바로 받아 온다.
    (비밀번호를 물으면 Pi 비밀번호 입력. 한 번 접속으로 찍기+받기를 같이 해서 비밀번호는 1번만 물음)"""
    remote = ("rpicam-still -n -t 1000 --autofocus-on-capture -o /tmp/demo.jpg >/dev/null 2>&1 "
              "&& cat /tmp/demo.jpg")
    # 비밀번호 없이 들어가려고 Windows 기본 ssh.exe + 12/4 05:04 에 만든 열쇠(id_ed25519)를 직접 지정.
    # (PATH 에 다른 ssh, 예: Git 의 ssh 가 먼저 잡히면 열쇠를 못 찾아 비밀번호를 물었음)
    ssh_exe = r"C:\Windows\System32\OpenSSH\ssh.exe"
    cmd = [ssh_exe if os.path.exists(ssh_exe) else "ssh"]
    key = os.path.expanduser(os.path.join("~", ".ssh", "id_ed25519"))
    if os.path.exists(key):
        cmd += ["-i", key]
    cmd += [PI_HOST, remote]
    with open(out_path, "wb") as f:
        r = subprocess.run(cmd, stdout=f)
    if r.returncode != 0 or os.path.getsize(out_path) < 10000:
        sys.exit("❌ 사진 찍기 실패. Pi 접속·카메라 케이블 확인 (Pi 에서 rpicam-still 직접 시험).")
    print("📷 사진 받음:", out_path)
    return out_path


def crop_for_yolo(path):
    """원본 사진(4608×2592)에서 학습 때와 똑같은 상자(CROP_BOX)만 잘라 1024×1024 로 만든다.
    YOLO 는 학습 때 본 모양과 같아야 잘 찾기 때문에 자르는 위치를 절대 바꾸면 안 된다."""
    img = cv2.imread(path)
    x0, y0, x1, y1 = CROP_BOX
    return cv2.resize(img[y0:y1, x0:x1], (CROP_SIZE, CROP_SIZE), interpolation=cv2.INTER_AREA)


# ═════════ 3. YOLO 로 말벌 찾는 부분 ═════════
def load_model():
    """학습한 AI 파일(best_hornet_v2.pt, 없으면 v1)을 읽어 YOLO 모델을 돌려준다.
    처음 한 번은 인터넷에서 YOLOv5 코드를 내려받으므로 몇십 초 걸린다."""
    os.environ["CUDA_VISIBLE_DEVICES"] = ""   # GPU 를 아예 안 보이게 해서 무조건 CPU 로 (torchvision 이 CPU 전용이라)
    import torch
    w = WEIGHTS if os.path.exists(WEIGHTS) else WEIGHTS.replace("v2", "v1")
    if not os.path.exists(w):
        sys.exit(f"❌ AI 파일이 없음: {w}  (구글 드라이브 hornet_finetune 에서 받아 이 폴더에 넣기)")
    # device="cpu": 이 노트북은 torch 는 GPU용, torchvision 은 CPU용이라 GPU 로 돌리면 NMS 에서 오류남 (12/4 04:20 확인).
    # 사진 1장이라 CPU 로도 1초 안쪽이면 충분.
    model = torch.hub.load("ultralytics/yolov5", "custom", path=w, trust_repo=True, device="cpu").cpu()
    model.conf = CONF_MIN
    print("🧠 AI 불러옴:", os.path.basename(w))
    return model


def find_hornet(model, crop):
    """잘라 낸 사진에서 말벌을 찾는다.
    네모가 여러 개면 점수(conf)가 가장 높은 1개만 쓴다(헛것을 본 네모를 버리기 위해).
    돌려주는 값: (가운데 x 픽셀, 가운데 y 픽셀, 점수, 네모[x0,y0,x1,y1]) / 못 찾으면 None"""
    res = model(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), size=640)
    det = res.xyxy[0].cpu().numpy()          # 각 줄: x0 y0 x1 y1 점수 종류
    if len(det) == 0:
        return None
    x0, y0, x1, y1, conf, _ = det[det[:, 4].argmax()]
    return (x0 + x1) / 2, (y0 + y1) / 2, float(conf), [int(x0), int(y0), int(x1), int(y1)]


def show(crop, hit, title="result", wait=True):
    """찾은 결과를 화면 창에 보여 준다(빨간 네모 + 점수). wait=True 면 아무 키나 누를 때까지 기다림."""
    v = crop.copy()
    if hit:
        cx, cy, conf, b = hit
        cv2.rectangle(v, (b[0], b[1]), (b[2], b[3]), (0, 0, 255), 4)
        cv2.circle(v, (int(cx), int(cy)), 10, (0, 0, 255), -1)
        cv2.putText(v, f"velutina {conf:.2f}", (b[0], max(30, b[1] - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    cv2.imshow(title, cv2.resize(v, (768, 768)))
    cv2.waitKey(0 if wait else 1)


# ═════════ 4. 보정: 사진 픽셀 → 모터 mm 바꾸기 ═════════
def fit_affine(points):
    """보정 점들(사진 픽셀 ↔ 모터 mm)로 '픽셀을 mm 로 바꾸는 식'(2×3 행렬)을 구한다.
    점이 3개 이상이어야 하고, 많을수록 오차가 줄어든다. 각 점의 오차(mm)도 함께 돌려준다."""
    P = np.array([[p["px"][0], p["px"][1], 1.0] for p in points])
    M = np.array([p["mm"] for p in points])
    A, *_ = np.linalg.lstsq(P, M, rcond=None)          # (3×2)
    err = np.linalg.norm(P @ A - M, axis=1)
    return A, err


def px_to_mm(A, u, v):
    """구해 둔 식 A 로 사진 픽셀 (u, v) 를 모터 좌표 (x_mm, y_mm) 로 바꾼다."""
    x, y = np.array([u, v, 1.0]) @ A
    return float(x), float(y)


def click_point(crop, msg):
    """사진 창을 띄우고, 사용자가 마우스로 한 번 누른 곳의 픽셀 좌표(1024 기준)를 돌려준다."""
    pt = []
    def on_mouse(ev, x, y, *_):
        if ev == cv2.EVENT_LBUTTONDOWN:
            pt.append((x * CROP_SIZE / 768, y * CROP_SIZE / 768))
    cv2.imshow(msg, cv2.resize(crop, (768, 768)))
    cv2.setMouseCallback(msg, on_mouse)
    while not pt:
        if cv2.waitKey(50) == 27:          # Esc 누르면 취소
            cv2.destroyWindow(msg); return None
    cv2.destroyWindow(msg)
    return pt[0]


def calibrate(ser):
    """보정 모드. 아래를 3~5번 되풀이해 calib.json 에 저장한다.
      ① 키보드로 x+ / x- / y+ / y- 를 쳐서 펜(표시 끝)을 격자 구멍 하나 바로 위에 맞춘다 → 'ok'
      ② 뜨는 사진에서 그 구멍을 마우스로 누른다
    네 귀퉁이 쪽 구멍 + 가운데 구멍처럼 넓게 퍼진 자리를 고르면 정확해진다."""
    path = capture(os.path.join(HERE, "calib_photo.jpg"))
    crop = crop_for_yolo(path)
    points = []
    while True:
        print(f"\n[보정 점 {len(points)+1}]  x+ x- y+ y- 로 맞추고 'ok', 끝내려면 'end'")
        while True:
            c = input("> ").strip().lower()
            if c in ("x+", "x-", "y+", "y-"):
                print(send(ser, c))
            elif c in ("ok", "end"):
                break
        if c == "end":
            break
        x, y, _ = read_pos(ser)
        px = click_point(crop, "Click the hole under the pen (Esc=cancel)")
        if px:
            points.append({"px": [px[0], px[1]], "mm": [x, y]})
            print(f"  기록: 픽셀 ({px[0]:.0f},{px[1]:.0f}) ↔ 모터 ({x:.1f},{y:.1f}) mm")
    if len(points) < 3:
        sys.exit("❌ 보정 점이 3개보다 적어 저장하지 않음.")
    A, err = fit_affine(points)
    json.dump({"points": points}, open(CALIB, "w"), indent=1)
    print(f"✅ 보정 저장: {CALIB}  (점 {len(points)}개, 평균 오차 {err.mean():.1f} mm, 최대 {err.max():.1f} mm)")
    print("XY 를 원점으로 돌림"); move_to(ser, 0, 0)


# ═════════ 5. 시연 흐름 ═════════
def run(ser):
    """시연 본편: ① Z 4번 올림 → ② Pi 사진 → ③ YOLO 로 말벌 찾기 → ④ 확인 후 XY 이동 → ⑤ 원점 복귀·Z 내림."""
    if not os.path.exists(CALIB):
        sys.exit("❌ calib.json 이 없음. 먼저 'py demo_hornet.py calib' 로 보정.")
    pts = json.load(open(CALIB))["points"]
    A, _ = fit_affine(pts)
    mm = np.array([p["mm"] for p in pts])
    lo, hi = mm.min(0) - MARGIN_MM, mm.max(0) + MARGIN_MM
    model = load_model()

    z_press(ser)                                                    # ①
    crop = crop_for_yolo(capture(os.path.join(HERE, "demo_photo.jpg")))   # ②
    hit = find_hornet(model, crop)                                  # ③
    if not hit:
        print("🔍 말벌을 못 찾음 (점수 0.40 이상 없음)"); show(crop, None); z_release(ser); return
    cx, cy, conf, _ = hit
    x, y = px_to_mm(A, cx, cy)
    print(f"🐝 말벌 발견: 점수 {conf:.2f}, 사진 ({cx:.0f},{cy:.0f}) → 목표 X={x:.1f} mm, Y={y:.1f} mm")
    show(crop, hit, wait=False)
    if not (lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]):
        print("⛔ 목표가 보정 범위 밖이라 움직이지 않음 (부딪힘 방지)"); cv2.waitKey(0); z_release(ser); return
    if input("Enter = 이동 / q = 취소 > ").strip().lower() == "q":
        z_release(ser); return
    print("➡️  도착:", move_to(ser, x, y))                            # ④
    input("Enter = 원점으로 돌아가고 Z 내림 > ")
    move_to(ser, 0, 0); z_release(ser); send(ser, "0")              # ⑤ (0 = XY 힘 빼기)
    print("✅ 끝")


def detect_only():
    """모터 없이 사진 찍기 + 말벌 찾기만 시험한다. (AI 와 카메라만 먼저 확인할 때)"""
    model = load_model()
    crop = crop_for_yolo(capture(os.path.join(HERE, "test_photo.jpg")))
    hit = find_hornet(model, crop)
    print("결과:", "못 찾음" if not hit else f"점수 {hit[2]:.2f}, 가운데 픽셀 ({hit[0]:.0f},{hit[1]:.0f})")
    show(crop, hit)


def main():
    """명령줄에서 모드(calib / run / detect)를 읽어 해당 기능을 실행한다."""
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["calib", "run", "detect"])
    ap.add_argument("--port", help="아두이노 포트 (예: COM5). 안 쓰면 자동으로 찾음")
    a = ap.parse_args()
    if a.mode == "detect":
        detect_only(); return
    ser = open_arduino(a.port or find_port())
    try:
        calibrate(ser) if a.mode == "calib" else run(ser)
    finally:
        cv2.destroyAllWindows(); ser.close()


if __name__ == "__main__":
    main()
