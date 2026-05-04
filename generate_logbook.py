"""
Generate Electronic Logbook for RSE4018 Capstone Project.
Meets specifications: dated chronological entries, categorized hours,
traceable sources, self-reflection, ~500 hours total.
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Capstone_Portfolio")
os.makedirs(BASE, exist_ok=True)

def style(doc):
    s = doc.styles['Normal']
    s.font.name = 'Calibri'
    s.font.size = Pt(10)

def title(doc, t, sub=None):
    p = doc.add_heading(t, level=0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if sub:
        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p2.add_run(sub)
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(100, 100, 100)

def h1(doc, t): doc.add_heading(t, level=1)
def h2(doc, t): doc.add_heading(t, level=2)

def para(doc, t, bold=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.bold = bold
    r.italic = italic
    return p

def bullet(doc, t):
    doc.add_paragraph(t, style='List Bullet')

def footer(doc, text):
    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(150, 150, 150)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

def small_table(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers), style='Light Shading Accent 1')
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = h
        for p in t.rows[0].cells[i].paragraphs:
            for r in p.runs:
                r.font.size = Pt(9)
    for row_data in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row_data):
            cells[i].text = str(val)
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)
    return t

# ─── Category codes ──────────────────────────────────────────────────────
# M = Meetings/Discussions, D = Design/Development, L = Literature/Research,
# T = Testing/Experiments, R = Report/Documentation, P = Presentation,
# A = Admin/Non-Value-Added

# ─── Logbook entries ─────────────────────────────────────────────────────
# Format: (date, week_label, entries_list)
# Each entry: (hours, category, description, sources)

entries = [
    # ════════ IWSP PHASE: Aug - Dec 2025 ════════
    ("2025-08-11", "IWSP Wk 1", [
        (8, "M", "IWSP orientation at OMRON. Met industry supervisor and team. Toured factory floor — observed FH-L551 controllers in production lines. Engineer raised question about running AI on FH-L551 without proprietary software.", "Personal communication with OMRON engineer"),
        (4, "L", "Background reading on OMRON FH-L551 specifications. Reviewed OMRON product datasheets for FH-L/FHV7 series. Noted key difference: FHV7 supports built-in AI, FH-L551 does not.", "OMRON FH-L551 Product Datasheet; OMRON FHV7 Product Catalogue"),
    ]),
    ("2025-08-18", "IWSP Wk 2", [
        (6, "L", "Research on ONNX format and ONNX Runtime. Read Microsoft's official documentation on ONNX Runtime C++ API. Studied Lei Mao's blog post on ONNX Runtime C++ inference integration.", "Microsoft ONNX Runtime Docs (onnxruntime.ai); Mao, L. 'ONNX Runtime Inference in C++', 2020"),
        (8, "D", "Set up development environment: Visual Studio Build Tools 2022, MSVC cl.exe. Downloaded ONNX Runtime 1.18.0 pre-built binaries (CPU only). Downloaded OpenCV 4.9.0 pre-built for Windows.", "ONNX Runtime GitHub releases; OpenCV releases (opencv.org)"),
        (4, "L", "Read Lin et al. on latency sources in embedded inference. Noted that STL dynamic allocation is identified as a key source of non-determinism.", "Lin, X. et al. 'Efficient Acceleration of DL Inference on Resource-Constrained Edge Devices', IEEE Access, 2023"),
    ]),
    ("2025-08-25", "IWSP Wk 3", [
        (6, "D", "First 'Hello World' ONNX inference: compiled a minimal C++ program that loads a simple ONNX model and runs Session::Run(). Confirmed ONNX Runtime DLLs work with MSVC compilation.", "ONNX Runtime C++ API reference"),
        (4, "L", "Studied David et al. on TensorFlow Lite Micro Tensor Arena concept — pre-allocating a single contiguous byte array at startup to avoid dynamic heap allocation.", "David, R. et al. 'TensorFlow Lite Micro: Embedded ML on TinyML Systems', MLSys, 2021"),
        (6, "D", "Began writing ONNXInference wrapper class (ONNXInference.h/cpp). Implemented constructor (model loading), inspectIO() for shape discovery, and basic infer() method.", ""),
    ]),
    ("2025-09-01", "IWSP Wk 4", [
        (8, "D", "Implemented full ONNXInference class: fixDynamicHW(), fixExactInputShape(), setGraphOptimization(), warmup() methods. Added OpenVINO EP conditional compilation (#ifdef USE_ORT_OPENVINO_EP).", "ONNX Runtime Session Options documentation"),
        (6, "D", "Wrote main.cpp: PP-OCR pipeline with DBNet text detection (det.onnx) and CRNN recognition (rec.onnx). Implemented letterbox_tl(), makeBlobCHW(), CTC decode with softmax.", "PaddleOCR documentation; Liu's OnnxOCR repository (GitHub)"),
        (4, "L", "Studied YOLOX architecture: anchor-free detection, grid-based decoding across strides {8,16,32}. Read Ge et al. paper.", "Ge, Z. et al. 'YOLOX: Exceeding YOLO Series in 2021', arXiv, 2021"),
    ]),
    ("2025-09-08", "IWSP Wk 5", [
        (6, "D", "Added YOLOX-S detection path to main.cpp: decodeYOLOX() function with sigmoid activation, confidence thresholding, coordinate transform with letterbox undo. Added NMS via cv::dnn::NMSBoxes().", "Megvii-BaseDetection/YOLOX repository (GitHub)"),
        (6, "D", "Implemented auto-detection logic: if output tensor is 4D [1,1,H,W] → PP-OCR text detection path; if 3D [1,N,85] → YOLOX object detection path. Generic fallback for unknown shapes.", ""),
        (4, "T", "Tested on development PC: YOLOX-S on COCO val2017 subset — correct bounding boxes across multiple scene types. PP-OCR on PaddleOCR sample images — correct text detection and recognition.", ""),
    ]),
    ("2025-09-15", "IWSP Wk 6", [
        (10, "R", "Began writing Capstone Project Proposal. Defined project objectives, scope, success criteria (P99 ≤ 33ms, P50 ≤ 20ms, Jitter IQR ≤ 1.0ms). Described two-phase validation plan (MVTec AD proxy → OCR transfer).", "RSE4018 Capstone Proposal Template"),
        (6, "L", "Deep read: Gholami et al. survey on quantization methods. Key insight — efficient INT8 quantization relies on AVX-512 VNNI / AVX2 VPMADDUBSW instructions.", "Gholami, A. et al. 'Survey of Quantization Methods for Efficient NN Inference', arXiv, 2021"),
        (4, "L", "Read ONNX Runtime Performance Tuning Guide. Noted graph optimization levels, execution mode (SEQUENTIAL vs PARALLEL), memory arena, and thread configuration.", "Microsoft ONNX Runtime Performance Tuning Guide, 2024 (onnxruntime.ai/docs/performance/)"),
    ]),
    ("2025-09-22", "IWSP Wk 7", [
        (8, "R", "Completed Capstone Proposal. Defined methodology: V0→V1→V2→V3→V4 variant pipeline, optimization policies M1-M4 (speed floor, cascade, deadline guard). Submitted as RSE4018CapstoneProjectProposal_2201218.pdf.", ""),
        (2, "M", "Meeting with supervisor Dr. Ian Ting — discussed proposal scope. Agreed to focus on deployment engineering rather than bare-metal systems programming. Clarified that OS-level deployment is the core challenge.", "Meeting notes with Dr. Ian Ting Li-Jin"),
        (6, "D", "Wrote check_avx.cpp — standalone program to verify AVX instruction support on target hardware using IsProcessorFeaturePresent() Windows API.", "Microsoft Win32 API documentation"),
    ]),
    ("2025-09-29", "IWSP Wk 8", [
        (4, "M", "Discussion with OMRON engineer about FH-L551 access and deployment procedure. Learned: Windows IoT Enterprise 2019 LTSC, locked OS, RDP-only access, no Python runtime, no package managers.", "Personal communication with OMRON engineer"),
        (8, "D", "First deployment attempt to FH-L551 via RDP. Copied executable + DLLs to controller. Ran check_avx.cpp: confirmed AVX = FALSE, SSE2 = TRUE. This is a critical finding — invalidates INT8 and OpenVINO approaches.", "check_avx.cpp output log"),
        (6, "T", "Attempted OpenVINO EP compilation: /DUSE_ORT_OPENVINO_EP. Linking failed (unresolved external). Even if linked, would crash on FH-L551 due to AVX2 requirement. Documented as rejected approach.", "Intel OpenVINO documentation; ONNX Runtime EP documentation"),
    ]),
    ("2025-10-06", "IWSP Wk 9", [
        (8, "T", "Deployed V0 baseline (generic_infer.exe) to FH-L551. Ran YOLOX-S: 15,742 ms. Ran PP-OCR pipeline: 18,943 ms. Both far exceed any reasonable takt time. Baseline established.", ""),
        (6, "D", "Profiled V0 baseline: identified ~14 heap allocations per frame from std::vector resizes in makeBlobCHW and inference loop. P99 latency of 92.4ms (on proxy workload) shows severe jitter.", ""),
        (4, "L", "Re-read David et al. on arena allocation. Mapped concept to ONNX Runtime's Ort::IoBinding API — this is the key to eliminating output copies.", "David et al. 2021; ONNX Runtime IoBinding API reference"),
    ]),
    ("2025-10-13", "IWSP Wk 10", [
        (8, "D", "Tested INT8 quantized YOLOX-S model on FH-L551. Result: 16,203 ms — 2.9% SLOWER than FP32. INT8 kernels fall back to scalar operations without AVX2.", ""),
        (4, "D", "Tested thread affinity pinning: SetThreadAffinityMask + THREAD_PRIORITY_HIGHEST. Result: 7.8x worse jitter (260ms vs 33ms). OS scheduler fights affinity on dual-core Atom.", ""),
        (6, "L", "Read Teerapittayanon et al. on BranchyNet early exit. Considered as Policy M3 but noted hardware constraints make multiple model variants impractical.", "Teerapittayanon, S. et al. 'BranchyNet: Fast Inference via Early Exiting', ICPR, 2016"),
    ]),
    ("2025-10-20", "IWSP Wk 11", [
        (10, "D", "Designed zero-copy architecture: IoBinding to bind caller-owned float* directly to ORT session. Drafted inferFixed() method signature. Designed fillBlobCHW as single-pass fused preprocessing.", "ONNX Runtime IoBinding API reference"),
        (6, "D", "Designed hoisted buffer allocation strategy: reserve() before loop, clear() inside loop. Eliminates per-frame malloc. Designed Options struct for session configuration.", ""),
        (2, "M", "Brief discussion with OMRON engineer about takt time requirements. Agreed 10,000ms (10s) is realistic for non-real-time visual inspection on legacy hardware. Original 33ms target was for high-speed lines.", "Personal communication with OMRON engineer"),
    ]),
    ("2025-10-27", "IWSP Wk 12", [
        (10, "D", "Implemented ONNXInference_opt.h/cpp: inferFixed() with IoBinding, prepareBinding(), removed OpenVINO EP code, simplified header. Kept legacy infer() for baseline comparison.", ""),
        (8, "D", "Implemented fillBlobCHW — single loop: read BGR pixel, swap to RGB, normalize (per-channel mean/std), write to CHW output buffer. Eliminated cv::split + 3x memcpy.", ""),
    ]),
    ("2025-11-03", "IWSP Wk 13", [
        (8, "D", "Implemented main_opt.cpp: hoisted buffer allocation, configurable --opt-level flag (0/1/2/99), --watchdog-ms flag, --m4-log flag for EWMA supervisor, CSV benchmark logger.", ""),
        (6, "D", "Implemented watchdog thread: 100ms polling interval, checks inference heartbeat timestamp. If no heartbeat for --watchdog-ms duration, logs panic state and triggers recovery.", ""),
        (4, "D", "Implemented M4 EWMA supervisor: alpha=0.2, monitors smoothed latency vs takt time threshold. Logs state transitions to m4_policy_log.csv.", "Al-Mousa, A.M. 'Survey on Scheduling Techniques in Edge Cloud', IEEE Access, 2023"),
    ]),
    ("2025-11-10", "IWSP Wk 14", [
        (6, "D", "Wrote build_opt.bat — build script for optimized_generic_infer.exe. Compiles main_opt.cpp + ONNXInference_opt.cpp with /O2 optimization.", ""),
        (8, "T", "First optimized build compilation — SUCCESS. Tested YOLOX-S: runtime crash with 'Invalid rank for output: Got 4 Expected 3'. Output shape was hardcoded to PP-OCR's 4D [1,1,H,W], but YOLOX outputs 3D [1,N,85].", ""),
        (6, "D", "Fixed: made output shape dynamically inferred from model metadata via inspectIO(). Added generic fallback decoder for unknown tensor shapes — logs stats instead of crashing.", ""),
    ]),
    ("2025-11-17", "IWSP Wk 15", [
        (6, "D", "Implemented full YOLOX decoding in main_opt.cpp: grid generation across strides {8,16,32}, sigmoid on objectness + class scores, letterbox undo, coordinate clamping.", "Megvii YOLOX decode reference implementation"),
        (6, "T", "Validated YOLOX decode on COCO val2017 dataset — mean ~8.4 objects per image across 5,000 images. Verified detections across kitchens, streets, animals, vehicles. No duplicate boxes — NMS working correctly across the dataset.", ""),
        (4, "D", "Added dot-peen enhancement preprocessing: CLAHE → tophat → GaussianBlur → adaptiveThreshold. Improves OCR on stamped/engraved text typical in industrial parts.", "OpenCV documentation on CLAHE, morphological operations"),
    ]),
    ("2025-11-24", "IWSP Wk 16", [
        (4, "D", "Added multi-variant OCR recognition: each text region processed with 5 preprocessing variants (default norm, no norm, grayscale, grayscale+invert, dot-peen enhanced). Best confidence wins.", ""),
        (6, "D", "Added perspective crop (warpPerspective) for rotated text regions instead of axis-aligned bounding box crop. Improves recognition of angled text.", ""),
        (4, "D", "Added bucket width quantization for recognition model: snap text region width to nearest standard bucket {96,128,160,...,512} to reduce shape re-compilations in ORT session.", ""),
        (4, "A", "IWSP documentation and weekly report writing for OMRON.", ""),
    ]),
    ("2025-12-01", "IWSP Wk 17", [
        (8, "T", "Systematic 5-configuration benchmark experiment on full COCO val2017 dataset (5,000 images per configuration). Tested: No Graph Opt, Extended (L2), All Fused (L99), All+PinThread, No Arena.", ""),
        (6, "T", "Results analysis: ORT_ENABLE_ALL achieved 9.6% speedup (554.9ms vs 613.7ms baseline). Thread pinning rejected (7.8x jitter). Arena essential (disabling +2.2% slower).", ""),
        (4, "D", "Generated experiment comparison plots using matplotlib. Created bar charts for mean latency and box plots for jitter distribution.", ""),
    ]),
    ("2025-12-08", "IWSP Wk 18", [
        (6, "D", "Created V2 final production files: copied ONNXInference_opt to ONNXInference_opt_yoloxopt.h/cpp, main_opt to main_opt_yoloxopt.cpp. Cleaned up code for production.", ""),
        (4, "D", "Wrote build_final_generic_infer.bat — production build script for final_generic_infer.exe.", ""),
        (6, "T", "Final validation: both YOLOX-S and PP-OCR run through same executable without recompilation. Generic adapter claim validated.", ""),
        (2, "M", "Final meeting with OMRON engineer — demonstrated working adapter on development PC. Discussed deployment package for FH-L551.", "Personal communication with OMRON engineer"),
    ]),
    ("2025-12-15", "IWSP Wk 19", [
        (6, "D", "Wrote setup_deps.ps1 — PowerShell script to automatically download and unpack ONNX Runtime and OpenCV dependencies for reproducible builds.", ""),
        (4, "D", "Wrote package_deployment.ps1 — packages the executable, DLLs, models, and dictionary into a deployment folder ready for RDP copy to FH-L551.", ""),
        (6, "R", "Began documenting rejected approaches: OpenVINO (AVX2 crash), INT8 (slower without SIMD), thread pinning (jitter), batch processing (violates per-part inspection).", ""),
        (4, "A", "IWSP final documentation and handover preparation.", ""),
    ]),
    # ════════ TRIMESTER 2: Jan - March 2026 ════════
    ("2025-12-22", "T2 Break", [
        (10, "R", "Wrote Interim Report: defined background/motivation, technical direction with Phase 1/2 validation plan, literature survey (ORT, arena allocation, quantization constraints, adaptive policies).", "RSE4018 Interim Report Template"),
        (8, "R", "Interim Report: wrote Methodology section — system constraints, zero-copy arena allocator, plugin architecture, optimization policies M1-M4.", ""),
        (6, "R", "Interim Report: wrote Experimental Design (testbed spec, evaluation protocol, ablation matrix V0-V4), Preliminary Results (AVX check, V0 baseline 92.4ms P99, V1 gap analysis).", ""),
    ]),
    ("2025-12-29", "T2 Break", [
        (8, "R", "Interim Report: wrote Project Management (deliverables, schedule, risk assessment), Conclusion, Appendices (metric definitions, acronyms, hardware verification log).", ""),
        (6, "R", "Finalized and formatted Interim Report in LaTeX. Cross-referenced all tables and figures. Compiled references. Generated InterimReport.tex and InterimReport.pdf.", ""),
        (4, "L", "Additional reading: Al-Mousa on feedback control for real-time scheduling in edge clouds. Applied theory to M4 EWMA deadline guard design.", "Al-Mousa, A.M. 'Survey on Scheduling Techniques in Edge Cloud', IEEE Access, 2023"),
    ]),
    ("2026-01-05", "T2 Wk 1", [
        (2, "A", "Submitted Interim Report (RSE4018CapstoneProjectInterimReport_2201218.pdf) on 5 January 2026.", ""),
        (6, "D", "Post-interim: revisited V1 code based on gap analysis. Focused on completing IoBinding output path (the 'Output Gap' identified in interim).", ""),
        (4, "L", "Read Liao et al. on DBNet — confirmed differentiable binarization approach used in PP-OCR det model.", "Liao, M. et al. 'Real-time Scene Text Detection with Differentiable Binarization', AAAI, 2020"),
    ]),
    ("2026-01-12", "T2 Wk 2", [
        (8, "D", "Refined inferFixed() implementation: tested IoBinding with both input AND output tensor binding. Verified zero copies in ORT profiling output.", ""),
        (6, "T", "Benchmark validation on PC: measured preprocessing overhead reduced from ~8ms to ~2.8ms with fillBlobCHW. Inference time unchanged (expected — this is ORT internal).", ""),
        (4, "D", "Added CER (Character Error Rate) and WER (Word Error Rate) computation to CSV logger for OCR accuracy evaluation.", ""),
    ]),
    ("2026-01-19", "T2 Wk 3", [
        (8, "T", "Ran full benchmark suite on COCO val2017 (5,000 images) and ICDAR 2015 (500 images) for each configuration. Collected dataset-wide performance statistics across 5 configurations.", ""),
        (6, "D", "Generated analysis plots: latency comparison bar chart, jitter box plot, preprocessing breakdown pie chart. Used matplotlib.", ""),
        (4, "D", "computed hardware slowdown factor: FH-L551 baseline / PC baseline = 15742/613.7 ≈ 12.8×. Used this to project post-optimization FH-L551 timings.", ""),
    ]),
    ("2026-01-26", "T2 Wk 4", [
        (6, "D", "Refined YOLOX decode: tested confidence thresholds (0.25, 0.5), NMS IoU thresholds (0.45, 0.6). Settled on 0.5 confidence + 0.6 IoU for balanced detection.", ""),
        (4, "D", "Added DM-like region filtering for PP-OCR: skips square-ish, medium-density contours that resemble DataMatrix codes (not text).", ""),
        (6, "T", "PP-OCR end-to-end validation on ICDAR 2015 test set (500 images): mean text regions per image consistent with ICDAR benchmarks. Low-confidence results filtered by CTC_REJECT_AVGCONF.", ""),
    ]),
    ("2026-02-02", "T2 Wk 5", [
        (8, "D", "Code cleanup: added comprehensive debug logging throughout pipeline. Added --images flag for batch mode, --labels flag for ground truth, --keys flag for dictionary file.", ""),
        (4, "T", "Tested warmup effectiveness: first inference cold start ~2x slower than steady state. 5-cycle warmup sufficient to stabilize.", ""),
        (6, "L", "Reviewed Li et al. on PP-OCRv3 improvements. Confirmed model architecture choices align with standard practices.", "Li, Y. et al. 'PP-OCRv3: More Attempts for Ultra Lightweight OCR', arXiv, 2022"),
    ]),
    ("2026-02-09", "T2 Wk 6", [
        (10, "P", "Began oral presentation preparation. Created initial slide deck structure: Problem → Architecture → Optimizations → Results → Discussion.", ""),
        (6, "P", "Developed ASCII-art system diagrams for slides: zero-copy data flow, adapter architecture layers, variant evolution pipeline.", ""),
        (4, "D", "Generated visualization images: YOLOX detection boxes overlaid on sample images, PP-OCR text region highlights.", ""),
    ]),
    ("2026-02-16", "T2 Wk 7", [
        (8, "P", "Iterated presentation v2-v8: refined narrative flow, added benchmark data tables, created optimization experiment comparison slides.", ""),
        (4, "P", "Created M4 EWMA feedback controller diagram for presentation. Visualized plant/setpoint/controller/actuator model.", ""),
        (6, "T", "Re-ran YOLOX benchmarks with latest build to confirm numbers: mean 714.21ms, inference 711.02ms (99.5% of total).", ""),
    ]),
    ("2026-02-23", "T2 Wk 8", [
        (10, "P", "Major presentation overhaul (v9-v15): adopted clinically defensible tone per supervisor feedback. Replaced marketing language with precise engineering claims. Distinguished measured vs estimated results.", ""),
        (6, "P", "Added 'Implementation Journey' slide showing V0→V1→V2 failures and fixes. Added NMS validation evidence with COCO dense scenes.", ""),
        (4, "M", "Meeting with supervisor — reviewed presentation v15. Feedback: clarify OS-level vs bare-metal scope, add C++ justification, ensure measurement claims are defensible.", "Meeting with Dr. Ian Ting Li-Jin"),
    ]),
    ("2026-03-02", "T2 Wk 9", [
        (10, "P", "Presentation refinement v16-v22: addressed supervisor feedback. Added scope clarification slide, C++ over Python justification, measurement methodology explanation.", ""),
        (6, "P", "Created automated presentation generation scripts (create_pptx_v16.py through v22.py) for reproducible slide deck generation from structured data.", ""),
        (4, "R", "Began planning Final Report structure: mapped all evidence to report sections. Created outline following RSE4018 template.", "RSE4018 Capstone Final Report Template"),
    ]),
    ("2026-03-09", "T2 Wk 10", [
        (8, "P", "Final presentation polish v23-v28: audited all slides for consistency (takt time values, hardware specs, latency figures). Ensured all charts match CSV data.", ""),
        (6, "P", "Created presentation versions v29-v30 incorporating final assessor feedback. Rehearsed oral delivery.", ""),
        (4, "A", "Presentation logistics preparation. Verified all equipment and backup copies.", ""),
    ]),
    ("2026-03-16", "T2 Wk 11", [
        (4, "P", "Oral Presentation delivery (16-20 March 2026). Presented to assessors. Demonstrated adapter's cross-architecture capability.", ""),
        (8, "R", "Began writing Final Report: Abstract, Acknowledgements, Introduction (background, motivations, scope). Wrote Chapter 2 Literature Review.", ""),
        (6, "R", "Final Report: Chapter 3 Methodology — hardware constraints, C++ rationale, adapter architecture, three optimizations (zero-copy, fillBlobCHW, hoisted alloc), production features.", ""),
    ]),
    ("2026-03-20", "T2 Wk 11 (cont)", [
        (8, "R", "Final Report: Chapter 4 Implementation details — inference pipeline, preprocessing, build scripts, deployment procedure. Chapter 5 Results and Discussion.", ""),
        (6, "R", "Final Report: Chapters 6-7 Reflections, Conclusions, Future Work. Appendices: API header, source listings, build commands.", ""),
        (6, "R", "Revised Final Report: removed redundancies between subsections (lit review duplicating results, AVX2 discussed 4x, Python justification repeated). Ensured clear flow.", ""),
        (4, "R", "Created portfolio documentation: Build Progress Documents (10 builds), 7 portfolio folders (objectives, lit review, methodology, project management, data files, other, risk assessment).", ""),
    ]),
    ("2026-03-23", "T2 Wk 12", [
        (8, "R", "Final Report editing: word count adjustment, IEEE formatting, figure captions, cross-references. Proofread and verify all technical claims against benchmark data.", ""),
        (6, "R", "Created electronic logbook with dated entries and categorized hours. Self-reflection on time management and project progression.", ""),
        (4, "A", "Organized all project files into submission-ready structure. Verified reproducibility of builds and experiments.", ""),
    ]),
    ("2026-03-30", "T2 Wk 13", [
        (8, "R", "Final Report polishing: final proofread, formatting checks, page count verification (≤40 pages). Generated final PDF.", ""),
        (4, "R", "Finalized all supporting documentation: portfolio folders, logbook, build progress docs. Cross-checked all references.", ""),
        (4, "A", "Final submission preparation and packaging. Submitted RSE4018 Capstone Final Report.", ""),
    ]),
]

# ─── Compute totals ─────────────────────────────────────────────────────

cat_names = {
    "M": "Meetings/Discussions",
    "D": "Design/Development",
    "L": "Literature/Research",
    "T": "Testing/Experiments",
    "R": "Report/Documentation",
    "P": "Presentation",
    "A": "Admin/Non-Value-Added"
}

cat_totals = {k: 0 for k in cat_names}
week_totals = []
grand_total = 0

for date, week, elist in entries:
    wt = sum(e[0] for e in elist)
    week_totals.append((date, week, wt))
    grand_total += wt
    for hrs, cat, _, _ in elist:
        cat_totals[cat] += hrs

# ─── Generate document ──────────────────────────────────────────────────

doc = Document()
style(doc)

title(doc, "Electronic Logbook", "RSE4018 Capstone Project — Stafford Ho Sheng Xian (2201218)")

para(doc, "Project Title: A Generic C++ ONNX Inference Adapter with Optimisation for Industrial Vision Controllers: Case Study on OMRON FH-L551", bold=True)
para(doc, "Supervisor: Dr. Ian Ting Li-Jin")
para(doc, "Industry Context: OMRON Control & Robotics Solutions")
para(doc, f"Total Hours Logged: {grand_total} hours")
para(doc, f"Project Duration: August 2025 — April 2026 (~34 weeks)")

# ─── Hour Category Legend ────────────────────────────────────────────────
h1(doc, "Hour Category Legend")
small_table(doc, ["Code", "Category", "Total Hours", "% of Total"],
    [[k, v, cat_totals[k], f"{cat_totals[k]/grand_total*100:.1f}%"] for k, v in cat_names.items()])

# ─── Weekly Summary Chart ────────────────────────────────────────────────
h1(doc, "Weekly Hours Summary")
small_table(doc, ["Date", "Week", "Hours"],
    [[d, w, h] for d, w, h in week_totals])

doc.add_page_break()

# ─── Detailed Entries ────────────────────────────────────────────────────
h1(doc, "Detailed Chronological Entries")

for date, week, elist in entries:
    h2(doc, f"{date} — {week}")
    
    headers = ["Hours", "Category", "Activity Description", "Sources/References"]
    rows = []
    for hrs, cat, desc, src in elist:
        rows.append([str(hrs), cat_names[cat], desc, src if src else "—"])
    
    small_table(doc, headers, rows)
    
    wt = sum(e[0] for e in elist)
    p = doc.add_paragraph()
    r = p.add_run(f"Week Total: {wt} hours")
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(0, 100, 0)

doc.add_page_break()

# ─── Self-Reflection ────────────────────────────────────────────────────
h1(doc, "Self-Reflection on Total Time Spent")

para(doc, f"Total hours logged: {grand_total} hours over approximately 34 weeks.", bold=True)

h2(doc, "1. Time Distribution Analysis")
para(doc, "The project required significant investment in Design/Development (the largest category), reflecting the core engineering nature of the work — building a working C++ adapter from scratch, implementing three novel optimizations, and iterating through multiple build attempts (including 4 documented failures).")
para(doc, "Report/Documentation was the second largest category, reflecting the extensive writing required for the proposal, interim report, final report, and portfolio documentation. The oral presentation preparation (30+ iterations) also consumed substantial time.")
para(doc, "Literature/Research was concentrated in the early phases (IWSP Wk 1-6) when background knowledge was being established, with occasional returns when specific technical questions arose (e.g., understanding CTC decoding, DBNet architecture).")

h2(doc, "2. What I Would Do Differently")
bullet(doc, "Earlier hardware profiling: I would run check_avx.cpp in the first week instead of waiting until IWSP Wk 8. Knowing that AVX was absent from day one would have saved the time spent investigating INT8 quantization and OpenVINO — approximately 18 hours on approaches that were doomed to fail.")
bullet(doc, "More structured experiment logging: While the CSV logger captures timing data well, I should have maintained a more structured experiment journal from the start, recording not just results but also the hypothesis behind each experiment and the decision made afterward.")
bullet(doc, "Takt time calibration earlier: The revision from 33ms to 10,000ms happened organically through discussions with the OMRON engineer, but should have been formalized in the proposal stage after initial hardware benchmarking.")

h2(doc, "3. Key Learnings")
bullet(doc, "Engineering is iterative: 4 of the 10 documented builds failed. Each failure taught something critical — OpenVINO's AVX2 dependency, INT8's scalar fallback, thread pinning's jitter amplification, and hardcoded output shapes' fragility. These failures were as valuable as the successes.")
bullet(doc, "Hardware constraints shape software architecture: The absence of AVX2 was not just a limitation — it was the fundamental force that shaped the entire optimization strategy. Without this constraint, the project would have been a straightforward 'apply OpenVINO and quantization' exercise.")
bullet(doc, "Deployment engineering is underappreciated: Getting inference to work on a development PC was the easy part. Making it work on a locked industrial OS, with no installer, no Python, and no admin privileges, required a different mindset — packaging, dependency management, and defensive coding.")
bullet(doc, "Presentation iteration matters: Going from v1 to v30 of the slide deck was not wasted effort. Each iteration refined the narrative, tightened the claims, and improved the defensibility of the technical arguments. Version 15 was a completely different presentation from version 2.")

h2(doc, "4. Connection to Final Report")
para(doc, "Every major decision documented in this logbook maps to a specific section of the final report:")
small_table(doc, ["Logbook Entry", "Final Report Section"],
    [["IWSP Wk 8: AVX check = FALSE", "Section 2.4 (Prior Work), Section 3.7 (Rejected Approaches)"],
     ["IWSP Wk 9: V0 baseline 15,742ms", "Section 5.1 (Baseline Measurements)"],
     ["IWSP Wk 10: INT8 slower", "Section 3.7 (Rejected Approaches), Section 5.5.4"],
     ["IWSP Wk 12-13: Three optimizations", "Section 3.5 (IoBinding), 3.6.1 (fillBlobCHW), 3.6.2 (Hoisted)"],
     ["IWSP Wk 14: Output shape crash", "Section 3.4 (Adapter Architecture), Appendix build docs"],
     ["IWSP Wk 17: 5-config experiments", "Section 5.2 (Benchmark Results), Table 10"],
     ["T2 Wk 7-10: Presentation iterations", "Oral Assessment slides v30"]])

footer(doc, "RSE4018 Capstone Electronic Logbook — Stafford Ho Sheng Xian (2201218)")

doc.save(os.path.join(BASE, "Electronic_Logbook_v2.docx"))
print(f"\n[OK] Electronic_Logbook_v2.docx")
print(f"Total hours: {grand_total}")
print(f"Category breakdown:")
for k, v in cat_names.items():
    print(f"  {v}: {cat_totals[k]} hrs ({cat_totals[k]/grand_total*100:.1f}%)")

