import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# Determine path relative to this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(SCRIPT_DIR, "scada_data_2026-07-21.csv")

df = pd.read_csv(csv_path, parse_dates=["timestamp"])

# Start of the day for warping
base_date = df["timestamp"].min().normalize()

# Function to warp the time (squeeze 00:00-08:00 and 18:00-24:00 by compression factor of 0.25)
def warp_time(dt_series):
    delta_hours = (dt_series - base_date).dt.total_seconds() / 3600.0
    comp = 0.25
    w = np.piecewise(
        delta_hours.values,
        [
            delta_hours.values <= 8,
            (delta_hours.values > 8) & (delta_hours.values <= 18),
            delta_hours.values > 18
        ],
        [
            lambda h: h * comp,
            lambda h: 8 * comp + (h - 8),
            lambda h: 8 * comp + 10 + (h - 18) * comp
        ]
    )
    return w

df["warped_time"] = warp_time(df["timestamp"])

# Calculate custom tick marks and labels for warped axis
comp_ratio = 0.25
tick_hours = [0, 2, 4, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 24]
def warp_hour(h, comp=0.25):
    if h <= 8:
        return h * comp
    elif h <= 18:
        return 8 * comp + (h - 8)
    else:
        return 8 * comp + 10 + (h - 18) * comp

tick_positions = [warp_hour(h, comp_ratio) for h in tick_hours]
tick_labels = [f"{h:02d}:00" if h < 24 else "00:00" for h in tick_hours]

plt.rcParams["figure.figsize"] = (14, 6)
plt.rcParams["font.size"] = 14
plt.rcParams["font.family"] = "Times New Roman"

# ------------------------------------------------------------------
# 1. Pressure chart: tank_pressure + pressure1-4
# ------------------------------------------------------------------
fig, ax = plt.subplots()
ax.plot(df["warped_time"], df["tank_pressure"], label="Tank Pressure", color="black", linewidth=2)
ax.plot(df["warped_time"], df["pressure1"], label="Compressor 1", alpha=0.7)
ax.plot(df["warped_time"], df["pressure2"], label="Compressor 2", alpha=0.7)
ax.plot(df["warped_time"], df["pressure3"], label="Compressor 3", alpha=0.7)
ax.plot(df["warped_time"], df["pressure4"], label="Compressor 4", alpha=0.7)
ax.set_title("Pressure - 2026-07-21 (Tank & Compressors)")
ax.set_ylabel("Pressure (Bar)")
ax.set_xlabel("Time")
ax.set_xticks(tick_positions)
ax.set_xticklabels(tick_labels)
ax.set_xlim(tick_positions[0], tick_positions[-1])
ax.legend(loc="upper right")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(SCRIPT_DIR, "1_pressure.png"), dpi=130)
plt.close(fig)

# ------------------------------------------------------------------
# 2. Temperature chart: temp1-4
# ------------------------------------------------------------------
fig, ax = plt.subplots()
for i in range(1, 5):
    ax.plot(df["warped_time"], df[f"temp{i}"], label=f"Temp {i}")
ax.axhline(70, color="red", linestyle="--", alpha=0.5, label="Max seen (70°C)")
ax.set_title("Temperature - 2026-07-21 (4 Compressors)")
ax.set_ylabel("Temperature (°C)")
ax.set_xlabel("Time")
ax.set_xticks(tick_positions)
ax.set_xticklabels(tick_labels)
ax.set_xlim(tick_positions[0], tick_positions[-1])
ax.legend(loc="upper right")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(SCRIPT_DIR, "2_temperature.png"), dpi=130)
plt.close(fig)

# ------------------------------------------------------------------
# 3. Motor runtime: state_motor1-4 as step chart + total ON time bar
# ------------------------------------------------------------------
fig, axes = plt.subplots(2, 1, figsize=(14, 9), gridspec_kw={"height_ratios": [2, 1]})

ax = axes[0]
offsets = {1: 3, 2: 2, 3: 1, 4: 0}
for i in range(1, 5):
    y = df[f"state_motor{i}"] * 0.8 + offsets[i]
    ax.fill_between(df["warped_time"], offsets[i], y, step="post", alpha=0.7, label=f"Motor {i}")
ax.set_yticks([0.4, 1.4, 2.4, 3.4])
ax.set_yticklabels(["Motor 4", "Motor 3", "Motor 2", "Motor 1"])
ax.set_title("Motor ON/OFF Timeline - 2026-07-21")
ax.set_xticks(tick_positions)
ax.set_xticklabels(tick_labels)
ax.set_xlim(tick_positions[0], tick_positions[-1])
ax.grid(alpha=0.3)

# estimate scan interval to convert samples to minutes
ts = df["timestamp"]
interval_sec = (ts.iloc[1] - ts.iloc[0]).total_seconds()
ax2 = axes[1]
totals_min = [df[f"state_motor{i}"].sum() * interval_sec / 60 for i in range(1, 5)]
bars = ax2.bar([f"Motor {i}" for i in range(1, 5)], totals_min, color=["#4C72B0", "#55A868", "#C44E52", "#8172B2"])
ax2.set_ylabel("Total Runtime (minutes)")
ax2.set_title("Total Runtime per Motor")
for b, v in zip(bars, totals_min):
    ax2.text(b.get_x() + b.get_width()/2, v, f"{v:.1f}m", ha="center", va="bottom")
ax2.grid(alpha=0.3, axis="y")

fig.tight_layout()
fig.savefig(os.path.join(SCRIPT_DIR, "3_motor_runtime.png"), dpi=130)
plt.close(fig)

# ------------------------------------------------------------------
# 4. Current chart: current1-4
# ------------------------------------------------------------------
fig, ax = plt.subplots()
for i in range(1, 5):
    ax.plot(df["warped_time"], df[f"current{i}"], label=f"Current {i}")
ax.set_title("Motor Current - 2026-07-21 (4 Compressors)")
ax.set_ylabel("Current (A)")
ax.set_xlabel("Time")
ax.set_xticks(tick_positions)
ax.set_xticklabels(tick_labels)
ax.set_xlim(tick_positions[0], tick_positions[-1])
ax.legend(loc="upper right")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(SCRIPT_DIR, "4_current.png"), dpi=130)
plt.close(fig)

print("Done. interval_sec=", interval_sec)
print("Motor runtime minutes:", dict(zip(range(1,5), totals_min)))
