from dead_zone_acquisition import acquire_dead_zone
from dead_zone_plot import (load_dead_zone, print_statistics,
                            plot_dead_zone_runs, plot_dead_zone_summary)

SERIAL_PORT = '/dev/ttyACM0'   # select port (e.g. 'COM4' on Windows)
BAUD_RATE = 115200
NUM_RUNS = 5                   # how many measurements to take

# uncomment which one is going to be used

# 1) measure: appends NUM_RUNS runs to dead_zone.csv
#acquire_dead_zone(SERIAL_PORT, BAUD_RATE, NUM_RUNS)

# 2) plot the data in dead_zone.csv
print_statistics(load_dead_zone())
plot_dead_zone_runs()          # start/stop duty of every run
plot_dead_zone_summary()       # mean +- std per direction
