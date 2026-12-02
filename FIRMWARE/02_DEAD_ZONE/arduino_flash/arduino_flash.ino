#include <ArduinoMotorCarrier.h>

#define HOLD_MS      600 // time per duty step
#define MOVE_THRESH  3 // counts per step that count as moving

// give the encoder counts for a given duty
long measure_at(int duty)
{
  M2.setDuty(duty);
  delay(150);
  long c0 = encoder2.getRawCount();
  delay(HOLD_MS);
  return abs(encoder2.getRawCount() - c0);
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
    Serial.print("Start duty value: ");
    Serial.println(d);
    if (measure_at(dir * d) >= MOVE_THRESH)
    {
      start_duty = d;
      break;
    }
  }

  if (start_duty <= 0)
  {
    Serial.println("No motion detected");
    M2.setDuty(0);
    return;
  }
  
  // a one second delay for opposite direction
  delay(1500);

  for (int d = start_duty + 3; d >= 0; d--)
  {
    Serial.print("Stop duty value: ");
    Serial.println(d);
    if (measure_at(dir * d) < MOVE_THRESH)
    {
      stop_duty= d;
      break;
    }
  }


  M2.setDuty(0);
  Serial.println(" ");
  Serial.print(dir > 0 ? "forward" : "reverse ");
  Serial.print(", start_duty="); Serial.print(start_duty);
  Serial.print(", stop_duty=");  Serial.println(stop_duty);
  delay(1500);
}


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

  encoder2.resetCounter(0);

  Serial.println("direction,start_duty,stop_duty");
  test_direction(+1);
  test_direction(-1);
  Serial.println("done");
}

void loop() {}
