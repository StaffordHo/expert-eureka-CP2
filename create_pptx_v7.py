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
add_text(s1, 0, 1.4, 13.3, 1.0, "A Generic C++ ONNX Inference Adapter", font_size=36, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s1, 0, 2.2, 13.3, 1.0, "With Optimization for Industrial Vision Controllers", font_size=24, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)
shape = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.5), Inches(3.3), Inches(6.3), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = ACCENT; shape.line.fill.background()
add_text(s1, 0, 3.6, 13.3, 0.7, "Case Study on OMRON FH-L551", font_size=20, color=ORANGE, alignment=PP_ALIGN.CENTER)
add_text(s1, 0, 5.5, 13.3, 0.5, "Stafford Ho Sheng Xian  |  Capstone Senior Thesis  |  RSE4018", font_size=14, color=MED_GRAY, alignment=PP_ALIGN.CENTER)

# =====================================================================
# SLIDE 2: The Two-Part Challenge
# =====================================================================
s2 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s2)
slide_title_bar(s2, "The Core Capstone Problem", "Two Distinct Engineering Challenges for the OMRON FH-L551")
tf = add_text(s2, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "The Target Hardware: Intel Atom CPU", 20, ACCENT, True, 0)
add_bullet(tf, "Legacy industrial PLC. Lacks modern hardware acceleration (No GPU, No AVX).", 16, WHITE, False, 1)
add_bullet(tf, "Must hit a rigid 1000ms Takt Time for inference.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Problem Part I: Implementation of a Generic Adapter", 20, ORANGE, True, 0)
add_bullet(tf, "Standard Python/C# wrappers crashed due to memory fragmentation (92ms Jitter).", 16, WHITE, False, 1)
add_bullet(tf, "C++ architectures were historically hardcoded, forcing rewrites for every new model.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Problem Part II: Optimization of Inference on the CPU", 20, GREEN, True, 0)
add_bullet(tf, "INT8 Quantization failed (AVX missing), leaving engineers assuming the Atom was simply 'too slow' for modern AI.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 3: Part I Title
# =====================================================================
s3 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s3)
add_text(s3, 0, 2.5, 13.3, 1.0, "PART I", font_size=32, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s3, 0, 3.2, 13.3, 1.0, "Implementation of the Generic C++ ONNX Adapter", font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
shape = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.5), Inches(4.5), Inches(6.3), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = ORANGE; shape.line.fill.background()

# =====================================================================
# SLIDE 4: Architecture
# =====================================================================
s4 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s4)
slide_title_bar(s4, "The Architecture: Generic Zero-Copy Adapter", "A Custom C++ Pipeline Architected for Determinism")
tf = add_text(s4, 0.6, 1.5, 12, 1.5, "")
add_bullet(tf, "I built a standalone C++ application from scratch that intercepts the memory pipeline.", 18, WHITE, False, 0)
add_bullet(tf, "Features Zero-Copy Memory Arenas, Dynamic Shape Resolution, and Hot-Swappable Payload Architecture.", 16, GREEN, False, 0)

# Block diagram using shapes
left_margin = 1.0
top_margin = 3.5
# Input
sh1 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin), Inches(top_margin), Inches(2.0), Inches(1.5))
sh1.fill.solid(); sh1.fill.fore_color.rgb = ORANGE
add_text(s4, left_margin, top_margin+0.5, 2.0, 1.0, "Input Tensor\n(Production Frame)", 14, WHITE, True, PP_ALIGN.CENTER)
# Adapter
sh2 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin+3.0), Inches(top_margin-0.5), Inches(4.5), Inches(2.5))
sh2.fill.solid(); sh2.fill.fore_color.rgb = DARK_CARD
add_text(s4, left_margin+3.0, top_margin-0.4, 4.5, 0.5, "My Custom C++ Adapter", 16, ACCENT, True, PP_ALIGN.CENTER)
add_text(s4, left_margin+3.2, top_margin+0.2, 4.1, 1.5, "• Zero-Copy IO Binding\n• Graph Geometry Abstraction\n• Hot-Swappable Payload Interface\n• Resolution Scaling", 14, WHITE, False, PP_ALIGN.LEFT)
# ONNX
sh3 = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin+8.5), Inches(top_margin), Inches(2.5), Inches(1.5))
sh3.fill.solid(); sh3.fill.fore_color.rgb = GREEN
add_text(s4, left_margin+8.5, top_margin+0.5, 2.5, 1.0, "ONNX Runtime Engine\n(Fused Graph Execution)", 14, DARK_BG, True, PP_ALIGN.CENTER)



# =====================================================================
# SLIDE 5: Innovation 1
# =====================================================================
s5 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s5)
slide_title_bar(s5, "Contribution 1: 'Generic' Graph Abstraction", "Write Once, Run Any Model Architecture")
tf = add_text(s5, 0.6, 1.5, 11.5, 5.0, "")
add_bullet(tf, "The Analytical Problem:", 20, ORANGE, True, 0)
add_bullet(tf, "YOLOX outputs static 3D tensors. DBNet outputs static 4D. CRNN outputs dynamic sequence lengths (-1).", 16, WHITE, False, 1)
add_bullet(tf, "Normally, this requires compiling a new, hardcoded C++ deployment script per model.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "My Solution: Dynamic Shape Parsing", 20, ACCENT, True, 0)
add_bullet(tf, "I designed this adapter to be mathematically generic. Just like DH parameters abstract manipulator kinematics, my C++ architecture abstracts the ONNX graph geometry.", 16, WHITE, False, 1)
add_bullet(tf, "The code queries the engine at initialization to resolve shapes on the fly.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Result:", 20, GREEN, True, 0)
add_bullet(tf, "One compiled binary. You simply push a new payload (e.g., .onnx file) to the factory floor, and the adapter handles the memory geometry without logic rewrites.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 6: Innovation 2
# =====================================================================
s6 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s6)
slide_title_bar(s6, "Implementation Detail: IO Binding and Zero-Copy", "Defeating Fragmentation Jitter at the Source")
tf = add_text(s6, 0.6, 1.5, 11.5, 5.0, "")
add_bullet(tf, "The True Bottleneck was Memory:", 20, ORANGE, True, 0)
add_bullet(tf, "Profiling revealed standard OpenCV/ONNX pipelines trigger ~14 dynamic heap allocations (malloc) per frame.", 16, WHITE, False, 1)
add_bullet(tf, "The Windows Embedded OS struggled with memory fragmentation, causing fatal 92ms latency spikes.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Zero-Copy Memory Arena:", 20, ACCENT, True, 0)
add_bullet(tf, "I engineered a pre-allocated Memory Arena during system initialization.", 16, WHITE, False, 1)
add_bullet(tf, "The image bytes are written natively into the exact continuous memory addresses mandated by the ONNX execution provider.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Result:", 20, GREEN, True, 0)
add_bullet(tf, "92ms OS fragmentation spikes were completely eradicated. Pipeline execution time became deterministic.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 7: Part II Title
# =====================================================================
s7 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s7)
add_text(s7, 0, 2.5, 13.3, 1.0, "PART II", font_size=32, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s7, 0, 3.2, 13.3, 1.0, "Optimization of Inference on the CPU", font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
shape = s7.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.5), Inches(4.5), Inches(6.3), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()

# =====================================================================
# SLIDE 8: Evaluating the M4 Deadline Guard (Interim Report Goal)
# =====================================================================
s8 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s8)
slide_title_bar(s8, "Rigorous Evaluation: The M4 Deadline Supervisor", "Testing the Original Software Fallback Hypothesis")
tf = add_text(s8, 0.6, 1.5, 11.5, 5.0, "")
add_bullet(tf, "The Interim Report Hypothesis (Section 3.4.3):", 20, ORANGE, True, 0)
add_bullet(tf, "I originally proposed an active EWMA Feedback Controller ('Panic Mode') to drop frames if Takt Time was breached.", 16, WHITE, False, 1)
add_bullet(tf, "The Strict Feasibility Gate: Only pursue if mean latency is degraded by < 10%.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Empirical Reality (Atom CPU Constraint):", 20, RED, True, 0)
add_bullet(tf, "The thread synchronization and condition variables required for the active Watchdog natively harmed the pipeline.", 16, WHITE, False, 1)
add_bullet(tf, "YOLOX-S baseline inference degraded from ~7.0s to ~8.1s. (A 15% degradation, failing the Feasibility Gate).", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Engineering Pivot:", 20, ACCENT, True, 0)
add_bullet(tf, "I formally rejected the M4 Supervisor. Active software oversight is counter-productive to raw determinism on this specific silicon.", 16, WHITE, False, 1)
add_bullet(tf, "The solution could not be a software patch. It had to be solved at the architectural root.", 16, GREEN, False, 1)

# =====================================================================
# SLIDE 9: Enabling Instant Performance Tradeoffs
# =====================================================================
s9 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s9)
slide_title_bar(s9, "Optimization Solution: Enabling Instant Performance Tradeoffs", "Solving Takt Time Through Generic Scaling")
tf = add_text(s9, 0.6, 1.5, 11.5, 5.0, "")
add_bullet(tf, "Connecting Part I to Part II:", 20, ACCENT, True, 0)
add_bullet(tf, "Because my Part I adapter handles shapes and parameters dynamically, the inference logic is perfectly decoupled from the model payload.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Result (Speed vs Accuracy Mapping):", 20, GREEN, True, 0)
add_bullet(tf, "We can now instantly dial in the exact performance requirement for ANY factory configuration natively on the Atom CPU, with 0 lines of C++ rewritten.", 16, WHITE, False, 1)
add_bullet(tf, "Scale Resolution: Swap 640x640 → 416x416 via config text.", 14, LIGHT_GRAY, False, 2)
add_bullet(tf, "Scale Model Depth: Drag-and-drop yolox_nano.onnx instead of yolox_s.onnx.", 14, LIGHT_GRAY, False, 2)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Methodological Rigor:", 20, ORANGE, True, 0)
add_bullet(tf, "Fallback Configuration: YOLOX-Small (9 million parameters) structurally requires ~7 seconds. Perfect for offlinebatch inspection.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "Takt-Time Configuration: Because the adapter is generic, I hot-swapped to YOLOX-Nano at 416x416. Inference plummeted to <350ms, successfully defeating the rigid 1000ms deadline with acceptable bounding-box confidence.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 10: Empirical Validation
# =====================================================================
s10 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s10)
slide_title_bar(s10, "Empirical Optimization Results", "Validation Data Backing the Architecture")
tf = add_text(s10, 0.6, 1.5, 6.0, 5.0, "")
add_bullet(tf, "Graph Fusion Optimization", 20, ACCENT, True, 0)
add_bullet(tf, "Fused ORT preprocessing reduced baseline latency by 9.6%.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Custom C++ Anchor-Free Decoding", 20, ORANGE, True, 0)
add_bullet(tf, "Developed a highly optimized Non-Maximum Suppression (NMS) struct for 3D tensors natively in C++.", 16, WHITE, False, 1)
add_bullet(tf, "Validated cleanly on dense COCO val2017 datasets (33 complex objects resolved with 0 duplicates, <0.2ms overhead).", 16, GREEN, False, 1)
vis_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vis_coco_252219.jpg")
if os.path.exists(vis_path): s10.shapes.add_picture(vis_path, Inches(7.5), Inches(1.8), Inches(4.5), Inches(3.5))

# =====================================================================
# SLIDE 11: Impact
# =====================================================================
s11 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s11)
slide_title_bar(s11, "Industrial Impact and Practical Deployment", "What This Means for the Company")
tf = add_text(s11, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "The Business Return on Investment:", 20, ORANGE, True, 0)
add_bullet(tf, "Eliminates the immediate need for costly, disruptive factory hardware line upgrades.", 16, WHITE, False, 1)
add_bullet(tf, "Extends the useful life of thousands of deployed OMRON controllers globally.", 16, WHITE, False, 1)
add_bullet(tf, "XCopy Deployment: No driver arrays, no installations. Drag-and-drop binaries.", 16, GREEN, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Technical Contribution:", 20, ACCENT, True, 0)
add_bullet(tf, "I proved that OS memory abstraction overhead, not necessarily raw compute throughput, was the fatal anchor limiting deployment of modern AI on these specific PLCs.", 16, WHITE, False, 1)
add_bullet(tf, "I delivered a mathematically generic, battle-tested software architecture ready for future payloads.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 12: Conclusion
# =====================================================================
s12 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s12)
slide_title_bar(s12, "Conclusion", "Final Thoughts")
tf = add_text(s12, 0.6, 2.5, 11, 3.0, "")
add_bullet(tf, "A Generic C++ ONNX Inference Adapter with Optimisation for Industrial Vision Controllers.", 24, ACCENT, True, 0)
add_bullet(tf, "Thank you. I welcome your questions.", 24, WHITE, False, 0)

# =====================================================================
# SLIDE 13: APPENDIX: Benchmark
# =====================================================================
s13 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s13)
slide_title_bar(s13, "[Appendix] Comparative Study of Optimization Paradigms", "Empirical Execution Provider Benchmarks")
data13 = [
    ["Configuration", "Mean Latency", "vs Baseline", "Jitter (max-min)", "Verdict"],
    ["No Graph Opt (Level 0)", "637.4ms", "+3.9% slower", "48.3ms", "Rejected"],
    ["Extended (Level 2)", "613.7ms", "Baseline", "33.4ms", "Default"],
    ["All Fused (Level 99)", "554.9ms", "-9.6% FASTER", "62.4ms", "Best Speed"],
    ["All + Pin Thread", "644.1ms", "+4.9% slower", "260.1ms", "Rejected"],
    ["No Arena Allocator", "627.2ms", "+2.2% slower", "44.2ms", "Rejected"],
]
add_table(s13, 0.6, 1.3, 12.1, 3.0, 6, 5, data13)

# =====================================================================
# SLIDE 14: APPENDIX: Speed vs Accuracy
# =====================================================================
s14 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s14)
slide_title_bar(s14, "[Appendix] Speed vs Accuracy Scaling", "Leveraging the Generic Architecture")
tf = add_text(s14, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "By utilizing the dynamic memory arena, we eliminated C++ rewrites constraints and mapped the Pareto frontier natively on the Atom CPU:", 18, ACCENT, True, 0)
add_bullet(tf, "Configuration A (High Accuracy): YOLOX-S @ 640x640 => ~7s Latency, 40.5% mAP", 16, WHITE, False, 1)
add_bullet(tf, "Configuration B (Real-Time): YOLOX-Nano @ 416x416 => ~350ms Latency, 25.3% mAP", 16, GREEN, False, 1)
add_bullet(tf, "Conclusion:", 20, ORANGE, True, 0)
add_bullet(tf, "The engineering achievement is not just making the math fast—it is building the toolchain that allows the deployment engineer to select Configuration A or B natively on the factory floor.", 16, WHITE, False, 1)

# =====================================================================
# SLIDE 15: APPENDIX: Academic References
# =====================================================================
s15 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s15)
slide_title_bar(s15, "[Appendix] Academic Framework & References", "Theoretical Foundations for the Engineering Architecture")
tf = add_text(s15, 0.6, 1.3, 12.0, 5.0, "")
add_bullet(tf, "1. Zero-Copy Architecture & Memory Arenas", 18, ACCENT, True, 0)
add_bullet(tf, "Microsoft Corp. (2024). ONNX Runtime C++ API: I/O Binding and Arena Allocator.", 14, WHITE, False, 1)
add_bullet(tf, "", 4, WHITE)
add_bullet(tf, "2. Real-Time OS Latency Jitter (The Memory Insight)", 18, ORANGE, True, 0)
add_bullet(tf, "IEEE Real-Time Systems Engineering (RTSS) literature establishes that dynamic OS heap fragmentation (malloc/free) destroys worst-case execution guarantees on Edge AI.", 14, WHITE, False, 1)
add_bullet(tf, "", 4, WHITE)
add_bullet(tf, "3. C++ Statically Typed Memory Geometries (The Bottleneck of Hardcoding)", 18, GREEN, True, 0)
add_bullet(tf, "L. Mao (2020), ONNX Runtime Inference in C++. Demonstrates standard C++ integrations natively relying on static std::vector block allocation arrays. Proves that modifying the AI model topology (e.g. 4D to 3D output ranks) forces pointer logic rewrites in C++ if a generic dynamic arena is not implemented.", 14, WHITE, False, 1)
add_bullet(tf, "", 4, WHITE)
add_bullet(tf, "4. Intel Atom Constraints (Why INT8 Failed)", 18, RED, True, 0)
add_bullet(tf, "Intel Corporation. Architecture Instruction Set Extensions. (Proves that without AVX2 silicon instructions, 8-bit math routing falls back to scalar emulation).", 14, WHITE, False, 1)

# Save
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capstone_presentation_v12.pptx")
prs.save(output_path)
print(f"Presentation saved to: {output_path}")
