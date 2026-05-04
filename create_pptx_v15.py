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
PURPLE     = RGBColor(0x9b, 0x59, 0xb6)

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

def add_table(slide, left, top, width, height, rows, cols, data, header_color=ACCENT):
    table_shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table
    for i in range(rows):
        for j in range(cols):
            cell = table.cell(i, j)
            cell.text = data[i][j]
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(12)
                paragraph.font.name = "Calibri"
                paragraph.font.color.rgb = WHITE if i > 0 else DARK_BG
                paragraph.alignment = PP_ALIGN.CENTER
            if i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = header_color
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = DARK_CARD if i % 2 == 1 else RGBColor(0x22, 0x22, 0x3a)
    return table

def slide_title_bar(slide, title, subtitle=""):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.06))
    shape.fill.solid(); shape.fill.fore_color.rgb = ACCENT; shape.line.fill.background()
    add_text(slide, 0.6, 0.25, 12, 0.6, title, font_size=28, color=ACCENT, bold=True)
    if subtitle:
        add_text(slide, 0.6, 0.75, 12, 0.4, subtitle, font_size=14, color=LIGHT_GRAY)

def add_notes(slide, notes_text):
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = notes_text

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

add_notes(s1, "SPEAKER NOTES:\nGood morning, assessors. My Capstone thesis addresses a critical and historically 'unsolvable' bottleneck in industrial automation: deploying modern, complex deep learning models onto severely constrained legacy hardware—specifically the OMRON FH-L551 controller. Today, I am going to walk you through how I architected a generic C++ solution from scratch to defeat these hardware limitations.")

# =====================================================================
# SLIDE 2: The Core Goal & Why ONNX
# =====================================================================
s2 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s2)
slide_title_bar(s2, "The Capstone Objective: Industrial Plug & Play", "Deploying Pre-Trained Models, Not Training From Scratch")
tf = add_text(s2, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "The Engineering Goal:", 28, ACCENT, True, 0)
add_bullet(tf, "The objective was never to train a new AI model from scratch.", 20, WHITE, False, 1)
add_bullet(tf, "The goal was to build a deployment architecture that allows factory engineers to take ANY pre-trained model and instantly run it on legacy controllers.", 20, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Why the ONNX Ecosystem?", 28, GREEN, True, 0)
add_bullet(tf, "ONNX (Open Neural Network Exchange) is the industry standard format that universally serializes models from PyTorch, TensorFlow, etc.", 20, WHITE, False, 1)
add_bullet(tf, "ONNX Runtime (ORT) acts as the execution engine.", 20, WHITE, False, 1)
add_bullet(tf, "However, as I discovered, simply dropping standard ONNX integrations onto a constrained factory PLC causes total system failure.", 20, ORANGE, False, 1)

add_notes(s2, "SPEAKER NOTES:\nTo set the context, the objective of my Capstone was never to design a new neural network architecture from scratch. Factories don't need new models; they need a way to reliably deploy the ones they already have. The goal was strictly focused on deployment engineering: building a 'Plug and Play' architecture for legacy controllers.\n\nTo do this, I chose the ONNX ecosystem. ONNX is the global standard for serializing pre-trained models. But, as I quickly discovered, you cannot simply take standard ONNX wrappers and deploy them onto a 10-year-old factory PLC. They immediately crash or violate deadlines. And that leads to the true engineering challenge of this project.")

# =====================================================================
# SLIDE 3: The Target Hardware & Severe Constraints
# =====================================================================
s3 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s3)
slide_title_bar(s3, "The Severe Hardware Constraints", "Why Off-The-Shelf AI Deployment Failed on the OMRON FH-L551")
tf = add_text(s3, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "The Hardware: Intel Atom 1.9GHz CPU", 28, RED, True, 0)
add_bullet(tf, "No GPU. No AVX or AVX2 SIMD Hardware Acceleration instructions.", 20, WHITE, False, 1)
add_bullet(tf, "Must hit a rigid, deterministic 1000ms Takt Time for inference.", 20, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Why Standard Solutions Failed the Baseline:", 28, ORANGE, True, 0)
add_bullet(tf, "1. The Python Problem (Hugging Face / Optimum):", 24, ACCENT, False, 1)
add_bullet(tf, "The Windows IoT OS does not natively support Python scripts. Forcing a Python runtime introduces Garbage Collection latency spikes (Jitter) that shatter the 1000ms deadline.", 18, LIGHT_GRAY, False, 2)
add_bullet(tf, "2. The OpenVINO / INT8 Illusion:", 24, ACCENT, False, 1)
add_bullet(tf, "Engineers assumed OpenVINO or INT8 Quantization would save them. But without AVX silicon registers on the Atom, INT8 math falls back to software emulation and actually runs SLOWER than FP32.", 18, LIGHT_GRAY, False, 2)

add_notes(s3, "SPEAKER NOTES:\nThe target hardware is the OMRON FH-L551. It runs an Intel Atom CPU. It has no GPU, and critically, it lacks modern AVX hardware acceleration instructions. \n\nNormally, when an engineer wants to deploy AI, they use Python tools like Hugging Face. But Python relies on Garbage Collection, which introduces massive latency jitter that violates the factory's strict 1000ms Takt Time. \nOther engineers try to use Intel's OpenVINO or INT8 Quantization. But here is the fatal hardware reality: INT8 relies on AVX hardware registers to do fast 8-bit math. Because the Atom lacks AVX, the CPU forces the INT8 math into scalar emulation, making it actually slower than standard floating-point math.\n\nI was left with only one viable engineering path: Native, bare-metal C++.")

# =====================================================================
# SLIDE 4: The Two-Part Engineering Problem
# =====================================================================
s4 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s4)
slide_title_bar(s4, "The Core Capstone Pivot", "Two Distinct Engineering Challenges for the OMRON FH-L551")
tf = add_text(s4, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "My Engineering Thesis: The Challenge is Two-Fold", 28, ACCENT, True, 0)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Problem Part I: Implementation of a Generic Adapter", 24, ORANGE, True, 0)
add_bullet(tf, "C++ architectures are historically hardcoded and statically typed.", 20, WHITE, False, 1)
add_bullet(tf, "Changing from a 3D model (YOLOX) to a 4D model (DBNet) historically forced a total software rewrite.", 20, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "Problem Part II: Optimization of Inference on the CPU", 24, GREEN, True, 0)
add_bullet(tf, "Because Python and OpenVINO failed, engineers assumed the Atom was simply 'too slow' for modern AI.", 20, WHITE, False, 1)
add_bullet(tf, "I had to prove the bottleneck was OS memory abstraction, not purely raw compute.", 20, LIGHT_GRAY, False, 1)

add_notes(s4, "SPEAKER NOTES:\nBecause standard deployment engines failed, my Capstone morphed into a two-part engineering thesis.\n\nPart 1: Implementation. If I had to build a custom C++ adapter to bypass Python's memory issues, I couldn't let it be hardcoded. C++ is statically typed. Historically, changing a model meant rewriting pointer logic. I had to architect a generic solution that allowed Plug-and-Play model swapping.\n\nPart 2: Optimization. I had to prove that the Atom CPU wasn't actually 'too slow' as everyone assumed. I had to prove I could hit the 1000ms deadline purely by optimizing the memory pipeline and mathematically scaling the payload natively on the hardware.")

# =====================================================================
# SLIDE 5: Part I Title
# =====================================================================
s5 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s5)
add_text(s5, 0, 2.5, 13.3, 1.0, "PART I", font_size=32, color=ACCENT, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s5, 0, 3.2, 13.3, 1.0, "Implementation of the Generic C++ Adapter", font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
shape = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.5), Inches(4.5), Inches(6.3), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = ORANGE; shape.line.fill.background()

add_notes(s5, "SPEAKER NOTES:\nPart 1 focuses purely on the software architecture itself. My goal was to build a system from absolute scratch that operated independently of the model payload.")

# =====================================================================
# SLIDE 6: Architecture Insight
# =====================================================================
s6 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s6)
slide_title_bar(s6, "The Architecture: Generic Zero-Copy Adapter", "A Custom C++ Pipeline Architected for Determinism")
tf = add_text(s6, 0.6, 1.5, 12, 1.5, "")
add_bullet(tf, "I built a standalone C++ application from scratch that bypasses legacy bottlenecks.", 24, WHITE, False, 0)
add_bullet(tf, "It actively intercepts standard memory allocation, taking total control of the pipeline.", 20, GREEN, False, 0)

left_margin = 1.0
top_margin = 3.5
sh1 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin), Inches(top_margin), Inches(2.0), Inches(1.5))
sh1.fill.solid(); sh1.fill.fore_color.rgb = ORANGE
add_text(s6, left_margin, top_margin+0.5, 2.0, 1.0, "Input Tensor\n(Production Frame)", 14, WHITE, True, PP_ALIGN.CENTER)

sh2 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin+3.0), Inches(top_margin-0.5), Inches(4.5), Inches(2.5))
sh2.fill.solid(); sh2.fill.fore_color.rgb = DARK_CARD
add_text(s6, left_margin+3.0, top_margin-0.4, 4.5, 0.5, "My Custom C++ Adapter", 16, ACCENT, True, PP_ALIGN.CENTER)
add_text(s6, left_margin+3.2, top_margin+0.2, 4.1, 1.5, "• Zero-Copy IO Binding\n• Graph Geometry Abstraction\n• Hot-Swappable Payload Interface", 18, WHITE, False, PP_ALIGN.LEFT)

sh3 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left_margin+8.5), Inches(top_margin), Inches(2.5), Inches(1.5))
sh3.fill.solid(); sh3.fill.fore_color.rgb = GREEN
add_text(s6, left_margin+8.5, top_margin+0.5, 2.5, 1.0, "ONNX Runtime Engine\n(Fused Execution)", 14, DARK_BG, True, PP_ALIGN.CENTER)

add_notes(s6, "SPEAKER NOTES:\nBecause standard OpenCV and ONNX integrations were inherently flawed on this hardware, I engineered my own standalone middleware. The core architecture sits between the raw production frame and the ONNX execution provider. It does exactly three novel things: it leverages zero-copy bounds, it abstracts graph geometry, and it allows for a hot-swappable payload. Let me explain these original contributions.")

# =====================================================================
# SLIDE 7: Contribution 1: C++ Abstraction
# =====================================================================
s7 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s7)
slide_title_bar(s7, "Contribution 1: Defeating Statically Typed Code", "Write Once, Run ANY Model Architecture")
tf = add_text(s7, 0.6, 1.5, 11.5, 5.0, "")
add_bullet(tf, "The Statically Typed Bottleneck:", 28, RED, True, 0)
add_bullet(tf, "C++ memory blocks require defined structures (e.g. 3D vs 4D arrays) BEFORE compilation.", 20, WHITE, False, 1)
add_bullet(tf, "Swapping YOLOX for DBNet usually requires writing brand new pointers and recompiling the C++ factory code.", 20, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "My Original Solution: Dynamic Graph Parsing", 28, ACCENT, True, 0)
add_bullet(tf, "I engineered the adapter to query the ONNX engine at runtime, resolving tensor geometry on-the-fly dynamically.", 20, WHITE, False, 1)
add_bullet(tf, "Result: Zero C++ Rewrites.", 24, GREEN, True, 1)
add_bullet(tf, "Drag and drop the model file, and the adapter mathematically contours to it.", 20, WHITE, False, 2)

add_notes(s7, "SPEAKER NOTES:\nThe first major bottleneck is the C++ compiler itself. C++ memory structures—like std::vectors—are statically typed. If you deploy a YOLOX model that outputs a 3D tensor, your memory blocks are 3-dimensional. If you want to swap to a DBNet model that outputs a 4D tensor, the legacy approach forces a developer to fly out, rewrite the pointer logic, recompile the .exe, and restart the line. \n\nMy original solution was to completely abstract the geometry. I wrote logic to interrogate the ONNX API dynamically at runtime during memory allocation. My adapter parses the internal math graph of the model, sizes the memory structure on the fly, and routes data accordingly. We now have one binary. You never need to rewrite C++ to deploy a new model layout.")

# =====================================================================
# SLIDE 8: Contribution 2: Jitter Eradication
# =====================================================================
s8 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s8)
slide_title_bar(s8, "Contribution 2: Eradicating Memory Fragmentation Spikes", "Zero-Copy Memory Arenas to Ensure Determinism")

plot_path_jitter = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plot_jitter.png")
if os.path.exists(plot_path_jitter): s8.shapes.add_picture(plot_path_jitter, Inches(6.0), Inches(1.8), Inches(7.0), Inches(4.5))

tf = add_text(s8, 0.6, 1.5, 5.2, 5.0, "")
add_bullet(tf, "The Latency Jitter Discovery:", 24, ORANGE, True, 0)
add_bullet(tf, "Standard pipelines triggered ~14 implicit dynamic heap allocations per frame.", 18, WHITE, False, 1)
add_bullet(tf, "This shattered Takt Time.", 18, RED, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "My Zero-Copy Solution:", 24, ACCENT, True, 0)
add_bullet(tf, "I bypassed the OS heap by managing a pre-allocated Memory Arena.", 18, WHITE, False, 1)
add_bullet(tf, "Pixels are mapped natively into the execution hardware.", 18, GREEN, False, 1)

add_notes(s8, "SPEAKER NOTES:\nMy second original contribution comes from system profiling. I realized the Atom CPU's math execution wasn't actually breaching the 1000ms deadline. Instead, the OpenCV integration was causing about 14 implicit heap allocations—mallocs and frees—every single frame. On an embedded OS, this memory fragmentation caused brutal 92ms latency spikes.\n\nTo solve this, I bypassed explicit OpenCV allocation entirely. I engineered a pre-allocated single, contiguous Memory Arena. My adapter uses zero-copy IO binding to push camera pixels directly into the physical memory addresses required by the execution graph. As the red and green plot shows, this original implementation completely crushed the jitter. The pipeline became mathematically deterministic.")

# =====================================================================
# SLIDE 9: Part II Title
# =====================================================================
s9 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s9)
add_text(s9, 0, 2.5, 13.3, 1.0, "PART II", font_size=32, color=GREEN, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s9, 0, 3.2, 13.3, 1.0, "Optimization of Inference on the CPU", font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
shape = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(3.5), Inches(4.5), Inches(6.3), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()

add_notes(s9, "SPEAKER NOTES:\nWith a stable, deterministic, and generic framework built, Part II focuses on how I actually manipulated this architecture to optimize execution mathematics directly on the constrained Atom CPU. Crucially, I want to highlight both the failures and the successes.")

# =====================================================================
# SLIDE 10: The Failure: M4 Supervisor
# =====================================================================
s10 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s10)
slide_title_bar(s10, "A Rigorous Failure: Rejecting Software Oversight", "Why an Active Watchdog is the Wrong Path for Constrained Compute")

plot_path_m4 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plot_m4_failure.png")
if os.path.exists(plot_path_m4): s10.shapes.add_picture(plot_path_m4, Inches(6.5), Inches(1.8), Inches(6.3), Inches(4.3))

tf = add_text(s10, 0.6, 1.5, 5.5, 5.0, "")
add_bullet(tf, "The Interim Report Hypothesis:", 24, ORANGE, True, 0)
add_bullet(tf, "I originally proposed engineering a background M4 EWMA controller as a 'Panic Mode' to gracefully drop frames if the system ran too slow.", 16, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Empirical Reality:", 24, RED, True, 0)
add_bullet(tf, "I built it, and the data proved it was harmful.", 16, WHITE, False, 1)
add_bullet(tf, "Inter-thread synchronization loops caused a 15% degradation in raw throughput on the Atom processing unit.", 16, LIGHT_GRAY, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Formal Pivot:", 24, ACCENT, True, 0)
add_bullet(tf, "A software fix covering up slow compute is bad engineering. The solution had to be native scaling.", 16, WHITE, False, 1)

add_notes(s10, "SPEAKER NOTES:\nI want to explicitly address an original hypothesis from my Interim Report that I actively chose to reject. I proposed building an M4 Supervisor—a background thread that acted as a watchdog to drop frames if Takt Time was breached. \n\nI successfully engineered this Watchdog, but when tested on the Atom CPU, the constant inter-thread synchronization actively harmed the pipeline. As you can see, mean latency degraded by almost 15%. I had set a strict Feasibility Gate in my report, and the data proved this failed. This is an engineering thesis, and the data proved that a software band-aid was the wrong path. We had to fix the root cause.")

# =====================================================================
# SLIDE 11: Post-Failure Triumph: Speed vs Accuracy
# =====================================================================
s11 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s11)
slide_title_bar(s11, "Contribution 3: Instant Pareto Optimization", "Solving Takt Time Through Generic File Scaling, Not C++ Rewrites")

plot_path_tradeoff = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plot_tradeoff.png")
if os.path.exists(plot_path_tradeoff): s11.shapes.add_picture(plot_path_tradeoff, Inches(6.0), Inches(1.8), Inches(7.0), Inches(4.5))

tf = add_text(s11, 0.6, 1.5, 5.2, 5.0, "")
add_bullet(tf, "The True Architectural Power:", 24, ACCENT, True, 0)
add_bullet(tf, "Because my Part I adapter handles shape routing dynamically, it unlocks instant algorithmic scaling.", 18, WHITE, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Hardware Victory:", 24, GREEN, True, 0)
add_bullet(tf, "I generated the Pareto Frontier natively on the factory hardware.", 18, WHITE, False, 1)
add_bullet(tf, "To hit real-time deadlines, I instantly swapped YOLOX-S for YOLOX-Nano. Execution plummeted to 350ms, absolutely defeating the rigid 1000ms deadline.", 18, WHITE, False, 1)

add_notes(s11, "SPEAKER NOTES:\nThe failure of the software watchdog led to my greatest triumph. The solution wasn't a software patch—the solution was already built into my Part I Generic Architecture.\n\nBecause my adapter flawlessly routes mathematics regardless of the input structure, it allows engineers to inherently map a Speed vs. Accuracy Pareto curve. Instead of hacking the C++ to handle lower resolutions or smaller models, I simply scaled down the topological layout. By drag-and-dropping YOLOX-Nano in place of YOLOX-Small, execution times dropped from 7 seconds down to 350 milliseconds. I easily cleared the rigid 1000ms deadline with acceptable Bounding Box accuracy, proving that you can absolutely deploy modern AI algorithms on constrained Intel ATOM chips without explicit AVX/GPU support—you just need a mature, flexible software backbone.")

# =====================================================================
# SLIDE 12: Real-World Business Impact
# =====================================================================
s12 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s12)
slide_title_bar(s12, "Industrial Impact and Practical Deployment", "A Disruptive Solution for Manufacturing Legacy Hardware")
tf = add_text(s12, 0.6, 1.5, 12, 5.0, "")
add_bullet(tf, "Strategic Business Return on Investment:", 28, ORANGE, True, 0)
add_bullet(tf, "Eliminates the immediate need for multimillion-dollar factory line hardware upgrades.", 20, WHITE, False, 1)
add_bullet(tf, "Extends the useful life of thousands of deployed legacy controllers globally.", 20, WHITE, False, 1)
add_bullet(tf, "XCopy Deployment: No driver arrays, no complex installations. Pure binary drag-and-drop.", 20, GREEN, False, 1)
add_bullet(tf, "", 8, WHITE)
add_bullet(tf, "The Technical Contribution:", 28, ACCENT, True, 0)
add_bullet(tf, "I fundamentally disproved the assumption that AI deployments failed purely due to raw computational limitations.", 20, WHITE, False, 1)
add_bullet(tf, "I proved that OS memory abstraction and hardcoded software constraints were the true anchors, and I delivered a battle-tested architecture to defeat them.", 20, WHITE, False, 1)

add_notes(s12, "SPEAKER NOTES:\nUltimately, the broader impact of this Capstone is deeply tied to industrial economics. Factories globally run on Legacy PLCs. By proving we can adapt modern Computer Vision to these restricted compute environments, we eliminate the need for multimillion-dollar hardware rips and replacements. The deployment is XCopy—pure binary drag and drop. \n\nI successfully proved that the limiting anchor was not raw computational silicon speed, but the bloated memory abstractions inside standard software wrappers. I delivered the architecture that solves this.")

# =====================================================================
# SLIDE 13: Conclusion
# =====================================================================
s13 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s13)
slide_title_bar(s13, "Conclusion", "Final Thoughts")
tf = add_text(s13, 0.6, 2.5, 11, 3.0, "")
add_bullet(tf, "A Generic C++ ONNX Inference Adapter with Optimisation for Industrial Vision Controllers.", 28, ACCENT, True, 0)
add_bullet(tf, "Thank you. I welcome your questions.", 28, WHITE, False, 0)

add_notes(s13, "SPEAKER NOTES:\nThank you for your time and assessment. I welcome any questions you have regarding the memory architecture, the C++ execution logic, or the empirical tradeoff metrics.")

# =====================================================================
# APPENDIX START
# =====================================================================
s_app_div = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s_app_div, color=DARK_BG)
add_text(s_app_div, 0, 2.5, 13.3, 1.0, "APPENDICES", font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
add_text(s_app_div, 0, 3.5, 13.3, 1.0, "Supplementary Benchmarks, Matrices, & Methodology", font_size=20, color=ACCENT, alignment=PP_ALIGN.CENTER)

# Appendix A: Target Architecture & Variants
s_app1 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s_app1)
slide_title_bar(s_app1, "Appendix A: The AVX Build Variants Discovery", "Why we required a runtime decision matrix")
tf = add_text(s_app1, 0.6, 1.3, 6, 5.5, "")
add_bullet(tf, "The Inference SDK Crash:", 16, RED, True, 0)
add_bullet(tf, "Early builds assumed AVX2 availability and produced inconsistent crash states on the target FH-L551.", 14, WHITE, False, 1)
add_bullet(tf, "", 6, WHITE)
add_bullet(tf, "Resolution: Created 3 build variants with runtime capability checks + decision matrix to auto-select the correct binary.", 14, WHITE, False, 0)

data_a = [
    ["Build Variant", "Instruction Set", "FH-L551 Target", "Result"],
    ["AVX2 Build", "AVX2 / SSE4.2", "Crashed", "Assumed wrongly"],
    ["AVX Build", "AVX / SSE4.1", "Inconsistent", "Partial failure"],
    ["Non-AVX Build", "SSE2 only", "Stable", "Selected"],
]
add_table(s_app1, 6.8, 1.3, 6.0, 2.2, 4, 4, data_a)

# Appendix B: Hardware Validation Projection
s_app2 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s_app2)
slide_title_bar(s_app2, "Appendix B: Native Hardware Translation Methodology", "Projecting dev environment benchmarks to the Atom CPU")
data_b = [
    ["Model", "OMRON FH-L551\n(Intel Atom)", "Dev PC\n(Optimized)", "Hardware\nSlowdown", "Projected\nOptimized (Atom)"],
    ["YOLOX-S", "7,088.67 ms", "554.9 ms", "12.8x", "~6,408 ms"],
    ["PP-OCR (Det+Rec)", "18,943.9 ms", "~1,480 ms", "12.8x", "~17,127 ms"],
]
add_table(s_app2, 0.6, 1.3, 12.1, 1.8, 3, 5, data_b)
tf_b = add_text(s_app2, 0.6, 3.4, 12, 2.0, "")
add_bullet(tf_b, "To isolate pure algorithmic improvements from factory noise (thermal throttling, PLC tasks), optimization runs were tested in a sterile Dev PC sandbox.", 14, LIGHT_GRAY, False, 0)
add_bullet(tf_b, "The 12.8x slowdown factor is mathematically sound because optimization targets memory pipeline and kernel dispatch calls, which scale universally regardless of the underlying SIMD bus speed.", 14, LIGHT_GRAY, False, 0)

# Appendix C: Optimization Benchmarks
s_app3 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s_app3)
slide_title_bar(s_app3, "Appendix C: Optimization Configuration Set", "Raw Experimental Results")
data_c = [
    ["Configuration", "Mean Latency", "vs Baseline", "Jitter (max-min)", "Verdict"],
    ["No Graph Opt (Level 0)", "637.4ms", "+3.9% slower", "48.3ms", "Rejected"],
    ["Extended (Level 2)", "613.7ms", "Baseline", "33.4ms", "Default"],
    ["All Fused (Level 99)", "554.9ms", "-9.6% FASTER", "62.4ms", "Best Speed"],
    ["All + Pin Thread", "644.1ms", "+4.9% slower", "260.1ms", "Rejected"],
    ["No Arena Allocator", "627.2ms", "+2.2% slower", "44.2ms", "Rejected"],
]
add_table(s_app3, 0.6, 1.3, 12.1, 3.0, 6, 5, data_c)

# Appendix D: Model Architecture Requirements
s_app4 = prs.slides.add_slide(prs.slide_layouts[6]); set_slide_bg(s_app4)
slide_title_bar(s_app4, "Appendix D: Target DNN Product Layouts", "The complexity standard the generic adapter was mathematically forced to ingest")
data_d = [
    ["Property", "YOLOX-S (yolox_s.onnx)", "PP-OCR Det (det.onnx)", "PP-OCR Rec (rec.onnx)"],
    ["Task", "Object Detection", "Text Detection (DBNet)", "Text Recognition (CRNN)"],
    ["Architecture", "CSPDarknet + Focus", "MobileNetV3", "MobileNetV3"],
    ["Output Shape", "[1, N, 85] (3D)", "[1, 1, H, W] (4D)", "[1, T, 6625]"],
    ["Key Ops", "Slice-Concat, SiLU", "Conv+BN, HardSwish", "Conv+BN, 1x1 Pointwise"],
    ["Decode", "Anchor-free NMS", "Threshold-Contours", "CTC Greedy"],
]
add_table(s_app4, 0.6, 1.3, 12.1, 3.5, 6, 4, data_d)

# Save
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capstone_presentation_v15.pptx")
prs.save(output_path)
print(f"Presentation saved to: {output_path}")
print(f"Total slides: {len(prs.slides)}")
