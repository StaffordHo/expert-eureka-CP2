"""
Generate 7 capstone portfolio folders with Word documents.
Each folder corresponds to a required portfolio section.
"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Capstone_Portfolio")
os.makedirs(BASE, exist_ok=True)

# ── Styling ──────────────────────────────────────────────────────────────

def style(doc):
    s = doc.styles['Normal']
    s.font.name = 'Calibri'
    s.font.size = Pt(11)

def title(doc, t, sub=None):
    p = doc.add_heading(t, level=0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if sub:
        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p2.add_run(sub)
        r.font.size = Pt(12)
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

def table(doc, headers, rows):
    t = doc.add_table(rows=1, cols=len(headers), style='Light Shading Accent 1')
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = h
    for row_data in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row_data):
            cells[i].text = str(val)
    return t

def footer(doc, text):
    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(150, 150, 150)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER

def save(doc, folder, fname):
    path = os.path.join(BASE, folder)
    os.makedirs(path, exist_ok=True)
    fp = os.path.join(path, fname)
    doc.save(fp)
    print(f"  [OK] {folder}/{fname}")

# ═════════════════════════════════════════════════════════════════════════
# FOLDER 1: Objectives and Expected Outcomes
# ═════════════════════════════════════════════════════════════════════════

def folder1():
    print("Folder 1: Objectives and Expected Outcomes")

    # --- Doc 1a: Original Proposal Objectives ---
    doc = Document(); style(doc)
    title(doc, "Original Proposal Objectives", "What was initially planned (Capstone Proposal, September 2025)")

    h1(doc, "1. Initial Project Vision")
    para(doc, "During the author's IWSP attachment at OMRON, an engineer raised a question: could the older FH-L551 vision controller run AI inference through independent, open-standard means — without relying on OMRON's proprietary software or replacing the hardware? At the time, this was considered infeasible by the engineering team.")
    para(doc, "The project proposed to answer this question by building a generic C++ adapter for ONNX inference on the OMRON FH-L551 industrial vision controller.")

    h1(doc, "2. Proposal Objectives")
    para(doc, "The original proposal outlined the following objectives:")
    bullet(doc, "Objective 1: Develop a generic C++17 adapter that standardizes the ONNX inference lifecycle on the FH-L551.")
    bullet(doc, "Objective 2: Achieve deterministic, jitter-free inference suitable for synchronized production lines (target: P99 ≤ 33.3ms for 30 FPS compliance).")
    bullet(doc, "Objective 3: Validate the adapter using MVTec AD (Anomaly Detection) as an infrastructure proxy in Phase 1.")
    bullet(doc, "Objective 4: Transfer the adapter to a two-stage OCR pipeline (Detection + Recognition) in Phase 2 to demonstrate genericity.")
    bullet(doc, "Objective 5: Implement optimization policies (M1–M4) including logistic regression speed floor, cascade inference, and EWMA deadline guard.")

    h1(doc, "3. Expected Outcomes (Proposal)")
    table(doc, ["Metric", "Target", "Justification"],
          [["P95 Latency", "≤ 33 ms", "30 FPS takt time compliance"],
           ["P50 (Median)", "≤ 20 ms", "CPU headroom for OS scheduling"],
           ["Jitter (IQR)", "≤ 1.0 ms", "PLC synchronization stability"],
           ["Crash-Free", "24 hours", "Continuous industrial operation"],
           ["Build Process", "Single command", "Reproducible deployment"]])

    h1(doc, "4. Key Assumptions at Proposal Stage")
    bullet(doc, "The FH-L551 was assumed to have some form of vector acceleration (AVX) — this turned out to be FALSE.")
    bullet(doc, "INT8 quantization was expected to be a primary optimization lever — this was INVALIDATED by the hardware.")
    bullet(doc, "The 33.3ms takt time (30 FPS) was based on high-speed vision inspection requirements — this was REVISED to 10,000ms for non-real-time visual inspection on legacy hardware.")
    bullet(doc, "MVTec AD was planned as the validation dataset — this was REPLACED by YOLOX-S and PP-OCR to better demonstrate genericity.")

    footer(doc, "RSE4018 Capstone Portfolio — Folder 1: Objectives and Expected Outcomes (1 of 3)")
    save(doc, "1_Objectives_and_Expected_Outcomes", "1a_Original_Proposal_Objectives.docx")

    # --- Doc 1b: Interim Report Objectives ---
    doc = Document(); style(doc)
    title(doc, "Revised Objectives at Interim Stage", "How the objectives evolved (Interim Report, January 2026)")

    h1(doc, "1. What Changed from Proposal to Interim")
    para(doc, "By the Interim Report stage, several key discoveries had reshaped the project direction:")

    table(doc, ["Discovery", "Impact on Objectives"],
          [["No AVX/AVX2 on FH-L551", "INT8 quantization abandoned; pivoted to structural memory optimizations"],
           ["92ms P99 tail latency spikes", "Confirmed heap allocation as primary jitter source; validated need for Arena allocator"],
           ["~14 allocations per frame in V0", "Identified std::vector resizes as the specific bottleneck"],
           ["Windows IoT is not RTOS", "Accepted that determinism targets are best-effort, not hard real-time guarantees"],
           ["MVTec AD replaced by YOLOX + PP-OCR", "Two architecturally different models better prove 'generic' adapter claim"]])

    h1(doc, "2. Revised Objectives (Interim)")
    bullet(doc, "Objective 1 (Unchanged): Build a generic C++ ONNX inference adapter for the FH-L551.")
    bullet(doc, "Objective 2 (Revised): Achieve deterministic inference through zero-copy memory management — target changed from 33ms to takt time compliance on heavier AI workloads.")
    bullet(doc, "Objective 3 (Revised): Validate using YOLOX-S (object detection) and PP-OCR (text recognition) instead of MVTec AD.")
    bullet(doc, "Objective 4 (Revised): Optimization focus shifted from quantization (M1) and cascade inference (M3) to zero-copy IoBinding, fused preprocessing, and hoisted allocation.")
    bullet(doc, "Objective 5 (New): Implement production-readiness features (watchdog, EWMA supervisor) for 24/7 factory operation.")

    h1(doc, "3. Variant Evolution Pipeline (Interim)")
    table(doc, ["Variant", "Configuration", "Key Feature"],
          [["V0", "Naive C++", "Standard std::vector + heap allocation"],
           ["V1", "Adapter Core", "Zero-copy arena + thread affinity"],
           ["V2", "Tuned IO", "V1 + ORT IoBinding + header pre-allocation"],
           ["V3", "Cascade", "V2 + Policy M3 (early exit)"],
           ["V4", "Guarded", "V3 + Policy M4 (deadline supervisor)"]])

    footer(doc, "RSE4018 Capstone Portfolio — Folder 1: Objectives and Expected Outcomes (2 of 3)")
    save(doc, "1_Objectives_and_Expected_Outcomes", "1b_Revised_Objectives_Interim.docx")

    # --- Doc 1c: Final Outcomes ---
    doc = Document(); style(doc)
    title(doc, "Final Outcomes vs Original Expectations", "What was actually achieved (Final Report, March 2026)")

    h1(doc, "1. Objectives Met")
    table(doc, ["Original Objective", "Status", "Actual Outcome"],
          [["Generic C++ ONNX adapter", "✅ Achieved", "Single executable runs YOLOX-S, PP-OCR det, and PP-OCR rec — three architecturally different models — without recompilation."],
           ["Deterministic inference", "✅ Achieved (Revised)", "Takt time revised to 10,000ms for legacy hardware. YOLOX-S at ~7,771ms (within takt). Jitter controlled via arena allocator."],
           ["Model validation", "✅ Achieved", "Full end-to-end validation on both YOLOX-S (object detection) and PP-OCR (text det + rec)."],
           ["Software optimization", "✅ Achieved", "Three original optimizations: zero-copy IoBinding, fused fillBlobCHW, hoisted buffer allocation."],
           ["Production features", "✅ Achieved", "Watchdog thread, M4 EWMA supervisor, built-in CSV benchmark logger."]])

    h1(doc, "2. Things That Changed Along the Way")
    table(doc, ["What Was Expected", "What Actually Happened", "Why"],
          [["33ms takt time (30 FPS)", "10,000ms takt time", "FH-L551's Atom CPU is 12.8x slower than dev PC; realistic target for non-real-time inspection on legacy hardware."],
           ["INT8 quantization as primary lever", "INT8 was 2.9% SLOWER", "No AVX2 SIMD instructions on Atom E3827; INT8 kernels fall back to scalar operations."],
           ["OpenVINO EP for Intel optimization", "Runtime crash (SIGILL)", "Pre-built OpenVINO requires AVX2; permanent hardware incompatibility."],
           ["Thread pinning for determinism", "7.8x worse jitter", "OS scheduler fights affinity mask on dual-core; cache thrashing between inference and system threads."],
           ["MVTec AD as validation dataset", "YOLOX-S + PP-OCR", "Two models better prove genericity (fixed vs dynamic shapes, single vs multi-model)."],
           ["Policies M1-M4 as optimization chain", "M1 (logistic regression) and M3 (cascade) de-scoped", "Hardware too constrained for multiple model variants; focus shifted to single-model latency optimization."],
           ["V0→V1→V2→V3→V4 linear progression", "V0→V1(opt)→V2(final) with experiments", "Some intermediate variants (V3 cascade, V4 guarded) added overhead; simpler architecture proved better."]])

    h1(doc, "3. Novel Contributions (Not Originally Planned)")
    bullet(doc, "First documented ONNX inference on the OMRON FH-L551 platform — no prior work exists.")
    bullet(doc, "First ONNX inference benchmark for Intel Bay Trail (Atom E3827) hardware.")
    bullet(doc, "fillBlobCHW: An original fused preprocessing function (3 passes → 1 pass) — not found in standard ONNX Runtime documentation.")
    bullet(doc, "OS-level deployment methodology — entire solution packaged as a single executable + DLLs, deployable via RDP without installation.")
    bullet(doc, "Cross-platform hardware slowdown factor (12.8x) enabling projected performance estimation from dev PC benchmarks.")

    h1(doc, "4. Key Performance Metrics (Final)")
    table(doc, ["Metric", "V0 Baseline (FH-L551)", "V2 Final (Estimated)", "Improvement"],
          [["YOLOX-S Latency", "15,742 ms", "~7,771 ms", "~50.6% faster"],
           ["PP-OCR Latency", "18,943 ms", "~10,920 ms", "~42.4% faster"],
           ["Heap Allocations/Frame", "~14", "0", "100% eliminated"],
           ["Memory Copies/Frame", "3 (split+memcpy)", "0 (zero-copy)", "100% eliminated"],
           ["Image Scan Passes", "3 (cvtColor+convert+split)", "1 (fillBlobCHW)", "67% reduction"]])

    footer(doc, "RSE4018 Capstone Portfolio — Folder 1: Objectives and Expected Outcomes (3 of 3)")
    save(doc, "1_Objectives_and_Expected_Outcomes", "1c_Final_Outcomes_vs_Expectations.docx")


# ═════════════════════════════════════════════════════════════════════════
# FOLDER 2: Review of Context of Research (Literature Review)
# ═════════════════════════════════════════════════════════════════════════

def folder2():
    print("Folder 2: Review of Context of Research")

    doc = Document(); style(doc)
    title(doc, "Review of Context of Research", "Literature Review — ONNX Inference on Constrained Industrial Hardware")

    h1(doc, "1. ONNX and Model Interoperability")
    para(doc, "The Open Neural Network Exchange (ONNX) format has emerged as the de facto standard for model interoperability, enabling models trained in PyTorch, TensorFlow, or PaddlePaddle to be exported to a common format and executed by any compliant runtime. ONNX Runtime (ORT), developed by Microsoft, is the primary inference engine for ONNX models, supporting multiple execution providers (CPU, CUDA, OpenVINO, TensorRT) through a unified API.")
    para(doc, "Mao [6] provides the foundational reference for integrating ONNX Runtime with C++, demonstrating the Session::Run() API pattern. However, his standard implementation uses C++ STL containers (std::vector) for tensor buffer management, which Lin et al. [5] identify as a source of non-deterministic latency in embedded environments due to dynamic heap allocation.")

    h1(doc, "2. Memory Determinism and Arena Allocation")
    para(doc, "In embedded and industrial contexts, dynamic heap allocation (malloc/new) induces memory fragmentation over time, causing unpredictable latency spikes. David et al. [2] formally introduced the 'Tensor Arena' concept in TensorFlow Lite Micro, where a single contiguous byte array is allocated at startup and all subsequent tensor operations use pre-determined offsets within this arena.")
    para(doc, "This project bridges the gap between Mao's C++ ORT integration patterns and David's fixed-arena strategy, adapted for the Windows IoT environment. The key insight is using Ort::IoBinding to bind caller-owned memory directly to the inference session, eliminating the data copy that Session::Run() normally performs.")

    h1(doc, "3. Hardware Acceleration and Quantization Constraints")
    para(doc, "The standard optimization pipeline for edge AI follows: model pruning → quantization (FP32 → INT8) → hardware-specific compilation (TensorRT/OpenVINO). The ONNX Runtime Performance Tuning Guide [4] outlines this pipeline. Gholami et al. [3] clarify that efficient INT8 quantization relies on specialized SIMD instructions (AVX-512 VNNI, AVX2 VPMADDUBSW).")
    para(doc, "Critical finding: The OMRON FH-L551 uses an Intel Atom E3827 (Bay Trail, 2013) with only SSE4.2 instructions — no AVX, no AVX2, no AVX-512. This permanently excludes both INT8 quantization acceleration and Intel's OpenVINO framework, which requires AVX2 as a minimum. Intel has confirmed AVX2 as the minimum from OpenVINO 2026.0.")
    para(doc, "This hardware constraint is the fundamental reason this project pivoted from 'quantization-first' strategies to structural memory optimizations (zero-copy, fused preprocessing, hoisted allocation).")

    h1(doc, "4. Edge AI on Constrained Hardware")
    para(doc, "While edge AI literature is extensive, prior work overwhelmingly targets hardware with at least AVX2 support (Intel Core/Xeon), ARM NEON (mobile SoCs), or dedicated NPUs. Bay Trail-era Atom processors represent a gap in the literature — too powerful for TinyML (TensorFlow Lite Micro) but too constrained for standard edge AI toolchains.")
    para(doc, "No prior published work documents ONNX inference on Bay Trail hardware, nor provides benchmarks for this class of processor. This project provides the first such benchmark, establishing a reference point for the industrial automation community.")

    h1(doc, "5. Adaptive Inference Policies")
    para(doc, "To operate within tight takt time budgets, research suggests adaptive computation strategies:")
    bullet(doc, "BranchyNet (Teerapittayanon et al. [7]): Adds early-exit branches to DNNs, allowing simple inputs to terminate inference early. This was considered as Policy M3 but de-scoped due to the overhead of maintaining multiple model variants on constrained hardware.")
    bullet(doc, "Control-Theoretic Scheduling (Al-Mousa [1]): Uses feedback control loops to manage real-time task scheduling. This was adapted as Policy M4 — an EWMA-based deadline guard that monitors inference latency and triggers a 'panic mode' if the takt time budget is at risk.")

    h1(doc, "6. Selected Models")
    h2(doc, "6.1 YOLOX-S (Object Detection)")
    para(doc, "YOLOX is an anchor-free, single-stage detector introduced by Ge et al. [3]. The S variant has a fixed input shape (1×3×640×640) and was selected because it tests the adapter's ability to handle standard fixed-shape CNN inference with grid-based decoding and NMS post-processing.")

    h2(doc, "6.2 PP-OCR (Text Detection + Recognition)")
    para(doc, "PaddleOCR's PP-OCR pipeline uses DBNet for text detection and CRNN for text recognition. It was selected because it tests fundamentally different challenges: dynamic input shapes (variable-width text regions), multi-model orchestration (two ONNX files coordinated), and sequential per-region inference.")

    h1(doc, "7. References")
    refs = [
        "[1] Al-Mousa, A. M. — Survey on Scheduling Techniques in Edge Cloud, IEEE Access, 2023.",
        "[2] David, R. et al. — TensorFlow Lite Micro: Embedded ML on TinyML Systems, MLSys, 2021.",
        "[3] Gholami, A. et al. — Survey of Quantization Methods for Efficient NN Inference, arXiv, 2021.",
        "[4] Microsoft — ONNX Runtime Performance Tuning Guide, 2024.",
        "[5] Lin, X. et al. — Efficient Acceleration of DL Inference on Resource-Constrained Edge Devices, IEEE Access, 2023.",
        "[6] Mao, L. — ONNX Runtime Inference in C++, Lei Mao's Blog, 2020.",
        "[7] Teerapittayanon, S. et al. — BranchyNet: Fast Inference via Early Exiting, ICPR, 2016.",
        "[8] Ge, Z. et al. — YOLOX: Exceeding YOLO Series in 2021, arXiv, 2021.",
        "[9] Li, Y. et al. — PP-OCRv3: More Attempts for the Improvement of Ultra Lightweight OCR System, arXiv, 2022.",
        "[10] Liao, M. et al. — Real-time Scene Text Detection with Differentiable Binarization, AAAI, 2020.",
    ]
    for r in refs:
        para(doc, r, italic=True)

    footer(doc, "RSE4018 Capstone Portfolio — Folder 2: Review of Context of Research")
    save(doc, "2_Literature_Review", "Literature_Review.docx")


# ═════════════════════════════════════════════════════════════════════════
# FOLDER 3: Proposed Methodology and Concept Designs
# ═════════════════════════════════════════════════════════════════════════

def folder3():
    print("Folder 3: Proposed Methodology and Concept Designs")

    # --- Doc 3a: Adapter Architecture ---
    doc = Document(); style(doc)
    title(doc, "Adapter Architecture Design", "Concept Design — Generic C++ ONNX Inference Adapter")

    h1(doc, "1. Design Philosophy")
    para(doc, "The adapter is designed as a lightweight middleware layer between the ONNX Runtime inference engine and the application-specific model logic (preprocessing, decoding). The key design principle is separation of concerns:")
    bullet(doc, "Core Engine: Handles ONNX model loading, session management, memory allocation, and inference execution. This is model-agnostic.")
    bullet(doc, "Preprocessing: Handles image format conversion (BGR→RGB, HWC→CHW) and normalization. Model-specific constants (mean/std) are parameters, not hardcoded.")
    bullet(doc, "Post-processing: Handles output tensor decoding (e.g., YOLOX grid decode, PP-OCR CTC decode). Each model family has its own decoder, but the core engine is shared.")

    h1(doc, "2. System Architecture Diagram")
    para(doc, "The adapter operates in the following data flow:")
    para(doc, """
┌─────────────────────────────────────────────────────────────────┐
│                    Application Layer (main.cpp)                 │
│  ┌──────────┐    ┌──────────────┐    ┌───────────────────────┐ │
│  │ Image     │───▸│ fillBlobCHW  │───▸│ ONNXInference Engine  │ │
│  │ Loading   │    │ (Preprocess) │    │ (inferFixed / infer)  │ │
│  │ (OpenCV)  │    │ 1-pass fused │    │                       │ │
│  └──────────┘    └──────────────┘    │  ┌─────────────────┐  │ │
│                                       │  │ Ort::IoBinding  │  │ │
│                                       │  │ (Zero-Copy)     │  │ │
│                                       │  └─────────────────┘  │ │
│                                       └───────────┬───────────┘ │
│                                                   │             │
│  ┌───────────────────────────────────────────────▾────────────┐ │
│  │                    Decoder Layer                            │ │
│  │  ┌──────────┐  ┌──────────────┐  ┌──────────────────────┐ │ │
│  │  │ YOLOX    │  │ PP-OCR Det   │  │ Generic Fallback     │ │ │
│  │  │ Decode   │  │ + Rec Decode │  │ (unknown models)     │ │ │
│  │  └──────────┘  └──────────────┘  └──────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
""", bold=False)

    h1(doc, "3. ONNXInference Class — Public API")
    table(doc, ["Method", "Purpose", "Optimization Level"],
          [["ONNXInference(path, opts)", "Load ONNX model, create session", "—"],
           ["infer(inputs)", "Legacy copy-based inference", "V0 Baseline"],
           ["inferFixed(ptrs, shapes)", "Zero-copy IoBinding inference", "V1+ Optimized"],
           ["prepareBinding()", "One-time IoBinding setup", "V1+ Optimized"],
           ["fixDynamicHW(h, w)", "Patch input H/W for dynamic models", "Shape Management"],
           ["fixExactInputShape(idx, shape)", "Set exact input shape (e.g., rec bucketing)", "Shape Management"],
           ["setGraphOptimization(level)", "Set ORT graph fusion level (0/1/2/99)", "Configuration"]])

    h1(doc, "4. Options Struct — Session Configuration")
    table(doc, ["Parameter", "Default", "Purpose"],
          [["intra_threads", "1", "Compute parallelism within a single operation"],
           ["inter_threads", "1", "Parallelism across independent operations"],
           ["graph_opt", "ORT_ENABLE_EXTENDED", "Graph fusion level"],
           ["enable_arena", "true", "Pre-allocate memory pool at startup"],
           ["enable_mem_pattern", "true", "Memory pattern optimization"]])

    h1(doc, "5. Deployment Architecture")
    para(doc, "The adapter is compiled to a single executable with MSVC (/O2 optimization). The deployment package consists of:")
    table(doc, ["File", "Size", "Purpose"],
          [["final_generic_infer.exe", "~200 KB", "The adapter executable"],
           ["onnxruntime.dll", "~28 MB", "ONNX Runtime inference engine"],
           ["opencv_world490.dll", "~92 MB", "OpenCV image processing"],
           ["yolox_s.onnx", "35.9 MB", "YOLOX-S object detection model"],
           ["det.onnx", "2.4 MB", "PP-OCR text detection model"],
           ["rec.onnx", "4.8 MB", "PP-OCR text recognition model"],
           ["ppocr_keys_v1.txt", "~230 KB", "Character dictionary for OCR"]])

    para(doc, "Deployment method: Copy the folder to the FH-L551 via Remote Desktop Protocol (RDP) over Ethernet. No installation, no registry changes, no admin privileges required.")

    footer(doc, "RSE4018 Capstone Portfolio — Folder 3: Proposed Methodology and Concept Designs (1 of 2)")
    save(doc, "3_Methodology_and_Concept_Designs", "3a_Adapter_Architecture.docx")

    # --- Doc 3b: Optimization Methodology ---
    doc = Document(); style(doc)
    title(doc, "Optimization Methodology", "The three software optimizations and experimental design")

    h1(doc, "1. The Three Core Optimizations")

    h2(doc, "1.1 Zero-Copy IoBinding")
    para(doc, "Problem: ONNX Runtime's standard Session::Run() copies all input data into internal buffers before inference and copies output data back after inference. On the Atom CPU with only 1MB L2 cache, copying a 640×640×3 image (4.9 MB as float32) exhausts the cache and causes significant memory bandwidth waste.")
    para(doc, "Solution: Use Ort::IoBinding to bind caller-owned float* pointers directly to the ONNX Runtime session. The runtime reads from and writes to the application's own buffers — zero bytes copied.")
    para(doc, "Implementation: The inferFixed() method in ONNXInference_opt.cpp creates an IoBinding object, binds the input and output tensors to pre-allocated buffers, and calls session->Run() with the binding instead of raw tensors.")

    h2(doc, "1.2 Fused Single-Pass Preprocessing (fillBlobCHW)")
    para(doc, "Problem: The original makeBlobCHW function performs three separate operations, each requiring a full scan of the image: (1) cv::cvtColor for BGR→RGB, (2) convertTo for normalization, (3) cv::split + memcpy for HWC→CHW layout conversion. Each operation allocates a temporary buffer.")
    para(doc, "Solution: A single function (fillBlobCHW) that walks each pixel once, performing color swap, normalization, and layout conversion in a single loop with direct pointer writes to the output CHW buffer.")
    para(doc, "Result: 3 image passes → 1 image pass. 2 temporary buffer allocations eliminated.")

    h2(doc, "1.3 Hoisted Buffer Allocation")
    para(doc, "Problem: In the original code, detBlob.resize(3 * H * W) is called inside the inference loop. Each call potentially requests new memory from the OS. After thousands of frames on a 24/7 industrial system, this fragments the heap and causes unpredictable latency spikes.")
    para(doc, "Solution: Call detBlob.reserve() once before the loop to pre-allocate the maximum required buffer. Inside the loop, only clear() is called (resets size counter to 0 without freeing or reallocating memory).")
    para(doc, "Result: 0 malloc calls per frame during steady-state operation.")

    h1(doc, "2. Experimental Design")
    h2(doc, "2.1 Testbed Specification")
    table(doc, ["Property", "Development PC", "Target Hardware"],
          [["CPU", "Intel Core (with AVX2)", "Intel Atom E3827 (SSE4.2 only)"],
           ["RAM", "16+ GB DDR4", "2 GB DDR3L"],
           ["OS", "Windows 10/11", "Windows 10 IoT Enterprise 2019 LTSC"],
           ["ONNX Runtime", "1.18.0", "1.18.0"],
           ["OpenCV", "4.9.0", "4.9.0"]])

    h2(doc, "2.2 Evaluation Protocol")
    bullet(doc, "Warm-up: 5 inference cycles (discarded) to stabilize CPU caches and JIT compilation.")
    bullet(doc, "Measurement: Inference on the full validation dataset for each model (COCO val2017: 5,000 images for YOLOX-S; ICDAR 2015: 500 images for PP-OCR). Latency reported as per-image mean across the dataset.")
    bullet(doc, "Timing Buckets: Preprocessing, ORT Inference, Post-processing (decode), Total E2E.")
    bullet(doc, "Metrics: Mean, Min, Max latency; Jitter (max-min range).")
    bullet(doc, "Repeatability: Each configuration run with identical CLI flags and image order.")

    h2(doc, "2.3 Configuration Matrix")
    table(doc, ["Config ID", "Graph Opt Level", "Arena", "Thread Pin", "Purpose"],
          [["Exp 1", "Level 0 (None)", "ON", "OFF", "Baseline without graph fusion"],
           ["Exp 2", "Level 2 (Extended)", "ON", "OFF", "Standard optimization"],
           ["Exp 3", "Level 99 (All)", "ON", "OFF", "Maximum graph fusion"],
           ["Exp 4", "Level 99 (All)", "ON", "ON", "Test thread affinity impact"],
           ["Exp 5", "Level 2 (Extended)", "OFF", "OFF", "Test arena allocator impact"]])

    footer(doc, "RSE4018 Capstone Portfolio — Folder 3: Proposed Methodology and Concept Designs (2 of 2)")
    save(doc, "3_Methodology_and_Concept_Designs", "3b_Optimization_Methodology.docx")


# ═════════════════════════════════════════════════════════════════════════
# FOLDER 4: Project Management and Meetings
# ═════════════════════════════════════════════════════════════════════════

def folder4():
    print("Folder 4: Project Management and Meetings")

    # --- Doc 4a: Project Timeline ---
    doc = Document(); style(doc)
    title(doc, "Project Timeline and Milestones", "RSE4018 Capstone — Trimester 2, AY2025/26")

    h1(doc, "1. Academic Schedule")
    table(doc, ["Activity", "Deadline", "Status"],
          [["Capstone Proposal Submission", "September 2025", "✅ Completed"],
           ["IWSP Attachment at OMRON", "Aug–Dec 2025", "✅ Completed"],
           ["Interim Report Submission", "5 January 2026 (Wk 1)", "✅ Completed"],
           ["V0 Baseline on FH-L551", "January 2026 (Wk 2-3)", "✅ Completed"],
           ["V1 Optimization Implementation", "Feb 2026 (Wk 4-5)", "✅ Completed"],
           ["Benchmark Experiments Suite", "Feb 2026 (Wk 6-8)", "✅ Completed"],
           ["V2 Final Production Build", "March 2026 (Wk 9)", "✅ Completed"],
           ["Oral Presentation", "16–20 March 2026 (Wk 11)", "✅ Completed"],
           ["Continuous Assessment", "22 March 2026 (Wk 11)", "✅ Completed"],
           ["Final Report Submission", "5 April 2026 (Wk 13)", "🔄 In Progress"]])

    h1(doc, "2. Technical Implementation Roadmap")
    table(doc, ["Phase", "Weeks", "Activities", "Deliverables"],
          [["Phase 1: Infrastructure", "Wk 2-3", "V0 baseline deployment to FH-L551, hardware profiling, AVX check", "Baseline timing data, hardware constraints confirmed"],
           ["Phase 2: Core Optimization", "Wk 4-5", "IoBinding implementation, fillBlobCHW, hoisted allocation", "V1 optimized_generic_infer.exe"],
           ["Phase 3: Integration", "Wk 6-8", "YOLOX-S full decode, PP-OCR pipeline, dynamic shapes, generic fallback", "V1 with full model support"],
           ["Phase 4: Experiments", "Wk 6-8", "5-configuration benchmark suite on full COCO val2017 dataset", "CSV data, experiment analysis"],
           ["Phase 5: Production", "Wk 9", "Final build, watchdog, M4 EWMA, deployment package", "V2 final_generic_infer.exe"],
           ["Phase 6: Presentation", "Wk 10-11", "Oral defense preparation, v1→v30 slide iterations", "Presentation deck v30"],
           ["Phase 7: Final Report", "Wk 11-13", "Report writing, figures, appendices", "Final report document"]])

    footer(doc, "RSE4018 Capstone Portfolio — Folder 4: Project Management (1 of 2)")
    save(doc, "4_Project_Management_and_Meetings", "4a_Project_Timeline.docx")

    # --- Doc 4b: Discussions with OMRON Engineer ---
    doc = Document(); style(doc)
    title(doc, "Key Discussions and Decisions", "Meetings and conversations that shaped the project")

    h1(doc, "1. Origin: OMRON Engineer's Question")
    para(doc, "During the IWSP attachment at OMRON, an OMRON engineer raised a specific technical question:")
    para(doc, '"OMRON\'s newer FHV7 vision controller can run AI inference natively using OMRON\'s proprietary software. Can the older FH-L551, still widely deployed on customers\' factory floors worldwide, do the same thing through independent open-standard means — without being replaced?"', italic=True)
    para(doc, "At the time, this was considered infeasible by the engineering team. This question became the core motivation for the capstone project.")

    h1(doc, "2. Key Technical Discussions")

    h2(doc, "Discussion 1: Hardware Constraints Discovery")
    para(doc, "Topic: Can we use OpenVINO to accelerate inference on the FH-L551?")
    para(doc, "Finding: The FH-L551 uses an Intel Atom E3827 (Bay Trail, 2013). Running check_avx.cpp confirmed: IsProcessorFeaturePresent(PF_AVX_INSTRUCTIONS_AVAILABLE) returned FALSE. The CPU supports only SSE4.2.")
    para(doc, "Decision: OpenVINO and INT8 quantization are permanently excluded. All optimization must be software-structural (memory management, preprocessing fusion).", bold=True)

    h2(doc, "Discussion 2: Takt Time Requirements")
    para(doc, "Topic: What is the acceptable inference speed for the FH-L551?")
    para(doc, "Finding: The initial proposal assumed 33.3ms (30 FPS) based on high-speed vision inspection. However, the FH-L551 is used for non-real-time visual inspection where parts are manually presented or conveyor speeds are low. A 10-second cycle time is acceptable.")
    para(doc, "Decision: Takt time target revised from 33.3ms to 10,000ms. This is still a meaningful constraint — both models must complete inference within 10 seconds per image.", bold=True)

    h2(doc, "Discussion 3: Deployment Constraints")
    para(doc, "Topic: How do we deploy software to the FH-L551?")
    para(doc, "Finding: The FH-L551 runs Windows 10 IoT Enterprise 2019 LTSC with a locked-down OS. No installers, no package managers, no Python runtime. Access is via RDP over Ethernet only.")
    para(doc, "Decision: The adapter must be a self-contained folder (EXE + DLLs + model files) copyable via RDP. No installation process. C++ with static/dynamic linking is the only viable language.", bold=True)

    h2(doc, "Discussion 4: Model Selection")
    para(doc, "Topic: Which models should we validate with?")
    para(doc, "Finding: The engineer suggested testing with models that customers actually need: object detection for part presence verification, and OCR for reading serial numbers/date codes on manufactured parts.")
    para(doc, "Decision: YOLOX-S (object detection, fixed-shape) and PP-OCR (text detection + recognition, dynamic-shape). Two architecturally different models prove the adapter is truly generic.", bold=True)

    footer(doc, "RSE4018 Capstone Portfolio — Folder 4: Project Management (2 of 2)")
    save(doc, "4_Project_Management_and_Meetings", "4b_Key_Discussions_and_Decisions.docx")


# ═════════════════════════════════════════════════════════════════════════
# FOLDER 5: Data Files
# ═════════════════════════════════════════════════════════════════════════

def folder5():
    print("Folder 5: Data Files")

    doc = Document(); style(doc)
    title(doc, "Data Files Catalogue", "ONNX Models, Datasets, and Benchmark Data")

    h1(doc, "1. ONNX Model Files")
    table(doc, ["Model File", "Size", "Architecture", "Task", "Input Shape", "Output Shape"],
          [["yolox_s.onnx", "35.9 MB", "YOLOX-S (anchor-free CNN)", "Object Detection", "[1, 3, 640, 640] (fixed)", "[1, 8400, 85] (3D)"],
           ["det.onnx", "2.4 MB", "DBNet (Differentiable Binarization)", "Text Detection", "[1, 3, H, W] (dynamic)", "[1, 1, H, W] (4D heatmap)"],
           ["rec.onnx", "4.8 MB", "CRNN + CTC", "Text Recognition", "[1, 3, 48, W] (dynamic width)", "[1, T, C] (3D logits)"]])

    h2(doc, "1.1 Model Sources")
    bullet(doc, "YOLOX-S: Exported from the Megvii-BaseDetection/YOLOX repository. Pre-trained on COCO (80 object classes, 200K+ labeled images).")
    bullet(doc, "PP-OCR det.onnx: Exported from PaddleOCR. DBNet architecture for text region detection.")
    bullet(doc, "PP-OCR rec.onnx: Exported from PaddleOCR. CRNN architecture for text recognition.")
    bullet(doc, "ppocr_keys_v1.txt: Character dictionary (6,623 entries) mapping CTC output indices to characters.")

    h2(doc, "1.2 Why Pre-Trained Models?")
    para(doc, "Model training is explicitly out of scope for this project. The adapter's purpose is to execute models trained elsewhere — pre-trained models are the appropriate choice for validating a generic inference engine. The focus is on inference performance, not training accuracy.")

    h1(doc, "2. Validation Datasets")
    table(doc, ["Dataset", "Source", "Size", "Used For"],
          [["COCO val2017", "cocodataset.org", "5,000 images, 80 object categories", "YOLOX-S object detection validation and benchmarking"],
           ["ICDAR 2015 Test Set", "ICDAR Robust Reading Competition", "500 images with scene text", "PP-OCR text detection and recognition validation"],
           ["PaddleOCR Sample Set", "PaddleOCR repository", "Supplementary samples", "PP-OCR pipeline development and debugging"]])

    h1(doc, "3. Benchmark Data Files (CSV)")
    para(doc, "All benchmark results are logged via the adapter's built-in CSV logger. Each row records one inference run with timing breakdown:")
    table(doc, ["CSV Field", "Description"],
          [["ts_us", "Timestamp in microseconds"],
           ["image", "Image filename"],
           ["run_idx", "Run index (0-based)"],
           ["warm", "Whether this is a warmup run (1) or measured (0)"],
           ["threads", "Number of ORT intra-op threads"],
           ["det_pre_ms", "Detection preprocessing time (ms)"],
           ["det_run_ms", "Detection ORT inference time (ms)"],
           ["det_decode_ms", "Detection post-processing/decode time (ms)"],
           ["rec_total_ms", "Total recognition time for all text regions (ms)"],
           ["num_boxes", "Number of detected objects/text regions"],
           ["total_ms", "Total end-to-end time (ms)"],
           ["text_concat", "Concatenated recognized text (OCR only)"],
           ["cer", "Character Error Rate (if ground truth provided)"],
           ["wer", "Word Error Rate (if ground truth provided)"]])

    h2(doc, "3.1 Experiment CSV Files")
    table(doc, ["CSV File", "Configuration", "Samples"],
          [["exp_noOpt.csv", "Graph Opt Level 0 (None)", "5,000 images (COCO val2017)"],
           ["exp_extended.csv", "Graph Opt Level 2 (Extended)", "5,000 images"],
           ["exp_optALL.csv", "Graph Opt Level 99 (All Fused)", "5,000 images"],
           ["exp_optALL_pin.csv", "Level 99 + Thread Pinning", "5,000 images"],
           ["exp_noArena.csv", "Level 2 + No Arena Allocator", "5,000 images"],
           ["bench_results.csv", "Production configuration runs", "Full dataset per model"]])

    h1(doc, "4. Supporting Files")
    table(doc, ["File", "Purpose"],
          [["check_avx.cpp", "Standalone program to verify AVX instruction support on target hardware"],
           ["images.txt", "List of image paths for batch benchmark mode"],
           ["ppocr_keys_v1.txt", "Character dictionary for PP-OCR text recognition (6,623 entries)"],
           ["setup_deps.ps1", "PowerShell script to download and unpack ONNX Runtime and OpenCV dependencies"]])

    footer(doc, "RSE4018 Capstone Portfolio — Folder 5: Data Files")
    save(doc, "5_Data_Files", "Data_Files_Catalogue_v2.docx")


# ═════════════════════════════════════════════════════════════════════════
# FOLDER 6: Other Assessment Components
# ═════════════════════════════════════════════════════════════════════════

def folder6():
    print("Folder 6: Other Assessment Components")

    doc = Document(); style(doc)
    title(doc, "Other Assessment Components", "Supplementary materials for capstone assessment")

    h1(doc, "1. Presentation Materials")
    para(doc, "The oral presentation was developed through 30+ iterations to meet academic and engineering standards:")
    table(doc, ["File", "Description"],
          [["RSE4018CapstoneProjectOralAssessment_2201218_v30.pptx", "Final presentation deck (latest)"],
           ["capstone_presentation_v1 through v23", "Development iterations showing the progression of the presentation narrative"],
           ["RSE4018CapstoneProjectOralAssessment_2201218_v24 through v30", "Post-feedback refinement iterations"]])

    h2(doc, "1.1 Presentation Structure")
    bullet(doc, "Part I — Implementation: Generic C++ middleware with zero-copy IoBinding and graph-geometry abstraction.")
    bullet(doc, "Part II — Optimization: Hardware scaling benchmarks (Pareto studies) and systematic configuration experiments.")
    bullet(doc, "Evidence: Live benchmark data, visualization screenshots, experiment comparison charts.")

    h1(doc, "2. Build Toolchain")
    table(doc, ["Tool", "Version", "Purpose"],
          [["MSVC (cl.exe)", "Visual Studio Build Tools 2022", "C++ compilation with /O2 optimization"],
           ["ONNX Runtime", "1.18.0", "AI inference engine (CPU execution provider)"],
           ["OpenCV", "4.9.0", "Image loading, preprocessing, drawing"],
           ["Python", "3.11", "Benchmark analysis scripts, plot generation, presentation generation"]])

    h1(doc, "3. Source Code Files")
    table(doc, ["Generation", "Files", "Purpose"],
          [["V0 (Baseline)", "main.cpp, ONNXInference.h, ONNXInference.cpp", "Original copy-based implementation"],
           ["V1 (Optimized)", "main_opt.cpp, ONNXInference_opt.h, ONNXInference_opt.cpp", "Three core optimizations + production features"],
           ["V2 (Final)", "main_opt_yoloxopt.cpp, ONNXInference_opt_yoloxopt.h/cpp", "Production-ready build with all optimizations"]])

    h1(doc, "4. Build Scripts")
    table(doc, ["Script", "Produces", "Source Files"],
          [["build_opt.bat", "optimized_generic_infer.exe", "main_opt.cpp + ONNXInference_opt.cpp"],
           ["build_final_generic_infer.bat", "final_generic_infer.exe", "main_opt_yoloxopt.cpp + ONNXInference_opt_yoloxopt.cpp"]])

    h1(doc, "5. Analysis and Visualization Scripts")
    table(doc, ["Script", "Purpose"],
          [["generate_capstone_plots.py", "Generates benchmark comparison charts from CSV data"],
           ["plot_experiments.py", "Generates optimization experiment comparison plots"],
           ["plot_gaps.py", "Visualizes gap analysis between V0 and V1"],
           ["gen_images_txt.py", "Generates the images.txt file listing test images for batch mode"],
           ["generate_build_docs.py", "Generates the Build Progress Documents (Folder in portfolio)"]])

    h1(doc, "6. Build Progress Documents")
    para(doc, "A separate folder (Build_Progress_Documents/) contains 10 Word documents, one for each build iteration during development. These document the full engineering journey from baseline compilation through failed approaches (OpenVINO, INT8, thread pinning) to the final production build, with annotated explanations of each change.")

    footer(doc, "RSE4018 Capstone Portfolio — Folder 6: Other Assessment Components")
    save(doc, "6_Other_Assessment_Components", "Other_Assessment_Components_v2.docx")


# ═════════════════════════════════════════════════════════════════════════
# FOLDER 7: Risk Assessments
# ═════════════════════════════════════════════════════════════════════════

def folder7():
    print("Folder 7: Risk Assessments")

    doc = Document(); style(doc)
    title(doc, "Risk Assessment", "Technical, Project, and Deployment Risks")

    h1(doc, "1. Technical Risks")
    table(doc, ["Risk", "Likelihood", "Impact", "Mitigation", "Outcome"],
          [["No AVX/AVX2 on FH-L551 — standard optimization techniques (INT8 quantization, OpenVINO) may not work",
            "High", "High",
            "Early hardware profiling (check_avx.cpp). Pivot to structural memory optimizations if hardware acceleration is unavailable.",
            "MATERIALIZED. AVX confirmed absent. INT8 was 2.9% slower. OpenVINO crashed at runtime. Successfully pivoted to zero-copy, fused preprocessing, and hoisted allocation."],
           ["ONNX Runtime operator compatibility — some ONNX operators may not be supported on the CPU execution provider",
            "Medium", "High",
            "Validate model graphs on FH-L551 early. Pin ONNX opset version. Replace unsupported ops during export. Enable ORT profiling to detect fallback kernels.",
            "DID NOT MATERIALIZE. All operators in YOLOX-S, det.onnx, and rec.onnx are supported by the CPU EP."],
           ["Dynamic tensor shapes — models with variable input/output dimensions may crash the zero-copy binding",
            "High", "High",
            "Implement dynamic shape inference from model metadata. Add generic fallback decoder for unknown output shapes.",
            "MATERIALIZED (Build 6). Hardcoded 4D output shape crashed when YOLOX (3D) was loaded. Fixed by dynamic shape discovery from ONNX graph metadata."],
           ["Thermal throttling — sustained inference may cause CPU temperature throttling, leading to inconsistent benchmarks",
            "Medium", "Medium",
            "Active cooling during benchmarks. Monitor CPU frequency. Run experiments with warm-up phase to reach thermal steady state.",
            "MITIGATED. 5-cycle warm-up phase used before all measurements. Consistent results across full dataset benchmarks."],
           ["Memory fragmentation over 24/7 operation — heap allocation per frame degrades performance over thousands of frames",
            "High", "High",
            "Hoisted buffer allocation (reserve once, clear per frame). Arena allocator for ORT internal memory. Watchdog thread to detect stalls.",
            "ADDRESSED PROACTIVELY. Hoisted allocation eliminates per-frame malloc. 0 allocations per frame in steady state."]])

    h1(doc, "2. Project Risks")
    table(doc, ["Risk", "Likelihood", "Impact", "Mitigation", "Outcome"],
          [["Scope creep — optimization policies M1-M4 may expand beyond capstone timeline",
            "High", "Medium",
            "Define clear feasibility gates for each policy. De-scope policies that do not demonstrate measurable improvement.",
            "MATERIALIZED. M1 (logistic regression) and M3 (cascade inference) were de-scoped because hardware constraints made multiple model variants impractical. M4 (EWMA supervisor) was implemented."],
           ["FH-L551 availability — limited access to target hardware during development",
            "Medium", "High",
            "Develop and test on development PC. Use hardware slowdown factor (12.8×) for projected estimates. Validate key results on real hardware.",
            "PARTIALLY MATERIALIZED. Development done on PC with projections. Baseline (V0) validated on real FH-L551. Post-optimization validation recommended as future work."],
           ["Presentation iteration volume — oral defense requires extensive slide refinement",
            "High", "Low",
            "Iterative development with version control (v1 through v30).",
            "MITIGATED. 30+ iterations produced a comprehensive defense deck."]])

    h1(doc, "3. Deployment Risks")
    table(doc, ["Risk", "Likelihood", "Impact", "Mitigation", "Outcome"],
          [["Locked OS prevents software installation — Windows IoT Enterprise may block DLL loading or execution",
            "Medium", "Critical",
            "Test deployment via RDP copy early. Ensure all DLLs are in the same folder as the executable (no system-wide installation). Use MSVC static linking where possible.",
            "DID NOT MATERIALIZE. Xcopy deployment (copy folder via RDP) works correctly. All DLLs loaded from the local directory."],
           ["DLL version conflicts — ONNX Runtime or OpenCV DLLs may conflict with pre-installed system libraries",
            "Low", "High",
            "Bundle exact specific DLL versions with the executable. Do not rely on system-installed libraries.",
            "DID NOT MATERIALIZE. Self-contained deployment prevents conflicts."],
           ["Network connectivity — FH-L551 may not have reliable network for deployment",
            "Low", "Medium",
            "Deployment via direct Ethernet RDP connection to the controller. No internet required.",
            "DID NOT MATERIALIZE. Direct Ethernet RDP connection is standard practice for OMRON controllers."]])

    h1(doc, "4. Risk Assessment from Interim Report")
    para(doc, "The following risks were specifically identified at the interim stage for the implementation phase:")
    table(doc, ["Risk", "Impact", "Mitigation Strategy"],
          [["Operator Compatibility", "Deployment failure or hidden slow fallbacks", "Validate model graph on FH-L551 early; pin opset; replace unsupported ops during export; enable ORT profiling to detect fallback kernels."],
           ["OS Jitter", "Thread starvation", "ORT SEQUENTIAL + threads=1; pin CPU affinity; increase priority only to 'Above Normal' (avoid TIME_CRITICAL)."],
           ["Thermal Throttling", "Inconsistent benchmarks", "Active cooling during benchmarks."]])

    para(doc, "Note: The 'pin CPU affinity' mitigation for OS jitter was experimentally tested (Build 4 in Build Progress Documents) and REJECTED — it caused 7.8× worse jitter on the dual-core Atom. The final solution uses single-threaded ORT SEQUENTIAL execution without affinity pinning.", bold=True)

    footer(doc, "RSE4018 Capstone Portfolio — Folder 7: Risk Assessments")
    save(doc, "7_Risk_Assessments", "Risk_Assessment_v2.docx")


# ═════════════════════════════════════════════════════════════════════════
# MAIN
# ═════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("Generating Capstone Portfolio Folders")
    print("=" * 60)
    folder1()
    folder2()
    folder3()
    folder4()
    folder5()
    folder6()
    folder7()
    print("=" * 60)
    print(f"All folders saved to: {BASE}")
    print("=" * 60)
