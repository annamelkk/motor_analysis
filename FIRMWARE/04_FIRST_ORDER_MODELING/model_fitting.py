import csv
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

CSV_FILE_PATH = "curr_data.csv"

def fit_model():
    """Fit a first-order (with optional dead time) model to step-response data.

    Model: y(t) = y0 + K*U*(1 - exp(-(t-L)/tau)) for t >= L, else y0
    Expects the CSV from the step-response sketch, where t = 0 is the step.
    """
    t, u, y = [], [], []
    with open(CSV_FILE_PATH, "r", newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            try:
                t.append(float(row["time_ms"]) / 1000.0)   # ms -> s
                u.append(float(row["duty_percent"]))
                y.append(float(row["rpm"]))
            except (ValueError, KeyError, TypeError):
                continue

    if len(t) < 10:
        print("Not enough valid data. Acquire a step response first.")
        return

    t, u, y = np.array(t), np.array(u), np.array(y)

    pre = t < 0
    post = t >= 0
    if not post.any():
        print("No samples at or after t = 0. Is this step-response data?")
        return

    y0 = y[pre].mean() if pre.any() else y[0]    # rest baseline
    U = np.median(u[post])                       # step size (% duty)
    if U == 0:
        print("Step size is 0. Is this step-response data?")
        return

    def model(tt, K, tau, L):
        return y0 + K * U * (1 - np.exp(-np.clip(tt - L, 0, None) / tau))

    y_final = y[post][-max(5, len(y[post]) // 10):].mean()
    p0 = [(y_final - y0) / U, 0.1, 0.0]
    K_lo = min(0, p0[0] * 5)
    K_hi = max(0, p0[0] * 5)
    try:
        (K, tau, L), _ = curve_fit(model, t, y, p0=p0,
                                   bounds=([K_lo, 1e-3, 0], [K_hi, 5, 0.2]))
    except (RuntimeError, ValueError) as err:
        print(f"Fit failed: {err}")
        return

    residuals = y - model(t, K, tau, L)
    rmse = np.sqrt(np.mean(residuals ** 2))

    print(f"\nStep size   U   = {U:.1f} %")
    print(f"Baseline    y0  = {y0:.2f} RPM")
    print(f"Gain        K   = {K:.3f} RPM/%")
    print(f"Time const  tau = {tau * 1000:.1f} ms")
    print(f"Dead time   L   = {L * 1000:.1f} ms")
    print(f"Fit RMSE        = {rmse:.2f} RPM")
    print(f"G(s) = {K:.3f} * e^(-{L:.4f}s) / ({tau:.4f}s + 1)")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    ax1.plot(t, y, ".", label="measured")
    ax1.plot(t, model(t, K, tau, L), label=f"fit (K={K:.2f}, tau={tau*1000:.0f} ms)")
    ax1.set(title="First-order fit", ylabel="RPM")
    ax1.legend()
    ax1.grid(True)

    ax2.plot(t, residuals, ".")
    ax2.axhline(0, color="k", linewidth=0.8)
    ax2.set(title="Residuals", xlabel="Time (s)", ylabel="RPM")
    ax2.grid(True)

    fig.tight_layout()
    plt.show()

    return K, tau, L

if __name__ == "__main__":
    fit_model()
