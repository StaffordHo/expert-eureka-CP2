# Optimization and Documentation Review

- [ ] Analyze current codebase <!-- id: 0 -->
    - [x] Read `ONNXInference.h` and `ONNXInference.cpp` to understand inference logic <!-- id: 1 -->
    - [x] Read `main.cpp` to see how inference is invoked and measured <!-- id: 2 -->
- [x] Review Documentation <!-- id: 3 -->
    - [x] Read `InterimReport.tex` to understand project goals and documented progress <!-- id: 4 -->
    - [x] Synthesize findings from Proposal (if accessible) or infer from Report <!-- id: 5 -->
- [x] Compare Code vs Documentation <!-- id: 6 -->
    - [x] Identify discrepancies between implementation and report <!-- id: 7 -->
    - [x] Verify if "No AVX/AV2" constraint is properly addressed in docs/code <!-- id: 8 -->
- [ ] Propose Optimizations <!-- id: 9 -->
    - [x] Create `implementation_plan.md` for optimization experiments <!-- id: 11 -->
    - [ ] **Optimization 1 (Critical/Easy):** Move `std::vector` allocations outside `main.cpp` loop to ensure O(1) memory behavior. <!-- id: 12 -->
    - [ ] **Optimization 2 (Architecture/Report V2):** Implement `Ort::IoBinding` in `ONNXInference` to remove output copies. <!-- id: 13 -->
    - [ ] **Optimization 3 (Compute):** Optimize `makeBlobCHW` to eliminate `cv::split` and `memcpy` overhead. <!-- id: 14 -->
- [ ] Verify Optimizations <!-- id: 15 -->
    - [x] Install dependencies (ONNX Runtime, OpenCV) <!-- id: 20 -->
    - [ ] Run benchmark with `main_opt.cpp` changes <!-- id: 16 -->
