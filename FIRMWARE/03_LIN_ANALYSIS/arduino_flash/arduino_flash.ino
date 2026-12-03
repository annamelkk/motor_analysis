#include <ArduinoMotorCarrier.h>

#define DUTY_MAX 100
#define DUTY_MIN -100
#define CNT_PER_REV 48
#define STEP 5
#define SAMPLES 25

unsigned long time = 0;
unsigned long init_time = 0;
float RPM = 0;

void setup() 
{
  Serial.begin(115200);
  if(controller.begin())
    Serial.print("OK");
  else
  {
    Serial.print("Init error");
    while(1);
  }
  controller.reboot();
  delay(500);

  M2.setDuty(-100);
  delay(1500);

  encoder2.resetCounter(0);
  init_time = millis();

  for(int d = -DUTY_MIN; d <= DUTY_MAX; d += STEP) {
    M2.setDuty(d);

    for (int j = 0; j < SAMPLES; j++) { // 25 measurements for each duty
      controller.ping();

      time = millis();
      RPM = (encoder1.getCountPerSecond() * 60) / CNT_PER_REV;
      
      Serial.print(time - init_time);
      Serial.print(",");
      Serial.print(d);
      Serial.print(",");
      Serial.println(RPM);

      while ((millis() - time) < 150) {}
    }
  }
}

void loop() {}
