import csv
import os
import statistics
from collections import defaultdict

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches, Pt


BASE_DIR = r"C:\XSITESITRSE\Y4T2\RSE4018"
SRC_PPT = os.path.join(BASE_DIR, "RSE4018CapstoneProjectOralAssessment_2201218_v27.pptx")
OUT_PPT = os.path.join(BASE_DIR, "RSE4018CapstoneProjectOralAssessment_2201218_v28.pptx")
EVIDENCE_DIR = os.path.join(BASE_DIR, "evidence_v28")


def remove_shape(shape):
    sp = shape._element
    sp.getparent().remove(sp)


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def by_image(rows):
    out = defaultdict(list)
    for row in rows:
        out[os.path.basename(row["image"])].append(float(row["total_ms"]))
    return dict(sorted(out.items()))


def p95(values):
    xs = sorted(values)
    idx = int(round(0.95 * (len(xs) - 1)))
    return xs[idx]


def set_table_text(cell, text, bold=False, font_size=Pt(12), color=None):
    cell.text = text
    for paragraph in cell.text_frame.paragraphs:
        for run in paragraph.runs:
            run.font.size = font_size
            run.font.bold = bold
            if color is not None:
                run.font.color.rgb = color


def update_slide_10(prs):
    slide = prs.slides[9]
    yolox_rows = read_rows(os.path.join(BASE_DIR, "bench_compare_yolox_new_samples.csv"))
    ocr_rows = read_rows(os.path.join(BASE_DIR, "bench_compare_ocr_new_samples.csv"))
    yolox_by = by_image(yolox_rows)
    ocr_by = by_image(ocr_rows)

    slide.shapes[2].text = "Same three public sample images used for both pipelines to show input sensitivity more clearly"
    slide.shapes[5].text = (
        "Note: The same three public sample images were used for both YOLOX-S and det+rec in this rerun. "
        "This slide is intended to show input-dependent behavior under one adapter, not to rank unlike tasks as if they were equivalent."
    )

    table = slide.shapes[3].table
    header = ["Input", "OCR mean (ms)", "OCR max (ms)", "YOLOX-S mean (ms)", "YOLOX-S max (ms)"]
    for c, text in enumerate(header):
        set_table_text(table.cell(0, c), text, bold=True, font_size=Pt(11), color=RGBColor(255, 255, 255))

    for r, image in enumerate(sorted(yolox_by.keys()), start=1):
        set_table_text(table.cell(r, 0), image, font_size=Pt(11))
        set_table_text(table.cell(r, 1), f"{statistics.mean(ocr_by[image]):.1f}", font_size=Pt(11))
        set_table_text(table.cell(r, 2), f"{max(ocr_by[image]):.1f}", font_size=Pt(11))
        set_table_text(table.cell(r, 3), f"{statistics.mean(yolox_by[image]):.1f}", font_size=Pt(11))
        set_table_text(table.cell(r, 4), f"{max(yolox_by[image]):.1f}", font_size=Pt(11))

    old_pic = slide.shapes[4]
    left, top, width, height = old_pic.left, old_pic.top, old_pic.width, old_pic.height
    remove_shape(old_pic)
    slide.shapes.add_picture(os.path.join(EVIDENCE_DIR, "same_input_behavior_boxplot.png"), left, top, width=width, height=height)


def add_appendix_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGBColor(22, 22, 46)
    bg.line.fill.background()

    title = slide.shapes.add_textbox(Inches(0.6), Inches(0.25), Inches(12), Inches(0.5))
    title.text_frame.text = "Appendix G: Same-Input Old-vs-New Cross-Check"
    title.text_frame.paragraphs[0].runs[0].font.size = Pt(24)
    title.text_frame.paragraphs[0].runs[0].font.bold = True
    title.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(72, 213, 255)

    subtitle = slide.shapes.add_textbox(Inches(0.6), Inches(0.75), Inches(12), Inches(0.35))
    subtitle.text_frame.text = "Developer-PC rerun on the same three public sample images"
    subtitle.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    subtitle.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor(230, 230, 230)

    slide.shapes.add_picture(
        os.path.join(EVIDENCE_DIR, "same_input_old_vs_new.png"),
        Inches(5.4), Inches(1.3), width=Inches(6.0), height=Inches(4.0)
    )

    rows = {
        "YOLOX-S original": read_rows(os.path.join(BASE_DIR, "bench_compare_yolox_old_samples.csv")),
        "YOLOX-S final": read_rows(os.path.join(BASE_DIR, "bench_compare_yolox_new_samples.csv")),
        "OCR original": read_rows(os.path.join(BASE_DIR, "bench_compare_ocr_old_samples.csv")),
        "OCR final": read_rows(os.path.join(BASE_DIR, "bench_compare_ocr_new_samples.csv")),
    }

    textbox = slide.shapes.add_textbox(Inches(0.8), Inches(1.45), Inches(4.3), Inches(3.4))
    tf = textbox.text_frame
    tf.word_wrap = True
    lines = [
        "What this cross-check shows:",
        "Same three public images were used for both the original and copied executables.",
        "The rerun did not show a universal speedup on the developer PC.",
        "YOLOX-S changed only marginally overall, while OCR improved slightly in aggregate but remained strongly input-dependent.",
        "This supports a conservative conclusion: further optimization should target model-specific hotspots rather than assume one global improvement path.",
    ]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        for run in p.runs:
            run.font.size = Pt(14 if i == 0 else 12)
            run.font.bold = (i == 0)
            run.font.color.rgb = RGBColor(255, 255, 255)

    table_shape = slide.shapes.add_table(5, 4, Inches(0.8), Inches(4.95), Inches(10.6), Inches(1.5))
    table = table_shape.table
    hdr = ["Scenario", "Mean (ms)", "P95 (ms)", "Max (ms)"]
    for c, txt in enumerate(hdr):
        set_table_text(table.cell(0, c), txt, bold=True, font_size=Pt(11), color=RGBColor(255, 255, 255))

    for r, (label, rows_) in enumerate(rows.items(), start=1):
        vals = [float(x["total_ms"]) for x in rows_]
        set_table_text(table.cell(r, 0), label, font_size=Pt(10.5))
        set_table_text(table.cell(r, 1), f"{statistics.mean(vals):.1f}", font_size=Pt(10.5))
        set_table_text(table.cell(r, 2), f"{p95(vals):.1f}", font_size=Pt(10.5))
        set_table_text(table.cell(r, 3), f"{max(vals):.1f}", font_size=Pt(10.5))


def main():
    prs = Presentation(SRC_PPT)
    update_slide_10(prs)
    add_appendix_slide(prs)
    prs.save(OUT_PPT)
    print("Saved", OUT_PPT)


if __name__ == "__main__":
    main()
