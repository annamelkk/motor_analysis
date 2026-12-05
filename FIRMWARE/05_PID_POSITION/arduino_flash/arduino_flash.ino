#include <ArduinoMotorCarrier.h>

#define T_SWITCH 5000     // ms between target switches
#define dT       5        // sampling time, ms
#define SWITCH_N 5

// using switching mechnism similar to lab 11 for intial PID tuning
#define TARGET_C1 0
#define TARGET_C2 230     // counts (about 69 degrees)

// gains in % duty per count
#define K_P 1.5
#define K_I 0.5
#define K_D 0.032

long target_count[2] = {TARGET_C1, TARGET_C2};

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

  float integral = 0;
  long prev_count = 0;
  unsigned long init_time = millis();

  for (int i = 0; i < 2 * SWITCH_N; i++)
  {
    long target = target_count[i % 2]; // switch between C1 and C2

    for (int j = 0; j < T_SWITCH / dT; j++)
    {
      unsigned long t = millis();

      controller.ping();

      long count = encoder2.getRawCount();
      float error = target - count;
      
      if (abs(error) < 20) // only use integral control if error is smaller than 20
        integral = integral + K_I * error * (dT / 1000.0);
      else 
        integral = 0;
      integral = constrain(integral, -100, 100);       // simple limit

      float velocity = (count - prev_count) / (dT / 1000.0);   // counts/s
      prev_count = count;

      float duty = K_P * error + integral - K_D * velocity;
      duty = constrain(duty, -100, 100);
      M2.setDuty(duty);

      Serial.print(t - init_time);
      Serial.print(",");
      Serial.print(target);
      Serial.print(",");
      Serial.println(count);

      while (millis() - t < dT) {}
    }
  }

  M2.setDuty(0);
}

void loop() {}
