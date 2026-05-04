import csv
import math
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


BASE_DIR = r"C:\XSITESITRSE\Y4T2\RSE4018"
OUT_DIR = os.path.join(BASE_DIR, "evidence_v28")
os.makedirs(OUT_DIR, exist_ok=True)


FILES = {
    "yolox_old": os.path.join(BASE_DIR, "bench_compare_yolox_old_samples.csv"),
    "yolox_new": os.path.join(BASE_DIR, "bench_compare_yolox_new_samples.csv"),
    "ocr_old": os.path.join(BASE_DIR, "bench_compare_ocr_old_samples.csv"),
    "ocr_new": os.path.join(BASE_DIR, "bench_compare_ocr_new_samples.csv"),
}


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def by_image(rows):
    out = defaultdict(list)
    for row in rows:
        out[os.path.basename(row["image"])].append(float(row["total_ms"]))
    return dict(sorted(out.items()))


def p95(values):
    if not values:
        return float("nan")
    xs = sorted(values)
    idx = int(round(0.95 * (len(xs) - 1)))
    return xs[idx]


def summarize(rows):
    vals = [float(r["total_ms"]) for r in rows]
    return {
        "n": len(vals),
        "mean": statistics.mean(vals),
        "p95": p95(vals),
        "max": max(vals),
    }


def make_same_input_plot(yolox_rows, ocr_rows):
    yolox_by = by_image(yolox_rows)
    ocr_by = by_image(ocr_rows)
    images = list(yolox_by.keys())

    fig, ax = plt.subplots(figsize=(9.2, 4.8), dpi=180)
    positions = np.arange(len(images)) * 3.0
    width = 0.7

    y_data = [yolox_by[img] for img in images]
    o_data = [ocr_by[img] for img in images]

    y_pos = positions - 0.45
    o_pos = positions + 0.45

    bp_y = ax.boxplot(
        y_data,
        positions=y_pos,
        widths=width,
        patch_artist=True,
        showmeans=True,
        meanline=False,
    )
    bp_o = ax.boxplot(
        o_data,
        positions=o_pos,
        widths=width,
        patch_artist=True,
        showmeans=True,
        meanline=False,
    )

    for patch in bp_y["boxes"]:
        patch.set_facecolor("#2f80ed")
        patch.set_alpha(0.75)
    for patch in bp_o["boxes"]:
        patch.set_facecolor("#f2994a")
        patch.set_alpha(0.75)
    for key in ("whiskers", "caps", "medians", "means"):
        for artist in bp_y[key]:
            artist.set_color("#1c5db6")
        for artist in bp_o[key]:
            artist.set_color("#b36417")

    ax.set_xticks(positions)
    ax.set_xticklabels(images)
    ax.set_ylabel("Total latency (ms)")
    ax.set_title("Developer-PC latency distribution on the same three sample images")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(
        [bp_y["boxes"][0], bp_o["boxes"][0]],
        ["YOLOX-S via final_generic_infer.exe", "det.onnx + rec.onnx via final_generic_infer.exe"],
        loc="upper left",
        fontsize=8,
    )

    for pos, img in zip(positions, images):
        y_mean = statistics.mean(yolox_by[img])
        o_mean = statistics.mean(ocr_by[img])
        ax.text(pos - 0.45, y_mean + 18, f"{y_mean:.0f}", ha="center", fontsize=7, color="#1c5db6")
        ax.text(pos + 0.45, o_mean + 18, f"{o_mean:.0f}", ha="center", fontsize=7, color="#b36417")

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "same_input_behavior_boxplot.png"), bbox_inches="tight")
    plt.close(fig)


def make_old_new_plot(yolox_old_rows, yolox_new_rows, ocr_old_rows, ocr_new_rows):
    labels = ["YOLOX-S", "OCR det+rec"]
    means_old = [summarize(yolox_old_rows)["mean"], summarize(ocr_old_rows)["mean"]]
    means_new = [summarize(yolox_new_rows)["mean"], summarize(ocr_new_rows)["mean"]]
    p95_old = [summarize(yolox_old_rows)["p95"], summarize(ocr_old_rows)["p95"]]
    p95_new = [summarize(yolox_new_rows)["p95"], summarize(ocr_new_rows)["p95"]]

    x = np.arange(len(labels))
    width = 0.34

    fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=180)
    b1 = ax.bar(x - width / 2, means_old, width, color="#8e9aad", label="optimized_generic_infer.exe mean")
    b2 = ax.bar(x + width / 2, means_new, width, color="#27ae60", label="final_generic_infer.exe mean")
    ax.plot(x - width / 2, p95_old, color="#5b6573", marker="o", linewidth=1.8, label="Original p95")
    ax.plot(x + width / 2, p95_new, color="#1f7a44", marker="o", linewidth=1.8, label="Final p95")

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Same-three-images cross-check: original vs copied optimized executable")
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.legend(fontsize=8, loc="upper left")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 20, f"{h:.0f}", ha="center", fontsize=8)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "same_input_old_vs_new.png"), bbox_inches="tight")
    plt.close(fig)


def write_summary_csv(data_map):
    out_path = os.path.join(OUT_DIR, "same_input_summary.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "image", "n", "mean_ms", "p95_ms", "max_ms"])
        for scenario, rows in data_map.items():
            grouped = by_image(rows)
            for image, vals in grouped.items():
                w.writerow([
                    scenario,
                    image,
                    len(vals),
                    f"{statistics.mean(vals):.3f}",
                    f"{p95(vals):.3f}",
                    f"{max(vals):.3f}",
                ])


def main():
    data = {name: read_rows(path) for name, path in FILES.items()}
    make_same_input_plot(data["yolox_new"], data["ocr_new"])
    make_old_new_plot(data["yolox_old"], data["yolox_new"], data["ocr_old"], data["ocr_new"])
    write_summary_csv(data)
    print("Generated evidence in", OUT_DIR)


if __name__ == "__main__":
    main()
