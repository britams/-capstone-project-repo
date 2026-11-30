// sim_l298n.cpp — trap_motion.ino 를 X_L298N 1 (플랜B 책상 시연, X만 보유 L298N)로 빌드해 시험 (서현 CAP-AI-62, 2026-11-30)
// 빌드:  zig c++ -std=c++17 -Wall -I. sim_l298n.cpp -o sim_l298n.exe   (run_all.ps1 이 해 줌)
// 세계 = 코일 A(D3 PWM·D7)·B(D11 PWM·D8)의 전류 방향을 읽어 반 걸음 칸(0~7)으로 바꾸고, 칸이 ±1 바뀔 때 모터가 반 걸음 감.
#define X_L298N 1
#include "Arduino.h"
#include "Servo.h"
SIM_DEFINE_GLOBALS
SIM_DEFINE_SERVO
#include "../../design/circuit/firmware/trap_motion/trap_motion.ino"
#include "sim_common.h"

static long mech = 0, swPos = 0;      // 모터 위치 (위치 셈 단위 = 1/100 mm, 반 걸음 = 2)
static int lastPh = 0;
static long badState = 0, jump = 0, lostEn = 0, enHighSamples = 0;

static int coilSign(int pwm, int dir) {   // +1 / 0 / −1, 허용 안 된 조합(예: 100 % 켬) = 9
  if (dir == 0 && pwm == L298N_DUTY) return 1;
  if (dir == 1 && pwm == 255 - L298N_DUTY) return -1;
  if (dir == 0 && pwm == 0) return 0;
  return 9;
}
static int phaseNow() {
  int a = coilSign(g_pins[3], g_pins[7]), b = coilSign(g_pins[11], g_pins[8]);
  for (int i = 0; i < 8; i++) if (HALF[i][0] == a && HALF[i][1] == b) return i;
  return -1;
}
static void world() {
  int ph = phaseNow();
  if (ph < 0) { badState++; return; }
  if (g_pins[12]) enHighSamples++;
  if (ph == lastPh) return;
  int d = (ph - lastPh + 8) % 8;
  if (d == 1) mech += 2; else if (d == 7) mech -= 2; else jump++;
  if (!g_pins[12]) lostEn++;
  lastPh = ph;
}
static double xmm() { return (mech - swPos) / 100.0; }

int main() {
  g_world = world;
  g_dread = [](int p) -> int { if (p == A4) return mech <= swPos ? 0 : 1; return g_pins[p]; };   // A5(Y)는 늘 안 눌림
  mech = swPos + 1500;                // X는 스위치 위 15 mm에서 시작 (MOVE X -10 이 스위치에 안 닿게)

  printf("[0] 켜기 (L298N 모드)\n");
  setup();
  CHECK(t_has(0, "EVT READY trap_motion v0.4 L298N_X"), "READY에 L298N_X");
  CHECK(g_pinmode[3] == OUTPUT && g_pinmode[7] == OUTPUT && g_pinmode[8] == OUTPUT && g_pinmode[11] == OUTPUT && g_pinmode[12] == OUTPUT, "D3·D7·D8·D11·D12 출력");
  CHECK(g_pinmode[A4] == INPUT_PULLUP && g_pinmode[A5] == INPUT_PULLUP, "A4·A5 풀업");
  CHECK(g_pins[12] == 0 && phaseNow() == 0, "켠 직후 EN LOW (코일 꺼짐), 코일 칸 0");

  printf("[1] ZERO X 0 → MOVE X 10 → MOVE X -10 (기본 2 mm/s)\n");
  long m0 = mech;
  size_t m = t_cmd("PEN UP", 10); CHECK(t_wait(m, "DONE PEN UP", 1000), "PEN UP 먼저 (LIMP면 X·Y가 ERR PEN_DOWN — 서보 안 꽂아도 됨)");
  m = t_cmd("ZERO X 0"); CHECK(t_has(m, "OK ZERO"), "OK ZERO");
  m = t_cmd("MOVE X 10", 10); CHECK(t_wait(m, "DONE MOVE X", 8000), "DONE MOVE X 10 (5 s 남짓)");
  CHECK(mech - m0 == 1000, "모터가 +10 mm (반 걸음 500)");
  CHECK(enHighSamples > 0, "도는 동안 EN HIGH");
  t_run(COIL_OFF_DWELL_MS + 20); CHECK(g_pins[12] == 0, "멈추고 20 ms 뒤 EN LOW (HOLD 0)");
  m = t_cmd("MOVE X -10", 10); CHECK(t_wait(m, "DONE MOVE X", 12000), "DONE MOVE X -10 (20 mm 감)");
  CHECK(mech - m0 == -1000, "-10 mm 자리 (MOVE는 절대 위치)");

  printf("[2] 빠르게: SPEED X 400 (25 mm/s) → MOVE X 18 → MOVE X 0\n");
  t_cmd("SPEED X 400");
  m = t_cmd("MOVE X 18", 10); CHECK(t_wait(m, "DONE MOVE X", 3000), "DONE MOVE X 18");
  CHECK(mech - m0 == 1800, "+18 mm, 칸 건너뜀 없음");
  m = t_cmd("MOVE X 0", 10); t_wait(m, "DONE MOVE X", 3000);
  t_cmd("SPEED X 5000");

  printf("[3] HOME X (A4 버튼 = 스위치)\n");
  m = t_cmd("HOME X", 10); CHECK(t_wait(m, "DONE HOME X", 30000), "DONE HOME X");
  m = t_cmd("STATUS"); CHECK(t_has(m, "HOMED=X"), "STATUS HOMED=X");
  CHECK(std::fabs(xmm()) < 0.6, "멈춘 자리 = 스위치 자리 (±0.6 mm)");

  printf("[4] Y는 없음 — 명령은 받지만 핀을 안 건드림\n");
  int d11 = g_pins[11], d9 = g_pins[9], d10 = g_pins[10];
  t_cmd("ZERO Y 0"); m = t_cmd("MOVE Y 5", 10); CHECK(t_wait(m, "DONE MOVE Y", 8000), "DONE MOVE Y");
  CHECK(g_pins[11] == d11 && g_pins[9] == d9 && g_pins[10] == d10, "D9·D10·D11 그대로 (D11 = 코일 B)");

  printf("[5] 전체 동안\n");
  CHECK(badState == 0, "100 % 켬 같은 허용 안 된 코일 조합 없음");
  CHECK(jump == 0, "코일 칸이 늘 이웃 칸으로만 바뀜");
  CHECK(lostEn == 0, "EN 꺼진 채 칸이 바뀐 적 없음");
  return t_summary("sim_l298n");
}
