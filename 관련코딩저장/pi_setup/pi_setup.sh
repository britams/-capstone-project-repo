#!/bin/bash
# pi_setup.sh — 라즈베리파이 5 (Raspberry Pi OS 64-bit Trixie) 트랩 소프트웨어 설치 + 시험 (서현 Claude, CAP-AI-62, 2026-11-30)
# 순서·설명: design/2026-11-30_라즈베리파이_세팅_서현.md
# 사용 (Pi에서):  bash ~/capstone/관련코딩저장/pi_setup/pi_setup.sh        여러 번 돌려도 됨
set -e
REPO=https://github.com/britams/-capstone-project-repo
DIR=~/capstone

echo "== 1. 패키지 (AI HAT+ = hailo-all, AI 카메라 = imx500-all, 시리얼·영상·컴파일러)"
sudo apt update
sudo apt install -y git build-essential dkms hailo-all imx500-all rpicam-apps \
  python3-serial python3-numpy python3-opencv python3-picamera2

echo "== 2. 레포 받기/최신으로 ($DIR)"
if [ -d "$DIR/.git" ]; then git -C "$DIR" pull --ff-only; else git clone --depth 20 "$REPO" "$DIR"; fi

echo "== 3. 펌웨어 시뮬레이터 빌드 (Pi 시험이 가짜 아두이노로 씀 — 이름은 .exe 그대로)"
cd "$DIR/관련코딩저장/sim"
for n in sim_motion sim_doors sim_l298n; do g++ -std=c++17 -O1 -w -I. "$n.cpp" -o "$n.exe"; done
./sim_motion.exe | tail -1; ./sim_doors.exe | tail -1; ./sim_l298n.exe | tail -1

echo "== 4. Pi 쪽 시험 (진짜 아두이노 없이 ~3분)"
cd "$DIR/관련코딩저장/pi_link"
python3 test_pi_link.py | tail -1
python3 test_process.py | tail -1

echo "== 5. 장치 확인 (설치 뒤 처음이면 재부팅한 다음 다시 돌려야 나옴)"
hailortcli fw-control identify 2>&1 | head -6 || true
rpicam-hello --list-cameras 2>&1 | head -6 || true
ls /dev/ttyACM* 2>/dev/null || echo "(아두이노 USB 안 꽂힘)"
echo "== 끝. 처음 설치였다면: sudo reboot → 다시 bash $0"
