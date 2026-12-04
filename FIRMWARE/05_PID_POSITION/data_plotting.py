import csv
from collections import defaultdict
import matplotlib.pyplot as plt

CSV_FILE_PATH = "curr_data.csv"

def plot_data():
    time_ms, target_count, count = [], [], []

    with open(CSV_FILE_PATH, "r", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            try:
                time_ms.append(float(row["time_ms"]))
                target_count.append(float(row["target_count"]))
                count.append(float(row["count"]))
            except (ValueError, KeyError, TypeError):
                continue

    if not time_ms:
        print("No valid measurements found. Acquire data first.")
        return

    fig, axes = plt.subplots(2, 1, figsize=(10, 11))

    axes[0].plot(time_ms, target_count)
    axes[0].set(title="Target Count vs time", xlabel="Time (ms)", ylabel="Duty (%)")
    axes[0].grid(True)

    axes[1].plot(time_ms, count)
    axes[1].set(title="Count vs time", xlabel="Time (ms)", ylabel="RPM")
    axes[1].grid(True)

    fig.tight_layout()
    plt.show()

if __name__ == "__main__":
    plot_data()

