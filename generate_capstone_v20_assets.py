from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


PROJECT_DIR = Path(r"C:\XSITESITRSE\Y4T2\RSE4018")
OUT_DIR = PROJECT_DIR / "evidence_v20"
DEADLINE_MS = 1000.0


def ensure_out_dir() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_named_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def load_headerless_bench_opt(path: Path) -> pd.DataFrame:
    cols = [
        "ts_us",
        "image",
        "run_idx",
        "warm",
        "threads",
        "det_pre_ms",
        "det_run_ms",
        "det_decode_ms",
        "rec_total_ms",
        "num_boxes",
        "total_ms",
        "text_concat",
        "cer",
        "wer",
    ]
    return pd.read_csv(path, header=None, names=cols)


def style():
    plt.style.use("seaborn-v0_8-whitegrid")
    plt.rcParams.update(
        {
            "figure.figsize": (10, 5.5),
            "axes.titlesize": 15,
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 9,
            "font.size": 10,
        }
    )


def save(fig: plt.Figure, name: str) -> None:
    fig.savefig(OUT_DIR / name, dpi=220, bbox_inches="tight")
    plt.close(fig)


def latency_trace_plot() -> None:
    baseline = load_named_csv(PROJECT_DIR / "bench_results.csv")
    m4 = load_named_csv(PROJECT_DIR / "bench_results_m4_fixed.csv")
    yolox = load_named_csv(PROJECT_DIR / "bench_results_yolox.csv")

    baseline = baseline[baseline["total_ms"] > 1].copy().reset_index(drop=True)
    m4 = m4[m4["total_ms"] > 1].copy().reset_index(drop=True)
    yolox = yolox[yolox["total_ms"] > 1].copy().reset_index(drop=True)

    baseline["seq"] = range(1, len(baseline) + 1)
    m4["seq"] = range(1, len(m4) + 1)
    yolox["seq"] = range(1, len(yolox) + 1)

    style()
    fig, ax = plt.subplots()
    ax.plot(baseline["seq"], baseline["total_ms"], label="OCR baseline (det+rec)", color="#E67E22", linewidth=1.8)
    ax.plot(m4["seq"], m4["total_ms"], label="OCR with M4 fixed", color="#C0392B", linewidth=1.6)
    ax.plot(yolox["seq"], yolox["total_ms"], label="YOLOX-S", color="#2E86AB", linewidth=1.8)
    ax.axhline(DEADLINE_MS, color="#1E8449", linestyle="--", linewidth=1.5, label="1000 ms deadline")
    ax.set_title("Measured Controller Latency Across Repeated Runs")
    ax.set_xlabel("Run Index")
    ax.set_ylabel("Total Latency (ms)")
    ax.legend(loc="upper right")
    ax.text(
        0.01,
        0.99,
        "Measured controller logs\nOCR baseline / M4 / YOLOX-S",
        transform=ax.transAxes,
        ha="left",
        va="top",
        bbox={"facecolor": "white", "edgecolor": "#DDDDDD", "boxstyle": "round,pad=0.25"},
    )
    save(fig, "latency_trace_measured.png")


def input_variation_plot() -> None:
    baseline = load_named_csv(PROJECT_DIR / "bench_results.csv")
    yolox = load_named_csv(PROJECT_DIR / "bench_results_yolox.csv")
    baseline = baseline[baseline["total_ms"] > 1].copy()
    yolox = yolox[yolox["total_ms"] > 1].copy()

    style()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), sharey=True)

    baseline_groups = [baseline.loc[baseline["image"] == name, "total_ms"] for name in sorted(baseline["image"].unique())]
    yolox_groups = [yolox.loc[yolox["image"] == name, "total_ms"] for name in sorted(yolox["image"].unique())]
    labels = sorted(baseline["image"].unique())

    axes[0].boxplot(baseline_groups, tick_labels=labels, patch_artist=True)
    axes[0].set_title("OCR baseline by sample image")
    axes[0].set_ylabel("Total Latency (ms)")
    axes[0].tick_params(axis="x", rotation=15)
    axes[0].axhline(DEADLINE_MS, color="#1E8449", linestyle="--", linewidth=1.2)

    axes[1].boxplot(yolox_groups, tick_labels=labels, patch_artist=True)
    axes[1].set_title("YOLOX-S by sample image")
    axes[1].tick_params(axis="x", rotation=15)
    axes[1].axhline(DEADLINE_MS, color="#1E8449", linestyle="--", linewidth=1.2)

    fig.suptitle("Input-Dependent Behavior on the FH-L551", fontsize=15)
    save(fig, "input_variation_measured.png")


def optimization_ablation_plot() -> None:
    files = {
        "exp_opt0": PROJECT_DIR / "exp_opt0.csv",
        "exp_opt2": PROJECT_DIR / "exp_opt2.csv",
        "exp_optALL": PROJECT_DIR / "exp_optALL.csv",
        "exp_noarena": PROJECT_DIR / "exp_noarena.csv",
    }
    rows = []
    for label, path in files.items():
        df = load_named_csv(path)
        df = df[df["total_ms"] > 1].copy()
        rows.append(
            {
                "variant": label,
                "mean": df["total_ms"].mean(),
                "p95": df["total_ms"].quantile(0.95),
                "max": df["total_ms"].max(),
            }
        )
    summary = pd.DataFrame(rows).sort_values("mean", ascending=False)

    style()
    fig, ax = plt.subplots()
    x = range(len(summary))
    ax.bar(x, summary["mean"], color="#2E86AB", label="Mean")
    ax.plot(x, summary["p95"], color="#E67E22", marker="o", linewidth=2, label="P95")
    ax.plot(x, summary["max"], color="#C0392B", marker="s", linewidth=1.8, label="Max")
    ax.set_xticks(list(x), summary["variant"])
    ax.set_ylabel("Latency (ms)")
    ax.set_title("YOLOX-S Optimization Ablation on the Controller")
    ax.legend(loc="upper right")
    ax.text(
        0.01,
        0.99,
        "Measured controller logs\nexp_opt0 / exp_opt2 / exp_optALL / exp_noarena",
        transform=ax.transAxes,
        ha="left",
        va="top",
        bbox={"facecolor": "white", "edgecolor": "#DDDDDD", "boxstyle": "round,pad=0.25"},
    )
    save(fig, "optimization_ablation_measured.png")


def watchdog_overhead_plot() -> None:
    baseline = load_named_csv(PROJECT_DIR / "bench_results.csv")
    m4 = load_named_csv(PROJECT_DIR / "bench_results_m4_fixed.csv")
    baseline = baseline[baseline["total_ms"] > 1].copy()
    m4 = m4[m4["total_ms"] > 1].copy()

    labels = ["OCR baseline", "OCR + M4 fixed"]
    means = [baseline["total_ms"].mean(), m4["total_ms"].mean()]
    p95s = [baseline["total_ms"].quantile(0.95), m4["total_ms"].quantile(0.95)]
    maxes = [baseline["total_ms"].max(), m4["total_ms"].max()]

    style()
    fig, ax = plt.subplots()
    x = range(len(labels))
    ax.bar(x, means, color=["#2E86AB", "#C0392B"], label="Mean")
    ax.plot(x, p95s, color="#E67E22", marker="o", linewidth=2, label="P95")
    ax.plot(x, maxes, color="#7D3C98", marker="s", linewidth=1.8, label="Max")
    ax.axhline(DEADLINE_MS, color="#1E8449", linestyle="--", linewidth=1.4, label="1000 ms deadline")
    ax.set_xticks(list(x), labels)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Watchdog / Supervisory Overhead Comparison")
    ax.legend(loc="upper left")
    save(fig, "watchdog_overhead_measured.png")


def model_comparison_plot() -> None:
    baseline = load_named_csv(PROJECT_DIR / "bench_results.csv")
    m4 = load_named_csv(PROJECT_DIR / "bench_results_m4_fixed.csv")
    yolox = load_named_csv(PROJECT_DIR / "bench_results_yolox.csv")
    baseline = baseline[baseline["total_ms"] > 1].copy()
    m4 = m4[m4["total_ms"] > 1].copy()
    yolox = yolox[yolox["total_ms"] > 1].copy()

    summary = pd.DataFrame(
        [
            {"scenario": "det+rec baseline", "mean": baseline["total_ms"].mean(), "p95": baseline["total_ms"].quantile(0.95), "pass_rate": (baseline["total_ms"] <= DEADLINE_MS).mean() * 100},
            {"scenario": "det+rec + M4", "mean": m4["total_ms"].mean(), "p95": m4["total_ms"].quantile(0.95), "pass_rate": (m4["total_ms"] <= DEADLINE_MS).mean() * 100},
            {"scenario": "YOLOX-S", "mean": yolox["total_ms"].mean(), "p95": yolox["total_ms"].quantile(0.95), "pass_rate": (yolox["total_ms"] <= DEADLINE_MS).mean() * 100},
        ]
    )

    style()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
    x = range(len(summary))

    axes[0].bar(x, summary["mean"], color=["#E67E22", "#C0392B", "#2E86AB"], label="Mean")
    axes[0].plot(x, summary["p95"], color="#34495E", marker="o", linewidth=2, label="P95")
    axes[0].axhline(DEADLINE_MS, color="#1E8449", linestyle="--", linewidth=1.4)
    axes[0].set_xticks(list(x), summary["scenario"], rotation=12)
    axes[0].set_ylabel("Latency (ms)")
    axes[0].set_title("Controller latency comparison")
    axes[0].legend(loc="upper right")

    axes[1].bar(x, summary["pass_rate"], color=["#E67E22", "#C0392B", "#2E86AB"])
    axes[1].set_xticks(list(x), summary["scenario"], rotation=12)
    axes[1].set_ylabel("Pass Rate <= 1000 ms (%)")
    axes[1].set_title("Deadline compliance")

    fig.suptitle("Measured Controller Trade-off Across Tested Pipelines", fontsize=15)
    save(fig, "controller_summary_measured.png")


def main() -> None:
    ensure_out_dir()
    latency_trace_plot()
    input_variation_plot()
    optimization_ablation_plot()
    watchdog_overhead_plot()
    model_comparison_plot()


if __name__ == "__main__":
    main()
