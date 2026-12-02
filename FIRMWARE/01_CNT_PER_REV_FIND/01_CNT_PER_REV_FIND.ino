#include <ArduinoMotorCarrier.h>

#define MOTOR_DUTY 30
#define RUN_TIME_MS 400   // measured time for 1 output rev at this duty
#define NUM_REVS 1

bool done = false;

void setup() {
  Serial.begin(115200);
  while (!Serial);

  if (!controller.begin()) {
    Serial.println("Motor Carrier not connected!");
    while (1);
  }

  controller.reboot();
  delay(500);

  M2.setDuty(0);
  encoder2.resetCounter(0);

  Serial.println("Starting rotation...");
  unsigned long start = millis();
  M2.setDuty(MOTOR_DUTY);

  while (millis() - start < RUN_TIME_MS) {
    controller.ping();   // keep the carrier alive
    delay(10);
  }

  M2.setDuty(0);
  delay(500);            // let it coast to a stop
  long total = encoder2.getRawCount();
  if (total < 0) total = -total;


  Serial.print("Total count: ");
  Serial.println(total);
  Serial.print("Counts per output rev: ");
  Serial.println((float)total / NUM_REVS);
}

void loop() {
  M2.setDuty(0);
  controller.ping();
}
