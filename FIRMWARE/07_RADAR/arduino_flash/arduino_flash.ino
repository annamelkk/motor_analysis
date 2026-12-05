#include <ArduinoMotorCarrier.h>

// ---------- Pins ----------
#define PIN_TRIG A2
#define PIN_ECHO A3

// ---------- Sweep settings ----------
#define CNT_PER_REV   1200
#define SWEEP_DEG     180          // change to 360 later
#define SWEEP_TIME_MS 5000         // time for ONE direction (use ~10000 for 360)
#define SWEEP_COUNTS  ((long)SWEEP_DEG * CNT_PER_REV / 360)

// ---------- Controller ----------
#define dT    5                    // control period, ms
#define K_P   2                  // % duty per count
#define K_I   0                  // % duty per (count*s)
#define K_D   0.02                // % duty per (count/s)
#define VEL_N 15                   // velocity averaged over the last VEL_N samples

// ---------- Ultrasonic ----------
#define PING_PERIOD_MS   60        // time between pings
#define ECHO_TIMEOUT_US  12000     // about 2 m range; pulseIn blocks at most this long

long          hist[VEL_N];         // count history for the velocity estimate
unsigned long hist_t[VEL_N];       // matching timestamps (ms)
int           hist_i = 0;

float integral = 0;
unsigned long init_time = 0, next_tick = 0, prev_now = 0, last_ping = 0;

// Triangle-wave position reference: 0 -> SWEEP_COUNTS -> 0 -> ...
// more details in report
float get_reference(unsigned long ms)
{
  unsigned long phase = ms % (2UL * SWEEP_TIME_MS); 
  if (phase < SWEEP_TIME_MS)
    return (float)SWEEP_COUNTS * phase / SWEEP_TIME_MS; // if phase is under 5000, going forward multiply by 600
  return (float)SWEEP_COUNTS * (2UL * SWEEP_TIME_MS - phase) / SWEEP_TIME_MS; // is phase is over 5000 going reverse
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

  M2.setDuty(0);
  encoder2.resetCounter(0);          // the sensor's starting direction = 0 degrees

  init_time = millis();
  next_tick = init_time;
  prev_now  = init_time;
  for (int i = 0; i < VEL_N; i++) { hist[i] = 0; hist_t[i] = init_time; }
}

void loop()
{
  // run once every dT ms on a fixed schedule
  if ((long)(millis() - next_tick) < 0) return;
  next_tick += dT;

  controller.ping();
  unsigned long now = millis();
  float dt = (now - prev_now) / 1000.0;      // real time step, seconds
  prev_now = now;
  long count = encoder2.getRawCount();

  // ---------- PID position control ----------
  float reference = get_reference(now - init_time);
  float error = reference - count;

  if (abs(error) < 20)
    integral = integral + K_I * error * dt;
  else
    integral = 0;
  integral = constrain(integral, -100, 100);

  // velocity over the last VEL_N samples, using real timestamps
  float velocity = (count - hist[hist_i]) * 1000.0 / (now - hist_t[hist_i]);   // counts/s
  hist[hist_i]   = count;
  hist_t[hist_i] = now;
  hist_i = (hist_i + 1) % VEL_N;

  float duty = K_P * error + integral - K_D * velocity;
  duty = constrain(duty, -100, 100);
  M2.setDuty(duty);

  // ---------- Ultrasonic ----------
  if (now - last_ping >= PING_PERIOD_MS)
  {
    last_ping = now;
    float angle = count * 360.0 / CNT_PER_REV;    // where the sensor points now

    digitalWrite(PIN_TRIG, LOW);
    delayMicroseconds(2);
    digitalWrite(PIN_TRIG, HIGH);
    delayMicroseconds(10);
    digitalWrite(PIN_TRIG, LOW);

    unsigned long duration = pulseIn(PIN_ECHO, HIGH, ECHO_TIMEOUT_US);
    float distance_cm = duration ? duration * 0.0343 / 2.0 : -1;   // -1 = no echo
    report(now, angle, distance_cm);

    next_tick = millis() + dT;                    // skip the ticks lost while waiting
  }
}
