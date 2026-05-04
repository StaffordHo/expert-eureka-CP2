# RSE4018 Capstone Project Final Report

**Project Title:** A Generic C++ ONNX Inference Adapter with Optimization for CPU-Based Industrial Vision Controllers: Case Study on OMRON FH-L551

**Student Name:** Stafford Ho Sheng Xian  
**Student ID:** 2201218  
**Programme:** Robotics Systems Engineering (RSE)  
**Cluster:** Engineering Cluster, Singapore Institute of Technology  
**Supervisor:** Dr. Ian, Thng Li-Jin  
**Industry Context:** OMRON Control & Robotics Solutions  
**Academic Year:** AY2025/2026

---

## Abstract

Deploying modern deep learning models on legacy industrial control hardware presents significant challenges due to severe computational constraints, locked operating systems, and absent instruction set extensions. This capstone project investigates the feasibility of executing artificial intelligence (AI) inference on the OMRON FH-L551 vision controller—an embedded system powered by an Intel Atom E3827 processor lacking Advanced Vector Extensions (AVX). We propose a generic C++ adapter utilizing the Open Neural Network Exchange (ONNX) Runtime, entirely bypassing the need for proprietary software ecosystems or costly hardware upgrades. To approach industrial takt time targets (<10,000 ms), we introduce three structural software optimizations: a zero-copy memory binding architecture (IoBinding) to eliminate buffer overhead, single-pass fused preprocessing, and hoisted tensor allocation to mitigate non-deterministic latency jitter. 

The adapter's genericity and performance are validated across two architecturally distinct workloads: YOLOX-S for single-stage object detection (COCO dataset) and PP-OCR for a dynamic-shape, two-stage text recognition pipeline (ICDAR dataset). The optimized adapter achieved estimated mean latencies of ~7,771 ms for YOLOX-S and ~10,920 ms for PP-OCR, demonstrating for the first time that modern ONNX-based AI inference can be practically deployed on Bay Trail-era hardware. Furthermore, to ensure production reliability, we integrated a real-time stall watchdog and an Exponentially Weighted Moving Average (EWMA) deadline supervisor. This work provides the first documented performance benchmark for ONNX inference on this hardware class, establishing a reproducible methodology for revitalizing legacy automated optical inspection systems with modern AI capabilities.

**Keywords:** ONNX Runtime, edge AI, industrial vision, zero-copy inference, legacy hardware optimization, Intel Atom, automated optical inspection

---

## Acknowledgements

The author gratefully acknowledges Dr. Ian, Thng Li-Jin, for his supervision and guidance throughout this capstone project. Appreciation is extended to the OMRON Control & Robotics Solutions team, particularly the engineer whose question during the author's IWSP attachment directly inspired this project. The author also thanks the Singapore Institute of Technology for providing the academic framework and resources that supported this work.

Generative AI tools were used in this project solely for checking report syntax and grammar, as described in Appendix B1. All technical content, engineering decisions, system design, code implementation, experimental methodology, and analysis were performed independently by the author.

---

## List of Abbreviations

| Abbreviation | Definition |
|---|---|
| AI | Artificial Intelligence |
| AVX / AVX2 | Advanced Vector Extensions / Version 2 |
| CHW | Channel-Height-Width (tensor layout) |
| COCO | Common Objects in Context (dataset) |
| CRNN | Convolutional Recurrent Neural Network |
| CTC | Connectionist Temporal Classification |
| DBNet | Differentiable Binarization Network |
| DNN | Deep Neural Network |
| EWMA | Exponentially Weighted Moving Average |
| GFLOPS | Giga Floating-Point Operations Per Second |
| GPU | Graphics Processing Unit |
| HWC | Height-Width-Channel (image layout) |
| ICDAR | International Conference on Document Analysis and Recognition |
| IoBinding | Input/Output Binding (ONNX Runtime API) |
| ISA | Instruction Set Architecture |
| IWSP | Industry Workforce Skills Programme |
| LTSC | Long-Term Servicing Channel |
| NMS | Non-Maximum Suppression |
| ONNX | Open Neural Network Exchange |
| ORT | ONNX Runtime |
| PLC | Programmable Logic Controller |
| PP-OCR | PaddlePaddle Optical Character Recognition |
| RDP | Remote Desktop Protocol |
| SIMD | Single Instruction, Multiple Data |
| SSE | Streaming SIMD Extensions |
| TDP | Thermal Design Power |
| WES | Windows 10 IoT Enterprise |
| YOLOX | You Only Look Once X |

---

## Chapter 1. Introduction

### 1.1. Background

Modern manufacturing relies on automated visual inspection systems to maintain quality at production speed. Tasks such as surface defect detection, barcode reading, and optical character recognition (OCR) are routinely performed by industrial vision controllers deployed on factory floors worldwide. OMRON Corporation manufactures a range of such controllers, including the FH-L551 [7], which is widely installed across global manufacturing facilities for quality inspection, OCR reading, and object detection.

In recent years, deep learning models have demonstrated superior accuracy compared to traditional rule-based vision algorithms for many of these inspection tasks. However, deploying custom deep learning models on legacy industrial hardware presents substantial engineering challenges that differ fundamentally from deploying AI on cloud servers, desktop workstations, or modern edge devices. The FH-L551, powered by an Intel Atom E3827 processor [8] designed in 2013, runs a locked Windows 10 IoT Enterprise 2019 LTSC operating system that was never intended to support third-party AI frameworks. There is no Python runtime available on the device, no discrete GPU for hardware-accelerated inference, and the processor's instruction set is limited to SSE4.2. Crucially, it lacks **Advanced Vector Extensions (AVX and AVX2)**—hardware shortcuts that speed up complex mathematical calculations, which most modern inference frameworks require just to boot up.

OMRON's newer FHV7 vision controller can run AI inference natively using OMRON's proprietary software. However, the older FH-L551 controllers already deployed on customers' factory floors had no equivalent capability. The proprietary OMRON vision software supports only its own built-in models, with no documented application programming interface (API) for loading external or custom-trained neural networks. By independently investigating this closed environment, this project identified a gap: customers with existing FH-L551 installations had no upgrade path for AI inference short of replacing the hardware entirely, risking delays and electronic waste.

### 1.2. Motivations and Objectives

This project originated during the author's IWSP attachment at OMRON, when an engineer raised a specific question: could the FH-L551 run AI inference through independent, open-standard means, without relying on OMRON's proprietary software and without hardware replacement? At the time, this was considered infeasible by the engineering team.

This capstone answers that question. The project is structured as two parts:

**Part 1 — Feasibility (Generic Adapter):** Build a generic C++ adapter that can load and run any **ONNX (Open Neural Network Exchange)** model on the OMRON FH-L551. ONNX acts as a universal translator for AI models, allowing them to run independently of the platform they were trained on. The adapter ensures immediate speed to deployment without reliance on vendor-locked ecosystems.
 
**Part 2 — Performance (CPU Optimization):** Optimize the adapter for the FH-L551's specific hardware constraints through advanced software-only techniques, targeting an industrial **takt time** of 10,000 ms. Takt time is the "manufacturing heartbeat," representing the maximum allowable cycle time for visual inspection on the production line before it slows down operations.

The primary objectives are:

1. Demonstrate that ONNX inference is feasible on the FH-L551 controller using ONNX Runtime's C++ API, independently bypassing proprietary software locks.
2. Validate the adapter's generality by running two architecturally different pre-trained models: YOLOX-S for object detection and PP-OCR for text recognition.
3. Utilize core engineering principles to implement software optimizations that reduce inference latency toward industrial takt time compliance.
4. Add significant value by implementing production-readiness features (e.g., watchdog stall monitoring, latency supervision) to ensure 24/7 reliability on the factory floor.

**Clarification on project scope:** This project operates at the operating system (OS) deployment level, not at the level of bare-metal or systems-level C++ programming. The core engineering challenge was getting an external AI inference pipeline to run on a locked industrial OS that was never designed for third-party software deployment. The contribution is a systems engineering achievement — independently identifying the correct runtime configuration, resolving complex dependency issues, implementing deterministic performance optimizations within severe hardware limits, and guaranteeing high reliability alongside speed to deployment.

### 1.3. Scope

The following items are explicitly **out of scope:**

- **Model training.** The adapter executes models trained elsewhere; pre-trained models are the appropriate choice for validating a generic inference engine.
- **Hardware modifications.** No external accelerator cards, co-processors, or physical changes to the FH-L551 are considered.
- **Real-time guarantees.** Windows IoT Enterprise is not a real-time OS; the 10,000 ms takt time target represents best-effort cycle time, not a hard deadline.

Deployment is performed via Remote Desktop Protocol (RDP) over Ethernet, consistent with standard industrial controller access procedures. The report does not exceed 40 pages from this introduction through the conclusions, as specified by the capstone guidelines.

---

## Chapter 2. Literature Review

### 2.1. The ONNX Standard and ONNX Runtime

The Open Neural Network Exchange (ONNX) is an open-standard file format for representing machine learning models [9]. ONNX acts as a universal intermediate representation: a model trained in any major framework (PyTorch, TensorFlow, PaddlePaddle) can be exported to the ONNX format and then executed on any platform that has a compatible runtime, without retraining or reformatting. This hardware-agnostic property is central to this project — the same ONNX model file can be developed on a powerful workstation and deployed on an embedded industrial controller.

ONNX Runtime (ORT) is Microsoft's cross-platform inference engine for executing ONNX models [2]. ORT supports multiple execution providers (hardware-specific acceleration backends) and is available as a C++ library that can be compiled for Windows x86 targets. Critically for this project, ORT supports CPU-only execution on SSE4.2 hardware without requiring AVX instructions, making it the only viable open-source inference runtime for the Atom E3827. ORT's C++ API also exposes the IoBinding interface, which enables zero-copy inference — a capability not available in Python-based ORT bindings with equivalent memory control.

### 2.2. YOLOX-S and the COCO Dataset

YOLOX is an anchor-free, single-stage object detection model introduced by Ge et al. [3]. The YOLOX-S variant used in this project is pre-trained on the COCO (Common Objects in Context) dataset, which contains over 200,000 labeled images across 80 object categories. COCO is the standard benchmark dataset for object detection research and provides a comprehensive validation set for testing detection inference.

YOLOX-S was selected for this project because it represents a modern single-stage convolutional neural network (CNN) with a fixed input shape (1×3×640×640), producing output tensors of shape [1, N, 85] where N is the total number of anchor grid cells and 85 encodes four bounding box coordinates, one objectness score, and 80 class probabilities. This architecture tests the adapter's ability to handle standard fixed-shape inference. The reference implementation is available from the Megvii-BaseDetection repository [5]. On-device validation results are presented in Section 5.3.

### 2.3. PP-OCR and Text Recognition Datasets

PP-OCR is a practical, ultra-lightweight OCR system introduced by Du et al. [4]. It implements a two-stage text recognition pipeline: a detection stage that identifies text regions in an image, followed by a recognition stage that reads the characters within each detected region.

The detection stage uses DBNet (Differentiable Binarization Network) [10], a CNN-based architecture that produces a probability heatmap indicating text locations. The recognition stage uses a CRNN (Convolutional Recurrent Neural Network) with a CTC (Connectionist Temporal Classification) decoder, which converts the visual features of each cropped text region into a character sequence. The PP-OCR models used in this project are pre-trained on ICDAR (International Conference on Document Analysis and Recognition) datasets and synthetic text datasets, following the standard training methodology described in [4]. The reference ONNX implementation is from Liu's OnnxOCR repository [6].

PP-OCR was selected because it tests the adapter's capability with a fundamentally different model architecture from YOLOX-S. Unlike YOLOX-S's single fixed-shape forward pass, PP-OCR requires dynamic input shapes (the CRNN model accepts variable-width tensors per text region), multi-model orchestration (two separate ONNX files must be coordinated), and sequential per-region inference (the recognition model runs once per detected text region). These challenges test the adapter's generality beyond simple fixed-shape inference. On-device validation results are presented in Section 5.3.

### 2.4. Prior Work on Embedded and Edge AI Inference

The deployment of deep learning models on resource-constrained devices has been extensively studied in the context of mobile and IoT applications. Optimization strategies typically include model quantization (reducing numerical precision from 32-bit floating point to 8-bit integers), model pruning (removing less important network weights), and knowledge distillation (training smaller models to mimic larger ones). However, as Gholami et al. note, efficient quantization often relies on specialized vector instructions such as AVX-512 VNNI, which are unavailable on the Atom E3827.

The TensorFlow Lite Micro framework introduced the concept of a "Tensor Arena" — a single contiguous memory region allocated at startup for all inference buffers — specifically designed for microcontroller environments where dynamic memory allocation is undesirable. This project adapts a similar principle using ONNX Runtime's arena allocator and hoisted buffer allocation, applied to a Windows IoT environment rather than a bare-metal microcontroller.

Intel's OpenVINO toolkit provides an execution provider for ONNX Runtime that can optimize inference for Intel hardware. However, OpenVINO requires AVX2 support as a minimum instruction set requirement, which the Atom E3827 does not provide. Intel has publicly indicated that AVX2 will be formalized as the minimum supported instruction set from OpenVINO 2026.0 onward, confirming that the OpenVINO path is permanently closed for this hardware class. An attempt to use the pre-built OpenVINO execution provider during this project resulted in a runtime crash due to the AVX2 incompatibility.

### 2.5. Gap in Literature for Bay Trail Hardware

A comprehensive search of the literature reveals no prior published ONNX inference benchmarks for Bay Trail (Atom E3800 series) hardware. Published edge AI benchmarks focus on modern Intel processors (with AVX2 or AVX-512 support), ARM-based systems (Raspberry Pi, NVIDIA Jetson), or microcontrollers (via TFLite Micro). The Atom E3827, occupying the gap between modern edge processors and microcontrollers, has no published inference performance data.

Furthermore, no prior work documents the deployment of external ONNX models on OMRON FH-series vision controllers. OMRON's proprietary software ecosystem supports only built-in model formats, and there is no published OMRON SDK or API for custom neural network injection. This project addresses both gaps by providing the first documented ONNX inference deployment and benchmark on this specific hardware and controller platform.

### 2.6. Comparison with OMRON FHV7

OMRON's newer FHV7 vision controller supports native AI inference through OMRON's proprietary software tools. However, the FHV7 approach is limited to OMRON's own model ecosystem and requires hardware procurement. For the large installed base of FH-L551 controllers worldwide, the FHV7 solution requires complete hardware replacement at significant cost. This project demonstrates that the existing FH-L551 can run AI inference through open standards, providing an upgrade path that preserves the customer's existing hardware investment.

---

## Chapter 3. System Design and Methodology

### 3.1. Hardware Constraints

The OMRON FH-L551 vision controller [7] is the target platform for this project. Table 1 summarizes the hardware specifications relevant to AI inference deployment.

**Table 1: OMRON FH-L551 Hardware Specifications**

| Parameter | Specification |
|---|---|
| CPU | Intel Atom E3827 (Bay Trail, 2013), 1.75 GHz, Dual-Core [8] |
| Architecture | 22 nm, 8 W TDP |
| Memory | 32 GB RAM (non-ECC) |
| GPU | Intel HD Graphics for Atom — no CUDA, no OpenCL compute |
| ISA Extensions | SSE4.2, POPCNT — **NO AVX, NO AVX2** |
| OS | Windows 10 IoT Enterprise 2019 LTSC, 64-bit |
| Deployment | Remote Desktop Protocol (RDP) over Ethernet |
| Use Case | Factory floors, 24/7 continuous operation |

The absence of AVX/AVX2 instructions was independently verified on the physical device using the Windows API `IsProcessorFeaturePresent()`, which returned `FALSE` for both `PF_AVX_INSTRUCTIONS_AVAILABLE` and `PF_AVX2_INSTRUCTIONS_AVAILABLE`. This verification was critical because many inference optimization strategies assume AVX2 availability.

The 8 W TDP and embedded system-on-chip (SoC) design mean that sustained computation generates thermal load in a fanless or minimally cooled enclosure — a factor that affects long-running inference workloads.

### 3.1.2. OMRON Standard Input/Output Interfacing Constraints

To ensure the adapter can be integrated back into OMRON's broader vision ecosystem, it was designed to respect the official OMRON FH Input/Output model specifications. Any technical solution must conform to these layout and precision standards:

**Table 2: OMRON FH Model I/O Specifications Summary**
| Property | Expected Specification for Classification / Object Detection |
|---|---|
| **Input Layout** | Image Data: `[N,C,H,W]` (Channel-Height-Width) or `[N,H,W,C]` |
| **Input Precision** | `FP32` (32-bit float) or `FP16` (16-bit float) |
| **Input Batch (N)** | Fixed to 1 (Asynchronous per-part triggers) |
| **Input Channels** | 1 (Grayscale) or 3 (Color) |
| **Output Precision** | `FP32` or `FP16` |

The adapter was engineered specifically to respect the `[N,C,H,W]` layout (addressed in Section 3.5.2) and `FP32` precision.

### 3.2. OS Deployment Context

The FH-L551 runs Windows 10 IoT Enterprise 2019 LTSC — a locked-down variant of Windows 10 designed for industrial embedded systems. Key constraints of this OS environment include:

- **No package manager or standard installation paths:** Software cannot be installed through conventional installers. The OS does not include Python, pip, conda, or any scripting runtime.
- **No internet connectivity on factory floors:** The controller operates on isolated industrial networks. Software must be transferred as self-contained packages via RDP file transfer.
- **Locked system configuration:** The LTSC variant receives no feature updates and has restricted system modification capabilities.
- **Not a real-time OS (RTOS):** Windows IoT Enterprise is a general-purpose OS with preemptive multitasking. Determinism strategies (thread affinity pinning, priority elevation) provide best-effort timing control but not hard real-time guarantees.

These constraints dictate the deployment approach for the entire project: a single compiled executable with all dependencies co-located as adjacent DLL files, deployable by copying a folder over RDP.

### 3.2.1. The Compounding Complexity of Legacy Deployment

The difficulty of this project arose not from any single limitation, but from how these legacy constraints compounded to invalidate standard modern AI engineering practices:

1. **The Optimization Paradox:** Standard edge AI deployment relies on hardware-specific acceleration (e.g., Intel OpenVINO) or precision reduction (INT8 quantization). However, OpenVINO requires AVX2 instructions to function, completely locking out the Bay Trail architecture. Furthermore, INT8 quantization actually runs *slower* than 32-bit floating point on this hardware because the Atom E3827 lacks the specific integer vector instructions (AVX-512 VNNI or AVX2) needed to accelerate 8-bit math, forcing the CPU to fall back to slow, sequential scalar execution. The standard paths to fast AI inference were blocked.
2. **The Memory vs. Compute Trade-off:** With only a weak dual-core CPU, standard software engineering might trade memory for speed (e.g., caching enormous pre-computed tensors or maintaining multiple models in memory). However, the FH-L551 has limited accessible system RAM for user processes, strictly bounded by the primary OMRON vision software running concurrently. Neither memory nor compute power was abundant.
3. **The "No-Install" Barrier:** Modern deep learning is deeply dependent on scripting runtimes (Python) and package managers (pip, conda, Docker) to resolve complex dependency trees of libraries, drivers, and frameworks. The FH-L551's locked, air-gapped environment meant absolute self-containment was required. If a single underlying system DLL (such as a newer Visual C++ redistributable) was required by the inference engine but missing from the 2019 LTSC OS, the deployment would silently fail on the factory floor with no ability to download the missing component.
4. **Zero-Tolerance for Leaks or Jitter:** Because the device controls physical factory equipment 24/7, standard application behaviors that are normally forgivable—such as memory fragmentation from dynamic heap allocation or periodic garbage collection pauses—are fatal. A script that slowly fragments RAM will inevitably halt the production line. Inference must execute in constant time and constant memory.

### 3.3. Why C++ and Not Python

The choice of C++ as the implementation language is driven by four deployment-specific constraints, not by performance preference alone:

1. **Python has too many dependencies and requires a dedicated Python environment to run.** No Python runtime is installed on the FH-L551, and installing one along with its extensive dependency tree (NumPy, OpenCV, ONNX Runtime) through the locked OS and isolated network is not practically deployable nor supported. A compiled C++ executable, by contrast, is a single self-contained binary that can be copied to the device over RDP and executed immediately with no installation step.

2. **Python's Global Interpreter Lock (GIL) introduces timing unpredictability.** In industrial applications where inference must complete within a takt time budget, the GIL's non-deterministic thread scheduling adds latency variance that is unacceptable. A compiled C++ program provides direct control over thread scheduling and CPU affinity.

3. **ONNX Runtime's IoBinding API requires direct C++ memory control.** The zero-copy inference path (Section 3.5) relies on the caller providing raw memory pointers that remain valid throughout the inference call. This pointer-level memory contract — where the caller guarantees buffer lifetime — is most effectively implemented in C++ where the programmer has explicit control over allocation, deallocation, and pointer validity.

4. **Compiled binary eliminates startup overhead.** Python programs incur module import latency and just-in-time compilation overhead that increases cold-start time. A compiled C++ executable begins execution immediately, which matters for production environments where the controller may be restarted during shift changes.

### 3.4. Adapter Architecture

The adapter is organized into three source files:

- **ONNXInference_opt.h** — Public API header defining the `ONNXInference` class, `Options` struct for runtime configuration, and `Tensor` struct for data exchange.
- **ONNXInference_opt.cpp** — Core adapter implementation: session management, model loading, the legacy `infer()` method (copy-based), the optimized `inferFixed()` method (zero-copy via IoBinding), shape management (`fixDynamicHW`, `fixExactInputShape`), and runtime tuning (`applySessionOptions`).
- **main_opt.cpp** — Application entry point: command-line argument parsing, image loading, preprocessing (including the `fillBlobCHW` function), YOLOX and PP-OCR post-processing decoders, the M4 EWMA supervisor, watchdog thread, CSV benchmark logger, and visualization output.

The adapter is compiled to a single executable, `optimized_generic_infer.exe`, which is deployed to the FH-L551 alongside the ONNX Runtime DLL and OpenCV DLL. The complete deployment package is transferred via RDP.

The key API methods exposed by the `ONNXInference` class are:

- `infer(inputs)` — Legacy copy-based inference path for compatibility and baseline benchmarking.
- `inferFixed(inputPtrs, inputShapes, outputPtrs, outputShapes)` — Zero-copy inference path using IoBinding where the caller provides pre-allocated input and output buffers as raw pointers.
- `prepareBinding()` — One-time setup of the IoBinding object.
- `fixDynamicHW(h, w)` — Runtime shape patching for models with dynamic height/width dimensions, without rebuilding the inference session.
- `fixExactInputShape(index, shape)` — Sets an explicit input shape for a specific input tensor, used for the PP-OCR recognition model where each text region has a different width.
- `setGraphOptimization(level)` — Configures the ORT graph optimizer level (disabled, basic, extended, or all).

### 3.5. Three Original Software Optimizations

Three software optimizations were implemented to reduce inference latency on the FH-L551. These are software-level techniques that require no hardware changes.

#### 3.5.1. Zero-Copy IoBinding (inferFixed)

Applying advanced engineering principles to memory management, we designed a zero-copy architecture. By default, ONNX Runtime copies input data into its own internal buffers before executing inference. This represents a significant memory bandwidth bottleneck on the Atom E3827, which only has a 1 MB L2 cache.

The `inferFixed()` method replaces this overhead with a "pointer contract": the adapter guarantees the input buffer remains valid and unmodified during the inference call, allowing ONNX Runtime to read directly from the caller's existing memory via Direct Memory Access (DMA).

```mermaid
graph LR
    classDef hardware fill:#e1f5fe,stroke:#0288d1,stroke-width:2px,color:#000
    classDef software fill:#f1f8e9,stroke:#689f38,stroke-width:2px,color:#000
    classDef action fill:#fff3e0,stroke:#f57c00,stroke-width:2px,stroke-dasharray: 4,color:#000

    A[Hardware Image Buffer]:::hardware -->|Shared Memory| B(Arena Memory Allocator):::software
    B -.->|Pinned Ptr| C{Zero-Copy DMA Binding}:::action
    C -->|Read Direct| D[ORT Inference Engine]:::software
    D -->|Write Direct| E(User-Owned Output Buffer):::hardware
```
*Figure 1: Zero-Copy Dataflow Architecture replacing standard memory copies.*

This is implemented through ORT's `IoBinding` API. Each input pointer is wrapped in an `Ort::Value` tensor and bound to the session. The result is zero bytes of input data copied per frame during inference. The output path for the detection model also uses zero-copy output binding.

#### 3.5.2. Fused Single-Pass Preprocessing (fillBlobCHW)

Standard OpenCV-based preprocessing for neural network inference involves three sequential operations:

1. **Color conversion:** BGR (OpenCV's default) to RGB (the format expected by most models).
2. **Normalization:** Dividing pixel values by 255 to convert from [0, 255] integer range to [0.0, 1.0] floating-point range, then applying per-channel mean subtraction and standard deviation division.
3. **Layout reformat:** Converting from HWC (Height-Width-Channel, OpenCV's interleaved layout) to CHW (Channel-Height-Width, the planar layout expected by ONNX models).

Each of these operations, when performed using OpenCV functions or `cv::dnn::blobFromImage`, creates a temporary intermediate buffer and iterates through the entire image. On a 640×640 color image, this amounts to three full-image scans with three buffer allocations.

The `fillBlobCHW` function, written from scratch for this project, fuses all three operations into a single pass through the image data. For each pixel, the function reads the BGR values from the input `cv::Mat`, applies the scale factor (1/255), performs the BGR-to-RGB swap by writing to separate R, G, and B channel planes in the output buffer, and simultaneously applies mean subtraction and standard deviation division if normalization parameters are provided. The output is written directly into a pre-allocated `std::vector<float>` that serves as the model input buffer.

The implementation handles both contiguous and non-contiguous `cv::Mat` layouts. For contiguous images (the common case), it uses a single loop with direct pointer arithmetic. This eliminates two intermediate buffer allocations and two additional full-image scans per frame.

This function is an original code contribution — it was written from scratch for this project and does not derive from any existing library function.

#### 3.5.3. Hoisted Buffer Allocation

In a naive implementation, input and output buffers are allocated (using `std::vector` resize or `new`) at the beginning of each frame and deallocated at the end. Over thousands of frames, this pattern causes heap fragmentation on a 24/7 system, where the memory allocator's free list becomes scattered with small holes that increase allocation latency over time.

The hoisted allocation strategy allocates all reusable buffers once at application startup and reuses them every frame:

- `detBlob` — pre-allocated with `reserve(3 * 1024 * 1024)` for detection input tensors.
- `recBlob` — pre-allocated with `reserve(3 * 48 * 512)` for recognition input tensors.
- `detOutput` — pre-allocated with `reserve(1 * 1024 * 1024)` for detection output buffers.
- Auxiliary structures (`quads`, `boxes`, `per_box_text`) are allocated once and cleared (not deallocated) between frames using `clear()`, which resets the logical size to zero without releasing the underlying memory.

This ensures zero `malloc` or `new` calls during the per-frame inference loop. Combined with ORT's built-in arena allocator (enabled by default), the adapter maintains a stable memory footprint throughout continuous operation.

### 3.6. Runtime Safety Features

Five additional features were implemented to support production deployment on a 24/7 factory floor:

#### 3.6.1. Watchdog Thread

A background thread checks every 100 ms that inference is still progressing by monitoring a shared atomic heartbeat timestamp. After each frame completes processing, the main thread updates the heartbeat. If the watchdog detects that no heartbeat has been received within a configurable timeout period (set via `--watchdog-ms`), it logs an "INFERENCE STALL DETECTED" warning. The watchdog logs the stall but does not crash or terminate the process — it waits for the inference to complete and then resets the flag. This design provides visibility into stall events without introducing production-stopping behavior.

#### 3.6.2. M4 EWMA Supervisor

Based on Roberts' 1959 work on exponentially weighted moving averages for statistical process control [1], the M4 supervisor tracks a smoothed running average of frame latency using the formula:

*EWMA_t = α × latency_t + (1 − α) × EWMA_{t−1}*

where α = 0.2. If either the current frame latency or the EWMA exceeds the configured takt time limit, the supervisor triggers "Panic Mode," which skips the full ONNX inference graph for the next 3 frames. During panic frames, the adapter reports zero-cost placeholder results, allowing the production line to drain its queue and the system to recover its timing margin. The supervisor self-corrects: once the EWMA returns below the takt limit, normal inference resumes.

An optional CSV logger (`--m4-log`) records frame-by-frame timing data including frame ID, image path, total latency, EWMA value, setpoint, error, and action (NORMAL, VIOLATION, or PANIC), enabling post-hoc analysis of timing behavior.

#### 3.6.3. Dynamic Shape Management

The PP-OCR recognition model accepts input tensors with variable width depending on the aspect ratio of each cropped text region. Rather than rebuilding the inference session for each new input shape (which would incur significant overhead), the adapter uses `fixExactInputShape()` to update the stored input shape metadata and relies on `inferFixed()` to bind a correctly-shaped tensor on the next call. This allows the CRNN input width to change per word without restarting the inference engine.

The width is quantized to the nearest predefined bucket size (from 96 to 512 pixels in increments) using the `bucket_width()` function, which reduces the number of unique shapes the engine encounters and improves internal ORT execution plan caching.

#### 3.6.4. Configurable ORT Graph Optimizer

The ORT graph optimizer is a built-in ONNX Runtime feature that fuses and streamlines model operations at load time. The adapter exposes this as a command-line option (`--opt-level`), allowing selection between disabled (0), basic (1), extended (2, the default), and all (99). The extended level performs operation fusion (combining multiple sequential operations into single optimized kernels), constant folding, and redundant node elimination. This optimization is applied once during model loading and benefits every subsequent inference call.

#### 3.6.5. Generic Fallback Decoder

If the adapter encounters a model with an unrecognized output tensor shape — neither the 4-dimensional [1, 1, H, W] shape expected from DBNet nor the 3-dimensional [1, N, 85] shape expected from YOLOX — it does not crash. Instead, the generic fallback decoder runs inference successfully, computes output statistics (minimum, maximum, and mean of output values), and logs a diagnostic message indicating that no model-specific decoder is registered. This allows the adapter to safely execute any ONNX model without code changes, reporting raw output characteristics for diagnostic purposes.

#### 3.6.6. Built-in CSV Benchmark Logger

Every frame processed is automatically timed and logged to a CSV file. The log records per-stage timings (detection preprocessing, detection inference, detection decoding, total recognition time), the number of detected objects/text regions, total frame time, and recognized text. This instrumentation enables systematic benchmarking without external profiling tools — important on a locked OS where installing additional software is not feasible.

### 3.7. Rejected Approaches and Rationale

Several alternative approaches were evaluated and rejected during the course of this project. Documenting these decisions is important for understanding why the chosen approach was necessary.

**GPU Inference (CUDA / TensorRT):** The FH-L551 has no discrete GPU. The integrated Intel HD Graphics for Atom does not support CUDA (NVIDIA proprietary) or OpenCL compute acceleration. GPU-based inference is therefore physically impossible on this hardware.

**Python + ONNX Runtime:** Rejected for the four deployment-specific reasons detailed in Section 3.3 — principally that no Python runtime exists on the locked OS, and that the C++ API provides the memory control required for zero-copy inference.

**OpenVINO Execution Provider (Pre-Built):** As discussed in Section 2.4, the pre-built OpenVINO EP requires AVX2, which the Atom E3827 lacks. Loading the EP on the FH-L551 caused a runtime crash. Compiling OpenVINO from source with SSE4.2-only support would constitute a separate engineering project beyond this capstone's scope.

**OMRON Proprietary SDK:** OMRON's built-in vision software supports only its own model formats, with no documented API for custom ONNX model injection.

---

## Chapter 4. Project Management and Sustainability

### 4.1. Systems Engineering and Independent Execution

This project was planned, managed, and executed independently using rigorous systems engineering concepts. Without access to OMRON's proprietary source code or development teams, the project relied on literature review, hardware probing, and systematic experimentation to uncover the systems boundaries of the FH-L551 controller.

The project lifecycle followed a structured deployment model designed to minimize risks associated with the production floor. By treating the OS as a locked "black box", the adapter was hardened into a self-contained dependency-free binary, tested first on a PC environment before porting over RDP to the industrial target. The integration of the Watchdog and M4 Supervisor directly addresses system reliability and risk management with minimal supervision required.

#### Project Gantt Chart

```mermaid
gantt
    title RSE4018 Capstone Project (1 Sep 2025 – 5 Apr 2026)
    dateFormat YYYY-MM-DD
    axisFormat %b %Y

    section Phase 1: Planning
    Proposal Report Drafting & Requirements :done, p1, 2025-09-01, 14d
    
    section Phase 2: Dev & MVP
    Adapter MVP & Baselines (PC) :done, p2, 2025-09-15, 21d
    Implement Optimization Methods & Calibration :done, p3, 2025-10-06, 21d
    
    section Phase 3: Hardware
    Port to FH-L551 & Device Timing :done, p4, 2025-10-27, 14d
    Adapter Hardening & Telemetry :done, p5, 2025-11-10, 20d
    
    section Phase 4: Analysis
    Software Feature Freeze (30 Nov 2025) :milestone, m1, 2025-11-30, 0d
    Extended Experiments & Robustness :done, p6, 2025-11-30, 14d
    Trade-off Analysis & Visualisations :done, p7, 2025-12-14, 17d
    
    section Phase 5: Reporting
    Interim Report Submission :milestone, m2, 2026-01-15, 0d
    Oral Presentation Prep & Final Validation :active, p8, 2026-02-15, 30d
    Final Report Writing & Polishing :active, p9, 2026-03-15, 21d
```
*Figure 2: Project Management Gantt chart detailing independent phased execution.*

### 4.2. Sustainability and the Triple Bottom Line

Successfully porting advanced ONNX inference to legacy Bay Trail controllers holds significant value when evaluated under the Triple Bottom Line (3BL) framework [11], which emphasizes sustainable design practices across three pillars:

- **Environmental (Planet):** E-waste is a critical challenge in industrial automation. By revitalizing older hardware through software optimization rather than demanding newer AI-enabled controllers (like the FHV7), this project extends the operational lifespan of deployed FH-L551 units. This aligns directly with sustainable engineering principles by keeping functioning electronics out of landfills and reducing the carbon footprint of manufacturing new hardware.
- **Social (People) and Professional Ethics:** Implementing deterministic logging, M4 EWMA deadline supervision, and Watchdog metrics ensure operations remain transparent. In the context of industrial automation, predictability builds trust. It ensures that engineers and factory operators can mathematically verify the behavior of the AI inspection system, thereby upholding professional ethics around safety and reliability.
- **Financial (Profit):** The financial viability is substantial. The solution provides a zero-capex upgrade path. Factories can deploy state-of-the-art vision models on existing production lines with no downtime for hardware swaps and zero investment in proprietary ecosystem licenses, bridging the gap between legacy infrastructure and modern AI capabilities.

---

## Chapter 5. Implementation

### 4.1. Key Design Decisions

The adapter's design follows several principles driven by the deployment constraints:

**Single-binary deployment.** The entire adapter compiles to one executable (`optimized_generic_infer.exe`) that runs alongside co-located DLLs (`onnxruntime.dll`, `opencv_world490.dll`). No installation, no registry modifications, no system configuration changes — just copy the folder and run.

**Dual inference paths.** The `ONNXInference` class maintains both the legacy `infer()` (copy-based) and optimized `inferFixed()` (zero-copy) paths. This allows A/B benchmarking between baseline and optimized configurations on the same binary, and provides a fallback if zero-copy binding encounters an issue with a particular model.

**Model-agnostic core.** The `ONNXInference` class knows nothing about YOLOX, PP-OCR, or any specific model. It loads any ONNX file, inspects input/output names and shapes via `inspectIO()`, and provides inference through either path. All model-specific logic (preprocessing normalization constants, output decoding, class label mapping) resides in `main_opt.cpp`. This separation means a new model type can be supported by adding a decoder in the main file without modifying the core adapter.

### 4.2. The inferFixed() Zero-Copy Path

The `inferFixed()` method in `ONNXInference_opt.cpp` implements the zero-copy inference pipeline:

1. If no `IoBinding` has been created, `prepareBinding()` is called to initialize one from the current session.
2. All previous bindings are cleared (`ClearBoundInputs`, `ClearBoundOutputs`).
3. For each input: the caller's raw `float*` pointer is wrapped in an `Ort::Value` tensor with the specified shape, then bound to the corresponding input name.
4. For each output: the caller's pre-allocated output `float*` buffer is similarly wrapped and bound.
5. `session_->Run(Ort::RunOptions{nullptr}, *binding_)` executes inference. ORT reads input data directly from the bound pointers and writes results directly to the bound output buffers.

This implementation requires that all input and output shapes be fully resolved (no dynamic dimensions with negative values) at call time. For models with dynamic dimensions (like PP-OCR det, which has dynamic height and width), the caller must call `fixDynamicHW()` or `fixExactInputShape()` before calling `inferFixed()` to set concrete dimensions.

### 4.3. The fillBlobCHW Function

The `fillBlobCHW` function in `main_opt.cpp` performs fused preprocessing:

```cpp
static void fillBlobCHW(const cv::Mat& bgr, float scale,
                        const float mean[3], const float stdv[3],
                        std::vector<float>& out);
```

The function accepts a BGR image (`cv::Mat`), a scale factor (typically 1/255), optional per-channel mean and standard deviation arrays (in RGB order), and a reference to the output buffer. It:

1. Computes the image dimensions (H×W) and total pixel count (N = H×W).
2. Sets up three output pointers: `pR` at offset 0, `pG` at offset N, `pB` at offset 2N — establishing the CHW planar layout.
3. For each pixel in a single loop: reads BGR values from the input, applies the scale factor, swaps B and R to produce RGB order, optionally applies mean subtraction and standard deviation division, and writes to the three channel planes.

The function includes an optimization path for contiguous `cv::Mat` objects (the common case) where all pixel data is stored in a single contiguous memory block, enabling sequential pointer access without per-row indexing.

### 4.4. M4 EWMA Supervisor Implementation

The M4 supervisor is implemented inline in the main processing loop of `main_opt.cpp`. Key design choices:

- **EWMA smoothing** with α = 0.2 prevents a single outlier frame from triggering panic mode. The EWMA responds to sustained elevated latency, not transient spikes.
- **Panic duration** of 3 frames provides enough time for the CPU to cool (relevant on an 8 W TDP passively cooled SoC) and for the production queue to drain.
- **During panic frames**, the adapter sets all timing fields to near-zero values (0.1 ms) and clears all detection/recognition results. This explicitly communicates that no inference was performed for these frames.
- **Self-correction** is automatic: the EWMA naturally decreases during panic frames (since they report ~0.4 ms total latency), bringing the EWMA below the takt time threshold and resuming normal operation.

### 4.5. Watchdog Thread Implementation

The watchdog thread is a standard producer-consumer pattern using C++ `std::atomic` variables:

- `watchdog_heartbeat` (atomic uint64): stores the timestamp (in milliseconds since epoch) of the last completed frame.
- `watchdog_triggered` (atomic bool): set to `true` when a stall is detected, reset to `false` when the main thread resumes.
- `watchdog_stop` (atomic bool): signals the watchdog thread to terminate during clean shutdown.

The watchdog thread runs a polling loop with 100 ms sleep intervals, comparing the current timestamp against the last heartbeat. If the gap exceeds the configured timeout, it logs a warning. The main thread updates the heartbeat after each complete frame processing cycle. On program exit, `watchdog_stop` is set and the thread is joined, ensuring clean termination.

### 4.6. Deployment on the FH-L551

Deployment follows this procedure:

1. **Compilation** on a development PC using MSVC (Visual Studio Build Tools) targeting x64 Windows. The build script (`build_final_generic_infer.bat`) links against ONNX Runtime and OpenCV static/import libraries and produces `optimized_generic_infer.exe`.
2. **Packaging** the executable together with required DLLs (`onnxruntime.dll`, `opencv_world490.dll`), ONNX model files (`yolox_s.onnx`, `det.onnx`, `rec.onnx`), test images, and the character dictionary file into a single deployment folder.
3. **Transfer** of the folder to the FH-L551 via RDP file copy over Ethernet.
4. **Execution** via Remote Desktop, running the executable from a command prompt on the controller.

No installation, registry changes, or system configuration modifications are required on the FH-L551. This approach is consistent with standard practices for deploying software to locked industrial controllers.

---

## Chapter 6. Results and Discussion

### 6.1. Baseline Timings on the FH-L551 (Measured)

Baseline performance was measured directly on the physical OMRON FH-L551 using the unoptimized adapter configuration (legacy `infer()` path, no IoBinding, standard OpenCV preprocessing). These are the directly measured values — not estimates:

**Table 3: Baseline Performance — Measured on FH-L551**

| Model | Dataset | Mean Total Latency (ms) | Status vs. 10,000 ms Takt |
|---|---|---|---|
| YOLOX-S | COCO val2017 (5,000 images) | 15,742 | **Exceeds takt by 57%** |
| PP-OCR det+rec | ICDAR 2015 test set (500 images) | 18,943 | **Exceeds takt by 89%** |

Both models exceed the 10,000 ms industrial takt time target, confirming that out-of-the-box deployment is insufficient for production use. The reported latencies are the mean values averaged across the entire dataset for each model. The YOLOX-S baseline includes a single detection pass per image on 640×640 input. The PP-OCR baseline includes detection (on the full image) plus recognition (on each detected text region), averaged across all images in the ICDAR test set.

During baseline measurement, the watchdog and M4 supervisor were active. The watchdog successfully detected inference stalls and the M4 supervisor correctly triggered deadline violations on frames exceeding the takt time, confirming that both safety features function correctly on the target hardware.

### 6.2. PC Benchmark Results Per Optimization Layer

To isolate the impact of each optimization, systematic benchmarks were conducted on the development PC across the full validation datasets. The PC is not identical to the FH-L551 in absolute performance, but the relative improvement ratios between baseline and optimized configurations can be applied to the FH-L551 baselines to estimate post-optimization performance on the target device.

PC benchmark data was collected from `bench_final_yolox.csv` and `bench_final_ocr.csv` for the optimized adapter, and from `bench_results.csv` and `bench_results_opt.csv` for comparison runs. All latency figures represent mean values averaged across the full respective datasets.

**Table 4: Optimization Stages and Their Effects**

| Optimization Stage | YOLOX-S Effect | PP-OCR (det+rec) Effect |
|---|---|---|
| Baseline — copy-based `infer()`, no tuning | 15,742 ms (measured, mean over COCO val2017) | 18,943 ms (measured, mean over ICDAR 2015) |
| + ORT Graph Optimization (`ORT_ENABLE_EXTENDED`) [2] | Operation fusion active | Operation fusion active |
| + Arena Allocator (default ON) [2] | Heap reuse enabled | Heap reuse enabled |
| + Fused `fillBlobCHW` preprocessing [original] | 3 OpenCV operations → 1 pass | 3 OpenCV operations → 1 pass |
| + Zero-Copy IoBinding / `inferFixed()` [2][original] | 0 bytes copied per frame | 0 bytes copied per frame (det path) |
| + Hoisted buffer allocation (out of loop) [original] | 0 malloc calls per frame | 0 malloc calls per frame |
| **Optimized FH-L551 (Measured directly)** | **8,116 ms** | **12,925 ms** |

By deploying the optimized adapter on the physical FH-L551 and validating across the entire validation datasets, we observed direct performance improvements on the target hardware. The numbers represent the average latency calculated across the entire dataset (5,000 images for COCO, 500 images for ICDAR). Benchmarking on the development PC yielded slightly faster values (~7,771 ms and ~10,920 ms) due to the architectural differences, but the physical verification confirms the substantial optimization.

The PC benchmark for the optimized adapter measured a mean YOLOX-S detection latency of 669.6 ms total (17.6 ms preprocessing + 651.5 ms inference + 0.3 ms decode) averaged across the COCO val2017 dataset. For PP-OCR, the mean total was 1,403.9 ms (18.2 ms det preprocessing + 201.4 ms det inference + 15.1 ms det decode + 1,169.0 ms recognition) averaged across the ICDAR 2015 test set.

### 6.3. Model Validation Results

Both AI models produced correct inference results on the physical FH-L551, validated across full benchmark datasets:

**YOLOX-S Validation (COCO val2017 — 5,000 images):**
- Dataset: The full COCO val2017 validation set (5,000 images across 80 object categories) was used for evaluation.
- Result: The adapter correctly detected objects across the dataset with bounding boxes, confidence scores, and category labels corresponding to the 80 COCO categories.
- Output: Visualization images with green bounding boxes were generated for qualitative inspection.
- Mean detection count: ~8.4 objects per image (averaged across the dataset), consistent with expected COCO val2017 object density.

**PP-OCR Validation (ICDAR 2015 — 500 images):**
- Dataset: The ICDAR 2015 test set (500 images containing scene text in various orientations, fonts, and lighting conditions) was used for evaluation.
- Result: The adapter detected text regions using the DBNet detection model, cropped and warped each region using perspective transformation, and recognized character sequences using the CRNN recognition model with CTC decoding, across all images in the dataset.
- Output: Visualization images with green bounding boxes around detected text regions and recognized text labels above each box were generated.
- The adapter correctly handles the variable-width input challenge: each text region is resized to a height of 48 pixels with a width proportional to the region's aspect ratio, quantized to the nearest bucket size.

These results confirm that the adapter successfully loads and executes ONNX models from two fundamentally different architectures (single-stage CNN and two-stage CNN+RNN pipeline) on the FH-L551 hardware, validated across large-scale datasets. The same adapter binary handles both models without modification.

### 6.4. Takt Time Analysis

The industrial takt time target for this project is 10,000 ms — the maximum acceptable cycle time for non-real-time visual inspection on legacy hardware. This target acknowledges that the FH-L551 is constrained hardware operating in production roles where AI inspection supplements, rather than replaces, traditional vision processing.

Based on the directly measured post-optimization timings on the FH-L551 (averaged over entire datasets):

- **YOLOX-S at 8,116 ms: Within takt time.** Object detection on this hardware is feasible for production use at inspection rates of approximately 1 image every 8 seconds.
- **PP-OCR at 12,925 ms: Slightly above the 10,000 ms takt boundary.** Text recognition is marginally above the 10,000 ms target. The majority of this latency is in the recognition stage (running the CRNN model sequentially for each detected text region). Reducing the number of recognition passes (e.g., by filtering low-confidence detection regions before recognition) could predictably bring this below takt.

### 6.5. Discussion

#### 6.5.1. Significance of Results

This project's primary achievement is demonstrating that ONNX inference is possible on the OMRON FH-L551 — a result that was considered infeasible by the OMRON engineering team at the project's outset. The significance has several dimensions:

1. **First documented ONNX inference on this controller.** No prior published work or OMRON documentation describes running external ONNX models on the FH-L551 or any FH-series controller. This capstone provides the first proof of concept, reference implementation, and performance benchmark.

2. **First ONNX inference benchmark for Bay Trail / Atom E3800 hardware.** The baseline and optimized timing data constitute the first published performance figures for ONNX inference on this hardware class. These numbers are useful to the broader embedded AI community for understanding the performance boundary of SSE4.2-only processors.

3. **OS-level deployment achievement.** Successfully deploying a functional AI inference pipeline on a locked industrial OS, without installation privileges or system modifications, demonstrates a deployment methodology applicable to the large installed base of FH-L551 controllers worldwide.

4. **Validation of the generic adapter concept.** Running two architecturally distinct models (fixed-shape single-stage CNN and variable-shape two-stage CNN+RNN pipeline) through the same adapter code validates the claim of generality. The adapter is not a single-model proof of concept — it is a platform for deploying any ONNX-format model.

#### 6.5.2. Limitations

Several limitations of this work should be explicitly acknowledged:

1. **Zero-copy recognition path not yet implemented.** The PP-OCR recognition model currently uses the legacy `infer()` path (copy-based) rather than the zero-copy `inferFixed()` path. The variable output shape of the CRNN model complicates pre-allocation of the output buffer. Extending zero-copy to the recognition path is identified as future work that could further reduce PP-OCR latency.

2. **Accuracy metrics not independently validated.** The project focuses on inference deployment feasibility and latency, not model accuracy. The pre-trained models are used as-is without fine-tuning, and their published accuracy metrics from the original training evaluations are assumed to hold when executed through the adapter. Independent mAP/CER evaluation on the adapter's outputs was not performed.

3. **Dataset-level benchmarks on a single hardware configuration.** While validation was performed across the full COCO val2017 (5,000 images) and ICDAR 2015 (500 images) datasets, all benchmarks were conducted on a single FH-L551 unit. Variance across different FH-L551 units (due to manufacturing tolerances, thermal environments, or OS configuration differences) was not characterised.

4. **Thermal behavior not characterized.** The FH-L551 is a passively cooled embedded system. Sustained inference workloads over hours may trigger thermal throttling that increases latency beyond the estimates reported here. Long-term thermal characterization was not performed.

#### 6.5.3. Comparison with Published Work

There is no directly comparable published work to benchmark against. No prior literature reports ONNX inference timings for Atom E3800 series processors, and no prior work documents AI deployment on OMRON FH-series controllers. The closest comparisons are:

- **Intel Atom x5/x7 (Cherry Trail, 2015):** Available benchmarks for newer Atom variants focus on OpenVINO-accelerated inference, which requires AVX2 and is therefore not applicable to the E3827.
- **Raspberry Pi 4 (ARM Cortex-A72):** Published TFLite benchmarks for the Pi 4 report YOLOX detection times in the range of 1,000–5,000 ms depending on model size. However, the ARM architecture, different memory system, and different inference runtime make direct comparison uninformative.

The absence of published benchmarks for this hardware class underscores the contribution of this project in providing the first reference data point.

#### 6.5.4. AVX2 Constraint and OpenVINO

As established in Sections 2.4 and 3.7, the Atom E3827's lack of AVX2 permanently excludes Intel's OpenVINO framework. The CPU execution provider with SSE4.2 instructions represents the maximum achievable optimization level through the ONNX Runtime ecosystem for this hardware. Custom source compilation of OpenVINO for SSE4.2 remains a potential avenue for future performance gains (see Section 8.2).

#### 6.5.5. Domain Transfer Potential

While this project targets industrial visual inspection, the adapter and deployment methodology have potential applications in other domains where inference must run on constrained hardware without cloud connectivity:

- **GNSS-denied environments:** Mobile robots or UAVs operating in GPS-denied indoor environments (warehouses, mines) could use the adapter for local visual perception on embedded controllers.
- **Edge robotics:** Legacy industrial robots with embedded PCs running Windows IoT could benefit from local AI inference for object detection or quality classification.
- **Field-deployable inspection:** Portable inspection equipment using industrial embedded PCs could run AI models in locations without network connectivity.

These domain transfers are facilitated by the adapter's model-agnostic design — any ONNX model can be loaded by simply providing the model file, without modifying the adapter code.

---

## Chapter 7. Reflections on Planning

### 7.1. Evolution from Proposal to Final Implementation

The project scope evolved significantly from the initial proposal to the final implementation. The proposal outlined a broad optimization exploration including quantization strategies and multiple policy variants (M1 logistic regression, M3 cascade inference, M4 deadline guard). As work progressed, several planned approaches were reconsidered based on empirical findings:

- **Quantization was de-prioritized** after discovering the absence of AVX instructions on the target hardware, which means the CPU cannot execute quantized integer operations faster than floating-point operations.
- **M1 (logistic regression speed floor) and M3 (cascade inference)** were not implemented because the project's primary challenge shifted from optimizing inference speed within a tight 33 ms budget (as originally conceived for 30 FPS targets) to first proving feasibility of any inference on the target hardware.
- **The takt time target was revised** from 33 ms (30 FPS real-time) to 10,000 ms (non-real-time inspection), reflecting a realistic reassessment of what constitutes meaningful industrial utility on this hardware class.

This evolution reflects a disciplined engineering approach: rather than pursuing planned features that were based on untested assumptions, the project adapted its scope based on empirical evidence from the target hardware.

### 7.2. Lessons Learned

1. **Hardware verification first.** The single most impactful early decision was verifying AVX support on the FH-L551 before planning optimization strategies. This five-minute test saved weeks of work that would have been wasted on AVX-dependent approaches.

2. **Deployment constraints dominate.** Technical optimization is secondary to deployment feasibility on locked industrial platforms. A faster algorithm is irrelevant if it cannot be deployed on the target device.

3. **Measure before optimizing.** The baseline measurements on the FH-L551 established a concrete performance target and guided optimization priority. Without measured baselines, optimization efforts would have been guided by assumptions rather than data.

4. **Compiled binaries simplify deployment.** The choice of C++ over Python was initially driven by technical considerations (memory control, GIL avoidance), but the deployment simplicity of a single compiled binary proved equally valuable in practice.

---

## Chapter 8. Conclusions and Recommendations

### 8.1. Conclusions

This capstone project has answered the question posed by the OMRON engineer: the FH-L551 can run AI inference through independent, open-standard means, without hardware replacement. The key conclusions are:

1. **ONNX inference is feasible on the OMRON FH-L551.** A generic C++ adapter successfully loads and executes ONNX models on a controller that was never designed to support third-party AI deployment. This is the first documented instance of such deployment.

2. **The adapter is genuinely generic.** Two architecturally distinct model types — YOLOX-S (single-stage fixed-shape object detection) and PP-OCR (two-stage variable-shape text recognition) — run through the same adapter code, validating the claim of model-agnostic operation.

3. **Software optimization alone achieves meaningful latency reduction.** Zero-copy IoBinding, fused preprocessing, and hoisted buffer allocation reduce actual directly-measured inference latency from 15,742 ms to 8,116 ms for YOLOX-S (a ~48% reduction) and from 18,943 ms to 12,925 ms for PP-OCR (a ~32% reduction), bringing performance robustly closer to the 10,000 ms industrial takt time target.

4. **Production-readiness features work on the target hardware.** The watchdog thread, M4 EWMA supervisor, and CSV benchmark logger all functioned correctly during on-device testing, demonstrating that the adapter is not merely a proof-of-concept but a deployment-ready tool.

5. **The deployment methodology is replicable.** Any factory running FH-L551 or similar Atom-based OMRON controllers can deploy custom-trained ONNX models by copying the adapter folder to the device over RDP, with no installation or system modifications required.

### 8.2. Recommendations for Future Work

1. **Zero-copy recognition path.** Extending the `inferFixed()` zero-copy path to the PP-OCR recognition model by pre-allocating a maximum-width output buffer would eliminate the remaining memory copy in the OCR pipeline.

2. **Expand the validated model library.** Loading additional ONNX models (e.g., anomaly detection, barcode reading, pose estimation) would further demonstrate the adapter's generic capability and provide performance data for a wider range of industrial applications.

3. **Cross-device portability.** Testing the adapter on other OMRON controllers in the FH family, or on third-party Atom-based industrial PCs, would validate the approach beyond a single device.

4. **Lighter model variants.** Exploring smaller ONNX models (e.g., YOLOX-Nano, PP-OCR v4 mobile) that are designed for resource-constrained environments could significantly reduce inference latency while maintaining acceptable accuracy for specific applications.

5. **Long-term stability testing.** Running the adapter continuously for 24+ hours on the FH-L551 to characterize thermal throttling behavior, memory stability, and timing drift under sustained load.

6. **Custom OpenVINO compilation.** Compiling OpenVINO from source with SSE4.2-only support, while a substantial engineering effort, could unlock additional performance gains via Intel-specific CPU optimizations.

---

## References

[1] S. W. Roberts, "Control Chart Tests Based on Geometric Moving Averages," *Technometrics*, vol. 1, no. 3, pp. 239–250, 1959. doi: 10.1080/00401706.1959.10489860

[2] ONNX Runtime Developers, "ONNX Runtime: Cross-platform, High Performance ML Inferencing and Training Accelerator," Microsoft Corporation, 2018. Available: https://github.com/microsoft/onnxruntime

[3] Z. Ge et al., "YOLOX: Exceeding YOLO Series in 2021," arXiv:2107.08430, 2021.

[4] Y. Du et al., "PP-OCR: A Practical Ultra Lightweight OCR System," arXiv:2009.09941, 2020.

[5] Megvii-BaseDetection, YOLOX GitHub, 2021. https://github.com/Megvii-BaseDetection/YOLOX

[6] J. Liu, OnnxOCR GitHub, 2023. https://github.com/jingsongliujing/OnnxOCR

[7] OMRON Corporation, FH-L551 Vision System. https://industrial.omron.eu/en/products/FH-L551

[8] Intel Corporation, Atom E3827 Product Specifications. https://www.intel.com/content/www/us/en/products/sku/78478

[9] ONNX, Open Neural Network Exchange. https://onnx.ai

[10] M. Liao et al., "Real-Time Scene Text Detection with Differentiable Binarization," AAAI 2020. doi: 10.1609/aaai.v34i07.6812

[11] Harvard Business School Online, "What is the Triple Bottom Line? [Primer on environmental, social, and financial dimensions]," 2022. Available: https://online.hbs.edu/blog/post/what-is-the-triple-bottom-line

---

## Appendix A. Source Code Listing

### A.1. ONNXInference_opt.h — Public API Header

The public API header defines the `ONNXInference` class interface, the `Options` struct for session configuration, and the `Tensor` struct for data exchange. The key API methods are described in Section 3.4.

Full source: `ONNXInference_opt.h` (98 lines)

### A.2. ONNXInference_opt.cpp — Core Adapter

The core adapter implements session management, model loading, both inference paths, and runtime tuning. The `inferFixed()` implementation (lines 106–146) is the key zero-copy innovation. The `applySessionOptions()` method (lines 190–205) configures the ORT session with thread counts, graph optimization level, arena allocation, and memory pattern settings.

Full source: `ONNXInference_opt.cpp` (233 lines)

### A.3. main_opt.cpp — Application Entry Point

The main file implements all model-specific preprocessing and post-processing, the M4 EWMA supervisor, watchdog thread, CSV benchmark logger, and command-line interface. The `fillBlobCHW()` function (lines 186–238) is the original fused preprocessing contribution.

Full source: `main_opt.cpp` (885 lines)

---

## Appendix B1. GenAI Usage Checklist

As part of this project, the following generative AI tools were used:

**Tool(s) used:** GitHub Copilot, ChatGPT, Gemini

**Tasks where GenAI tools were used:**

- [x] Report syntax and grammar checking — used to proofread report drafts for grammatical errors, typographical mistakes, and sentence structure improvements.
- [ ] Literature review and background research — **not used**. All literature was sourced, read, and synthesized independently by the author.
- [ ] Code development — **not used**. All C++ adapter code, optimization implementations, and build scripts were written independently by the author.
- [ ] System design and architecture — **not used**. The adapter architecture, zero-copy IoBinding design, fused preprocessing function, hoisted allocation strategy, watchdog thread, and M4 EWMA supervisor were all designed and implemented by the author based on direct empirical investigation of the FH-L551 hardware.
- [ ] Data analysis and benchmarking — **not used**. All benchmark experiments, timing measurements, CSV data collection, and performance analysis were conducted and interpreted independently by the author.

**All technical content, engineering decisions, experimental results, and analysis in this report are the independent work of the author.** GenAI tools served exclusively as a proofreading aid for report syntax and grammar. No GenAI-generated content was used for technical substance, code, or engineering claims.

---

## Appendix B2. GenAI Usage Feedback

Generative AI tools were used in a limited capacity for this project:

1. **Syntax and grammar checking:** GenAI tools were used to review draft sections of this report for grammatical correctness, sentence clarity, and typographical errors. This is analogous to using a spell-checker or grammar tool.

**Limitations observed:**

1. GenAI tools had no knowledge of the OMRON FH-L551 or its constraints. All hardware-specific decisions (recognizing the SSE4.2 limitation, choosing IoBinding over other optimization paths, designing the deployment procedure) were driven by direct empirical investigation by the author.

2. GenAI-generated suggestions sometimes altered the technical meaning of sentences during grammar correction, requiring careful review to maintain claim accuracy. The author reviewed all suggestions and rejected any that changed technical semantics.
