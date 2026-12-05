"""Radar-style display of ultrasonic sweep data.

Data rows are: time_ms, angle_deg, distance_cm  (distance -1 or 0 = no echo).

show_radar()       - replay the saved curr_data.csv
show_radar_live()  - read the serial port and draw as the data arrives
                     (the data is also saved to curr_data.csv)
"""
import csv
import threading
import time
from collections import deque

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.colors import to_rgb
from matplotlib.patches import Arc, Circle, Wedge

CSV_FILE_PATH = "curr_data.csv"

# ---- Settings ----
SPEED = 1.0            # replay speed (1.0 = real time)
PERSISTENCE_S = 8.0    # how long a detected dot stays on screen
TRAIL_DEG = 35         # length of the fading sweep trail
MIN_DIST_CM = 2.0      # closer readings are treated as noise
MAX_DIST_CM = 400.0    # farther readings are treated as noise
RING_STEP_CM = 50      # distance between range rings

# ---- Live mode: must match the Arduino sketch ----
LIVE_SWEEP_DEG = 180   # SWEEP_DEG in radar.ino
LIVE_RANGE_CM = 200    # outer ring of the live display

# ---- Themes (press T in the window to switch) ----
THEME = "dark"         # "dark" or "light": the theme the window opens with

THEMES = {
    "dark": {              # navy
        "bg": "#030a1a", "grid": "#1b4b8f", "accent": "#3fb8ff",
        "text": "#9fd8ff", "dot": "#eaf9ff", "arm": "#bfe9ff",
    },
    "light": {             # pastel blue
        "bg": "#ffffff", "grid": "#9cc3e8", "accent": "#3b86d6",
        "text": "#2f5f95", "dot": "#0d2b57", "arm": "#2a6fc2",
    },
}


def build_radar(span, R, theme=THEME):
    """Create the figure. Returns (fig, draw); draw(t, ang, dist, sim_t) renders one frame."""
    state = {"theme": theme if theme in THEMES else "dark"}
    colors = lambda: THEMES[state["theme"]]
    half = span <= 200                         # half-disc for sweeps up to ~180 deg
    if not half:
        span = 360.0
    offset = -span / 2 if half else 0.0        # on-screen bearing = angle + offset
    lo, hi = offset, offset + span

    def xy(bearing_deg, r):                    # bearing: degrees clockwise from "up"
        b = np.radians(bearing_deg)
        return r * np.sin(b), r * np.cos(b)

    fig, ax = plt.subplots(figsize=(9, 6 if half else 8.5))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    ax.set_aspect("equal")
    ax.axis("off")
    pad = 1.16
    ax.set_xlim(-R * pad, R * pad)
    ax.set_ylim(-0.16 * R if half else -R * pad, R * pad)

    # ---- Static background ----
    styled = {"grid": [], "accent": [], "text": []}   # artists recoloured on theme change
    th1, th2 = 90 - span / 2, 90 + span / 2    # matplotlib angles (counter-clockwise)
    for r in np.arange(RING_STEP_CM, R + 1, RING_STEP_CM):
        outer = abs(r - R) < 1e-6
        arc = Arc((0, 0), 2 * r, 2 * r, theta1=th1, theta2=th2,
                  lw=2.0 if outer else 1.2, alpha=0.9)
        ax.add_patch(arc)
        styled["accent" if outer else "grid"].append(arc)
        styled["text"].append(ax.text(0.015 * R, r, f"{r:.0f} cm", alpha=0.6,
                                      fontsize=8, ha="left", va="bottom"))

    stop = span + 1 if half else span
    for a in np.arange(0, stop, 30):           # spokes every 30 degrees
        x, y = xy(a + offset, R)
        styled["grid"].append(ax.plot([0, x], [0, y], lw=1.0, alpha=0.7)[0])
        lx, ly = xy(a + offset, R * 1.10)
        styled["text"].append(ax.text(lx, ly, f"{a:.0f}\u00b0", fontsize=9,
                                      ha="center", va="center"))
    for a in np.arange(0, stop, 10):           # outer tick marks every 10 degrees
        major = (a % 30 == 0)
        x1, y1 = xy(a + offset, R * 1.015)
        x2, y2 = xy(a + offset, R * (1.05 if major else 1.035))
        styled["accent"].append(ax.plot([x1, x2], [y1, y2], lw=1.6 if major else 1.0,
                                        alpha=0.9)[0])

    center = Circle((0, 0), 0.012 * R, zorder=5)
    ax.add_patch(center)

    # ---- Moving parts ----
    n_trail = 36
    trail = []
    for _ in range(n_trail):
        w = Wedge((0, 0), R, 0, 0, edgecolor="none", alpha=0.0, zorder=2)
        ax.add_patch(w)
        trail.append(w)
    arm, = ax.plot([0, 0], [0, 0], lw=2.2, zorder=6)

    glow = ax.scatter(np.empty(0), np.empty(0), s=450, edgecolors="none", zorder=7)
    dots = ax.scatter(np.empty(0), np.empty(0), s=70, edgecolors="none", zorder=8)

    readout = ax.text(-R * pad * 0.98, R * pad * 0.97, "",
                      fontsize=11, family="monospace", va="top", ha="left")
    title = ax.text(R * pad * 0.98, R * pad * 0.97, "ULTRASONIC RADAR",
                    fontsize=11, family="monospace", va="top", ha="right")

    def apply_theme(name):
        state["theme"] = name
        c = THEMES[name]
        fig.set_facecolor(c["bg"])
        ax.set_facecolor(c["bg"])
        for a in styled["grid"]:
            a.set_color(c["grid"]) if hasattr(a, "set_data") else a.set_edgecolor(c["grid"])
        for a in styled["accent"]:
            a.set_color(c["accent"]) if hasattr(a, "set_data") else a.set_edgecolor(c["accent"])
        for a in styled["text"]:
            a.set_color(c["text"])
        title.set_color(c["text"])
        readout.set_color(c["accent"])
        center.set_color(c["accent"])
        arm.set_color(c["arm"])
        for w in trail:
            w.set_facecolor(c["accent"])
        fig.canvas.draw_idle()

    def on_key(event):
        if event.key == "t":                   # switch between dark and light
            apply_theme("light" if state["theme"] == "dark" else "dark")

    fig.canvas.mpl_connect("key_press_event", on_key)
    apply_theme(state["theme"])

    def clear_dots():
        for sc in (dots, glow):
            sc.set_offsets(np.empty((0, 2)))
            sc.set_facecolors(np.empty((0, 4)))

    def draw(t, ang, dist, sim_t):
        if len(t) < 2:                          # nothing received yet
            readout.set_text("WAITING FOR DATA...")
            arm.set_data([0, 0], [0, 0])
            for w in trail:
                w.set_alpha(0.0)
            clear_dots()
            return

        ang_now = float(np.interp(sim_t, t, ang))
        ang_prev = float(np.interp(max(sim_t - 0.15, t[0]), t, ang))
        direction = 1 if ang_now >= ang_prev else -1
        bearing = ang_now + offset

        x, y = xy(bearing, R)
        arm.set_data([0, x], [0, y])

        step = TRAIL_DEG / n_trail
        for k, w in enumerate(trail):
            b1 = bearing - direction * k * step
            b2 = bearing - direction * (k + 1) * step
            if half:
                b1, b2 = np.clip(b1, lo, hi), np.clip(b2, lo, hi)
            m1, m2 = 90 - b1, 90 - b2
            w.set_theta1(min(m1, m2))
            w.set_theta2(max(m1, m2))
            w.set_alpha(0.40 * (1 - k / n_trail) ** 2)

        # valid echoes that happened within the persistence window
        mask = ((dist >= MIN_DIST_CM) & (dist <= MAX_DIST_CM)
                & (t <= sim_t) & (sim_t - t < PERSISTENCE_S))
        a_det, d_det = ang[mask], dist[mask]
        alpha = np.clip(1 - (sim_t - t[mask]) / PERSISTENCE_S, 0, 1)
        px, py = xy(a_det + offset, d_det)
        pts = np.column_stack([px, py])
        c = colors()
        dot_rgb, glow_rgb = to_rgb(c["dot"]), to_rgb(c["accent"])
        dots.set_offsets(pts)
        dots.set_facecolors(np.column_stack([np.tile(dot_rgb, (len(alpha), 1)), alpha]))
        glow.set_offsets(pts)
        glow.set_facecolors(np.column_stack([np.tile(glow_rgb, (len(alpha), 1)), alpha * 0.22]))

        text = f"ANGLE  {ang_now:6.1f}\u00b0\n"
        if len(d_det):
            text += f"OBJECT {d_det[-1]:6.1f} cm @ {a_det[-1]:.0f}\u00b0\n"
        else:
            text += "OBJECT    ---\n"
        text += f"TIME   {sim_t:6.1f} s"
        readout.set_text(text)

    return fig, draw


# ---------------------------------------------------------------- replay ----

def load_data():
    t, ang, dist = [], [], []
    with open(CSV_FILE_PATH, "r", newline="") as csv_file:
        for row in csv.reader(csv_file):
            try:
                t_ms, a, d = float(row[0]), float(row[1]), float(row[2])
            except (ValueError, IndexError):
                continue                       # header or damaged row
            t.append(t_ms / 1000.0)
            ang.append(a)
            dist.append(d)
    return np.array(t), np.array(ang), np.array(dist)


def show_radar(speed=SPEED, theme=THEME):
    """Replay the saved CSV in a loop."""
    try:
        t, ang, dist = load_data()
    except FileNotFoundError:
        print(f"{CSV_FILE_PATH} not found. Acquire data first.")
        return
    if len(t) < 2:
        print("No valid measurements found. Acquire data first.")
        return

    t = t - t[0]
    duration = float(t[-1])
    span = max(10.0, round(float(ang.max()) / 10.0) * 10.0)
    valid = (dist >= MIN_DIST_CM) & (dist <= MAX_DIST_CM)
    max_valid = float(dist[valid].max()) if valid.any() else 100.0
    R = max(100.0, np.ceil(max_valid * 1.15 / RING_STEP_CM) * RING_STEP_CM)

    fig, draw = build_radar(span, R, theme)
    start = time.time()

    def update(_):
        draw(t, ang, dist, ((time.time() - start) * speed) % duration)
        return []

    anim = FuncAnimation(fig, update, interval=33, cache_frame_data=False)
    plt.show()
    del anim


# ------------------------------------------------------------------ live ----

class LiveReader(threading.Thread):
    """Reads 'time_ms,angle,distance' lines from the serial port in the background."""

    def __init__(self, port, baud, save_path=CSV_FILE_PATH):
        super().__init__(daemon=True)
        import serial
        self.ser = serial.Serial(port, baud, timeout=0.5)   # raises if the port is missing
        self.save_path = save_path
        self.rows = deque(maxlen=1500)
        self.lock = threading.Lock()
        self.stop_event = threading.Event()
        self.error = None

    def run(self):
        try:
            self.ser.reset_input_buffer()
            with open(self.save_path, "w", newline="") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(["time_ms", "angle_deg", "distance_cm"])
                while not self.stop_event.is_set():
                    line = self.ser.readline().decode("utf-8", errors="ignore").strip()
                    fields = [f.strip() for f in line.split(",")]
                    if len(fields) != 3:
                        continue
                    try:
                        t_ms, a, d = map(float, fields)
                    except ValueError:
                        continue               # status messages from the Arduino
                    writer.writerow([t_ms, a, d])
                    csv_file.flush()
                    with self.lock:
                        if self.rows and t_ms / 1000.0 < self.rows[-1][0]:
                            self.rows.clear()  # board was reset: time started over
                        self.rows.append((t_ms / 1000.0, a, d))
        except Exception as err:
            self.error = err
        finally:
            self.ser.close()

    def snapshot(self):
        with self.lock:
            data = list(self.rows)
        if not data:
            return np.empty(0), np.empty(0), np.empty(0)
        arr = np.array(data)
        return arr[:, 0], arr[:, 1], arr[:, 2]


def show_radar_live(port, baud=115200, sweep_deg=LIVE_SWEEP_DEG,
                    range_cm=LIVE_RANGE_CM, theme=THEME):
    """Draw the radar live from the serial port. Close the window to stop."""
    try:
        reader = LiveReader(port, baud)
    except Exception as err:
        print(f"Could not open {port}: {err}")
        return

    fig, draw = build_radar(sweep_deg, range_cm, theme)
    reader.start()
    print(f"Live radar on {port}. Recording to {CSV_FILE_PATH}. Close the window to stop.")
    reported = False

    def update(_):
        nonlocal reported
        if reader.error and not reported:
            print(f"Serial error: {reader.error}")
            reported = True
            plt.close(fig)
            return []
        t, ang, dist = reader.snapshot()
        draw(t, ang, dist, float(t[-1]) if len(t) else 0.0)
        return []

    anim = FuncAnimation(fig, update, interval=33, cache_frame_data=False)
    try:
        plt.show()
    finally:
        reader.stop_event.set()
        reader.join(timeout=2)
        print(f"Data saved in {CSV_FILE_PATH}")
    del anim


if __name__ == "__main__":
    show_radar()
