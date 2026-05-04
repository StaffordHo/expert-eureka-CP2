from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
import os

# Colors
DARK_BG    = RGBColor(0x1a, 0x1a, 0x2e)
ACCENT     = RGBColor(0x00, 0xd2, 0xff)
GREEN      = RGBColor(0x2e, 0xcc, 0x71)
RED        = RGBColor(0xe7, 0x4c, 0x3c)
ORANGE     = RGBColor(0xf3, 0x9c, 0x12)
WHITE      = RGBColor(0xff, 0xff, 0xff)
LIGHT_GRAY = RGBColor(0xbb, 0xbb, 0xbb)
MED_GRAY   = RGBColor(0x88, 0x88, 0x88)
DARK_CARD  = RGBColor(0x2d, 0x2d, 0x44)

prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)

def set_slide_bg(slide, color=DARK_BG):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color

def add_text(slide, left, top, width, height, text, font_size=18, color=WHITE, bold=False, alignment=PP_ALIGN.LEFT):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = "Calibri"
    p.alignment = alignment
    return tf

def add_bullet(tf, text, font_size=16, color=WHITE, bold=False, level=0):
    p = tf.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = "Calibri"
    p.level = level
    p.space_before = Pt(4)
    return p

def slide_title_bar(slide, title, subtitle=""):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    shape.fill.solid(); shape.fill.fore_color.rgb = ACCENT; shape.line.fill.background()
    add_text(slide, 0.6, 0.25, 12, 0.6, title, font_size=28, color=ACCENT, bold=True)
    if subtitle:
        add_text(slide, 0.6, 0.75, 12, 0.4, subtitle, font_size=14, color=LIGHT_GRAY)

def add_table(slide, left, top, width, height, rows, cols, data, header_color=ACCENT):
    table_shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    for i in range(rows):
        for j in range(cols):
            cell = table_shape.table.cell(i, j)
            cell.text = data[i][j]
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(12)
                paragraph.font.name = "Calibri"
                paragraph.font.color.rgb = WHITE if i > 0 else DARK_BG
                paragraph.alignment = PP_ALIGN.CENTER
            if i == 0:
                cell.fill.solid(); cell.fill.fore_color.rgb = header_color
            else:
                cell.fill.solid(); cell.fill.fore_color.rgb = DARK_CARD if i % 2 == 1 else RGBColor(0x22, 0x22, 0x3a)

# =====================================================================
# SLIDE 1: Title
# =====================================================================
s1 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s1)
add_text(s1, 0, 1.4, 13.3, 1.0, "Bringing Modern AI to Legacy Vision Controllers", font_size=36, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s1, 0, 2.2, 13.3, 1.0, "A Generic C++ ONNX Inference Adapter for Intel Atom", font_size=24, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)
shape = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.5), Inches(3.3), Inches(6.3), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = ACCENT; shape.line.fill.background()
add_text(s1, 0, 3.6, 13.3, 0.7, "The OMRON FH-L551 was never designed for DNN inference.", font_size=20, color=ORANGE, alignment=PP_ALIGN.CENTER)
add_text(s1, 0, 4.2, 13.3, 0.6, "No existing solution worked. I built one from scratch.", font_size=18, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)
add_text(s1, 0, 5.5, 13.3, 0.5, "Stafford Ho Sheng Xian  |  Capstone Senior Thesis  |  RSE4018", font_size=14, color=MED_GRAY, alignment=PP_ALIGN.CENTER)

# =====================================================================
# SLIDE 2: The Unsolved Problem
# =====================================================================
s2 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s2)
slide_title_bar(s2, "The 'Unsolved' Problem: Modern DNNs on 2018 Hardware", "Why Standard Wrappers and SDKs Failed")
tf = add_text(s2, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "The Environment:", 20, ACCENT, True, 0)
add_bullet(tf, "OMRON FH-L551 features an Intel Atom CPU with NO hardware acceleration (No GPU, No AVX instructions)", 16, WHITE, False, 1)
add_bullet(tf, "Must hit a rigid 1000ms Takt Time for inference.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Why Everyone Else Failed:", 20, ORANGE, True, 0)
add_bullet(tf, "Standard Python/C# wrappers crashed or leaked memory.", 16, WHITE, False, 1)
add_bullet(tf, "INT8 Quantization assumes AVX SIMD instructions exist. Without AVX, INT8 is SLOWER than FP32.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "Multi-threading caused CPU cache thrashing.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The prevailing assumption: The CPU is simply too slow.", 20, RED, True, 0)

# =====================================================================
# SLIDE 3: My Core Insight
# =====================================================================
s3 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s3)
slide_title_bar(s3, "My Insight: It Was Never a Compute Problem", "Profiling Revealed Memory Architecture as the True Bottleneck")
tf = add_text(s3, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "I profiled the execution stack of the baseline C++ wrappers.", 20, WHITE, True, 0)
add_bullet(tf, "Discovered standard implementations trigger ~14 dynamic heap allocations (malloc) per frame.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Real Bottleneck: Fragmentation Jitter", 20, ORANGE, True, 0)
add_bullet(tf, "The OS struggled with memory fragmentation, causing unpredictable 92ms latency spikes.", 16, WHITE, False, 1)
add_bullet(tf, "This jitter caused random Takt Time violations even when the math was fast enough.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "My Pivot:", 20, ACCENT, True, 0)
add_bullet(tf, "Instead of trying to compress the math (quantization), I needed to re-engineer the software memory stack from the ground up.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 4: Architecture
# =====================================================================
s4 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s4)
slide_title_bar(s4, "My Solution: The Generic Zero-Copy Adapter", "A Custom C++ Pipeline Architected for Determinism")
tf = add_text(s4, 0.6, 1.5, 12, 2.0, "")
add_bullet(tf, "I built a standalone C++ application that wraps the ONNX engine.", 18, WHITE, False, 0)
add_bullet(tf, "Replaces Python overhead and dynamic memory with exact Memory Arenas and Control Theory supervision.", 18, GREEN, False, 0)

# Add basic block diagram using shapes
left_margin = 1.0
top_margin = 3.5
# Input
sh1 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin), Inches(top_margin), Inches(2.0), Inches(1.5))
sh1.fill.solid(); sh1.fill.fore_color.rgb = ORANGE
add_text(s4, left_margin, top_margin+0.5, 2.0, 1.0, "Input Image\n(Production Line)", 14, WHITE, True, PP_ALIGN.CENTER)
# Adapter
sh2 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin+3.0), Inches(top_margin-0.5), Inches(4.5), Inches(2.5))
sh2.fill.solid(); sh2.fill.fore_color.rgb = DARK_CARD
add_text(s4, left_margin+3.0, top_margin-0.4, 4.5, 0.5, "My Custom C++ Adapter", 16, ACCENT, True, PP_ALIGN.CENTER)
add_text(s4, left_margin+3.2, top_margin+0.2, 4.1, 1.5, "• Zero-Copy Arena (No malloc)\n• M4 Feedback Controller\n• Watchdog Health Thread\n• Dynamic Shape Resolution", 14, WHITE, False, PP_ALIGN.LEFT)
# ONNX
sh3 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin+8.5), Inches(top_margin), Inches(2.5), Inches(1.5))
sh3.fill.solid(); sh3.fill.fore_color.rgb = ACCENT
add_text(s4, left_margin+8.5, top_margin+0.5, 2.5, 1.0, "ONNX Runtime Engine\n(Fused Graph)", 14, DARK_BG, True, PP_ALIGN.CENTER)

# =====================================================================
# SLIDE 5: Innovation 1
# =====================================================================
s5 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s5)
slide_title_bar(s5, "Innovation 1: Making it 'Generic'", "Write Once, Run Any Model Architecture")
tf = add_text(s5, 0.6, 1.5, 5.5, 5.0, "")
add_bullet(tf, "The Analytical Problem:", 20, ORANGE, True, 0)
add_bullet(tf, "YOLOX outputs 3D tensors. DBNet outputs 4D. CRNN outputs dynamic sequences.", 16, WHITE, False, 1)
add_bullet(tf, "Normally, this requires compiling a new C++ script per model.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "My Abstraction Model:", 20, ACCENT, True, 0)
add_bullet(tf, "Similar to how DH Parameters in robotics abstract any manipulator geometry.", 16, WHITE, False, 1)
add_bullet(tf, "My C++ adapter dynamically parses the DNN graph geometry via the ONNX API.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Result:", 20, GREEN, True, 0)
add_bullet(tf, "One compiled binary. You simply push a new .onnx file to the factory floor, and it adapts instantly.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 6: Innovation 2
# =====================================================================
s6 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s6)
slide_title_bar(s6, "Innovation 2: Defeating the Spikes", "Zero-Copy Memory Management")
tf = add_text(s6, 0.6, 1.5, 6.0, 5.0, "")
add_bullet(tf, "Eliminating Jitter at the Source:", 20, ACCENT, True, 0)
add_bullet(tf, "I engineered a pre-allocated Memory Arena during initialization.", 16, WHITE, False, 1)
add_bullet(tf, "Intercepted the OpenCV pipeline to prevent it from implicitly allocating memory.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Zero-Copy Execution:", 20, ORANGE, True, 0)
add_bullet(tf, "The image bytes are written directly into the exact memory addresses expected by the ONNX execution provider.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Result:", 20, GREEN, True, 0)
add_bullet(tf, "92ms latency spikes were completely eliminated. Execution time became 100% deterministic, critical for factory control.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 7: Innovation 3
# =====================================================================
s7 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s7)
slide_title_bar(s7, "Innovation 3: The Active M4 Supervisor", "Applying Control Theory to Software Deadlines")
tf = add_text(s7, 8.0, 1.5, 5.0, 5.0, "")
add_bullet(tf, "The Heavy Model Reality:", 20, ORANGE, True, 0)
add_bullet(tf, "Even with Zero-Copy, heavy OCR pipelines exceed 1000ms on the slow Atom CPU.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Interdisciplinary Solution:", 20, ACCENT, True, 0)
add_bullet(tf, "Implemented an EWMA (Exponential Weighted Moving Average) Feedback Controller.", 16, WHITE, False, 1)
add_bullet(tf, "Plant: Variable inference latency.", 14, LIGHT_GRAY, False, 2)
add_bullet(tf, "Setpoint: 1000ms Takt deadline.", 14, GREEN, False, 2)
add_bullet(tf, "Actuator: Dynamic feature degradation (Panic Mode).", 14, RED, False, 2)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Proof: Graceful degradation, no crashes.", 16, GREEN, True, 0)
m4_chart = os.path.join(os.path.dirname(os.path.abspath(__file__)), "m4_feedback_chart.png")
if os.path.exists(m4_chart): s7.shapes.add_picture(m4_chart, Inches(0.4), Inches(1.5), Inches(7.0), Inches(4.5))

# =====================================================================
# SLIDE 8: Methodological Rigor
# =====================================================================
s8 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s8)
slide_title_bar(s8, "Methodological Rigor & Hardware Validation", "Empirical Testing on the Actual Production Controller")
tf = add_text(s8, 0.6, 1.5, 6.0, 5.0, "")
add_bullet(tf, "Rigorous Isolation:", 20, ACCENT, True, 0)
add_bullet(tf, "Benchmarked 5 different optimization paradigms systematically on a Dev PC, isolating features from ambient PLC noise.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Successful Physical Validation:", 20, GREEN, True, 0)
add_bullet(tf, "Deployed exact zero-dependency artifact back to the OMRON FH-L551 Atom processor.", 16, WHITE, False, 1)
add_bullet(tf, "The Watchdog flawlessly logged stalls down to the millisecond.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "The M4 Controller accurately intercepted 12.9s inference times and actuated real-time recovery.", 16, LIGHT_GRAY, False, 1)

# =====================================================================
# SLIDE 9: Empirical Validation Results
# =====================================================================
s9 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s9)
slide_title_bar(s9, "Empirical Results: The Math Checks Out", "Validation Proves Production Readiness")
tf = add_text(s9, 0.6, 1.5, 6.0, 5.0, "")
add_bullet(tf, "Graph Fusion Optimization", 20, ACCENT, True, 0)
add_bullet(tf, "Fused ORT preprocessing reduced latency by 9.6%.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Anchor-Free NMS Accuracy", 20, ORANGE, True, 0)
add_bullet(tf, "Developed a custom fast Non-Maximum Suppression algorithm for YOLOX.", 16, WHITE, False, 1)
add_bullet(tf, "Validated perfectly on dense COCO val2017 datasets (33 complex objects resolved with 0 duplicates).", 16, GREEN, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Decoding Overhead", 20, ACCENT, True, 0)
add_bullet(tf, "Post-processing bounded to under 0.2ms total overhead regardless of box count.", 16, WHITE, False, 1)
vis_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vis_coco_252219.jpg")
if os.path.exists(vis_path): s9.shapes.add_picture(vis_path, Inches(7.5), Inches(1.8), Inches(4.5), Inches(3.5))

# =====================================================================
# SLIDE 10: Impact
# =====================================================================
s10 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s10)
slide_title_bar(s10, "What This Means for the Industry", "Business and Technical Impact")
tf = add_text(s10, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "The Return on Investment:", 24, ORANGE, True, 0)
add_bullet(tf, "Prevents costly factory line hardware upgrades.", 18, WHITE, False, 1)
add_bullet(tf, "Extends the useful life of thousands of deployed OMRON controllers globally.", 18, WHITE, False, 1)
add_bullet(tf, "XCopy Deployment: No drivers, no installations. Just drag-and-drop.", 18, GREEN, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Technical Contribution:", 24, ACCENT, True, 0)
add_bullet(tf, "Proved that memory structure, not compute bandwidth, was the true limiting factor for deploying modern AI on legacy PLCs.", 18, WHITE, False, 1)
add_bullet(tf, "Created a mathematically generic, battle-tested software architecture ready for future DNN models dynamically.", 18, WHITE, False, 1)

# =====================================================================
# SLIDE 11: Conclusion
# =====================================================================
s11 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s11)
slide_title_bar(s11, "Conclusion", "Moving Forward")
tf = add_text(s11, 0.6, 1.5, 6.0, 5.0, "")
add_bullet(tf, "Future Directions:", 20, ACCENT, True, 0)
add_bullet(tf, "VLM Edge AI for Embodied Navigation.", 16, WHITE, False, 1)
add_bullet(tf, "Transferable to UAVs, AMRs, and SWaP-constrained defense systems.", 16, WHITE, False, 1)
add_bullet(tf, "OpenVINO compilation for future scalable hardware.", 16, WHITE, False, 1)
add_text(s11, 6.0, 3.0, 7.3, 2.0, "Thank You.\nQuestions?", font_size=40, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)

# =====================================================================
# SLIDE 12: APPENDIX: Optimization Table
# =====================================================================
s12 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s12)
slide_title_bar(s12, "[Appendix] Comparative Study of Optimization Paradigms", "Methodologically Rigorous Benchmarks Isolating Compute vs. Memory")
data12 = [
    ["Configuration", "Mean Latency", "vs Baseline", "Jitter (max-min)", "Verdict"],
    ["No Graph Opt (Level 0)", "637.4ms", "+3.9% slower", "48.3ms", "Rejected"],
    ["Extended (Level 2)", "613.7ms", "Baseline", "33.4ms", "Default"],
    ["All Fused (Level 99)", "554.9ms", "-9.6% FASTER", "62.4ms", "Best Speed"],
    ["All + Pin Thread", "644.1ms", "+4.9% slower", "260.1ms", "Rejected"],
    ["No Arena Allocator", "627.2ms", "+2.2% slower", "44.2ms", "Rejected"],
]
add_table(s12, 0.6, 1.3, 12.1, 3.0, 6, 5, data12)

# =====================================================================
# SLIDE 13: APPENDIX: Watchdog
# =====================================================================
s13 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s13)
slide_title_bar(s13, "[Appendix] Watchdog Implementation Details", "Handling 24/7 Industrial Production Stalls")
tf = add_text(s13, 0.6, 1.5, 12.0, 5.0, "")
add_bullet(tf, "Background Heartbeat Thread:", 20, ACCENT, True, 0)
add_bullet(tf, "Main loop updates atomic heartbeat after each frame.", 16, WHITE, False, 1)
add_bullet(tf, "Watchdog thread polls every 100ms. If (now - last_beat) > 5000ms:", 16, WHITE, False, 1)
add_bullet(tf, "Logs INFERENCE STALL DETECTED and unblocks system.", 16, ORANGE, False, 2)

# Save
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capstone_presentation_v6.pptx")
prs.save(output_path)
print(f"Presentation saved to: {output_path}")
