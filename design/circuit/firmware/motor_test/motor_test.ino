// motor_test.ino (= 5_모터하나씩 v2) — X·Y·Z를 한 번에 2 mm씩 움직여 보는 시험 (서현, 2026-12-03)
// UNO ① (드라이버 쉴드)에 올림. 시리얼 모니터 115200, 새 줄(Newline).
//
// 명령:
//   x+  x-   X를 +2 mm / -2 mm
//   y+  y-   Y를 +2 mm / -2 mm
//   z+  z-   Z(mightyZAP 바닥)를 +2 mm 올림 / -2 mm 내림
//   ?        지금 위치 보기 (켠 자리 = X 0, Y 0 / Z는 0 ~ 26 mm)
//   0        X·Y 모터 힘 빼기
//
// 연결 (12/2 실제 배선):
//   X = 쉴드 MOTOR-1 (DIR 4, STEP 5, EN 8)   Y = 쉴드 MOTOR-2 (DIR 7, STEP 6, EN 9)
//   Z = mightyZAP 흰 선 → 쉴드 2번 S (PWM 900 µs = 0 mm, 2100 µs = 26 mm)
// X·Y: 1/4 스텝 (MS2 캡만), T8 리드 8 mm → 1 mm = 100 걸음, 약 2 mm/s
// 켤 때: Z는 0 mm (맨 아래)로 감. X·Y는 안 움직이고, 켠 자리를 0으로 셈 (원점 스위치 안 씀).

#include <Servo.h>

const int X_DIR = 4, X_STEP = 5, X_EN = 8;
const int Y_DIR = 7, Y_STEP = 6, Y_EN = 9;
const int Z_PIN = 2;

const int   STEP_MM  = 2;        // 한 번에 2 mm
const int   STEPS_1MM = 100;
const int   HALF_US  = 500;      // 걸음 사이 1 ms → 약 10 mm/s (12/4 04:47 서현: 5배. 이전 2500 = 2 mm/s. 탈조 나면 1000 으로)
const float Z_MAX    = 26.0;     // mightyZAP 행정 전부

Servo zap;
long xSteps = 0, ySteps = 0;     // 켠 자리에서 몇 걸음
float zMm = 0;

void zGo(float mm) {
  if (mm < 0) mm = 0;
  if (mm > Z_MAX) mm = Z_MAX;
  zMm = mm;
  zap.writeMicroseconds(900 + (int)(mm * (1200.0 / 26.0) + 0.5));
}

void moveXY(int dirPin, int stepPin, int enPin, bool plus, long &count) {
  digitalWrite(enPin, LOW);            // LOW = 드라이버 켬
  digitalWrite(dirPin, plus ? HIGH : LOW);
  delay(5);
  long n = (long)STEP_MM * STEPS_1MM;
  for (long i = 0; i < n; i++) {
    digitalWrite(stepPin, HIGH); delayMicroseconds(HALF_US);
    digitalWrite(stepPin, LOW);  delayMicroseconds(HALF_US);
  }
  count += plus ? n : -n;
  delay(20);
  digitalWrite(enPin, HIGH);           // 다 움직이면 끔 (열 안 나게)
}

void report() {
  Serial.print("POS X="); Serial.print(xSteps / (float)STEPS_1MM, 1);
  Serial.print(" Y=");    Serial.print(ySteps / (float)STEPS_1MM, 1);
  Serial.print(" Z=");    Serial.println(zMm, 1);
}

void setup() {
  pinMode(X_DIR, OUTPUT); pinMode(X_STEP, OUTPUT); pinMode(X_EN, OUTPUT);
  pinMode(Y_DIR, OUTPUT); pinMode(Y_STEP, OUTPUT); pinMode(Y_EN, OUTPUT);
  digitalWrite(X_EN, HIGH); digitalWrite(Y_EN, HIGH);   // X·Y 꺼 둠
  zap.attach(Z_PIN, 900, 2100);
  zGo(0);                                                // Z 맨 아래
  Serial.begin(115200);
  Serial.println("READY 모터하나씩 v2 — x+ x- y+ y- z+ z- ? 0  (한 번 2 mm)");
  report();
}

void loop() {
  if (!Serial.available()) return;
  String c = Serial.readStringUntil('\n');
  c.trim(); c.toLowerCase();
  if      (c == "x+") moveXY(X_DIR, X_STEP, X_EN, true,  xSteps);
  else if (c == "x-") moveXY(X_DIR, X_STEP, X_EN, false, xSteps);
  else if (c == "y+") moveXY(Y_DIR, Y_STEP, Y_EN, true,  ySteps);
  else if (c == "y-") moveXY(Y_DIR, Y_STEP, Y_EN, false, ySteps);
  else if (c == "z+") { if (zMm >= Z_MAX) { Serial.println("ERR Z 끝 (26 mm)"); return; } zGo(zMm + STEP_MM); delay(300); }
  else if (c == "z-") { if (zMm <= 0)     { Serial.println("ERR Z 맨 아래 (0 mm)"); return; } zGo(zMm - STEP_MM); delay(300); }
  else if (c == "0")  { digitalWrite(X_EN, HIGH); digitalWrite(Y_EN, HIGH); Serial.println("OK X·Y 힘 뺌"); return; }
  else if (c == "?")  { }
  else if (c.length()) { Serial.println("ERR 모르는 명령 (x+ x- y+ y- z+ z- ? 0)"); return; }
  else return;
  Serial.print("DONE "); report();
}
