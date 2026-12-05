#include <ArduinoMotorCarrier.h>

#define NUM_TESTS   5
#define MOTOR_DUTY  27  // duty value for testing
#define NUM_REVS    2 
#define RUN_TIME_MS (NUM_REVS*400)   // measured time for 1 output rev at this duty

bool done       = false;
long total_cnts = 0;

void motor_test(int test_num)
{
  M2.setDuty(0);
  encoder2.resetCounter(0);
  delay(500);

  Serial.print("\nTest ");
  Serial.println(test_num);

  unsigned long start = millis();
  M2.setDuty(MOTOR_DUTY);

  while (millis() - start < RUN_TIME_MS)
  {
    controller.ping();
    delay(10);
  }

  M2.setDuty(0);
  delay(500);

  long count = encoder2.getRawCount();
  if (count < 0) count = -count;

  // count per revolution is the toatl count over the number of revolutions
  float CNT_PER_REV = float(count) / NUM_REVS;
  total_cnts += count;

  Serial.print("total count: ");
  Serial.println(count);

  Serial.print("count per output revolution: ");
  Serial.println(CNT_PER_REV, 2);

  delay(1000);

}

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

  Serial.println("Starting rotation...");

  // repeat the test NUM_TESTS times
  for (int i = 1; i <= NUM_TESTS; i++) motor_test(i);
  
  float average = (float)total_cnts / (NUM_TESTS * NUM_REVS);

  Serial.println("\n========== RESULTS ==========");

  Serial.print("Number of tests: ");
  Serial.println(NUM_TESTS);

  Serial.print("Average counts per output revolution: ");
  Serial.println(average, 2);

  Serial.println("=============================");

}

void loop() {}
