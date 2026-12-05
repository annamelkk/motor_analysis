#include <ArduinoMotorCarrier.h>

#define HOLD_MS           600 // time per duty step
#define SETTLE_MS         150
#define MOVE_THRESH       3 // counts per step that count as moving
#define RAMP_DOWN_OFFSET  3
#define PAUSE_MS          1500

// give the encoder counts for a given duty
long measure_at(int duty)
{
  M2.setDuty(duty);
  delay(SETTLE_MS); // wait to reach steady speed
  long c0 = encoder2.getRawCount(); // count before
  delay(HOLD_MS); // measurement window
  return abs(encoder2.getRawCount() - c0); // count since start of measurement
}

void print_result(int dir, int start_duty, int stop_duty)
{
  Serial.print(dir > 0 ? "forward" : "reverse");
  Serial.print(",");
  Serial.print(start_duty);
  Serial.print(",");
  Serial.println(stop_duty);
}

// the basic idea is to increase duty until the motion  
// starts and the derease it until it stop_duty
// dir decideds rotation direction
void test_direction(int dir)
{

  int start_duty = -1;
  int stop_duty = -1;

  for (int d = 0; d <= 100; d++)
  {
    Serial.print("# ramp up, duty ");
    Serial.println(d);
    if (measure_at(dir * d) >= MOVE_THRESH)
    {
      start_duty = d;
      break;
    }
  }

  if (start_duty < 0)
  {
    M2.setDuty(0);
    print_result(dir, -1, -1);
    return;
  }
  
  // a one second delay for opposite direction
  delay(PAUSE_MS);

  for (int d = start_duty + RAMP_DOWN_OFFSET; d >= 0; d--)
  {
    if (!Serial) { M2.setDuty(0); return; }
    Serial.print("# ramp down, duty ");
    Serial.println(d);
    if (measure_at(dir * d) < MOVE_THRESH)
    {
      stop_duty= d;
      break;
    }
  }


  M2.setDuty(0);
  print_result(dir, start_duty, stop_duty);
  delay(PAUSE_MS);   // let the motor come to rest before the next direction}
}

void setup() 
{
  Serial.begin(115200);
  while (!Serial);
  delay(1000);

  if(!controller.begin())
  {
    Serial.print("# init error");
    while(1);
  }
  controller.reboot();
  delay(500);

  encoder2.resetCounter(0);
  Serial.println("# ready");
}

void loop() 
{
    // If the PC closed the port, stop the motor and wait until it is opened again
  if (!Serial)
  {
    M2.setDuty(0);
    while (!Serial);
    delay(1000);
    Serial.println("# ready");
  }
 
  Serial.print("# MOVE_THRESH=");
  Serial.print(MOVE_THRESH);
  Serial.print(" HOLD_MS=");
  Serial.println(HOLD_MS);
 
  test_direction(+1);
  test_direction(-1);
  Serial.println("done");
  delay(2000);   // pause between runs
}
