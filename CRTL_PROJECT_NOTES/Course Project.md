Anna Melkonyan


```table-of-contents
option1: value1
option2: value2
```

### Introduction

This project uses Arduino Nano MotorCarrier board for controlling a small DC motor. The motor is connected to the board's M2 port.  The system components include:
- Arduino Nano 33 IoT
- Arduino MotorCarrier board
- DC motor
- Ultrasonic sensor
- 3.7V Li-ion battery
- USB cable for flashing firmware and debugging
- Additional components for mechanical design

### 1. DC Motor - linearity analysis, modeling

Before conducting the motor linearity analysis, it is important to determine the motor's basic characteristics.

The DC motor has a gearbox, which increases the torque while reducing the output shaft speed. Since no specific datasheet is available for the motor, the encoder counts per output shaft revolution were determined experimentally. The corresponding Arduino sketch can be found in the project folder `01_CNT_PER_REV_FIND`.

To determine the encoder counts per revolution, an approximate time required for one complete output shaft revolution was first estimated through preliminary testing. A test program was then written to run the motor for approximately two output shaft revolutions, measure the total encoder counts, and divide the result by the number of revolutions. This experiment was repeated five times to improve the reliability of the measurement.

The experimental results are presented below:

```fish
Test 1
total count: 2416
count per output revolution: 1208.00

Test 2
total count: 2280
count per output revolution: 1140.00

Test 3
total count: 2408
count per output revolution: 1204.00

Test 4
total count: 2439
count per output revolution: 1219.50

Test 5
total count: 2445
count per output revolution: 1222.50

========== RESULTS ==========
Number of tests: 5
Average counts per output revolution: 1198.80
=============================
```

Based on these measurements, the average encoder resolution was found to be around 1198.8 counts per output shaft revolution.  This will be later used for converting encoder measurements into the rotational speed (RPM) of the output shaft.

Also, the experimental results can be used to estimate the gearbox ratio. The encoder produces 12 counts per revolution of the motor shaft, and around 1199 counts are registered for one output shaft revolution. Therefore, the estimated gearbox ratio is:

$$ G=\frac{1198.8}{12}\approx 99.9\approx 100  $$

So, the gearbox has an estimated reduction ratio of 100:1.


After this, the dead zone of the motor was found. Related Arduino sketch is in project folder 02_DEAD_ZONE folder.

![[reverse_dead_zone.png|center|532]]


### 2. Controller - position control based on the encoder count value

### 3. Ultrasonic sensor - interfacing and distance measurement

### 4. Radar Implementation - output distance data for different angles

### 5. Visualization


















