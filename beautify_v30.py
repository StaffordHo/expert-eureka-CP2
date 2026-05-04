import os
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = r"C:\XSITESITRSE\Y4T2\RSE4018"
SRC = os.path.join(BASE_DIR, "RSE4018CapstoneProjectOralAssessment_2201218_v28.pptx")
OUT = os.path.join(BASE_DIR, "RSE4018CapstoneProjectOralAssessment_2201218_v30.pptx")

NAVY = RGBColor(18, 21, 40)
NAVY2 = RGBColor(27, 32, 58)
PANEL = RGBColor(31, 37, 68)
PANEL2 = RGBColor(39, 47, 82)
CYAN = RGBColor(72, 213, 255)
GREEN = RGBColor(52, 190, 130)
ORANGE = RGBColor(255, 177, 66)
RED = RGBColor(244, 109, 109)
WHITE = RGBColor(244, 247, 250)
MUTED = RGBColor(196, 205, 217)


def fill(shape, color, line=None, width=1.0):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(width)


def style_runs(p, size, color=WHITE, bold=False, name='Aptos'):
    for r in p.runs:
        r.font.size = size
        r.font.color.rgb = color
        r.font.bold = bold
        r.font.name = name


def set_text(shape, text, size=Pt(12), color=WHITE, bold=False, align=PP_ALIGN.LEFT, name='Aptos'):
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    style_runs(p, size, color=color, bold=bold, name=name)
    tf.word_wrap = True


def remove(shape):
    el = shape._element
    el.getparent().remove(el)


def add_card(slide, left, top, width, height, title, body, accent=CYAN):
    box = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    fill(box, PANEL, line=accent, width=1.1)
    title_box = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.12), width - Inches(0.36), Inches(0.3))
    set_text(title_box, title, size=Pt(13), color=accent, bold=True)
    body_box = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.5), width - Inches(0.36), height - Inches(0.62))
    tf = body_box.text_frame
    tf.word_wrap = True
    lines = body if isinstance(body, list) else [body]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = PP_ALIGN.LEFT
        style_runs(p, Pt(11.3), color=WHITE)
    return box


def style_title(slide, idx, total):
    if len(slide.shapes) > 1 and hasattr(slide.shapes[1], 'text_frame'):
        set_text(slide.shapes[1], slide.shapes[1].text, size=Pt(22), color=CYAN, bold=True, name='Aptos Display')
    if len(slide.shapes) > 2 and hasattr(slide.shapes[2], 'text_frame'):
        set_text(slide.shapes[2], slide.shapes[2].text, size=Pt(11.5), color=MUTED)
    bar = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0.62), Inches(0.82), Inches(2.0), Inches(0.06))
    fill(bar, CYAN)
    footer = slide.shapes.add_textbox(Inches(10.6), Inches(6.55), Inches(0.9), Inches(0.2))
    set_text(footer, f"{idx}/{total}", size=Pt(9), color=MUTED, align=PP_ALIGN.RIGHT)
    if hasattr(slide.shapes[0], 'fill'):
        try:
            if slide.shapes[0].height < Inches(0.08):
                fill(slide.shapes[0], CYAN)
        except Exception:
            pass


def style_picture_frame(slide, picture_shape):
    frame = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                                   picture_shape.left - Inches(0.06), picture_shape.top - Inches(0.06),
                                   picture_shape.width + Inches(0.12), picture_shape.height + Inches(0.12))
    fill(frame, NAVY2, line=CYAN, width=0.9)
    spTree = slide.shapes._spTree
    spTree.remove(frame._element)
    spTree.insert(list(spTree).index(picture_shape._element), frame._element)


def style_table(shape, header=CYAN):
    t = shape.table
    for c in range(len(t.columns)):
        cell = t.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = header
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            style_runs(p, Pt(11), color=NAVY, bold=True)
    for r in range(1, len(t.rows)):
        for c in range(len(t.columns)):
            cell = t.cell(r, c)
            cell.fill.solid(); cell.fill.fore_color.rgb = PANEL if r % 2 else PANEL2
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
                style_runs(p, Pt(10.3), color=WHITE)


def rebuild_slide3(slide):
    remove(slide.shapes[3])
    add_card(slide, Inches(0.75), Inches(1.55), Inches(3.4), Inches(2.05), 'Target platform', [
        'OMRON FH-L551 using an Intel Atom E3827.',
        'No GPU and a controller-class CPU budget.',
        'Published connectivity focuses on wired industrial interfaces.'
    ], accent=CYAN)
    add_card(slide, Inches(4.35), Inches(1.55), Inches(3.35), Inches(2.05), 'Operational requirement', [
        'Inference needed predictable behavior under a fixed takt-time condition.',
        'Stable timing mattered, not just average speed.'
    ], accent=GREEN)
    add_card(slide, Inches(7.9), Inches(1.55), Inches(3.15), Inches(2.05), 'Engineering implication', [
        'Desktop-assumed deployment paths were not a clean fit.',
        'The solution had to be controller-targeted.'
    ], accent=ORANGE)
    set_text(slide.shapes[4], 'Design implication\nThe controller constraints shaped the software design, so the deployment path had to be explicit, lightweight, and predictable.', size=Pt(11.6), color=WHITE)


def rebuild_slide5(slide):
    remove(slide.shapes[3])
    add_card(slide, Inches(0.9), Inches(1.7), Inches(4.9), Inches(2.6), 'Requirement 1: Generic model support', [
        'Different ONNX payloads usually force model-specific code changes.',
        'The adapter needed runtime graph parsing and model-agnostic tensor handling.'
    ], accent=ORANGE)
    add_card(slide, Inches(6.0), Inches(1.7), Inches(4.6), Inches(2.6), 'Requirement 2: Runtime stability', [
        'Loading a model was not enough if runtime behavior was erratic.',
        'The deployment path also needed stable, repeatable execution behavior.'
    ], accent=CYAN)


def rebuild_slide6(slide):
    remove(slide.shapes[3])
    add_card(slide, Inches(0.8), Inches(1.55), Inches(3.2), Inches(1.6), 'Data source', [
        'Benchmark plots in this deck come from developer-PC runtime logs.',
        'FH-L551 evidence is functional validation, not timed benchmarking.'
    ], accent=GREEN)
    add_card(slide, Inches(4.15), Inches(1.55), Inches(3.2), Inches(1.6), 'Run setup', [
        'Warm-up frames were discarded.',
        'Repeated runs used the same image set and model under fixed settings.'
    ], accent=CYAN)
    add_card(slide, Inches(7.5), Inches(1.55), Inches(3.2), Inches(1.6), 'Reported metrics', [
        'Mean, p95, and max were considered together.',
        'The plots show trends and relative behavior, not final FH-L551 timing.'
    ], accent=ORANGE)


def rebuild_slide12(slide):
    remove(slide.shapes[5]); remove(slide.shapes[4]); remove(slide.shapes[3])
    add_card(slide, Inches(0.85), Inches(1.45), Inches(4.8), Inches(2.5), 'What can be claimed', [
        'optimized_generic_infer.exe was validated to run on the FH-L551.',
        'This supports deployment feasibility on the target controller.'
    ], accent=GREEN)
    add_card(slide, Inches(6.0), Inches(1.45), Inches(4.3), Inches(2.5), 'What cannot be claimed here', [
        'These charts are not timed FH-L551 performance results.',
        'Developer-PC logs should not be presented as final controller latency.'
    ], accent=RED)
    add_card(slide, Inches(0.85), Inches(4.2), Inches(9.45), Inches(1.2), 'Confidentiality note', [
        'Successful FH-L551 validation cannot be illustrated with raw controller-side evidence or visuals in this presentation due to industrial project constraints.'
    ], accent=ORANGE)


def rebuild_slide18(slide):
    remove(slide.shapes[5]); remove(slide.shapes[4]); remove(slide.shapes[3])
    add_card(slide, Inches(0.75), Inches(1.45), Inches(3.25), Inches(2.0), 'Scope limit', [
        'These results should not be generalized to all industrial hardware.',
        'The evidence is strongest for the tested controller and tested model families.'
    ], accent=RED)
    add_card(slide, Inches(4.2), Inches(1.45), Inches(3.25), Inches(2.0), 'Evidence limit', [
        'Latency is better supported than formal accuracy and stress-case validation.',
        'Lab results do not guarantee identical factory-load behavior.'
    ], accent=ORANGE)
    add_card(slide, Inches(7.65), Inches(1.45), Inches(3.1), Inches(2.0), 'Design limit', [
        'The watchdog result was a project-specific trade-off decision, not a universal rule.'
    ], accent=CYAN)
    add_card(slide, Inches(0.75), Inches(4.0), Inches(10.0), Inches(1.1), 'Industrial confidentiality', [
        'Successful FH-L551 validation exists, but raw industrial evidence and controller-side visuals cannot be shared in this deck.'
    ], accent=GREEN)


def rebuild_slide20(slide):
    remove(slide.shapes[2])
    add_card(slide, Inches(0.95), Inches(1.75), Inches(3.0), Inches(2.15), 'Built', [
        'A generic C++ ONNX deployment adapter for a constrained industrial controller.'
    ], accent=CYAN)
    add_card(slide, Inches(4.15), Inches(1.75), Inches(3.0), Inches(2.15), 'Showed', [
        'Multiple tested ONNX payloads could run without rewriting the deployment pipeline.'
    ], accent=GREEN)
    add_card(slide, Inches(7.35), Inches(1.75), Inches(3.0), Inches(2.15), 'Learned', [
        'Industrial AI deployment depends on evidence, trade-offs, hardware limits, and validation discipline.'
    ], accent=ORANGE)
    set_text(slide.shapes[3], 'Final message\nThe strongest claim is not that every problem was solved, but that a credible controller-target deployment path was designed, implemented, and defended with evidence.', size=Pt(11.8), color=WHITE)


def main():
    prs = Presentation(SRC)
    total = len(prs.slides)
    for idx, slide in enumerate(prs.slides, start=1):
        if idx == 1:
            style_title(slide, idx, total)
            continue
        if idx in (4, 13):
            if len(slide.shapes) > 0:
                set_text(slide.shapes[0], slide.shapes[0].text, size=Pt(28), color=CYAN, bold=True, align=PP_ALIGN.CENTER, name='Aptos Display')
                set_text(slide.shapes[1], slide.shapes[1].text, size=Pt(24), color=WHITE, bold=True, align=PP_ALIGN.CENTER, name='Aptos Display')
                fill(slide.shapes[2], ORANGE)
                footer = slide.shapes.add_textbox(Inches(10.6), Inches(6.55), Inches(0.9), Inches(0.2))
                set_text(footer, f"{idx}/{total}", size=Pt(9), color=MUTED, align=PP_ALIGN.RIGHT)
            continue
        if idx in (21, 22):
            footer = slide.shapes.add_textbox(Inches(10.6), Inches(6.55), Inches(0.9), Inches(0.2))
            set_text(footer, f"{idx}/{total}", size=Pt(9), color=MUTED, align=PP_ALIGN.RIGHT)
            continue
        style_title(slide, idx, total)
        for shape in list(slide.shapes):
            if shape.shape_type == 19:
                header = CYAN
                if idx == 14: header = ORANGE
                if idx == 17: header = GREEN
                style_table(shape, header)
            elif shape.shape_type == 13:
                style_picture_frame(slide, shape)
            elif hasattr(shape, 'text_frame') and shape not in [slide.shapes[1], slide.shapes[2]]:
                txt = shape.text.strip()
                if txt:
                    set_text(shape, txt, size=Pt(11.4), color=WHITE)
        if idx == 3: rebuild_slide3(slide)
        if idx == 5: rebuild_slide5(slide)
        if idx == 6: rebuild_slide6(slide)
        if idx == 12: rebuild_slide12(slide)
        if idx == 18: rebuild_slide18(slide)
        if idx == 20: rebuild_slide20(slide)
        if idx == 19:
            for shp in [slide.shapes[3], slide.shapes[5], slide.shapes[7]]:
                fill(shp, PANEL, line=ORANGE, width=1.1)
            for i in [4,6,8]:
                set_text(slide.shapes[i], slide.shapes[i].text, size=Pt(11.2), color=WHITE)
    prs.save(OUT)
    print('Saved', OUT)

if __name__ == '__main__':
    main()
