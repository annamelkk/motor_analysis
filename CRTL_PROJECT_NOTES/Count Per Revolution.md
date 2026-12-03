Since the motors has a gearbox the encoder count of 12 converts to different output value after the shaft. To find this number a test code was flashed into the board. Where an approximate time of one revolution is found via experimenting and then the count is found.

To experimentally find the count per shaft full rotation, I estimated the time of one revolution. After this I set a loop that checks the counts per revolution of two rotations, and then divides the total count to the number of rotations. I repeated the test 5 times.

After several tests, I fount the average of values I got experimentally:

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


so the count per revolution is around 1198.80, This will help to find the RPM.

This also helps in finding the gear ratio. Since the count per revolution of the encoder is 12, and count per output revolution is around 1200, the gear ratio should be 100.

