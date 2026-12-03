import csv
import os
import time
import serial

'''
Listens to the dead zone sketch (02_dead_zone.ino), which starts measuring on its
own as soon as the port is opened, and appends the results of NUM_RUNS runs to dead_zone.csv in the format used by dead_zone_plot.py:
    run,direction,start_duty,stop_duty
Run numbers continue from the highest run already in the file.
To start fresh, delete or rename dead_zone.csv first.
'''

CSV_FILE = 'dead_zone.csv'
HEADER = ['run', 'direction', 'start_duty', 'stop_duty']
RUN_TIMEOUT_S = 180   # a full run (both directions) takes well under this


def _next_run_number(csv_file_path):
    """Highest run number already in the CSV, plus one."""
    last = 0
    if os.path.exists(csv_file_path):
        with open(csv_file_path, newline='') as f:
            for row in csv.DictReader(f):
                try:
                    last = max(last, int(row['run']))
                except (ValueError, KeyError, TypeError):
                    pass
    return last + 1


def _read_one_run(ser):
    """
    Reads serial lines until the sketch prints 'done'.
    Returns {'forward': (start, stop), 'reverse': (start, stop)}.
    '#' lines are status messages and are only displayed.
    """
    results = {}
    t0 = time.time()
    while time.time() - t0 < RUN_TIMEOUT_S:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        if not line:
            continue

        if line.startswith('#'):
            if line.startswith('# ramp'):
                print(f"\r{line:<30}", end='', flush=True)   # progress on one line
            else:
                print(f"\n{line}")
            continue

        if line == 'done':
            print()
            return results

        parts = line.split(',')
        if len(parts) == 3 and parts[0] in ('forward', 'reverse'):
            try:
                results[parts[0]] = (int(parts[1]), int(parts[2]))
            except ValueError:
                print(f"\nSkipping malformed line: {line}")

    raise TimeoutError("No 'done' received from the board (is the sketch uploaded?)")


def acquire_dead_zone(serial_port, baud_rate, num_runs=5, csv_file_path=CSV_FILE):
    # Opening the port is what starts the measurements on the board
    ser = serial.Serial(serial_port, baud_rate, timeout=1)

    run = _next_run_number(csv_file_path)
    new_file = not os.path.exists(csv_file_path) or os.path.getsize(csv_file_path) == 0

    try:
        with open(csv_file_path, mode='a', newline='') as csv_file:
            writer = csv.writer(csv_file)
            if new_file:
                writer.writerow(HEADER)

            collected = 0
            while collected < num_runs:
                print(f"--- waiting for measurement {collected + 1} of {num_runs} (run {run}) ---")
                results = _read_one_run(ser)

                # Only keep runs where motion was detected in both directions
                valid = all(d in results and min(results[d]) >= 0
                            for d in ('forward', 'reverse'))
                if not valid:
                    print(f"Run discarded (no motion detected or incomplete): {results}")
                    continue

                for direction in ('forward', 'reverse'):
                    start, stop = results[direction]
                    writer.writerow([run, direction, start, stop])
                    print(f"run {run}: {direction}, start={start}, stop={stop}")
                csv_file.flush()
                run += 1
                collected += 1

    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        ser.close()   # closing the port also stops the motor on the board
