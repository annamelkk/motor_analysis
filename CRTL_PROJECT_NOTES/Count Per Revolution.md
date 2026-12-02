Since the motors has a gearbox the encoder count of 12 converts to different output value after the shaft. To find this number a test code was flashed into the board. Where an approximate time of one revolution is found via experimenting and then the count is found.

After several tests, I fount the average of values I got experimentally:

```fish
run 1:
Total count: 3552
Counts per output rev: 1184.00

run 2:
Total count: 3575
Counts per output rev: 1191.67

run 3:
Total count: 3585
Counts per output rev: 1195.00

run 4:
Total count: 3585
Counts per output rev: 1195.00

run 5:
Total count: 3588
Counts per output rev: 1196.00

```


so the count per revolution is around 1192.334, This will help to find the RPM.