import csv
import numpy as np
import matplotlib.pyplot as plt

'''
Plots the dead zone measurements from dead_zone.csv.
CSV columns: run, direction (forward/reverse), start_duty, stop_duty
  start_duty = duty at which the motor starts moving (ramping up)
  stop_duty  = first duty at which the motor is no longer moving (ramping down)
Add a new row per measurement; the plots and statistics update automatically.
'''

CSV_FILE = 'dead_zone.csv'
DIRECTIONS = ['forward', 'reverse']


def load_dead_zone(csv_file_path=CSV_FILE):
    """Returns {direction: {'run': [...], 'start': [...], 'stop': [...]}}"""
    data = {d: {'run': [], 'start': [], 'stop': []} for d in DIRECTIONS}
    with open(csv_file_path, newline='') as f:
        for row in csv.DictReader(f):
            d = row['direction'].strip()
            data[d]['run'].append(int(row['run']))
            data[d]['start'].append(float(row['start_duty']))
            data[d]['stop'].append(float(row['stop_duty']))
    return data


def print_statistics(data):
    """Mean and standard deviation per direction (copy into the report)."""
    print("direction, start_mean, start_std, stop_mean, stop_std, n")
    for d in DIRECTIONS:
        s, e = np.array(data[d]['start']), np.array(data[d]['stop'])
        print(f"{d}, {s.mean():.2f}, {s.std(ddof=1):.2f}, "
              f"{e.mean():.2f}, {e.std(ddof=1):.2f}, {len(s)}")


def plot_dead_zone_runs(save_as=None):
    """Start and stop duty for every run, with mean lines (one subplot per direction)."""
    data = load_dead_zone()
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)

    for ax, d in zip(axes, DIRECTIONS):
        runs = data[d]['run']
        start, stop = np.array(data[d]['start']), np.array(data[d]['stop'])

        ax.plot(runs, start, 'o-', color='tab:blue', label='Start duty (moving)')
        ax.plot(runs, stop, 's-', color='tab:red', label='Stop duty (stopped)')
        ax.axhline(start.mean(), color='tab:blue', linestyle='--', linewidth=1,
                   label=f'Start mean = {start.mean():.1f}')
        ax.axhline(stop.mean(), color='tab:red', linestyle='--', linewidth=1,
                   label=f'Stop mean = {stop.mean():.1f}')

        ax.set_title(d.capitalize())
        ax.set_xlabel('Run')
        ax.set_xticks(runs)
        ax.grid(True)
        ax.legend(fontsize=8)

    axes[0].set_ylabel('Duty [%]')
    fig.suptitle('Dead zone measurements')
    fig.tight_layout()
    if save_as:
        fig.savefig(save_as, dpi=200, bbox_inches='tight')
    plt.show()


def plot_dead_zone_summary(save_as=None):
    """Mean start/stop duty per direction with std error bars (one summary figure)."""
    data = load_dead_zone()
    x = np.arange(len(DIRECTIONS))
    w = 0.35

    start_m = [np.mean(data[d]['start']) for d in DIRECTIONS]
    start_s = [np.std(data[d]['start'], ddof=1) for d in DIRECTIONS]
    stop_m = [np.mean(data[d]['stop']) for d in DIRECTIONS]
    stop_s = [np.std(data[d]['stop'], ddof=1) for d in DIRECTIONS]

    plt.figure(figsize=(7, 5))
    plt.bar(x - w / 2, start_m, w, yerr=start_s, capsize=4,
            color='tab:blue', label='Start duty (moving)')
    plt.bar(x + w / 2, stop_m, w, yerr=stop_s, capsize=4,
            color='tab:red', label='Stop duty (stopped)')
    plt.xticks(x, [d.capitalize() for d in DIRECTIONS])
    plt.ylabel('Duty [%]')
    plt.title('Dead zone: mean ± std')
    plt.grid(True, axis='y')
    plt.legend()
    if save_as:
        plt.savefig(save_as, dpi=200, bbox_inches='tight')
    plt.show()


def plot_duty_vs_speed_with_dead_zone(save_as=None):
    """
    Overlays the measured dead zone (shaded) on the steady-state duty vs. speed curve.
    Needs data_plotting.py and curr_data.csv from the previous step.
    """
    from data_plotting import load_data, steady_state_per_duty

    dz = load_dead_zone()
    fwd_start = np.mean(dz['forward']['start'])
    rev_start = np.mean(dz['reverse']['start'])

    _, duty, rpm = load_data()
    d, mean, std = steady_state_per_duty(duty, rpm)

    plt.figure(figsize=(8, 6))
    plt.errorbar(d, mean, yerr=std, fmt='o-', capsize=3, label='Steady-state speed')
    plt.axvspan(-rev_start, fwd_start, color='gray', alpha=0.25,
                label=f'Dead zone (-{rev_start:.1f}% to +{fwd_start:.1f}%)')
    plt.axhline(0, color='k', linewidth=0.8)
    plt.axvline(0, color='k', linewidth=0.8)
    plt.xlabel('Duty [%]')
    plt.ylabel('Steady-state speed [RPM]')
    plt.title('DC motor: speed vs. duty with dead zone')
    plt.grid(True)
    plt.legend()
    if save_as:
        plt.savefig(save_as, dpi=200, bbox_inches='tight')
    plt.show()
