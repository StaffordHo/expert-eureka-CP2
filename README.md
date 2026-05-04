# Generic C++ ONNX Inference Adapter for OMRON FH-L551

> **RSE4018 Capstone Project** — A hardware-aware, zero-copy C++ inference adapter designed for deployment on the OMRON FH-L551 Vision Controller (Intel Atom E3827 / SSE4.2-only, no AVX).

---

## Overview

This project addresses a real industrial challenge: deploying modern deep learning models (YOLOX-S object detection + PaddleOCR text recognition) on legacy embedded vision hardware that **lacks modern SIMD instruction sets** (AVX/AVX2). The OMRON FH-L551 runs an Intel Atom E3827 processor with only 2 cores, 1 MB L2 cache, and SSE4.2 as its highest instruction set — making most off-the-shelf inference accelerators (OpenVINO, TensorRT) incompatible.

The adapter wraps [ONNX Runtime](https://onnxruntime.ai/) and [OpenCV](https://opencv.org/) into a single portable executable (`final_generic_infer.exe`) that can load **any** ONNX model and run inference with minimal latency, using optimizations that work _within the constraints of the hardware_.

### Key Results

| Model | V0 Baseline (ms) | V2 Final (ms) | Improvement |
|-------|------------------:|---------------:|:-----------:|
| YOLOX-S (Object Detection) | 15,742 | ~7,771 | **50.6%** |
| PP-OCR (Text Recognition) | 18,943 | ~10,920 | **42.3%** |

---

## Repository Structure

```
.
├── 📦 Source Code (Adapter)
│   ├── ONNXInference.h / .cpp              # V0 Baseline adapter (copy-based)
│   ├── ONNXInference_opt.h / .cpp          # V1 Optimized adapter (+IoBinding, +zero-copy)
│   ├── ONNXInference_opt_yoloxopt.h / .cpp # V2 Final adapter (+binding cache, production)
│   ├── main.cpp                            # V0 Application harness (baseline)
│   ├── main_opt.cpp                        # V1 Optimized harness (+fused preprocessing, +watchdog, +M4 EWMA)
│   └── main_opt_yoloxopt.cpp               # V2 Final harness (all optimizations combined)
│
├── 🔨 Build Scripts
│   ├── build_opt.bat                       # Builds V1 optimized_generic_infer.exe
│   ├── build_final_generic_infer.bat       # Builds V2 final_generic_infer.exe (production)
│   ├── setup_deps.ps1                      # Downloads ONNX Runtime 1.17.1 + OpenCV 4.9.0
│   └── package_deployment.ps1              # Packages deployment ZIP for FH-L551
│
├── 🧪 Benchmarking & Experiments
│   ├── plot_experiments.py                 # Generates optimization experiment charts
│   ├── check_avx.cpp                       # CPUID utility to detect SSE4.2/AVX/AVX2 support
│   ├── exp_opt0.csv                        # Experiment: No graph optimization (Level 0)
│   ├── exp_opt2.csv                        # Experiment: Extended optimization (Level 2) — baseline
│   ├── exp_optALL.csv                      # Experiment: All fused (Level 99) — best speed
│   ├── exp_optALL_pin.csv                  # Experiment: All + thread pinning — rejected
│   └── exp_noarena.csv                     # Experiment: No arena allocator — rejected
│
├── 📊 Results & Evidence
│   ├── optimization_experiments.png        # 3-panel benchmark comparison chart
│   ├── bench_results*.csv                  # Benchmark CSV data files
│   ├── vis_*.jpg                           # Visualization outputs (annotated inference results)
│   └── nms_validation_chart.png            # NMS correctness validation
│
├── 📝 Documentation
│   ├── Build_Progress_Documents/           # 10 Word documents (one per build iteration)
│   ├── generate_build_docs.py              # Script to generate Build Progress Documents
│   ├── optimization_plan.md                # Optimization plan (Phases 1–3)
│   └── optimization_task.md                # Task tracker for optimization work
│
└── 📁 Supporting Files
    ├── sample1.jpg, sample2.jpg, sample3.jpg  # Test images (dot-peen marking)
    ├── coco_*.jpg                              # COCO validation images
    └── images.txt, images_coco.txt            # Image list files for benchmarking
```

---

## Builds & Compilation

The project evolved through **10 documented build iterations** (4 failed, 6 successful), each exploring a different optimization strategy. The full build history is documented in `Build_Progress_Documents/`.

### Prerequisites

- **Windows 10/11** (x64)
- **Visual Studio Build Tools** with MSVC compiler (`cl.exe`)
- Run all build commands from a **Developer Command Prompt for VS**

### Quick Start: Setup Dependencies

```powershell
# Download ONNX Runtime 1.17.1 and OpenCV 4.9.0 into deps/
.\setup_deps.ps1
```

This creates:
```
deps/
├── onnxruntime/    # ONNX Runtime 1.17.1 (CPU, x64)
│   ├── include/
│   └── lib/
└── opencv/         # OpenCV 4.9.0
    └── build/
        ├── include/
        └── x64/vc16/lib/
```

---

### Build 1 — V0 Baseline (`generic_infer.exe`)

The original, unoptimized adapter. Uses copy-based `Session::Run()`, `cv::split` + `memcpy` preprocessing, and per-frame heap allocation.

```bat
cl /O2 /EHsc /Fe:generic_infer.exe ^
   main.cpp ONNXInference.cpp ^
   /I "deps\onnxruntime\include" ^
   /I "deps\opencv\build\include" ^
   /link ^
   /LIBPATH:"deps\onnxruntime\lib" ^
   /LIBPATH:"deps\opencv\build\x64\vc16\lib" ^
   onnxruntime.lib opencv_world490.lib
```

**Key characteristics:**
- All input/output data **copied** into ONNX Runtime internal buffers every frame
- Preprocessing uses 3 separate OpenCV operations (3 full image scans)
- Buffers allocated **inside** the inference loop (heap fragmentation over time)
- Measured on FH-L551: **YOLOX-S = 15,742 ms**, PP-OCR = 18,943 ms

---

### Build 5 — V1 Optimized (`optimized_generic_infer.exe`)

First successful optimization build. Introduces zero-copy IoBinding, fused preprocessing, and hoisted allocation.

```bat
.\build_opt.bat
```

**Three core optimizations introduced:**

1. **Zero-Copy `IoBinding`** (`inferFixed()` method)
   - Binds caller's raw `float*` pointers directly to ONNX Runtime — eliminates all `memcpy` per frame
   - Critical on Atom with only 1 MB L2 cache (a 640×640×3 image = 4.9 MB as float)

2. **Fused Preprocessing** (`fillBlobCHW()` function)
   - Replaces 3 separate OpenCV calls (`cvtColor` → `convertTo` → `split` + `memcpy`) with a single fused loop
   - One pass: read BGR, swap to RGB, normalize, write to CHW planes
   - Eliminates 2 temporary buffer allocations per frame

3. **Hoisted Buffer Allocation**
   - `detBlob.reserve()` called **once** before the loop; `clear()` inside (no `free`)
   - Prevents heap fragmentation on 24/7 industrial systems

---

### Build 10 — V2 Final (`final_generic_infer.exe`) ⭐

The production build combining all proven optimizations.

```bat
.\build_final_generic_infer.bat
```

**Everything included:**
- ✅ Zero-copy `IoBinding` with binding cache (skip re-binding when pointers unchanged)
- ✅ Fused `fillBlobCHW` preprocessing (1 pass instead of 3)
- ✅ Hoisted buffer allocation (0 `malloc` calls per frame)
- ✅ Full YOLOX-S decode with greedy NMS (strides {8, 16, 32})
- ✅ Full PP-OCR det+rec pipeline with dynamic shape management
- ✅ Generic fallback decoder (unknown ONNX models don't crash — log diagnostics)
- ✅ Watchdog thread for inference stall detection
- ✅ M4 EWMA supervisor for takt time compliance
- ✅ Built-in CSV benchmark logger with CER/WER accuracy metrics

---

### Rejected Approaches

| Build | Approach | Result | Reason |
|:-----:|----------|--------|--------|
| 2 | OpenVINO Execution Provider | ❌ `SIGILL` crash | OpenVINO requires AVX2; Atom E3827 only has SSE4.2 |
| 3 | INT8 Quantization | ❌ 2.9% slower | Without AVX2 VNNI, INT8 requires scalar fallback + de-quantization overhead |
| 4 | Thread Affinity Pinning | ❌ 7.8× worse jitter | On a 2-core system, pinning to core 0 causes cache thrashing with OS threads |

---

## Optimization Down to OS Level

The optimization work went beyond algorithmic changes — it included **OS-level** and **hardware-level** tuning specific to the FH-L551's Intel Atom E3827:

### CPU Instruction Set Constraints

The `check_avx.cpp` utility was used to verify the exact SIMD capabilities of the target hardware:

```
SSE4.2: YES
AVX:    NO
AVX2:   NO
```

This single diagnostic permanently eliminated three optimization paths (OpenVINO EP, INT8 quantization, and any AVX-dependent libraries), focusing all effort on software-structural optimizations.

### ONNX Runtime Session Configuration

Five configurations were systematically benchmarked across 5,000 COCO images:

| Configuration | Mean Latency | vs Baseline | Jitter | Verdict |
|---------------|-------------|-------------|--------|---------|
| No Graph Opt (Level 0) | 637.4 ms | +3.9% | 48.3 ms | Rejected |
| Extended (Level 2) | 613.7 ms | Baseline | 33.4 ms | **Default** |
| All Fused (Level 99) | 554.9 ms | **-9.6%** | 62.4 ms | **Best Speed** |
| All + Pin Thread | 644.1 ms | +4.9% | 260.1 ms | Rejected |
| No Arena Allocator | 627.2 ms | +2.2% | 44.2 ms | Rejected |

### Memory Architecture Optimization

- **Arena Allocator**: ONNX Runtime's arena pre-reserves a memory pool at startup, reusing it across frames. Disabling it caused 2.2% latency increase from repeated OS-level `malloc`/`free` calls.
- **Hoisted Allocation**: Moving `std::vector` allocations outside the loop reduced per-frame heap allocations from ~14 to near 0, stabilizing latency jitter.
- **Zero-Copy IoBinding**: Binding raw `float*` pointers eliminates the internal `memcpy` from ORT tensor buffers to user buffers — critical when the entire working set exceeds L2 cache.

### OS Scheduler Interaction

Thread affinity pinning (`SetThreadAffinityMask`) was tested and rejected. On a 2-core system, forcing the inference thread to core 0 competes with Windows kernel threads for cache lines, causing 7.8× worse jitter. The OS scheduler makes better decisions on constrained hardware.

---

## The Generic C++ Inference Adapter

The `ONNXInference` class is designed to be a **model-agnostic** wrapper around ONNX Runtime. It can load any `.onnx` model and run inference without model-specific code:

### Design Principles

1. **Model Agnostic**: Loads any ONNX model, inspects I/O shapes automatically via `inspectIO()`
2. **Zero-Copy Path**: `inferFixed()` binds raw pointers — no data copying
3. **Dynamic Shape Support**: `fixDynamicHW()` and `fixExactInputShape()` handle models with variable input dimensions
4. **Runtime Tuning**: Thread count, graph optimization level, arena allocator, and execution provider can all be changed at runtime (triggers session rebuild)
5. **Graceful Degradation**: Unknown output shapes trigger a generic fallback decoder (logs diagnostics, returns empty results) instead of crashing

### API Overview

```cpp
// Construction
ONNXInference engine("model.onnx");               // Default options
ONNXInference engine("model.onnx", customOpts);    // Custom thread/EP config

// Legacy inference (copy-based)
auto outputs = engine.infer({inputBlob});

// Zero-copy inference (production)
engine.prepareBinding();
engine.inferFixed(inputPtrs, inputShapes, outputPtrs, outputShapes);

// Runtime tuning
engine.setIntraOpThreads(2);
engine.setGraphOptimization(ORT_ENABLE_ALL);
engine.enableArena(true);
engine.rebuild();
```

### Evolution Across Builds

| Version | Header | Key Addition |
|---------|--------|-------------|
| V0 | `ONNXInference.h` | Copy-based `infer()`, OpenVINO EP support (conditional) |
| V1 | `ONNXInference_opt.h` | `inferFixed()` zero-copy path, `prepareBinding()`, simplified header |
| V2 | `ONNXInference_opt_yoloxopt.h` | Binding cache (`binding_cache_valid_`), skip re-bind when pointers unchanged |

---

## Deployment

### Package for FH-L551

```powershell
.\package_deployment.ps1
```

Creates `OMRON_FHL551_Deployment.zip` containing:
- `final_generic_infer.exe` (or `optimized_generic_infer.exe`)
- `onnxruntime.dll`, `opencv_world490.dll`
- ONNX model files (`det.onnx`, `rec.onnx`, `yolox_s.onnx`)
- Test images and image lists

### Running Inference

```bash
# Single image (PP-OCR text detection + recognition)
final_generic_infer.exe det.onnx rec.onnx sample1.jpg --keys ppocr_keys_v1.txt

# Batch benchmark (YOLOX object detection, 50 runs, 5 warmup)
final_generic_infer.exe yolox_s.onnx --images images_coco.txt --runs 50 --warmup 5 --csv results.csv

# With M4 EWMA supervisor and watchdog
final_generic_infer.exe det.onnx rec.onnx --images images.txt --runs 30 --watchdog-ms 5000 --m4-log

# Experiment: test graph optimization levels
final_generic_infer.exe yolox_s.onnx --images images_coco.txt --opt-level 99 --csv exp_all.csv
final_generic_infer.exe yolox_s.onnx --images images_coco.txt --opt-level 0  --csv exp_none.csv
```

---

## Build Progress Documents

The `Build_Progress_Documents/` folder contains **10 Word documents**, one per build iteration, generated by `generate_build_docs.py`. Each document includes:

- What files changed and why
- The exact build command used
- Build output (success or error)
- A plain-language explanation of the engineering decision

| # | Build | Result | Key Takeaway |
|---|-------|:------:|-------------|
| 1 | V0 Baseline | ✅ | First compilation. 15,742 ms YOLOX on FH-L551. |
| 2 | V0 + OpenVINO EP | ❌ | AVX2 required — permanent incompatibility. |
| 3 | V0 + INT8 Quantization | ❌ | 2.9% slower without AVX2 SIMD. |
| 4 | V0 + Thread Pinning | ❌ | 7.8× worse jitter on 2-core Atom. |
| 5 | V1 Optimized | ✅ | Zero-copy, fused preprocessing, hoisted alloc. |
| 6 | V1 + YOLOX Shape Mismatch | ❌ | Hardcoded output shapes crash on model switch. |
| 7 | V1 Fixed | ✅ | Dynamic shape inference makes adapter generic. |
| 8 | V1 + YOLOX Decode + NMS | ✅ | Full anchor-free decode with greedy NMS. |
| 9 | V1 Experiments | ✅ | 5-config benchmark identifies optimal ORT settings. |
| 10 | V2 Final | ✅ | Production build with all proven optimizations. |

---

## Dependencies

| Dependency | Version | Purpose |
|-----------|---------|---------|
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) | 1.17.1 | Neural network inference engine |
| [OpenCV](https://github.com/opencv/opencv) | 4.9.0 | Image I/O, preprocessing, NMS |
| MSVC (Visual Studio Build Tools) | 19.x | C++17 compiler |

---

## License

This project was developed as part of the RSE4018 Capstone module. All source code is provided for academic and portfolio purposes.

## Author

**Stafford Ho** — Robotics & Systems Engineering, Year 4
