import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


BASE_DIR = r"C:\XSITESITRSE\Y4T2\RSE4018"
SRC = os.path.join(BASE_DIR, "RSE4018CapstoneProjectOralAssessment_2201218_v28.pptx")
OUT = os.path.join(BASE_DIR, "RSE4018CapstoneProjectOralAssessment_2201218_v29.pptx")


CYAN = RGBColor(72, 213, 255)
WHITE = RGBColor(245, 245, 245)
SOFT = RGBColor(220, 220, 220)
NAVY = RGBColor(28, 31, 52)
BLUE = RGBColor(47, 128, 237)
ORANGE = RGBColor(242, 153, 74)
GREEN = RGBColor(39, 174, 96)
RED = RGBColor(235, 87, 87)


def remove_shape(shape):
    el = shape._element
    el.getparent().remove(el)


def set_cell(cell, text, *, size=Pt(12), bold=False, color=WHITE, align=PP_ALIGN.LEFT):
    cell.text = text
    for p in cell.text_frame.paragraphs:
        p.alignment = align
        for r in p.runs:
            r.font.size = size
            r.font.bold = bold
            r.font.color.rgb = color


def style_table(table, header_fill=BLUE):
    for c in range(len(table.columns)):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
    for r in range(1, len(table.rows)):
        for c in range(len(table.columns)):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY


def add_note_box(slide, left, top, width, height, title, body):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    for r in p0.runs:
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = ORANGE
    p1 = tf.add_paragraph()
    p1.text = body
    for r in p1.runs:
        r.font.size = Pt(11.5)
        r.font.color.rgb = WHITE


def simplify_slide_3(slide):
    remove_shape(slide.shapes[3])
    table = slide.shapes.add_table(4, 3, Inches(0.7), Inches(1.7), Inches(10.8), Inches(3.2)).table
    style_table(table)
    headers = ["Constraint", "Plain meaning", "Why it mattered"]
    for c, text in enumerate(headers):
        set_cell(table.cell(0, c), text, size=Pt(12), bold=True)
    rows = [
        ("Atom E3827, no GPU", "This is a controller-class CPU, not a desktop AI platform.", "Heavy desktop-style inference paths were a poor fit."),
        ("Predictable timing needed", "The system needs stable behavior, not just one fast run.", "Average speed alone was not enough for deployment."),
        ("Wired industrial setup", "Published connectivity is wired and controller-focused.", "The solution had to be self-contained and deployment-oriented."),
    ]
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, size=Pt(11.5))

    add_note_box(
        slide,
        Inches(0.8),
        Inches(5.05),
        Inches(10.2),
        Inches(0.7),
        "Design implication",
        "I treated the FH-L551 as a constrained industrial controller, so the deployment path had to be controller-targeted rather than desktop-derived.",
    )


def simplify_slide_5(slide):
    remove_shape(slide.shapes[3])
    table = slide.shapes.add_table(3, 3, Inches(0.8), Inches(1.8), Inches(10.5), Inches(2.6)).table
    style_table(table, header_fill=ORANGE)
    headers = ["Requirement", "Problem in simple terms", "What the adapter needed"]
    for c, text in enumerate(headers):
        set_cell(table.cell(0, c), text, size=Pt(12), bold=True)
    rows = [
        ("Generic model support", "Different ONNX models usually force code changes.", "Runtime graph parsing and model-agnostic tensor handling."),
        ("Runtime stability", "Loading a model is not enough if runtime behavior is erratic.", "A memory path and execution strategy that behaved more repeatably."),
    ]
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, size=Pt(11.5))

    add_note_box(
        slide,
        Inches(0.8),
        Inches(4.7),
        Inches(10.3),
        Inches(0.8),
        "Why this matters",
        "Part I is not only about loading models. It is about making one adapter credible enough to deploy across the tested ONNX payloads.",
    )


def simplify_slide_6(slide):
    remove_shape(slide.shapes[3])
    table = slide.shapes.add_table(6, 2, Inches(0.8), Inches(1.7), Inches(10.5), Inches(3.4)).table
    style_table(table, header_fill=GREEN)
    headers = ["Benchmark rule", "What the audience should understand"]
    for c, text in enumerate(headers):
        set_cell(table.cell(0, c), text, size=Pt(12), bold=True)
    rows = [
        ("Benchmark source", "Charts in this deck come from developer-PC runtime logs."),
        ("FH-L551 evidence", "Target-hardware claim is successful execution validation, not timed benchmarking."),
        ("Warm-up policy", "Startup frames are discarded before timed runs."),
        ("Repeated runs", "The same image set and model are rerun under fixed conditions."),
        ("Reported metrics", "Mean, p95, max, and other summary values are used together."),
    ]
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, size=Pt(11.5))


def simplify_slide_12(slide):
    remove_shape(slide.shapes[5])
    remove_shape(slide.shapes[4])
    remove_shape(slide.shapes[3])
    table = slide.shapes.add_table(4, 2, Inches(0.8), Inches(1.5), Inches(10.6), Inches(3.3)).table
    style_table(table, header_fill=BLUE)
    set_cell(table.cell(0, 0), "Can claim", size=Pt(12), bold=True)
    set_cell(table.cell(0, 1), "Cannot claim from this deck", size=Pt(12), bold=True)
    left_rows = [
        "optimized_generic_infer.exe was validated to run on the FH-L551.",
        "This supports deployment feasibility on the target controller.",
        "The project achieved real controller-side validation under industrial constraints.",
    ]
    right_rows = [
        "These charts are not timed FH-L551 performance results.",
        "Developer-PC logs should not be presented as final controller latency.",
        "No controller-side visual evidence is shown due to project confidentiality.",
    ]
    for r in range(1, 4):
        set_cell(table.cell(r, 0), left_rows[r - 1], size=Pt(11.5))
        set_cell(table.cell(r, 1), right_rows[r - 1], size=Pt(11.5))

    add_note_box(
        slide,
        Inches(0.8),
        Inches(5.05),
        Inches(10.3),
        Inches(0.75),
        "Confidentiality note",
        "Successful FH-L551 validation cannot be illustrated with raw controller-side evidence in this presentation, so the visuals and benchmark plots remain developer-PC based.",
    )


def simplify_slide_18(slide):
    remove_shape(slide.shapes[5])
    remove_shape(slide.shapes[4])
    remove_shape(slide.shapes[3])
    table = slide.shapes.add_table(6, 2, Inches(0.75), Inches(1.35), Inches(10.8), Inches(3.9)).table
    style_table(table, header_fill=RED)
    set_cell(table.cell(0, 0), "Limit", size=Pt(12), bold=True)
    set_cell(table.cell(0, 1), "Plain-English meaning", size=Pt(12), bold=True)
    rows = [
        ("Controller-specific evidence", "These results should not be treated as proof for all industrial hardware."),
        ("Not all evidence types are complete", "Latency is shown more strongly than formal accuracy or stress-case validation."),
        ("Tested-model scope only", "Genericity is supported for the tested ONNX families, not all ONNX models."),
        ("Lab setup is not factory load", "Passing a benchmark condition does not prove identical factory-floor behavior."),
        ("Watchdog result is project-specific", "It was the wrong trade-off here, not a universal bad idea."),
    ]
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, size=Pt(11.2))

    add_note_box(
        slide,
        Inches(0.8),
        Inches(5.45),
        Inches(10.4),
        Inches(0.65),
        "Industrial confidentiality",
        "Successful FH-L551 validation exists, but raw industrial evidence and controller-side visuals cannot be shared in this deck.",
    )


def simplify_slide_19(slide):
    slide.shapes[4].text = (
        "Practical value\n"
        "Reuse constrained deployed hardware where replacement cost is high.\n"
        "Support deployment decisions with measured evidence rather than assumption.\n"
        "Make model-size and latency trade-offs visible."
    )
    slide.shapes[6].text = (
        "What was contributed\n"
        "One generic C++ adapter architecture.\n"
        "A tested memory strategy for more stable runtime behavior.\n"
        "A deployment path that supports model swapping without recompiling the adapter."
    )
    slide.shapes[8].text = (
        "Conservative summary\n"
        "This does not solve every industrial ONNX deployment problem.\n"
        "It demonstrates one viable controller-target path, with runtime trends studied on the developer PC and execution validated on the FH-L551.\n"
        "Further validation is still needed for wider model sets and factory-load conditions."
    )


def simplify_slide_20(slide):
    remove_shape(slide.shapes[2])
    table = slide.shapes.add_table(4, 2, Inches(1.1), Inches(1.9), Inches(9.8), Inches(2.9)).table
    style_table(table, header_fill=GREEN)
    set_cell(table.cell(0, 0), "Summary", size=Pt(13), bold=True)
    set_cell(table.cell(0, 1), "What to say simply", size=Pt(13), bold=True)
    rows = [
        ("Built", "A generic C++ ONNX adapter for a constrained industrial controller."),
        ("Demonstrated", "Multiple tested ONNX payloads could run without rewriting the deployment pipeline."),
        ("Learned", "Industrial AI deployment depends on evidence, trade-offs, hardware limits, and validation discipline."),
    ]
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            set_cell(table.cell(r, c), text, size=Pt(12))

    add_note_box(
        slide,
        Inches(1.1),
        Inches(5.05),
        Inches(9.8),
        Inches(0.7),
        "Final message",
        "The strongest claim is not that every problem was solved, but that a credible controller-target deployment path was designed, implemented, and defended with evidence.",
    )


def main():
    prs = Presentation(SRC)
    simplify_slide_3(prs.slides[2])
    simplify_slide_5(prs.slides[4])
    simplify_slide_6(prs.slides[5])
    simplify_slide_12(prs.slides[11])
    simplify_slide_18(prs.slides[17])
    simplify_slide_19(prs.slides[18])
    simplify_slide_20(prs.slides[19])
    prs.save(OUT)
    print("Saved", OUT)


if __name__ == "__main__":
    main()
