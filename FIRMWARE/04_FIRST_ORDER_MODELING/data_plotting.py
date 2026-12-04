import csv
from collections import defaultdict
import matplotlib.pyplot as plt

CSV_FILE_PATH = "curr_data.csv"

def plot_data():
    time_ms, duty, rpm = [], [], []

    with open(CSV_FILE_PATH, "r", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            try:
                time_ms.append(float(row["time_ms"]))
                duty.append(float(row["duty_percent"]))
                rpm.append(float(row["rpm"]))
            except (ValueError, KeyError, TypeError):
                continue

    if not time_ms:
        print("No valid measurements found. Acquire data first.")
        return

    # Calculate mean RPM for each commanded duty level.
    grouped = defaultdict(list)
    for d, speed in zip(duty, rpm):
        grouped[d].append(speed)

    duty_levels = sorted(grouped)
    average_rpm = [sum(grouped[d]) / len(grouped[d]) for d in duty_levels]

    fig, axes = plt.subplots(3, 1, figsize=(10, 11))

    axes[0].plot(time_ms, duty)
    axes[0].set(title="Duty cycle vs time", xlabel="Time (ms)", ylabel="Duty (%)")
    axes[0].grid(True)

    axes[1].plot(time_ms, rpm)
    axes[1].set(title="Motor speed vs time", xlabel="Time (ms)", ylabel="RPM")
    axes[1].grid(True)

    axes[2].plot(duty_levels, average_rpm, "o-")
    axes[2].set(title="Average RPM vs duty cycle",
                xlabel="Duty (%)", ylabel="Average RPM")
    axes[2].grid(True)

    fig.tight_layout()
    plt.show()

if __name__ == "__main__":
    plot_data()
