# Capstone References and Evidence Map

## Official Technical References

1. ONNX documentation
   - Home: https://onnx.ai/
   - Intro: https://onnx.ai/onnx/intro/
   - IR specification: https://onnx.ai/onnx/repo-docs/IR.html

2. ONNX Runtime documentation
   - Performance overview: https://onnxruntime.ai/docs/performance/
   - I/O Binding: https://onnxruntime.ai/docs/performance/tune-performance/iobinding.html
   - Graph optimizations: https://onnxruntime.ai/docs/performance/model-optimizations/graph-optimizations.html

3. OpenVINO documentation
   - Documentation home: https://docs.openvino.ai/

4. OMRON product and hardware references
   - OMRON Industrial Automation home: https://www.ia.omron.com/
   - FH Series product family search page: https://www.ia.omron.com/products/category/automation-systems/vision-sensor/

## Local Evidence Sources Used in the Presentation

### Benchmark CSVs
- C:\XSITESITRSE\Y4T2\RSE4018\bench_results.csv
- C:\XSITESITRSE\Y4T2\RSE4018\bench_results_opt.csv
- C:\XSITESITRSE\Y4T2\RSE4018\bench_results_m4.csv
- C:\XSITESITRSE\Y4T2\RSE4018\bench_results_m4_fixed.csv
- C:\XSITESITRSE\Y4T2\RSE4018\bench_results_yolox.csv
- C:\XSITESITRSE\Y4T2\RSE4018\exp_opt0.csv
- C:\XSITESITRSE\Y4T2\RSE4018\exp_opt2.csv
- C:\XSITESITRSE\Y4T2\RSE4018\exp_optALL.csv
- C:\XSITESITRSE\Y4T2\RSE4018\exp_noarena.csv

### Visual Evidence Files
- C:\XSITESITRSE\Y4T2\RSE4018\sample1.jpg
- C:\XSITESITRSE\Y4T2\RSE4018\sample2.jpg
- C:\XSITESITRSE\Y4T2\RSE4018\sample3.jpg
- C:\XSITESITRSE\Y4T2\RSE4018\vis_sample1.jpg
- C:\XSITESITRSE\Y4T2\RSE4018\vis_sample2.jpg
- C:\XSITESITRSE\Y4T2\RSE4018\vis_sample3.jpg
- C:\XSITESITRSE\Y4T2\RSE4018\coco_037777.jpg
- C:\XSITESITRSE\Y4T2\RSE4018\vis_coco_037777.jpg

### Existing Plot Assets
- C:\XSITESITRSE\Y4T2\RSE4018\plot_jitter.png
- C:\XSITESITRSE\Y4T2\RSE4018\plot_m4_failure.png
- C:\XSITESITRSE\Y4T2\RSE4018\plot_tradeoff.png
- C:\XSITESITRSE\Y4T2\RSE4018\optimization_experiments.png

### Generated Evidence Assets
- C:\XSITESITRSE\Y4T2\RSE4018\evidence_v21\latency_trace_measured.png
- C:\XSITESITRSE\Y4T2\RSE4018\evidence_v21\input_variation_measured.png
- C:\XSITESITRSE\Y4T2\RSE4018\evidence_v21\optimization_ablation_measured.png
- C:\XSITESITRSE\Y4T2\RSE4018\evidence_v21\watchdog_overhead_measured.png
- C:\XSITESITRSE\Y4T2\RSE4018\evidence_v21\controller_summary_measured.png

### Deployment and Code Artifacts
- C:\XSITESITRSE\Y4T2\RSE4018\optimized_generic_infer.exe
- C:\XSITESITRSE\Y4T2\RSE4018\main.cpp
- C:\XSITESITRSE\Y4T2\RSE4018\main_opt.cpp
- C:\XSITESITRSE\Y4T2\RSE4018\ONNXInference.cpp
- C:\XSITESITRSE\Y4T2\RSE4018\ONNXInference_opt.cpp
- C:\XSITESITRSE\Y4T2\RSE4018\create_pptx_v23.py
- C:\XSITESITRSE\Y4T2\RSE4018\generate_capstone_v21_assets.py

## Final Report Guidance

- Preserve the distinction between developer-PC benchmark data and FH-L551 deployment validation.
- Reuse the local evidence list as a data provenance appendix in the final report.
- Keep URLs to official documentation in the references section even if they are not cited verbally on slides.
