# Generic C++ ONNX Inference Adapter for OMRON FH-L551

A hardware-aware, zero-copy C++ inference adapter for deploying deep learning models on the OMRON FH-L551 Vision Controller (Intel Atom E3827, SSE4.2-only).

## What It Does

Wraps ONNX Runtime + OpenCV into a single portable executable that runs **any** ONNX model on legacy embedded hardware lacking AVX/AVX2 instructions. Supports YOLOX-S object detection and PaddleOCR text recognition out of the box.

## Results

| Model | Before | After | Improvement |
|-------|-------:|------:|:-----------:|
| YOLOX-S | 15,742 ms | ~7,771 ms | **50.6%** |
| PP-OCR | 18,943 ms | ~10,920 ms | **42.3%** |

## Quick Start

```powershell
# 1. Install dependencies
.\setup_deps.ps1

# 2. Build (from VS Developer Command Prompt)
.\build_final_generic_infer.bat

# 3. Run
final_generic_infer.exe det.onnx rec.onnx sample1.jpg --keys ppocr_keys_v1.txt
```

## Build Versions

| Version | Executable | Key Feature |
|---------|-----------|-------------|
| V0 | `generic_infer.exe` | Baseline — copy-based inference |
| V1 | `optimized_generic_infer.exe` | Zero-copy IoBinding, fused preprocessing |
| V2 | `final_generic_infer.exe` | Production build with all optimizations |

## Documentation

- **[Technical Documentation](https://staffordho.github.io/capstone-doc.html)** — Full architecture, optimization details, and benchmark analysis
- **[Build Progress](Build_Progress_Documents/)** — 10 documented build iterations with annotated build logs
- **[Optimization Plan](optimization_plan.md)** — Phase 1–3 optimization strategy

## Dependencies

- ONNX Runtime 1.17.1 · OpenCV 4.9.0 · MSVC 19.x (C++17)

## Author

Stafford Ho — RSE4018 Capstone Project
