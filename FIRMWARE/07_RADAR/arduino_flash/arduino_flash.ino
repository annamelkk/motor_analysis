#include <ArduinoMotorCarrier.h>

// ---------- Pins ----------
#define PIN_TRIG A2
#define PIN_ECHO A3

// ---------- Sweep settings ----------
#define CNT_PER_REV   1200
#define SWEEP_DEG     180          // can change to 360 later
#define SWEEP_TIME_MS 5000         // time for ONE direction (use ~10000 for 360)
#define SWEEP_COUNTS  ((long)SWEEP_DEG * CNT_PER_REV / 360)

// ---------- Controller ----------
#define dT    10                    // control period, ms
#define K_P   1.5                  // % duty per count
#define K_I   0.5                 // % duty per (count*s)
#define K_D   0.032                 // % duty per (count/s)
#define VEL_N 10                   // velocity averaged over VEL_N samples (50 ms)

// ---------- Ultrasonic ----------
#define PING_PERIOD_MS  60         // time between pings
#define ECHO_TIMEOUT_MS 30         // no echo after this long -> distance = -1

// Echo timing is captured by an interrupt, so the control loop never blocks
volatile unsigned long t_rise = 0, t_fall = 0;
volatile bool got_rise = false, echo_done = false;

float integral = 0;
long  hist[VEL_N];
int   hist_i = 0;

unsigned long init_time = 0, next_tick = 0, last_ping = 0;
bool  waiting = false;
float angle_at_ping = 0;

void echoISR()
{
  if (digitalRead(PIN_ECHO)) { t_rise = micros(); got_rise = true; }
  else if (got_rise)         { t_fall = micros(); echo_done = true; }
}

void triggerPing()
{
  noInterrupts();
  got_rise = false;
  echo_done = false;
  interrupts();

  digitalWrite(PIN_TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
}

// Triangle-wave position reference: 0 -> SWEEP_COUNTS -> 0 -> ...
float getReference(unsigned long ms)
{
  unsigned long phase = ms % (2UL * SWEEP_TIME_MS);
  if (phase < SWEEP_TIME_MS)
    return (float)SWEEP_COUNTS * phase / SWEEP_TIME_MS;
  return (float)SWEEP_COUNTS * (2UL * SWEEP_TIME_MS - phase) / SWEEP_TIME_MS;
}

void report(unsigned long now, float angle, float distance_cm)
{
  Serial.print(now - init_time);
  Serial.print(",");
  Serial.print(angle, 2);
  Serial.print(",");
  Serial.println(distance_cm, 1);
}

void setup()
{
  Serial.begin(115200);
  while (!Serial);

  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  digitalWrite(PIN_TRIG, LOW);

  if (!controller.begin())
  {
    Serial.println("Init error");
    while (1);
  }
  controller.reboot();
  delay(500);

  attachInterrupt(digitalPinToInterrupt(PIN_ECHO), echoISR, CHANGE);

  M2.setDuty(0);
  encoder2.resetCounter(0);          // the sensor's starting direction = 0 degrees
  for (int i = 0; i < VEL_N; i++) hist[i] = 0;

  init_time = millis();
  next_tick = init_time;
}

void loop()
{
  // run once every dT ms on a fixed schedule
  if ((long)(millis() - next_tick) < 0) return;
  next_tick += dT;

  controller.ping();
  unsigned long now = millis();
  long count = encoder2.getRawCount();

  // ---------- PID position control ----------
  float reference = getReference(now - init_time);
  float error = reference - count;

  if (abs(error) < 20)
    integral = integral + K_I * error * (dT / 1000.0);
  else
    integral = 0;
  integral = constrain(integral, -100, 100);

  // velocity over the last VEL_N samples (less noisy at slow sweep speeds)
  float velocity = (count - hist[hist_i]) / (VEL_N * dT / 1000.0);   // counts/s
  hist[hist_i] = count;
  hist_i = (hist_i + 1) % VEL_N;

  float duty = K_P * error + integral - K_D * velocity;
  duty = constrain(duty, -100, 100);
  M2.setDuty(duty);

  // ---------- Ultrasonic ----------
  if (!waiting)
  {
    if (now - last_ping >= PING_PERIOD_MS)
    {
      angle_at_ping = count * 360.0 / CNT_PER_REV;   // where the sensor points now
      last_ping = now;
      triggerPing();
      waiting = true;
    }
  }
  else if (echo_done)
  {
    noInterrupts();
    unsigned long duration = t_fall - t_rise;        // microseconds
    interrupts();

    float distance_cm = duration * 0.0343 / 2.0;
    if (duration > 30000UL) distance_cm = -1;        // sensor's "no echo" pulse
    report(now, angle_at_ping, distance_cm);
    waiting = false;
  }
  else if (now - last_ping > ECHO_TIMEOUT_MS)
  {
    report(now, angle_at_ping, -1);                  // nothing detected
    waiting = false;
  }
}
