#include <ArduinoMotorCarrier.h>

#define CNT_PER_REV 1195 // each encoder count is 7.5 degrees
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

  M1.setDuty(-100);
  delay(1500);

  encoder1.resetCounter(0);
  init_time = millis();

  for(int d = -100; d <= 100; d += STEP) {
    M1.setDuty(d);

    for (int j = 0; j < SAMPLES; j++) { //15 measurements for each duty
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

void loop() 
{
  
  // M1.setDuty(duty);

  // if (duty >= 100)
  //   i = -STEP;
  // else if (duty <= -100)
  //   i = STEP;

  // duty += i;

  // for (int j = 0; j < SAMPLES; j++) { //15 measurements for each duty
  //   controller.ping();

  //   time = millis();
  //   RPM = (encoder1.getCountPerSecond() * 60) / CNT_PER_REV;
    
  //   Serial.print(time);
  //   Serial.print(",");
  //   Serial.print(duty);
  //   Serial.print(",");
  //   Serial.println(RPM);

  //   while ((millis() - time) < 100) {}
  // }
}
