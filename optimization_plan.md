# Optimization and Documentation Review Plan

## Documentation Verification
Your **Interim Report** is technically sound and aligns well with the project state, but I found a crucial discrepancy in the "V1 Adapter" implementation versus the "Zero-Copy/Determinism" claims.

-   **Claim:** "V1 Adapter" aims for determinism and low jitter.
-   **Reality (in `main.cpp`):** The current code re-allocates `std::vector` buffers (`detBlob`, `boxes`, `quads`) *inside* the inference loop. This causes heap fragmentation and `malloc/free` cycles every frame, which is the exact "V0" behavior you want to avoid.
-   **Gap:** You correctly identified the "Output Copy Gap" (Lack of IO Binding), and addressing this is the correct next step (V2).

## Proposed Optimizations

I propose executing these in three phases, from "Low Hanging Fruit" to "Architectural Change".

### Phase 1: Heap Stability (The "V1" Fix)
**Goal:** Eliminate per-frame heap allocations to stabilize Jitter (IQR).
-   **Actions:**
    -   Hoist `std::vector<float> detBlob`, `decoded_boxes`, and `quads` *outside* the `main.cpp` loop.
    -   Use `std::vector::clear()` and `reserve()` to ensure capacity reuse.
    -   **Benefit:** Immediate reduction in "Allocations per frame" metric (likely from ~14 to near 0).

### Phase 2: True Zero-Copy Output (The "V2" Milestone)
**Goal:** Implement the missing `IO Binding` to write inference results directly to your buffers.
-   **Actions:**
    -   **Update `ONNXInference.cpp`:** Add `inferWithBinding(..., std::vector<Ort::Value>& outputs)`.
    -   Use `Ort::IoBinding` to bind pointers to `detBlob` (input) and pre-allocated output tensors.
    -   **Benefit:** Removes the `memcpy` from ORT internal tensors to your `Tensor` struct.

### Phase 3: Fused Preprocessing
**Goal:** Reduce "Det Preprocess" time.
-   **Actions:**
    -   **Replace `makeBlobCHW`:** Currently uses `cv::split` + `memcpy`.
    -   **New Implementation:** A single fused loop that reads HWC and writes CHW + Normalization in one pass, writing directly into the `detBlob` pointer.
    -   **Benefit:** Reduces memory bandwidth usage by 2-3x during preprocessing.

## Proposed Changes

### [Conversion Adapter]
#### [MODIFY] [ONNXInference.h](file:///c:/XSITESITRSE/Y4T2/RSE4018/ONNXInference.h)
-   Add `std::unique_ptr<Ort::IoBinding> binding_;` to class.
-   Add `prepareBinding()` and `inferFixed()` methods.

#### [MODIFY] [ONNXInference.cpp](file:///c:/XSITESITRSE/Y4T2/RSE4018/ONNXInference.cpp)
-   Implement `IoBinding` logic.

### [Application Harness]
#### [MODIFY] [main.cpp](file:///c:/XSITESITRSE/Y4T2/RSE4018/main.cpp)
-   **Hoist variables:** Move `detBlob`, `boxes`, `scores` to `main()` scope.
-   **Optimize Preprocessing:** Inline the HWC->CHW conversion.
-   **Integrate Binding:** Use the new `IO Binding` API.

## Verification Plan

### Automated Tests
We will use your existing benchmark harness (`main.cpp`) to measure improvements.
1.  **Baseline:** Run `generic_infer.exe` (existing build) for 50 runs. Record P99 and Jitter.
2.  **Phase 1 Test:** Recompile with "Hoisted Vectors". Run 50 runs. Verify Jitter reduction.
3.  **Phase 2 Test:** Implement IO Binding. measure "Ort Run" time.
4.  **Phase 3 Test:** Measure "Pre-process" time.

### Manual Verification
-   **Profiling:** If available, use Visual Studio Profiler to confirm `malloc` calls drop to near zero in the main loop.
-   **Correctness:** Verify `bench_results.csv` CER/WER remains identical.

> [!IMPORTANT]
> I need to know how you build the project. I did not find a `CMakeLists.txt`. Please provide the build command or script (e.g., `build.bat` or VS Solution).
