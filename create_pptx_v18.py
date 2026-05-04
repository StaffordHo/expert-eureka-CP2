from pathlib import Path
import csv

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


DARK_BG = RGBColor(0x1A, 0x1A, 0x2E)
ACCENT = RGBColor(0x00, 0xD2, 0xFF)
GREEN = RGBColor(0x2E, 0xCC, 0x71)
RED = RGBColor(0xE7, 0x4C, 0x3C)
ORANGE = RGBColor(0xF3, 0x9C, 0x12)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xCC, 0xCC, 0xCC)
MED_GRAY = RGBColor(0x88, 0x88, 0x88)
DARK_CARD = RGBColor(0x2D, 0x2D, 0x44)
MUTED_CARD = RGBColor(0x22, 0x22, 0x3A)

SCRIPT_DIR = Path(__file__).resolve().parent
PLAYGROUND_SUPPORT_DIR = Path(r"C:\Users\Stafford\Documents\Playground\capstone_support_plots")
ASSET_DIRS = [
    SCRIPT_DIR,
    SCRIPT_DIR / "capstone_support_plots",
    PLAYGROUND_SUPPORT_DIR,
]

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def set_slide_bg(slide, color=DARK_BG):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text,
    font_size=18,
    color=WHITE,
    bold=False,
    alignment=PP_ALIGN.LEFT,
):
    textbox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    text_frame = textbox.text_frame
    text_frame.word_wrap = True
    paragraph = text_frame.paragraphs[0]
    paragraph.text = text
    paragraph.font.size = Pt(font_size)
    paragraph.font.color.rgb = color
    paragraph.font.bold = bold
    paragraph.font.name = "Calibri"
    paragraph.alignment = alignment
    return text_frame


def add_bullet(text_frame, text, font_size=16, color=WHITE, bold=False, level=0):
    paragraph = text_frame.add_paragraph()
    paragraph.text = text
    paragraph.font.size = Pt(font_size)
    paragraph.font.color.rgb = color
    paragraph.font.bold = bold
    paragraph.font.name = "Calibri"
    paragraph.level = level
    paragraph.space_before = Pt(3)
    return paragraph


def add_table(slide, left, top, width, height, rows, cols, data, header_color=ACCENT):
    shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    for row_index in range(rows):
        for col_index in range(cols):
            cell = table.cell(row_index, col_index)
            cell.text = data[row_index][col_index]
            cell.fill.solid()
            cell.fill.fore_color.rgb = header_color if row_index == 0 else (DARK_CARD if row_index % 2 == 1 else MUTED_CARD)
            for paragraph in cell.text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.CENTER
                paragraph.font.size = Pt(11 if row_index == 0 else 10)
                paragraph.font.bold = row_index == 0
                paragraph.font.name = "Calibri"
                paragraph.font.color.rgb = DARK_BG if row_index == 0 else WHITE
    return table


def slide_title_bar(slide, title, subtitle=""):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    add_text(slide, 0.6, 0.22, 12.0, 0.45, title, font_size=27, color=ACCENT, bold=True)
    if subtitle:
        add_text(slide, 0.6, 0.68, 12.0, 0.35, subtitle, font_size=13, color=LIGHT_GRAY)


def add_notes(slide, notes_text):
    slide.notes_slide.notes_text_frame.text = notes_text


def add_badge(slide, left, top, width, text, fill_color=ORANGE, text_color=DARK_BG):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(0.38),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    add_text(slide, left + 0.06, top + 0.03, width - 0.12, 0.25, text, font_size=11, color=text_color, bold=True)


def add_card(slide, left, top, width, height, title, body_lines, title_color=ACCENT):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = DARK_CARD
    shape.line.color.rgb = MED_GRAY
    tf = add_text(slide, left + 0.2, top + 0.15, width - 0.4, 0.35, title, font_size=16, color=title_color, bold=True)
    for line in body_lines:
        add_bullet(tf, line, font_size=14, color=WHITE, level=0)
    return shape


def add_placeholder_panel(slide, left, top, width, height, title, body, badge_text="Placeholder structure"):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = MUTED_CARD
    shape.line.color.rgb = MED_GRAY
    add_text(slide, left + 0.25, top + 0.22, width - 0.5, 0.4, title, font_size=16, color=ACCENT, bold=True)
    add_text(slide, left + 0.25, top + 0.65, width - 0.5, height - 0.95, body, font_size=13, color=LIGHT_GRAY)
    add_badge(slide, left + 0.22, top + height - 0.48, 2.15, badge_text, fill_color=ORANGE, text_color=DARK_BG)


def resolve_asset_path(relative_path):
    if isinstance(relative_path, (list, tuple)):
        for item in relative_path:
            candidate = resolve_asset_path(item)
            if candidate:
                return candidate
        return None
    for asset_dir in ASSET_DIRS:
        candidate = asset_dir / relative_path
        if candidate.exists():
            return candidate
    return None


def add_picture_or_placeholder(slide, image_rel_path, left, top, width, height, placeholder_title, placeholder_body):
    image_path = resolve_asset_path(image_rel_path)
    if image_path and image_path.exists():
        slide.shapes.add_picture(str(image_path), Inches(left), Inches(top), Inches(width), Inches(height))
        add_badge(slide, left, top - 0.34, 1.75, "Evidence plot", fill_color=GREEN, text_color=DARK_BG)
    else:
        add_placeholder_panel(slide, left, top, width, height, placeholder_title, placeholder_body)


def read_bullet_file(filename, fallback_lines):
    path = resolve_asset_path(filename)
    if path and path.exists():
        lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        cleaned = [line for line in lines if not line.lower().startswith("measurement methodology") and not line.lower().startswith("limitations and credibility")]
        if cleaned:
            return cleaned
    return fallback_lines


def load_csv_rows(filename):
    path = resolve_asset_path(filename)
    if not path or not path.exists():
        return None
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def get_summary_table_rows():
    rows = load_csv_rows("benchmark_summary_table.csv")
    if not rows:
        return [
            ["Scenario", "Model", "Mean", "P95", "Max", "Pass Rate", "Status"],
            ["Baseline", "Fill from logs", "[fill]", "[fill]", "[fill]", "[fill]", "Measured data needed"],
            ["Optimized", "Fill from logs", "[fill]", "[fill]", "[fill]", "[fill]", "Measured data needed"],
        ]

    table_data = [["Scenario", "Model", "Mean", "P95", "Max", "Pass Rate", "Status"]]
    for row in rows[:4]:
        table_data.append(
            [
                row.get("scenario_name", "") or "[scenario]",
                row.get("model_name", "") or "[model]",
                row.get("mean_latency_ms", "") or "[fill]",
                row.get("p95_latency_ms", "") or "[fill]",
                row.get("max_latency_ms", "") or "[fill]",
                row.get("deadline_pass_rate_percent", "") or "[fill]",
                row.get("data_label", "") or "unlabeled",
            ]
        )
    return table_data


def get_generic_model_rows():
    rows = load_csv_rows("illustrative_data/generic_model_support_placeholder.csv")
    if not rows:
        rows = load_csv_rows("templates/generic_model_support_template.csv")
    if not rows:
        return [
            ["Model", "Task", "Input", "Same Binary", "Recompile", "Runtime Parse"],
            ["Model A", "Classification", "1x3x224x224", "yes", "no", "test and fill"],
            ["Model B", "Detection", "1x3x416x416", "yes", "no", "test and fill"],
            ["Model C", "Segmentation", "1x3x512x512", "yes", "no", "test and fill"],
        ]

    table_data = [["Model", "Task", "Input", "Same Binary", "Recompile", "Runtime Parse"]]
    for row in rows[:3]:
        table_data.append(
            [
                row.get("model_name", ""),
                row.get("task_type", ""),
                row.get("input_shape", ""),
                row.get("loaded_by_same_adapter", ""),
                row.get("binary_recompile_required", ""),
                row.get("runtime_parse_success", ""),
            ]
        )
    return table_data


METHODOLOGY_FALLBACK = [
    "- Hardware under test: OMRON FH-L551, controller-target build, fixed runtime configuration.",
    "- Warm-up policy: discard startup frames before timed runs.",
    "- Repetition: record at least 50 to 100 consecutive frames per scenario.",
    "- Report mean, standard deviation, p95, max, and deadline pass rate.",
    "- Use the same image set, model, and timing boundaries for all compared variants.",
    "- Label any non-measured figures as illustrative or placeholder.",
]

LIMITATIONS_FALLBACK = [
    "- Results are controller-specific and should not be generalized to all industrial vision hardware.",
    "- Latency improvement alone does not prove acceptable output quality; task metrics still matter.",
    "- Runtime genericity only covers the tested ONNX operators and model families.",
    "- Deadline compliance in isolated tests may differ from full factory integration conditions.",
    "- Any illustrative chart must be explicitly separated from measured controller evidence.",
]


s1 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s1)
add_text(s1, 0, 1.35, 13.3, 0.9, "A Generic C++ ONNX Inference Adapter", font_size=35, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s1, 0, 2.1, 13.3, 0.7, "Optimized for Industrial Vision Controllers", font_size=24, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)
rule = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.6), Inches(3.1), Inches(6.1), Inches(0.04))
rule.fill.solid()
rule.fill.fore_color.rgb = ACCENT
rule.line.fill.background()
add_text(s1, 0, 3.4, 13.3, 0.6, "Case Study: OMRON FH-L551", font_size=20, color=ORANGE, alignment=PP_ALIGN.CENTER)
add_text(s1, 0, 5.55, 13.3, 0.4, "Stafford Ho Sheng Xian  |  Capstone Senior Thesis  |  RSE4018", font_size=14, color=MED_GRAY, alignment=PP_ALIGN.CENTER)
add_notes(s1, "SPEAKER NOTES:\nThis version emphasizes evidence framing and explicitly separates measured controller results from placeholders.")


s2 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s2)
slide_title_bar(s2, "Capstone Objective", "Model deployment on a constrained industrial controller")
tf = add_text(s2, 0.6, 1.45, 12.0, 5.0, "")
add_bullet(tf, "Goal:", 28, ACCENT, True, 0)
add_bullet(tf, "Design a generic C++ ONNX inference adapter that can load different model payloads on the OMRON FH-L551 without rewriting the deployment pipeline.", 20, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "What must be shown credibly:", 28, GREEN, True, 0)
add_bullet(tf, "The adapter is generic across tested model families.", 19, WHITE, False, 1)
add_bullet(tf, "The memory strategy improves timing stability under controller constraints.", 19, WHITE, False, 1)
add_bullet(tf, "The selected model variants meet the tested deadline conditions with acceptable task quality.", 19, WHITE, False, 1)


s3 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s3)
slide_title_bar(s3, "Hardware Constraints", "Why standard deployment paths were unsuitable")
tf = add_text(s3, 0.6, 1.45, 12.0, 5.2, "")
add_bullet(tf, "Target platform:", 28, RED, True, 0)
add_bullet(tf, "OMRON FH-L551 vision controller with Intel Atom CPU, no GPU, and limited modern SIMD support.", 20, WHITE, False, 1)
add_bullet(tf, "Operational requirement: inference must behave predictably under a fixed industrial takt-time condition.", 20, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Initial engineering findings:", 28, ORANGE, True, 0)
add_bullet(tf, "Python-heavy deployment paths were unsuitable because unmanaged runtime overhead and garbage collection can introduce timing variance.", 18, WHITE, False, 1)
add_bullet(tf, "AVX-dependent optimization paths were not a clean fit for this controller class, so the deployment strategy had to be controller-targeted rather than desktop-assumed.", 18, WHITE, False, 1)


s4 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s4)
slide_title_bar(s4, "The Core Capstone Pivot", "Two engineering problems had to be solved separately")
tf = add_text(s4, 0.6, 1.45, 12.0, 5.2, "")
add_bullet(tf, "Part I: Generic adapter problem", 26, ORANGE, True, 0)
add_bullet(tf, "C++ deployment pipelines are normally tightly coupled to tensor shapes and model-specific assumptions.", 19, WHITE, False, 1)
add_bullet(tf, "A practical solution required runtime graph parsing and model-agnostic tensor handling.", 19, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Part II: Deterministic runtime problem", 26, GREEN, True, 0)
add_bullet(tf, "Even if the model loads successfully, the controller still needs stable and deadline-compliant inference behavior.", 19, WHITE, False, 1)
add_bullet(tf, "This required isolating the effect of memory strategy, build options, and model size trade-offs.", 19, WHITE, False, 1)


s5 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s5)
slide_title_bar(s5, "Measurement Methodology", "Define the benchmark rules before discussing results")
add_badge(s5, 9.5, 0.98, 2.35, "Use measured logs where possible", fill_color=GREEN, text_color=DARK_BG)
method_lines = read_bullet_file("methodology_slide_bullets.txt", METHODOLOGY_FALLBACK)
tf = add_text(s5, 0.6, 1.45, 12.0, 5.4, "")
for line in method_lines:
    add_bullet(tf, line, 18, WHITE, False, 0)


s6 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s6)
slide_title_bar(s6, "Adapter Architecture", "Generic model handling plus deterministic data movement")
add_bullet(add_text(s6, 0.6, 1.35, 12.0, 0.7, ""), "The adapter separates deployment plumbing from model payload details.", 22, WHITE, False, 0)

left_margin = 0.9
top_margin = 3.0
box1 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin), Inches(top_margin), Inches(2.1), Inches(1.7))
box1.fill.solid()
box1.fill.fore_color.rgb = ORANGE
add_text(s6, left_margin, top_margin + 0.48, 2.1, 0.6, "Input Frame\nor Tensor Buffer", 15, WHITE, True, PP_ALIGN.CENTER)

box2 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin + 3.0), Inches(top_margin - 0.25), Inches(4.6), Inches(2.2))
box2.fill.solid()
box2.fill.fore_color.rgb = DARK_CARD
add_text(s6, left_margin + 3.1, top_margin - 0.08, 4.4, 0.4, "Generic C++ ONNX Adapter", 17, ACCENT, True, PP_ALIGN.CENTER)
add_text(s6, left_margin + 3.25, top_margin + 0.35, 4.1, 1.2, "- Runtime graph parsing\n- Model-agnostic tensor geometry\n- Zero-copy or preallocated memory path\n- Hot-swappable model payload", 16, WHITE, False, PP_ALIGN.LEFT)

box3 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin + 8.45), Inches(top_margin), Inches(2.7), Inches(1.7))
box3.fill.solid()
box3.fill.fore_color.rgb = GREEN
add_text(s6, left_margin + 8.45, top_margin + 0.45, 2.7, 0.6, "ONNX Runtime\nController-target build", 15, DARK_BG, True, PP_ALIGN.CENTER)


s7 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s7)
slide_title_bar(s7, "Evidence: Generic Model Support", "Claim is only credible if multiple tested models load through the same adapter binary")
add_badge(s7, 8.95, 0.98, 2.45, "Replace with tested model list", fill_color=ORANGE, text_color=DARK_BG)
generic_table = get_generic_model_rows()
add_table(s7, 0.6, 1.6, 7.1, 2.4, len(generic_table), len(generic_table[0]), generic_table)
tf = add_text(s7, 8.0, 1.6, 4.7, 4.7, "")
add_bullet(tf, "What this slide should prove:", 20, ACCENT, True, 0)
add_bullet(tf, "Different model families and tensor shapes were loaded by the same compiled adapter.", 16, WHITE, False, 1)
add_bullet(tf, "Any model-specific post-processing exceptions are stated rather than hidden.", 16, WHITE, False, 1)
add_bullet(tf, "If a model failed due to unsupported operators, report that explicitly as a limitation.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Assessor-safe phrasing:", 18, GREEN, True, 0)
add_bullet(tf, "The adapter demonstrated generic loading across the tested model set without recompilation of the deployment binary.", 15, WHITE, False, 1)


s8 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s8)
slide_title_bar(s8, "Evidence: Latency Stability Over Repeated Frames", "Baseline versus optimized repeated-run behavior")
add_picture_or_placeholder(
    s8,
    ["output/latency_timeseries.png", "plot_jitter.png"],
    6.05,
    1.65,
    6.7,
    4.55,
    "Latency time-series plot",
    "Insert the PNG generated by latency_timeseries_plot.py.\n\nRecommended content:\n- 50 to 100 repeated frames\n- Baseline vs optimized\n- Deadline line\n- Same model and same input conditions",
)
tf = add_text(s8, 0.6, 1.45, 5.0, 5.0, "")
add_bullet(tf, "Why this matters:", 20, ORANGE, True, 0)
add_bullet(tf, "Averages alone are weak. Industrial deployments are judged by consistency and worst-case excursions.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Desired interpretation:", 20, ACCENT, True, 0)
add_bullet(tf, "The optimized adapter should show tighter clustering and fewer or no deadline excursions under the tested conditions.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Slide-ready takeaway:", 18, GREEN, True, 0)
add_bullet(tf, "The optimized adapter reduced timing variability and achieved more stable execution within the tested deadline condition.", 15, WHITE, False, 1)


s9 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s9)
slide_title_bar(s9, "Evidence: Jitter Distribution", "Show spread, not only central tendency")
add_picture_or_placeholder(
    s9,
    ["output/jitter_distribution.png", "plot_jitter.png"],
    6.05,
    1.65,
    6.7,
    4.55,
    "Jitter distribution plot",
    "Insert the PNG generated by jitter_distribution_plot.py.\n\nRecommended content:\n- Boxplot or histogram\n- Same benchmark run set as the latency time-series slide\n- Use controller-measured data when available",
)
tf = add_text(s9, 0.6, 1.45, 5.0, 5.0, "")
add_bullet(tf, "What this slide supports:", 20, ORANGE, True, 0)
add_bullet(tf, "The zero-copy or preallocated memory path reduced jitter rather than just improving the mean.", 16, WHITE, False, 1)
add_bullet(tf, "This is the right place to support the memory-related jitter claim.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Weak metric warning:", 19, RED, True, 0)
add_bullet(tf, "A single best-case latency number is not persuasive evidence for deterministic operation.", 15, WHITE, False, 1)


s10 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s10)
slide_title_bar(s10, "Evidence: Ablation and Build Variants", "Which design decisions materially changed behavior?")
add_picture_or_placeholder(
    s10,
    ["output/build_variant_comparison.png", "optimization_experiments.png"],
    6.0,
    1.65,
    6.75,
    4.55,
    "Build variant comparison plot",
    "Insert the PNG generated by build_variant_comparison_plot.py.\n\nSuggested variants:\n- Baseline dynamic allocation\n- Graph optimization only\n- Arena allocation\n- Full optimized\n- Optional desktop-only reference shown as non-target context",
)
tf = add_text(s10, 0.6, 1.45, 5.0, 5.0, "")
add_bullet(tf, "Why assessors need this:", 20, ORANGE, True, 0)
add_bullet(tf, "Without ablation, the project risks looking like a bundle of changes with unclear causality.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "What to conclude carefully:", 20, ACCENT, True, 0)
add_bullet(tf, "The evidence should identify which optimization steps improved pass rate and worst-case latency on the controller-target build.", 15, WHITE, False, 1)


s11 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s11)
slide_title_bar(s11, "Evidence: Why the Watchdog Approach Was Rejected", "Reject the wrong solution with measured overhead, not opinion")
add_picture_or_placeholder(
    s11,
    ["output/watchdog_throughput.png", "plot_m4_failure.png", "m4_feedback_chart.png"],
    6.15,
    1.7,
    6.6,
    4.45,
    "Watchdog overhead plot",
    "Insert the PNG generated by watchdog_throughput_plot.py.\n\nRecommended comparison:\n- Adapter only\n- Adapter plus watchdog or supervisory thread\n- Throughput plus mean or p95 latency",
)
tf = add_text(s11, 0.6, 1.45, 5.1, 5.0, "")
add_bullet(tf, "Credible framing:", 20, ORANGE, True, 0)
add_bullet(tf, "The watchdog was rejected because it added measurable overhead while not addressing the main bottleneck.", 16, WHITE, False, 1)
add_bullet(tf, "This is a project-specific design decision, not a universal rejection of supervision mechanisms.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Assessor-safe takeaway:", 18, GREEN, True, 0)
add_bullet(tf, "Measured overhead indicated that supervisory intervention was not the most effective way to improve deadline compliance for this controller-target workload.", 15, WHITE, False, 1)


s12 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s12)
slide_title_bar(s12, "Evidence: Model Swap Trade-off", "Latency versus task quality under one generic adapter")
add_picture_or_placeholder(
    s12,
    ["output/model_pareto.png", "plot_tradeoff.png"],
    6.0,
    1.65,
    6.75,
    4.55,
    "Latency-versus-accuracy plot",
    "Insert the PNG generated by model_pareto_plot.py.\n\nRecommended content:\n- Nano, Tiny, S, or your actual tested variants\n- Deadline threshold\n- Same evaluation subset and same metric definition",
)
tf = add_text(s12, 0.6, 1.45, 5.0, 5.0, "")
add_bullet(tf, "What this slide must prove:", 20, ORANGE, True, 0)
add_bullet(tf, "Hot-swapping was not only a software convenience; it enabled practical exploration of latency-quality trade-offs.", 16, WHITE, False, 1)
add_bullet(tf, "The claim is stronger if all variants were run through the same adapter binary.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE, False, 0)
add_bullet(tf, "Important caution:", 19, RED, True, 0)
add_bullet(tf, "Do not claim accuracy retention unless you have a real task metric or output-comparison protocol.", 15, WHITE, False, 1)


s13 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s13)
slide_title_bar(s13, "Evidence: Deadline Compliance Summary", "Compact evidence table for assessors")
summary_table = get_summary_table_rows()
add_table(s13, 0.6, 1.7, 12.1, 2.25, len(summary_table), len(summary_table[0]), summary_table)
tf = add_text(s13, 0.8, 4.35, 11.7, 1.8, "")
add_bullet(tf, "Minimum fields worth reporting: mean, p95, max, standard deviation, and deadline pass rate.", 18, WHITE, False, 0)
add_bullet(tf, "If the table still contains placeholders, say that the slide structure is ready and the measured controller logs will populate the final values.", 16, LIGHT_GRAY, False, 0)
add_badge(s13, 9.5, 0.98, 2.3, "Best slide for viva questions", fill_color=GREEN, text_color=DARK_BG)


s14 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s14)
slide_title_bar(s14, "Limitations and Credibility Framing", "State the boundary of the claim clearly")
limit_lines = read_bullet_file("limitations_slide_bullets.txt", LIMITATIONS_FALLBACK)
tf = add_text(s14, 0.6, 1.45, 12.0, 5.3, "")
for line in limit_lines:
    add_bullet(tf, line, 18, WHITE, False, 0)
add_badge(s14, 9.35, 0.98, 2.45, "Important for assessor trust", fill_color=ORANGE, text_color=DARK_BG)


s15 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s15)
slide_title_bar(s15, "Industrial Relevance", "Why these results matter beyond the prototype")
add_card(
    s15,
    0.8,
    1.7,
    4.0,
    3.8,
    "Practical value",
    [
        "Extends the usefulness of constrained deployed hardware where replacement cost is high.",
        "Supports controller-target deployment decisions with measured evidence instead of assumption.",
        "Makes model-size trade-offs visible for deadline-driven engineering choices.",
    ],
    title_color=ORANGE,
)
add_card(
    s15,
    4.95,
    1.7,
    3.4,
    3.8,
    "What was actually contributed",
    [
        "A generic C++ adapter architecture.",
        "A deterministic memory strategy for tested workloads.",
        "A deployment process that supports model swapping without recompilation of the adapter.",
    ],
    title_color=ACCENT,
)
add_card(
    s15,
    8.55,
    1.7,
    4.0,
    3.8,
    "Conservative summary",
    [
        "The project does not claim to solve all industrial ONNX deployment problems.",
        "It demonstrates a viable controller-specific deployment path under the tested conditions.",
        "Further validation is needed for wider model sets and factory-load conditions.",
    ],
    title_color=GREEN,
)


s16 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s16)
slide_title_bar(s16, "Conclusion", "Assessor-credible closing")
tf = add_text(s16, 0.8, 2.0, 11.6, 3.0, "")
add_bullet(tf, "The capstone delivered a generic C++ ONNX deployment adapter for a constrained industrial controller.", 24, ACCENT, True, 0)
add_bullet(tf, "Its strongest evidence should come from measured latency stability, ablation, model-swap trade-offs, and deadline compliance on the FH-L551.", 20, WHITE, False, 0)
add_bullet(tf, "Where results are still placeholders, the deck now labels them clearly and preserves a defensible evidence structure for final replacement.", 20, LIGHT_GRAY, False, 0)
add_bullet(tf, "", 6, WHITE, False, 0)
add_bullet(tf, "Thank you. Questions?", 26, WHITE, False, 0)


s17 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s17)
add_text(s17, 0, 2.5, 13.3, 1.0, "APPENDICES", font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)


s18 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s18)
slide_title_bar(s18, "Appendix A: Real Experiments to Complete", "Use this checklist to replace placeholders with measured evidence")
tf = add_text(s18, 0.6, 1.45, 12.0, 5.4, "")
checklist = [
    "Collect 50 to 100 repeated-frame latency logs for baseline and optimized paths on the same model and same image subset.",
    "Record mean, standard deviation, p95, max, and deadline pass rate for each build variant.",
    "Benchmark the watchdog or supervisory approach under the same conditions as the adapter-only path.",
    "Test at least three model families or tensor-shape patterns through the same adapter binary and record any unsupported operators.",
    "Run one task-quality comparison across swappable models using the same evaluation subset and metric definition.",
    "Repeat one benchmark under a stress condition such as cold start, long-run drift, or a more difficult image subset.",
]
for item in checklist:
    add_bullet(tf, item, 18, WHITE, False, 0)


s19 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s19)
slide_title_bar(s19, "Appendix B: Benchmark Summary Schema", "Compact fields to keep in your final dataset")
schema_data = [
    ["Field", "Purpose"],
    ["scenario_name", "Identifies baseline, optimized, watchdog, or ablation variant"],
    ["model_name", "Makes latency comparable only within the correct model context"],
    ["runs", "Documents sample size for the reported statistics"],
    ["mean_latency_ms / p95_latency_ms / max_latency_ms", "Supports average, tail, and worst-case reasoning"],
    ["deadline_ms / deadline_pass_rate_percent", "Shows practical deadline compliance"],
    ["accuracy_metric_name / accuracy_metric_value", "Prevents speed-only conclusions"],
    ["data_label", "Distinguishes measured, illustrative, placeholder, or mock data"],
]
add_table(s19, 0.8, 1.6, 11.8, 3.9, len(schema_data), 2, schema_data)


s20 = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(s20)
slide_title_bar(s20, "Appendix C: Example Build and Variant Matrix", "Keep controller-target and desktop-reference data clearly separated")
matrix_data = [
    ["Variant", "Graph Opt", "Arena", "Zero-Copy", "Target", "Use in main claim?"],
    ["baseline_dynamic_alloc", "off", "off", "off", "controller_cpu", "yes"],
    ["graph_opt_only", "on", "off", "off", "controller_cpu", "yes"],
    ["graph_opt_plus_arena", "on", "on", "off", "controller_cpu", "yes"],
    ["full_optimized", "on", "on", "on", "controller_cpu", "yes"],
    ["desktop_reference", "on", "on", "on", "desktop_reference", "context only"],
]
add_table(s20, 0.7, 1.7, 12.0, 2.8, len(matrix_data), len(matrix_data[0]), matrix_data)
tf = add_text(s20, 0.9, 4.95, 11.8, 1.1, "")
add_bullet(tf, "Desktop-reference results can be useful for context, but they should not be used as proof of controller-target deadline compliance.", 16, LIGHT_GRAY, False, 0)


output_path = SCRIPT_DIR / "capstone_presentation_v18.pptx"
prs.save(str(output_path))
print(f"Presentation saved to: {output_path}")
print(f"Total slides: {len(prs.slides)}")
