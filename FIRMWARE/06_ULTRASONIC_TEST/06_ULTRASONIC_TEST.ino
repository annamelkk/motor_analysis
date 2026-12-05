#define PIN_ECHO  A3
#define PIN_TRIG  A2

void setup() {
  Serial.begin(115200);
  while(!Serial);
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);

  // checking for interrupt support in case the final implementation uses interrupt
  Serial.print("does echo pin support interrupt?");
  Serial.println(digitalPinToInterrupt(PIN_ECHO)); //check for interrupt
  Serial.print("does trig pin support interrupt?");
  Serial.println(digitalPinToInterrupt(PIN_TRIG));

  delay(500);
}

void loop() {
  digitalWrite(PIN_TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  
  // distance using sound speed
  unsigned long duration = pulseIn(PIN_ECHO, HIGH, 20000);
  int distance = (duration * 0.0343) / 2;
  
  Serial.print("Distance: ");
  Serial.println(distance);
  delay(200);
}
