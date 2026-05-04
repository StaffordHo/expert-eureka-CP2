"""
Generate graphical evidence charts for the Viva-Voce gap solutions.
Chart 1: M4 Policy EWMA Feedback Loop (Gap 4 / Q11)
Chart 2: Multi-Object NMS Detection Counts (Gap 2 / Q9)
"""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# ====== Chart 1: M4 Policy EWMA Feedback Loop ======
rows = list(csv.DictReader(open('m4_policy_log.csv')))
frames = [int(r['frame_id']) for r in rows]
total = [float(r['total_ms']) for r in rows]
ewma  = [float(r['ewma_ms']) for r in rows]
setpt = [float(r['setpoint_ms']) for r in rows]
error = [float(r['error_ms']) for r in rows]

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
fig.suptitle('Policy M4: EWMA Feedback Controller Evidence\n(Control Theory Applied to Inference Scheduling)', 
             fontsize=14, fontweight='bold')

# Top: Latency + EWMA + Setpoint
ax1.plot(frames, total, 'o-', color='#3498db', linewidth=1.5, markersize=6, label='Frame Latency (Plant Output)', alpha=0.8)
ax1.plot(frames, ewma, 's-', color='#e74c3c', linewidth=2.5, markersize=7, label='EWMA (Smoothed Feedback)', zorder=3)
ax1.axhline(y=setpt[0], color='#2ecc71', linewidth=2, linestyle='--', label=f'Setpoint (Takt Time = {setpt[0]:.0f}ms)')
ax1.fill_between(frames, [setpt[0]*0.9]*len(frames), [setpt[0]*1.1]*len(frames), alpha=0.1, color='green', label='Acceptable Band')
ax1.set_ylabel('Latency (ms)', fontsize=12)
ax1.set_title('Plant Output vs Controller Setpoint', fontsize=12)
ax1.legend(loc='upper right', fontsize=9)
ax1.grid(True, alpha=0.3)
ax1.set_ylim(min(total)*0.9, setpt[0]*1.15)

# Bottom: Error signal
colors = ['#2ecc71' if e < 0 else '#e74c3c' for e in error]
ax2.bar(frames, error, color=colors, edgecolor='white', linewidth=0.8, alpha=0.8)
ax2.axhline(y=0, color='white', linewidth=1)
ax2.set_xlabel('Frame ID', fontsize=12)
ax2.set_ylabel('Error (ms) = EWMA - Setpoint', fontsize=12)
ax2.set_title('Error Signal (Negative = Within Deadline)', fontsize=12)
ax2.grid(True, alpha=0.3)

# Annotate
for i, e in enumerate(error):
    ax2.text(frames[i], e + (5 if e > 0 else -15), f'{e:.0f}', ha='center', fontsize=8, color='white')

plt.tight_layout()
plt.savefig('m4_feedback_chart.png', dpi=150, bbox_inches='tight', facecolor='#1a1a2e')

# Apply dark theme
for ax in [ax1, ax2]:
    ax.set_facecolor('#2d2d44')
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.title.set_color('white')
    for spine in ax.spines.values():
        spine.set_color('#555')
    ax.legend(facecolor='#2d2d44', edgecolor='#555', labelcolor='white')
fig.patch.set_facecolor('#1a1a2e')
fig.suptitle('Policy M4: EWMA Feedback Controller Evidence\n(Control Theory Applied to Inference Scheduling)', 
             fontsize=14, fontweight='bold', color='white')
plt.savefig('m4_feedback_chart.png', dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
print('Saved m4_feedback_chart.png')

# ====== Chart 2: NMS Detection Counts ======
nms_rows = list(csv.DictReader(open('nms_test.csv')))
# Get first-run data only (run=0)
first_run = [r for r in nms_rows if r['run_idx'] == '0']

img_names = [r['image'].split('\\')[-1].split('/')[-1] for r in first_run]
num_boxes = [int(r['num_boxes']) for r in first_run]
inf_times = [float(r['det_run_ms']) for r in first_run]

fig2, (ax3, ax4) = plt.subplots(1, 2, figsize=(14, 5))
fig2.suptitle('Multi-Object NMS Validation on COCO val2017\n(Gap 2: Stress-Testing the Anchor-Free Decode Pipeline)', 
              fontsize=14, fontweight='bold', color='white')
fig2.patch.set_facecolor('#1a1a2e')

# Detection counts
colors2 = ['#3498db', '#2ecc71', '#e74c3c']
bars = ax3.bar(img_names, num_boxes, color=colors2, edgecolor='white', linewidth=1.5)
for bar, val in zip(bars, num_boxes):
    ax3.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
             f'{val} objects', ha='center', va='bottom', fontweight='bold', fontsize=11, color='white')
ax3.set_ylabel('Objects Detected (after NMS)', fontsize=12)
ax3.set_title('Detection Count per Image', fontsize=12)
ax3.set_ylim(0, max(num_boxes) * 1.3)

# Inference times
bars2 = ax4.bar(img_names, inf_times, color=colors2, edgecolor='white', linewidth=1.5)
for bar, val in zip(bars2, inf_times):
    ax4.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 5,
             f'{val:.1f}ms', ha='center', va='bottom', fontweight='bold', fontsize=11, color='white')
ax4.set_ylabel('Inference Time (ms)', fontsize=12)
ax4.set_title('Inference Latency per Image', fontsize=12)
ax4.set_ylim(0, max(inf_times) * 1.2)

for ax in [ax3, ax4]:
    ax.set_facecolor('#2d2d44')
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.title.set_color('white')
    for spine in ax.spines.values():
        spine.set_color('#555')

plt.tight_layout()
plt.savefig('nms_validation_chart.png', dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
print('Saved nms_validation_chart.png')
