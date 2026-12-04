import csv
import time
import serial

CSV_FILE_PATH = "curr_data.csv"

def get_data(serial_port, baud_rate=115200):
    """Save Arduino CSV lines formatted as elapsed_ms,duty,rpm."""
    print(f"Opening {serial_port} at {baud_rate} baud...")
    ser = serial.Serial(serial_port, baud_rate, timeout=1)
    time.sleep(2)                 # Allow Arduino auto-reset
    ser.reset_input_buffer()

    try:
        # Start a clean file for each new experiment.
        with open(CSV_FILE_PATH, "w", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["time_ms", "target_count", "count"])
            print(f"Recording to {CSV_FILE_PATH}. Press Ctrl+C to stop.")

            while True:
                line = ser.readline().decode("utf-8", errors="ignore").strip()
                fields = [field.strip() for field in line.split(",")]
                if len(fields) != 3:
                    continue
                try:
                    elapsed_ms, target_count, count = map(float, fields)
                except ValueError:
                    continue  # Ignore headers and Arduino status messages

                writer.writerow([elapsed_ms, target_count, count])
                csv_file.flush()
                print(f"{elapsed_ms:.0f},{target_count:.0f},{count:.2f}")

    except KeyboardInterrupt:
        print("\nStopping data collection.")
    finally:
        ser.close()
        print(f"Data saved in {CSV_FILE_PATH}")

