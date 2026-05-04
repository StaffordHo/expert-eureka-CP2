import csv, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Load all experiment data
experiments = [
    ('No Opt\n(Level 0)', 'exp_opt0.csv'),
    ('Extended\n(Level 2)', 'exp_opt2.csv'),
    ('All Fused\n(Level 99)', 'exp_optALL.csv'),
    ('All + Pin\nThread', 'exp_optALL_pin.csv'),
    ('No Arena\nAllocator', 'exp_noarena.csv')
]

means, mins, maxes, jitters, all_totals = [], [], [], [], []
labels = []
for name, f in experiments:
    rows = list(csv.reader(open(f)))
    hdr = rows[0]
    data = rows[1:]
    tot = [float(r[hdr.index('total_ms')]) for r in data]
    labels.append(name)
    means.append(sum(tot)/len(tot))
    mins.append(min(tot))
    maxes.append(max(tot))
    jitters.append(max(tot)-min(tot))
    all_totals.append(tot)

colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6']

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('YOLOX-S Optimization Experiment Results\n(Generic C++ ONNX Adapter for Intel Atom Vision Controller)', fontsize=13, fontweight='bold')

# Chart 1: Mean inference comparison
ax1 = axes[0]
bars = ax1.bar(labels, means, color=colors, edgecolor='white', linewidth=1.5)
for bar, val in zip(bars, means):
    ax1.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 5,
             f'{val:.1f}ms', ha='center', va='bottom', fontweight='bold', fontsize=9)
ax1.set_ylabel('Mean Total Latency (ms)')
ax1.set_title('Mean End-to-End Latency')
ax1.set_ylim(0, max(means)*1.15)
ax1.axhline(y=means[1], color='gray', linestyle='--', alpha=0.5, label='Baseline')
ax1.legend()

# Chart 2: Jitter (max-min) comparison
ax2 = axes[1]
bars2 = ax2.bar(labels, jitters, color=colors, edgecolor='white', linewidth=1.5)
for bar, val in zip(bars2, jitters):
    ax2.text(bar.get_x() + bar.get_width()/2., bar.get_height() + 3,
             f'{val:.1f}ms', ha='center', va='bottom', fontweight='bold', fontsize=9)
ax2.set_ylabel('Jitter (max - min) (ms)')
ax2.set_title('Latency Jitter (Determinism)')
ax2.set_ylim(0, max(jitters)*1.2)

# Chart 3: Box plot of all latencies
ax3 = axes[2]
short_labels = ['No Opt', 'Extended', 'All Fused', 'All+Pin', 'No Arena']
bp = ax3.boxplot(all_totals, labels=short_labels, patch_artist=True)
for patch, color in zip(bp['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax3.set_ylabel('Total Latency (ms)')
ax3.set_title('Latency Distribution (Box Plot)')
ax3.tick_params(axis='x', rotation=25)

plt.tight_layout()
plt.savefig('optimization_experiments.png', dpi=150, bbox_inches='tight')
print('Chart saved as optimization_experiments.png')

# Speedup summary
baseline = means[1]
print(f'\nSpeedup Summary (vs Extended baseline {baseline:.1f}ms):')
for i in range(len(labels)):
    name_flat = labels[i].replace('\n', ' ')
    m = means[i]
    pct = ((baseline - m) / baseline) * 100
    symbol = "faster" if pct > 0 else "slower"
    print(f'  {name_flat:20s}: {m:.1f}ms ({abs(pct):.1f}% {symbol})')
