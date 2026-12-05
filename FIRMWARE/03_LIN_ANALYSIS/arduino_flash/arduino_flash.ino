#include <ArduinoMotorCarrier.h>

#define DUTY_MAX 100
#define DUTY_MIN -100
#define CNT_PER_REV 1200 // was found previously to be 1199, i hace rounded it up
#define STEP 5           // step size
#define SAMPLES 5       // samples per each step
#define SETTLE_TIME     1000
#define SAMPLE_INTERVAL 250

unsigned long init_time = 0;
float RPM = 0;

void setup()
{
  Serial.begin(115200);
  while (!Serial);
  delay(1000);

  if (!controller.begin())
  {
    Serial.print("Init error");
    while (1);
  }
  controller.reboot();
  delay(500);

  M2.setDuty(0);
  encoder2.resetCounter(0);

  init_time = millis();

  // for each step SAMPLES amount of samples recorded
  for (int d = DUTY_MIN; d <= DUTY_MAX; d += STEP)
  {
    M2.setDuty(d);

    unsigned long settle_start = millis();
    while (millis() - settle_start < SETTLE_TIME)
    {
      controller.ping();
      delay(10);
    }

    long prev_count = encoder2.getRawCount();
    unsigned long prev_time = millis();

    for (int j = 0; j < SAMPLES; j++)
    {
      delay(SAMPLE_INTERVAL);
      controller.ping();

      long count = encoder2.getRawCount();
      unsigned long now = millis();

      RPM = (float)(count - prev_count) / ((now - prev_time) / 1000.0f)
            * 60.0f / CNT_PER_REV; // (delta(count)/( delta(time)/1000 ) * 60) / CNT_PER_REV
                                  // converts the differnce between raw counts to count per min then divides with count per rev = RPM

      prev_count = count;
      prev_time = now;

      Serial.print(now - init_time);
      Serial.print(",");
      Serial.print(d);
      Serial.print(",");
      Serial.println(RPM);
    }
  }

  M2.setDuty(0);
}

void loop() {}
