"""Plot the sweep reference (triangle) against the measured output.

Reads curr_data.csv rows of: time_ms, angle_deg, distance_cm
The reference is recomputed here with the same formula as getReference()
in radar.ino, so SWEEP_DEG and SWEEP_TIME_MS must match the sketch.
"""
import csv

import numpy as np
import matplotlib.pyplot as plt

CSV_FILE_PATH = "curr_data.csv"

SWEEP_DEG = 180          # SWEEP_DEG in radar.ino
SWEEP_TIME_MS = 5000     # SWEEP_TIME_MS in radar.ino
MIN_DIST_CM = 2.0        # distances outside this range are treated as "no echo"
MAX_DIST_CM = 400.0


def reference_deg(t_ms):
    """Triangle wave: 0 -> SWEEP_DEG -> 0 -> ... (same logic as getReference())."""
    phase = np.mod(t_ms, 2 * SWEEP_TIME_MS)
    frac = np.where(phase < SWEEP_TIME_MS,
                    phase / SWEEP_TIME_MS,
                    (2 * SWEEP_TIME_MS - phase) / SWEEP_TIME_MS)
    return SWEEP_DEG * frac


def plot_sweep():
    t_ms, angle, dist = [], [], []
    try:
        with open(CSV_FILE_PATH, "r", newline="") as csv_file:
            for row in csv.reader(csv_file):
                try:
                    t_ms.append(float(row[0]))
                    angle.append(float(row[1]))
                    dist.append(float(row[2]))
                except (ValueError, IndexError):
                    continue                    # header or damaged row
    except FileNotFoundError:
        print(f"{CSV_FILE_PATH} not found. Acquire data first.")
        return

    if len(t_ms) < 2:
        print("No valid measurements found. Acquire data first.")
        return

    t_ms, angle, dist = np.array(t_ms), np.array(angle), np.array(dist)
    t = t_ms / 1000.0
    ref = reference_deg(t_ms)
    error = ref - angle

    print(f"\nSweep tracking ({len(t)} samples, {t[-1] - t[0]:.1f} s)")
    print(f"RMS error        = {np.sqrt(np.mean(error ** 2)):.2f} deg")
    print(f"Max |error|      = {np.abs(error).max():.2f} deg")
    print(f"Peak at far end  = {angle.max():.1f} deg (target {SWEEP_DEG})")
    print(f"Low point at 0   = {angle.min():.1f} deg (target 0)")

    valid = (dist >= MIN_DIST_CM) & (dist <= MAX_DIST_CM)

    fig, axes = plt.subplots(3, 1, figsize=(10, 11), sharex=True)

    axes[0].plot(t, ref, "--", label="reference (triangle)")
    axes[0].plot(t, angle, label="measured angle")
    axes[0].set(title="Sweep reference vs measured angle", ylabel="Angle (deg)")
    axes[0].legend()
    axes[0].grid(True)

    axes[1].plot(t, error)
    axes[1].axhline(0, color="k", linewidth=0.8)
    axes[1].set(title="Tracking error (reference - measured)", ylabel="Error (deg)")
    axes[1].grid(True)

    axes[2].plot(t[valid], dist[valid], "o", markersize=4)
    axes[2].set(title="Detected distance vs time (echoes only)",
                xlabel="Time (s)", ylabel="Distance (cm)")
    axes[2].grid(True)

    fig.tight_layout()
    plt.show()


if __name__ == "__main__":
    plot_sweep()
