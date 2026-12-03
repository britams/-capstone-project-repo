// trap_motion.ino — UNO 1 (움직임): 바닥 F mightyZAP, 마커 X·Y 스텝 (DRV8825), 펜 서보, 원점 스위치 2 — v0.4c
// v0.4c (서현 Claude, CAP-AI-62, 2026-12-02): X·Y 핀을 X2 STEPPER 쉴드 인쇄대로 (X 5·4·8, Y 6·7·9). 명령·응답 그대로
// v0.3 (서현 Claude, CAP-AI-62, 2026-11-17): X·Y를 28BYJ-48 코일 4선 → LM-NK1134 + DRV8825 STEP·DIR·EN (서현 11/17 13시 핀),
//   1/4 스텝 400 걸음/mm (design/2026-11-16_XY_튜닝_체크리스트.md 3장), 스프링 146 서지 띠 거부 없앰 (11/14 mightyZAP으로 스프링 없음)
// v0.4 (서현 Claude, CAP-AI-62, 2026-11-24): X·Y 모터 LM-NK1134 (리드 2) → NEMA17 + T8 리드 8 일체형 (승준 11/23, 내써팝)
//   → 1/4 스텝 100 걸음/mm. 걸음 간격 값을 4배로 (속도 mm/s는 그대로: 기본 2, 최대 25, 원점 다시 닿기 1). 핀·명령·응답은 그대로
// v0.4b (서현 Claude, CAP-AI-62, 2026-11-30 플랜B): DRV8825가 오기 전 책상 시연용 — X_L298N 1이면 X를 보유 L298N으로 (아래 'L298N' 절).
//   기본 0 = DRV8825 그대로. 명령·응답·mm 단위 같음. 배선: design/2026-11-30_플랜B_책상데모_X축_배선_서현.md
// (11/10 밤, CAP-AI-60) 교수님 피드백 '로드셀은 과함' → HX711·로드셀 없앰. 스프링 146(k 103.6 N/m)이 4.8 mm 눌리면(0.5 N)
//   축 147의 걸쇠가 누름 스위치(KW11, NC 접점)를 누름 → 멈춤. 힘은 스위치 자리로 정함 (저울로 한 번 맞춤)
// 작성: 서현 (Claude, CAP-AI-40, 2026-11-08). 바탕: control/firmware/trap_controller/trap_controller.ino v0.1 (승준 SJ-19)
// 사양: design/2026-11-06_펌웨어_변경요청_서현.md 1장, 핀 원본: design/circuit/circuit.py 11/17 판 (검사 통과)
// ※ 승준 control/ 은 고치지 않음. 승준이 동의하면 control/firmware/ 로 옮긴다.
//
// (11/14, CAP-AI-62) 바닥 F = mightyZAP D7-6PT-3 리니어 서보 (PWM 900~2100 µs = 행정 0~26 mm, 스스로 위치 유지).
//   스테핑·원점 스위치·누름 스위치 없음. F 좌표 = 쉼 자리(행정 8 mm, 바닥 윗면 z 370) 위 mm. 누름 = F 10 (행정 18, 격자 아랫면까지 5 mm).
//   위치를 되읽지 못하므로 '도착'은 시간으로 셈 (F_UM_PER_MS — 미검증, 실측으로 맞춤). 힘 제한은 나중에 (지금은 거리로만).
// 핀 (UNO 1 + 센서 쉴드 1, 10/18)
//   F 바닥 승강 301 : D2 (mightyZAP PWM, 전원 7.4 V = XL4015 ②)   D3 D4 D5 예비
//   X 마커 X   215 : D5 STEP · D4 DIR · D8 EN   → X2 STEPPER 쉴드 MOTOR-1 (DRV8825, EN LOW = 켬)
//   Y 마커 Y   209 : D6 STEP · D7 DIR · D9 EN   → X2 STEPPER 쉴드 MOTOR-2        D10~D13 예비
//   (12/2 서현: ARD200928 = YwRobot X2 STEPPER Driver Shield, UNO 위에 끼움 — 핀은 쉴드 인쇄대로. 그 전 D6~D11)
//   PEN 펜 서보 205 : A0  (SG90, 전원 +5V_B)
//   A1 A2 A3 예비 (11/14 누름 스위치·F 원점 스위치 없앰)
//   원점 X / Y : A4 / A5  (VLT-SM006, INPUT_PULLUP, 눌리면 LOW [받고 확인])
//
// 시리얼 115200, 한 줄 = 명령 하나 (대문자로 바꿔 읽음)
//   응답: OK ... (접수) / ERR <이유> / DONE ... (끝) / EVT ... (사건)
//   PING                         → OK PONG
//   STATUS                       → OK STATUS F=<mm> X=<mm> Y=<mm> MOVING=<FXY|-> HOMED=<FXY|-> PEN=<UP|DOWN|MOVING|LIMP> SW=<FXY 눌림 1/0, F는 늘 0>
//   HOME <F|X|Y>                 → OK HOME <축>, 끝나면 DONE HOME <축> <찾을 때까지 걸음> | ERR HOME <축> NOSWITCH | ERR HOME <축> STUCK
//                                  (F: 서보를 붙이고 F 0으로 보냄, 행정 전체 시간 뒤 DONE HOME F 0)
//   MOVE <F|X|Y> <mm>            → OK MOVE <축> <mm>, 끝나면 DONE MOVE <축> <mm>   (HOME/ZERO 전에는 ERR NOT_HOMED, 펜 DOWN이면 X·Y와 F 올리기는 ERR PEN_DOWN)
//   STOP                         → OK STOP (HOME 중이면 HOME도 멈춤 → ERR HOME <축> STOPPED)
//   ZERO <X|Y> <mm>              현재 위치를 <mm>로 (스위치 고장일 때 손으로) → OK ZERO, 그 축은 HOMED (F는 ERR AXIS_F)
//   SPEED <X|Y> <us>             걸음 간격 (기본 5000 = 2 mm/s, 최소 400 = 25 mm/s → ERR SPEED_MIN) (F는 ERR AXIS_F)
//   LIMIT <F|X|Y> <min> <max>    소프트 한계 mm (F는 0 ~ F_HARD_MAX 안에서만)
//   HOLD <F|X|Y> <0|1>           멈춘 뒤 코일 전류 = DRV8825 EN (기본 모두 0 = 끔). F는 받기만 함 (서보가 스스로 유지)
//   PRESS <g> [<mm>]             → OK PRESS, DONE PRESS <mm> <g>  — (11/14) 바닥을 F_PRESS_MM(또는 <mm>)까지 올림.
//                                  g는 기록용 (힘 감지 없음, 거리로만). DONE PRESS LIMIT는 이제 안 나옴
//   PEN <UP|DOWN>                → OK PEN, 끝나면 DONE PEN UP|DOWN. DOWN은 2단계(마지막 구간 ≤ 60 °/s). X·Y가 움직이면 ERR XY_MOVING
//   SERVO PEN <deg>              각도 직접 (보정용) → OK SERVO
//   SETDOOR PEN <위> <아래>       펜 각도 보정 (전원 끄면 사라짐) → OK SETDOOR
//   WATCHDOG <s>                 s초 명령 없으면 정지·펜 들기 (0 = 끔)
//
// 안전 규칙 (AI 판단, 서현 위임 — CAP-AI-40)
//   - X·Y는 펜이 UP일 때만 움직인다 (MOVE·HOME 모두). 펜이 캡 컵에 꽂힌 채 끌리지 않게. → ERR PEN_DOWN
//   - 켤 때 펜 서보를 붙이지 않는다 (LIMP). Pi가 PEN UP을 먼저 보낸다. 서보 1개뿐이라 켤 때 전류 문제 없음.
//   - R1 (검토 CAP-AI-42) → R1′ (CAP-AI-48): 펜이 DOWN이고 마킹실 위(Y > -20.5)면 F를 올리는 MOVE 거부 (ERR PEN_DOWN).
//     펜이 대기 자리 캡 컵에 꽂혀 있으면 F 올리기 허용 (재방문 말벌 급이 높이로). PRESS는 언제나 펜 UP일 때만. F 내리기·HOME F는 언제나.
//   - 스위치 쪽으로 MOVE 하다가 원점보다 0.5 mm 넘게 위에서 스위치가 눌리면 걸음을 잃은 것 → 그 축 정지, HOMED 지움, EVT SWITCH <축> <mm>
//   - 마지막 걸음 뒤 코일(EN)은 COIL_OFF_DWELL_MS(20 ms) 뒤에 끈다 (CAP-AI-44, 시뮬레이터가 찾음): 이전 코드는 도착한 loop에서 걸음 코일을 켜자마자 꺼서
//     모터가 마지막 반걸음(약 2 µm)을 돌 시간이 없고, 이동마다 쌓여 위치가 틀어질 수 있음. v0.1(승준)에도 같은 구조. 실물 효과는 미검증.
//   - 원점 위치는 LIMIT와 따로 상수(HOME_*_MM)로 둔다 (LIMIT를 바꿔도 스위치 자리는 그대로)

#include <Servo.h>

// ---------------- 값 (미검증은 실물에서 맞춤) ----------------
#define STEPS_PER_MM      100.0f    // X·Y: 200 걸음/회전 × 1/4 스텝 (M0 L·M1 H·M2 L) ÷ T8 리드 8 mm (v0.4, 11/24) — 튜닝표 3장에서 실측
#define STEPS_PER_MM_F    1000.0f   // F (11/14): '걸음' = µm (위치 셈 단위일 뿐, 스테핑 아님)
#define F_PIN             2
#define F_US_MIN          900       // mightyZAP PWM: 900 µs = 행정 0, 2100 µs = 26 mm [확실 — 판매처 사양]
#define F_US_MAX          2100
#define F_STROKE_MM       26.0f
#define F_REST_STROKE_MM  8.0f      // F 0 = 행정 8 mm (쉼, 바닥 윗면 z 370) — cad/lift_v3.py S_REST
#define F_PRESS_MM        10.0f     // 누름 = 행정 18 mm (바닥 윗면 z 380, 격자 아랫면 385) — 인터페이스 정의서 구동기 1
#define F_HARD_MAX        12.0f     // LIMIT F 위 끝 최대: 바닥이 격자(F 15)에 3 mm 앞 (AI 판단, 서현 위임)
#define F_UM_PER_MS       25        // 25 mm/s로 셈 — 판매처 무부하 36 mm/s보다 느리게 [추측 — 미검증, 실측으로 맞춤]
#define F_SETTLE_MS       150       // 도착 뒤 더 기다림 [추측 — 미검증]
#define HALF_US_DEFAULT   5000UL   // 걸음 간격 µs = 2 mm/s (튜닝표 6장 시작값, v0.4 리드 8)
#define HALF_US_MIN       400UL    // 25 mm/s (v0.4 리드 8 — 리드 2 때 100 µs와 같은 속도) [추측 — 튜닝표 6장]
#define HOME_SLOW_US      10000UL  // 원점 다시 닿을 때 1 mm/s (튜닝표 5장, v0.4 리드 8)
#define STEP_PULSE_US     2        // DRV8825 STEP HIGH 최소 1.9 µs
#define HOME_BACKOFF_MM   1.0f     // 사양: 1 mm 물러났다 다시
#define HOME_MARGIN_MM    4.0f     // 찾는 최대 거리 = 행정 + 이 값 — (AI 판단) 아래 HOME_MAX 주석
#define HOME_F_MM         0.0f     // 스위치 자리 = 소프트 한계 아래 끝 (사양)
#define HOME_X_MM         (-18.0f)
#define HOME_Y_MM         (-40.0f)
#define SWITCH_SAMPLES    3        // 걸음마다 읽어 3번 연속 LOW면 눌림 (튐 막기) — 미검증
#define SWITCH_GUARD_MM   0.5f     // 원점보다 이만큼 넘게 위에서 눌리면 걸음 잃음
#define PEN_CHAMBER_Y_MM  (-20.5f)  // Y가 이보다 크면 펜이 마킹실 위 (trap_sim: Y > -20.5) — [가능성 높음] D5e 모델 값, R1′
#define COIL_OFF_DWELL_MS 20       // 마지막 걸음 뒤 코일을 이만큼 더 켜 둔 다음 끔 (HOLD 0일 때) — 미검증, 아래 안전 규칙
#define PEN_UP_DEG        60       // v0.1 값 — 미검증 (SETDOOR PEN으로 맞춤)
#define PEN_DOWN_DEG      0        // v0.1 값 — 미검증
#define PEN_SLOW_DEG      12       // 여기부터 천천히 (팁 위 약 2 mm ≈ 60° × 2/10 mm) — [추측] 미검증
#define PEN_SLOW_MS_DEG   17       // 1°당 17 ms ≈ 59 °/s (인터페이스 정의서 구동기 4: 마지막 2 mm ≤ 60 °/s)
#define PEN_FAST_MS       150      // SG90 0.1 s/60° + 여유 (trap_sim pen_up_s)

// ---------------- L298N (플랜B 11/30) — X만, Y는 안 씀 ----------------
// IN1 D3(PWM) · IN2 D7 = 코일 A (OUT1·2),  IN3 D11(PWM) · IN4 D8 = 코일 B (OUT3·4),  ENA·ENB 점퍼 빼고 둘 다 D12 (+ 10 kΩ로 GND: 리셋 중 꺼짐)
// 반 걸음 (200 × 2 = 400/회전 ÷ 리드 8 = 50 반 걸음/mm) — 위치 셈은 그대로 100/mm로 두고 2 셈마다 코일 한 칸
// L298N은 전류 제한이 없음 → IN을 31 kHz로 켰다/쉬었다(두 IN 같음 = 코일 단락, 전류가 천천히 줄어 듀티에 거의 비례).
//   EN을 PWM 하면 꺼질 때 전류가 12 V로 되돌아가 빨리 0이 됨 → 듀티 60/255에선 거의 0 A라 IN 쪽을 씀
//   코일 전압 ≈ 듀티/255 × 11.5 V − 2 V → 전류 = 그 ÷ 코일 Ω. 60 → 약 0.7 V (1.5 Ω이면 0.5 A) [추측: L298N 전압 강하 2 V 가정]
#ifndef X_L298N
#define X_L298N           0
#endif
#define L298N_DUTY        60
#if X_L298N
const uint8_t L_PWM[2] = {3, 11}, L_DIR[2] = {7, 8}, L_EN = 12;
const int8_t HALF[8][2] = {{1,0},{1,1},{0,1},{-1,1},{-1,0},{-1,-1},{0,-1},{1,-1}};   // 코일 A·B: +1 / 0 / −1
#endif
const bool DIR_INV[3] = {false, false, false};   // +명령이 −로 가면 그 축을 true (튜닝표 4장 — 선은 안 바꿈)

enum HomePhase { H_NONE = 0, H_SEEK, H_BACK, H_SLOW };

struct Axis {
  char name;
  uint8_t pins[3];     // STEP, DIR, EN
  uint8_t sw;          // 원점 스위치 핀
  float homeMm;        // 스위치 자리
  long pos, target;    // 걸음
  unsigned long intervalUs, lastUs;
  float minMm, maxMm;
  bool hold, moving, homed;
  uint8_t home;        // HomePhase
  long homeCount, homeLeg;
  uint8_t swLow;       // 연속 LOW 수
  bool offPending;     // HOLD 0: 마지막 걸음 뒤 코일 끄기 대기
  unsigned long offAt; // 그 시각 (ms)
};

Axis axes[3] = {
  {'F', {0, 0, 0},    A3, HOME_F_MM, 0, 0, HALF_US_DEFAULT, 0, 0.0f,   F_PRESS_MM, false, false, false, H_NONE, 0, 0, 0, false, 0},   // F: 스텝·스위치 안 씀
  {'X', {5, 4, 8},    A4, HOME_X_MM, 0, 0, HALF_US_DEFAULT, 0, -18.0f, 20.0f, false, false, false, H_NONE, 0, 0, 0, false, 0},
  {'Y', {6, 7, 9},    A5, HOME_Y_MM, 0, 0, HALF_US_DEFAULT, 0, -40.0f, 18.0f, false, false, false, H_NONE, 0, 0, 0, false, 0},
};

bool pressActive = false;
float pressGrams = 0;

// ---------------- 펜 ----------------
enum PenState { PEN_LIMP = 0, PEN_IS_UP, PEN_IS_DOWN, PEN_MOVING };
Servo pen;
const uint8_t PEN_PIN = A0;
int penUpDeg = PEN_UP_DEG, penDownDeg = PEN_DOWN_DEG;
uint8_t penState = PEN_LIMP;
bool penTargetUp = true;
int penCur = PEN_UP_DEG;          // 지금 쓴 각도
unsigned long penT = 0;           // 다음 일 시각 (ms)
uint8_t penStage = 0;             // 0 없음, 1 빠르게 가는 중, 2 천천히 내리는 중

// ---------------- 바닥 F = mightyZAP (11/14) ----------------
Servo lift;
long fFrom = 0;                   // 이동 시작 위치 (µm)
unsigned long fT0 = 0, fDur = 0;  // 시작 시각·걸리는 시간 (ms, 도착 대기 포함)
bool fHoming = false;

// ---------------- 기타 ----------------
char line[64];
uint8_t lineLen = 0;
unsigned long watchdogMs = 0, lastCmdMs = 0;

Axis* findAxis(const char* t) {
  if (!t || t[0] == '\0' || t[1] != '\0') return nullptr;
  for (int i = 0; i < 3; i++) if (axes[i].name == t[0]) return &axes[i];
  return nullptr;
}

#if X_L298N
void lPhase(const Axis& a) {                 // 지금 위치에 맞는 코일 칸 (DIR_INV면 거꾸로)
  long p = DIR_INV[1] ? -a.pos : a.pos;
  for (int k = 0; k < 2; k++) {
    int8_t s = HALF[(p >> 1) & 7][k];        // +: PWM·LOW,  −: (255−PWM)·HIGH,  0: LOW·LOW
    digitalWrite(L_DIR[k], s < 0 ? HIGH : LOW);
    analogWrite(L_PWM[k], s > 0 ? L298N_DUTY : s < 0 ? 255 - L298N_DUTY : 0);
  }
}
#endif
void coils(Axis& a, bool on) {
  if (a.name == 'F') return;                 // F는 서보
#if X_L298N
  if (a.name == 'Y') return;                 // L298N 때 Y는 안 씀 (D11 = ENB)
  if (a.name == 'X') { digitalWrite(L_EN, on ? HIGH : LOW); return; }   // L298N EN: HIGH = 켬 (DRV8825와 반대)
#endif
  digitalWrite(a.pins[2], on ? LOW : HIGH);  // DRV8825 EN: LOW = 켬
}
float spm(const Axis& a) { return a.name == 'F' ? STEPS_PER_MM_F : STEPS_PER_MM; }
float posMm(const Axis& a) { return a.pos / spm(a); }
long mmToSteps(const Axis& a, float mm) { return lround(mm * spm(a)); }
bool swPressed(const Axis& a) { return a.name != 'F' && digitalRead(a.sw) == LOW; }

void reply(const char* s);
int fUs(long um) { return F_US_MIN + (int)lround((um / 1000.0f + F_REST_STROKE_MM) * (F_US_MAX - F_US_MIN) / F_STROKE_MM); }
void fStart(Axis& f, long um, unsigned long durMs) {
  if (!lift.attached()) lift.attach(F_PIN);
  f.target = um;
  fFrom = f.pos; fT0 = millis(); fDur = durMs;
  lift.writeMicroseconds(fUs(um));
  f.moving = true;
}
void fStop(Axis& f) {                       // 지금 셈한 자리에서 멈춤
  if (f.moving && lift.attached()) lift.writeMicroseconds(fUs(f.pos));
  f.target = f.pos; f.moving = false;
  if (fHoming) { fHoming = false; f.homed = false; reply("ERR HOME F STOPPED"); }
}

void reply(const char* s) { Serial.println(s); }
void replyAxis(const char* head, const Axis& a, const char* tail) {
  Serial.print(head); Serial.print(a.name); Serial.println(tail);
}
void doneMove(const Axis& a) {
  Serial.print(F("DONE MOVE ")); Serial.print(a.name); Serial.print(' '); Serial.println(posMm(a), 3);
}

void startMove(Axis& a, float mm) {
  if (a.name == 'F') {
    if (a.moving) fStop(a);                   // 가는 중 새 목표: 지금 셈한 자리부터
    long um = mmToSteps(a, mm);
    fStart(a, um, labs(um - a.pos) / F_UM_PER_MS + F_SETTLE_MS);
    return;
  }
  a.offPending = false;
  a.target = mmToSteps(a, mm);
  a.moving = (a.target != a.pos);
  a.lastUs = micros();
  if (!a.moving) doneMove(a);
}

void endAxis(Axis& a) {
  a.target = a.pos;
  a.moving = false;
  a.home = H_NONE;
  a.swLow = 0;
  // 마지막 걸음 뒤 코일을 바로 끄면 모터가 그 걸음을 돌 시간이 없다 → 잠깐 두었다 끔
  if (!a.hold) { a.offPending = true; a.offAt = millis() + COIL_OFF_DWELL_MS; }
}

void homeFail(Axis& a, const char* why) {
  endAxis(a);
  Serial.print(F("ERR HOME ")); Serial.print(a.name); Serial.print(' '); Serial.println(why);
}

void stopAll() {
  fStop(axes[0]);
  for (int i = 1; i < 3; i++) {
    if (axes[i].home != H_NONE) homeFail(axes[i], "STOPPED");
    else endAxis(axes[i]);
  }
  pressActive = false;
}

bool xyMoving() { return axes[1].moving || axes[2].moving; }

// ---------------- 펜 (막지 않는 동작) ----------------
void penAttach() { if (!pen.attached()) pen.attach(PEN_PIN); }

void penStart(bool up) {
  penAttach();
  penTargetUp = up;
  penState = PEN_MOVING;
  if (up) {
    penCur = penUpDeg; pen.write(penCur);
    penStage = 1; penT = millis() + PEN_FAST_MS;
  } else {
    // 1단계: 천천히 내리기 시작할 각도까지 빠르게 (위 → 아래 방향 부호를 보정값에서 정함)
    int dir = (penDownDeg < penUpDeg) ? -1 : 1;
    int slowAt = penDownDeg - dir * PEN_SLOW_DEG;
    penCur = slowAt; pen.write(penCur);
    penStage = 1; penT = millis() + PEN_FAST_MS;
  }
}

void penPoll() {
  if (penState != PEN_MOVING) return;
  if ((long)(millis() - penT) < 0) return;
  if (penTargetUp) {
    penState = PEN_IS_UP; penStage = 0;
    reply("DONE PEN UP");
    return;
  }
  // 2단계: 1°씩 ≤ 60 °/s
  if (penCur == penDownDeg) {
    penState = PEN_IS_DOWN; penStage = 0;
    reply("DONE PEN DOWN");
    return;
  }
  penStage = 2;
  penCur += (penDownDeg > penCur) ? 1 : -1;
  pen.write(penCur);
  penT = millis() + PEN_SLOW_MS_DEG;
}

const char* penName() {
  switch (penState) {
    case PEN_IS_UP: return "UP";
    case PEN_IS_DOWN: return "DOWN";
    case PEN_MOVING: return "MOVING";
    default: return "LIMP";
  }
}

// 바닥 F: 시간으로 위치를 셈하고, 다 되면 보고
void fPoll() {
  Axis& f = axes[0];
  if (!f.moving) return;
  unsigned long el = millis() - fT0, travel = fDur - F_SETTLE_MS;
  if (!fHoming) f.pos = (el >= travel) ? f.target : fFrom + (long)((f.target - fFrom) * (float)el / travel);
  if (el < fDur) return;
  f.pos = f.target; f.moving = false;
  if (fHoming) { fHoming = false; f.homed = true; reply("DONE HOME F 0"); }
  else if (pressActive) {
    pressActive = false;
    Serial.print(F("DONE PRESS ")); Serial.print(posMm(f), 3); Serial.print(' '); Serial.println(pressGrams, 1);
  } else doneMove(f);
}

// ---------------- 원점 ----------------
long homeMaxSteps(const Axis& a) { return mmToSteps(a, a.maxMm - a.homeMm + HOME_MARGIN_MM); }
// HOME_MAX: 축마다 (행정 + 4 mm) — X 4,200 · Y 6,200 걸음 (AI 판단, CAP-AI-40; v0.4 100 걸음/mm)

void homeStart(Axis& a) {
  a.offPending = false;
  a.homeCount = 0; a.homeLeg = 0; a.swLow = 0;
  a.moving = true;
  a.homed = false;
  a.lastUs = micros();
  if (swPressed(a)) a.home = H_BACK;      // 이미 눌려 있으면 먼저 물러남
  else a.home = H_SEEK;
}

// 한 걸음 (dir = +1/-1)
void stepOnce(Axis& a, int dir) {
#if X_L298N
  if (a.name == 'Y') { a.pos += dir; return; }   // Y 없음 — 셈만
  if (a.name == 'X') { a.pos += dir; lPhase(a); coils(a, true); return; }
#endif
  coils(a, true);
  digitalWrite(a.pins[1], ((dir > 0) != DIR_INV[a.name == 'X' ? 1 : 2]) ? HIGH : LOW);
  digitalWrite(a.pins[0], HIGH); delayMicroseconds(STEP_PULSE_US); digitalWrite(a.pins[0], LOW);
  a.pos += dir;
}

void homeStep(Axis& a) {
  // 스위치 읽기 (걸음마다 한 번, 연속 SWITCH_SAMPLES번 LOW면 눌림)
  if (swPressed(a)) { if (a.swLow < 255) a.swLow++; } else a.swLow = 0;
  bool hit = a.swLow >= SWITCH_SAMPLES;
  long back = mmToSteps(a, HOME_BACKOFF_MM);

  if (a.home == H_SEEK) {
    if (hit) { a.home = H_BACK; a.homeLeg = 0; a.swLow = 0; return; }
    if (a.homeCount >= homeMaxSteps(a)) { homeFail(a, "NOSWITCH"); return; }
    stepOnce(a, -1); a.homeCount++;
  } else if (a.home == H_BACK) {
    if (a.homeLeg >= back) {
      if (swPressed(a)) { homeFail(a, "STUCK"); return; }   // 1 mm 물러나도 눌림 = 스위치가 붙었거나 신호선이 GND에 닿음
      a.home = H_SLOW; a.homeLeg = 0; a.swLow = 0;
      return;
    }
    stepOnce(a, +1); a.homeLeg++;
  } else if (a.home == H_SLOW) {
    if (hit) {
      a.pos = a.target = mmToSteps(a, a.homeMm);
      a.homed = true;
      long n = a.homeCount;
      endAxis(a);
      Serial.print(F("DONE HOME ")); Serial.print(a.name); Serial.print(' '); Serial.println(n);
      return;
    }
    if (a.homeLeg >= 3 * back) { homeFail(a, "NOSWITCH"); return; }   // 물러난 거리의 3배 안에 다시 못 닿음
    stepOnce(a, -1); a.homeLeg++;
  }
}

// ---------------- 명령 ----------------
void handle(char* cmd) {
  char* tok[5] = {0};
  int n = 0;
  for (char* p = strtok(cmd, " "); p && n < 5; p = strtok(nullptr, " ")) tok[n++] = p;
  if (n == 0) return;
  lastCmdMs = millis();

  if (!strcmp(tok[0], "PING")) { reply("OK PONG"); return; }

  if (!strcmp(tok[0], "STATUS")) {
    Serial.print(F("OK STATUS F=")); Serial.print(posMm(axes[0]), 3);
    Serial.print(F(" X=")); Serial.print(posMm(axes[1]), 3);
    Serial.print(F(" Y=")); Serial.print(posMm(axes[2]), 3);
    Serial.print(F(" MOVING="));
    bool any = false;
    for (int i = 0; i < 3; i++) if (axes[i].moving) { Serial.print(axes[i].name); any = true; }
    if (!any) Serial.print('-');
    Serial.print(F(" HOMED="));
    any = false;
    for (int i = 0; i < 3; i++) if (axes[i].homed) { Serial.print(axes[i].name); any = true; }
    if (!any) Serial.print('-');
    Serial.print(F(" PEN=")); Serial.print(penName());
    Serial.print(F(" SW="));
    for (int i = 0; i < 3; i++) Serial.print(swPressed(axes[i]) ? '1' : '0');
    Serial.println();
    return;
  }

  if (!strcmp(tok[0], "HOME") && n == 2) {
    Axis* a = findAxis(tok[1]);
    if (!a) { reply("ERR AXIS"); return; }
    if (a->moving) { reply("ERR BUSY"); return; }
    if (a->name != 'F' && penState != PEN_IS_UP) { reply("ERR PEN_DOWN"); return; }
    if (a->name == 'F') {                 // (11/14) 스위치 없음: 어디 있든 F 0으로 — 행정 전체 시간 기다림
      pressActive = false;
      replyAxis("OK HOME ", *a, "");
      a->pos = 0; a->homed = false; fHoming = true;
      fStart(*a, 0, (unsigned long)(F_STROKE_MM * 1000) / F_UM_PER_MS + F_SETTLE_MS);
      return;
    }
    replyAxis("OK HOME ", *a, "");
    homeStart(*a);
    return;
  }

  if (!strcmp(tok[0], "MOVE") && n == 3) {
    Axis* a = findAxis(tok[1]);
    if (!a) { reply("ERR AXIS"); return; }
    if (a->home != H_NONE || (a->name == 'F' && fHoming)) { reply("ERR BUSY"); return; }
    if (!a->homed) { reply("ERR NOT_HOMED"); return; }
    if (a->name != 'F' && penState != PEN_IS_UP) { reply("ERR PEN_DOWN"); return; }
    float mm = atof(tok[2]);
    if (mm < a->minMm || mm > a->maxMm) { reply("ERR LIMIT"); return; }
    // R1 (검토 문서 CAP-AI-42): 바닥을 '올리는' MOVE는 펜 UP일 때만. 내리기는 언제나 허용 (말벌에서 멀어짐)
    // R1′ (CAP-AI-48): 펜이 내려가 있고 마킹실 위에 있으면 막음. 대기 자리(캡 컵, Y ≤ -20.5)에 꽂혀 있으면 허용 (재방문 급이)
    if (a->name == 'F' && mmToSteps(*a, mm) > a->pos && penState != PEN_IS_UP && posMm(axes[2]) > PEN_CHAMBER_Y_MM) { reply("ERR PEN_DOWN"); return; }
    if (a->name == 'F') pressActive = false;
    Serial.print(F("OK MOVE ")); Serial.print(a->name); Serial.print(' '); Serial.println(mm, 3);
    startMove(*a, mm);
    return;
  }

  if (!strcmp(tok[0], "STOP")) { stopAll(); reply("OK STOP"); return; }

  if (!strcmp(tok[0], "ZERO") && n == 3) {
    Axis* a = findAxis(tok[1]);
    if (!a) { reply("ERR AXIS"); return; }
    if (a->name == 'F') { reply("ERR AXIS_F"); return; }   // F는 PWM이 곧 위치
    if (a->moving) { reply("ERR BUSY"); return; }
    a->pos = a->target = mmToSteps(*a, atof(tok[2]));
    a->homed = true;
    reply("OK ZERO");
    return;
  }

  if (!strcmp(tok[0], "SPEED") && n == 3) {
    Axis* a = findAxis(tok[1]);
    long us = atol(tok[2]);
    if (!a) { reply("ERR AXIS"); return; }
    if (a->name == 'F') { reply("ERR AXIS_F"); return; }
    if (us < (long)HALF_US_MIN) { reply("ERR SPEED_MIN"); return; }
    a->intervalUs = us;
    reply("OK SPEED");
    return;
  }

  if (!strcmp(tok[0], "LIMIT") && n == 4) {
    Axis* a = findAxis(tok[1]);
    if (!a) { reply("ERR AXIS"); return; }
    float lo = atof(tok[2]), hi = atof(tok[3]);
    if (lo >= hi) { reply("ERR RANGE"); return; }
    if (a->name == 'F' && (lo < 0 || hi > F_HARD_MAX)) { reply("ERR RANGE"); return; }   // 쉼 아래는 상자 바닥, F 15는 격자
    a->minMm = lo; a->maxMm = hi;
    reply("OK LIMIT");
    return;
  }

  if (!strcmp(tok[0], "HOLD") && n == 3) {
    Axis* a = findAxis(tok[1]);
    if (!a) { reply("ERR AXIS"); return; }
    a->hold = atoi(tok[2]) != 0;
    if (!a->moving) { coils(*a, a->hold); a->offPending = false; }
    reply("OK HOLD");
    return;
  }

  if (!strcmp(tok[0], "PRESS") && (n == 2 || n == 3)) {
    Axis& f = axes[0];
    if (f.moving) { reply("ERR BUSY"); return; }
    if (!f.homed) { reply("ERR NOT_HOMED"); return; }
    if (penState != PEN_IS_UP) { reply("ERR PEN_DOWN"); return; }   // R1: 펜이 내려간 채 바닥을 올리면 말벌이 눌림
    float toMm = (n == 3) ? atof(tok[2]) : F_PRESS_MM;
    if (toMm > f.maxMm) toMm = f.maxMm;
    pressGrams = atof(tok[1]);
    if (pressGrams <= 0) { reply("ERR GRAMS"); return; }
    pressActive = true;
    reply("OK PRESS");
    startMove(f, toMm);
    return;
  }

  if (!strcmp(tok[0], "PEN") && n == 2) {
    bool up;
    if (!strcmp(tok[1], "UP")) up = true;
    else if (!strcmp(tok[1], "DOWN")) up = false;
    else { reply("ERR STATE"); return; }
    if (!up && xyMoving()) { reply("ERR XY_MOVING"); return; }
    reply("OK PEN");
    penStart(up);
    return;
  }

  if (!strcmp(tok[0], "SERVO") && n == 3) {
    if (strcmp(tok[1], "PEN")) { reply("ERR DOOR"); return; }   // 문 서보는 UNO 2 (trap_doors)
    int deg = atoi(tok[2]);
    if (deg < 0 || deg > 180) { reply("ERR DEG"); return; }
    if (xyMoving()) { reply("ERR XY_MOVING"); return; }
    penAttach();
    pen.write(deg); penCur = deg;
    penState = (deg == penUpDeg) ? PEN_IS_UP : PEN_IS_DOWN;   // 위 각도가 아니면 X·Y 막음
    reply("OK SERVO");
    return;
  }

  if (!strcmp(tok[0], "SETDOOR") && n == 4) {
    if (strcmp(tok[1], "PEN")) { reply("ERR DOOR"); return; }
    penUpDeg = constrain(atoi(tok[2]), 0, 180);
    penDownDeg = constrain(atoi(tok[3]), 0, 180);
    reply("OK SETDOOR");
    return;
  }


  if (!strcmp(tok[0], "WATCHDOG") && n == 2) { watchdogMs = (unsigned long)(atof(tok[1]) * 1000); reply("OK WATCHDOG"); return; }

  reply("ERR UNKNOWN");
}

void stepAxes() {
  unsigned long now = micros();
  for (int i = 1; i < 3; i++) {             // F(0)는 fPoll
    Axis& a = axes[i];
    if (a.offPending && !a.moving && (long)(millis() - a.offAt) >= 0) { coils(a, false); a.offPending = false; }
    if (!a.moving) continue;
    unsigned long iv = (a.home == H_SLOW) ? HOME_SLOW_US : a.intervalUs;
    if (now - a.lastUs < iv) continue;
    a.lastUs = now;

    if (a.home != H_NONE) { homeStep(a); continue; }

    int dir = (a.target > a.pos) ? 1 : -1;
    // 스위치 쪽(-)으로 가는데 원점보다 한참 위에서 눌림 → 걸음 잃음
    if (dir < 0) {
      if (swPressed(a)) { if (a.swLow < 255) a.swLow++; } else a.swLow = 0;
      if (a.swLow >= SWITCH_SAMPLES && posMm(a) > a.homeMm + SWITCH_GUARD_MM) {
        float at = posMm(a);
        a.homed = false;
        endAxis(a);
        Serial.print(F("EVT SWITCH ")); Serial.print(a.name); Serial.print(' '); Serial.println(at, 3);
        continue;
      }
    } else a.swLow = 0;

    stepOnce(a, dir);
    if (a.pos == a.target) {
      endAxis(a);
      doneMove(a);
    }
  }
}

void setup() {
  Serial.begin(115200);
#if X_L298N
#ifdef TCCR2B
  TCCR2B = (TCCR2B & 0xF8) | 0x01;          // D3·D11 PWM 31 kHz (코일 전류가 고르게, 소리 안 들림)
#endif
  for (int k = 0; k < 2; k++) { pinMode(L_PWM[k], OUTPUT); pinMode(L_DIR[k], OUTPUT); }
  pinMode(L_EN, OUTPUT);
  coils(axes[1], false); lPhase(axes[1]);
  pinMode(axes[1].sw, INPUT_PULLUP); pinMode(axes[2].sw, INPUT_PULLUP);   // Y 스위치도 풀업 (떠 있으면 HOME Y가 아무렇게나 끝남)
#endif
  for (int i = 1; i < 3; i++) {
#if X_L298N
    if (true) continue;                    // X는 위에서, Y는 안 씀
#endif
    for (int k = 0; k < 3; k++) pinMode(axes[i].pins[k], OUTPUT);
    coils(axes[i], false);                 // HOLD 기본 0 — 켤 때 코일 끔
    pinMode(axes[i].sw, INPUT_PULLUP);
  }
  // 펜 서보·바닥 서보는 붙이지 않음 (LIMP — mightyZAP은 펄스가 없으면 그 자리) — Pi가 PEN UP·HOME F를 보냄
  lastCmdMs = millis();
#if X_L298N
  reply("EVT READY trap_motion v0.4 L298N_X");
#else
  reply("EVT READY trap_motion v0.4");
#endif
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      line[lineLen] = '\0';
      for (uint8_t i = 0; i < lineLen; i++) line[i] = toupper(line[i]);
      handle(line);
      lineLen = 0;
    } else if (lineLen < sizeof(line) - 1) {
      line[lineLen++] = c;
    } else {
      lineLen = 0;
      reply("ERR TOO_LONG");
    }
  }
  stepAxes();
  fPoll();
  penPoll();
  if (watchdogMs && millis() - lastCmdMs > watchdogMs) {
    stopAll();
    if (penState != PEN_LIMP && !(penState == PEN_IS_UP)) penStart(true);
    reply("EVT WATCHDOG_STOP");
    lastCmdMs = millis();
  }
}

