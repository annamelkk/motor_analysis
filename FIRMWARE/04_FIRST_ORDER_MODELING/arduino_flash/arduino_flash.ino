#include <ArduinoMotorCarrier.h>

#define DUTY               50
#define CNT_PER_REV        1200
#define SAMPLE_INTERVAL_MS 10
#define PRE_SAMPLES        20     // 200 ms at rest before the step
#define STEP_SAMPLES       200    // 2 s of response after the step
#define N_TOTAL            (PRE_SAMPLES + STEP_SAMPLES)

long counts[N_TOTAL]; // raw encoder counts
unsigned long times_us[N_TOTAL]; // mirosecond timestamps for every sample

void setup()
{
  Serial.begin(115200);
  while (!Serial);

  if (!controller.begin())
  {
    Serial.println("Init error");
    while (1);
  }
  controller.reboot();
  delay(500);

  M2.setDuty(0);
  encoder2.resetCounter(0);
  delay(2500);                 // Python connect and the motor settle at rest

  unsigned long start_us = micros();
  unsigned long step_us = 0;

  for (int i = 0; i < N_TOTAL; i++)
  {
    // wait for the scheduled sample time (no drift)
    unsigned long target = start_us + (unsigned long)i * SAMPLE_INTERVAL_MS * 1000UL;
    while ((long)(micros() - target) < 0);

    if (i == PRE_SAMPLES)
    {
      M2.setDuty(DUTY);        // the step
      step_us = micros();      // t = 0 for the response
    }

    controller.ping();
    counts[i]   = encoder2.getRawCount();
    times_us[i] = micros();
  }

  M2.setDuty(0);

  // Print after the test so serial traffic can't disturb the timing
  for (int i = 1; i < N_TOTAL; i++)
  {
    float dt  = (times_us[i] - times_us[i - 1]) / 1e6f;
    float rpm = (float)(counts[i] - counts[i - 1]) / dt * 60.0f / CNT_PER_REV;

    // label each speed at the midpoint of its interval, relative to the step
    float t_ms = ((long)(times_us[i]     - step_us) +
                  (long)(times_us[i - 1] - step_us)) / 2000.0f;
    int duty = (t_ms >= 0) ? DUTY : 0;

    Serial.print(t_ms, 2);
    Serial.print(",");
    Serial.print(duty);
    Serial.print(",");
    Serial.println(rpm, 2);
  }
}

void loop() {}
