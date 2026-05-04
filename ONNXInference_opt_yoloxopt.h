#pragma once
#include <string>
#include <vector>
#include <memory>
#include <unordered_map>

#ifndef ORT_API_VERSION
#  define ORT_API_VERSION 17
#endif

#include <onnxruntime_cxx_api.h>

#if defined(USE_ORT_OPENVINO_EP)
#  include "onnxruntime_openvino_provider_factory.h"
#endif

struct Tensor {
  std::vector<int64_t> shape;
  std::vector<float>   data;
};

class ONNXInference {
public:
  struct Options {
    int  intra_threads = 1;
    int  inter_threads = 1;
    GraphOptimizationLevel graph_opt = GraphOptimizationLevel::ORT_ENABLE_EXTENDED;
    bool enable_arena      = true;
    bool enable_mem_pattern= true;
    bool        use_openvino_ep = false;
    std::string openvino_device = "CPU";
  };

  explicit ONNXInference(const std::string& model_path,
                         const Options& opts = Options{});

  // Legacy
  std::vector<Tensor> infer(const std::vector<std::vector<float>>& input_tensors);

  // ---- Zero-Copy Interfaces ---------------------------------------
  void prepareBinding();

  // outputShapes: MUST be provided if the model has dynamic outputs. 
  // Contains the exact shape of the pre-allocated outputPtrs buffers.
  void inferFixed(const std::vector<float*>& inputPtrs, 
                  const std::vector<std::vector<int64_t>>& inputShapes,
                  const std::vector<float*>& outputPtrs,
                  const std::vector<std::vector<int64_t>>& outputShapes);

  // ---- Shape management ------------------------------------------------
  void fixDynamicHW(int newH, int newW);
  void fixExactInputShape(size_t index, const std::vector<int64_t>& shape);

  // ---- Runtime tuning --------------------------------------------------
  void setThreads(int n); 
  void setIntraOpThreads(int n);
  void setInterOpThreads(int n);
  void setGraphOptimization(GraphOptimizationLevel lvl);
  void enableArena(bool on);
  void enableMemPattern(bool on);
  void useOpenVINO(bool on, const std::string& device = "CPU");
  void rebuild();
  void warmup(const std::vector<std::vector<float>>& input_tensors);

  // ---- Introspection ---------------------------------------------------
  const std::vector<std::string>&            inputNames()   const { return input_names_; }
  const std::vector<std::vector<int64_t>>&   inputShapes()  const { return input_shapes_; }
  const std::vector<std::string>&            outputNames()  const { return output_names_; }
  const std::vector<std::vector<int64_t>>&   outputShapes() const { return output_shapes_; }

  std::string activeProvider() const { return active_provider_; }

private:
  void loadModel(const std::string& model_path);
  void inspectIO();
  void applySessionOptions();
  void markDirtyAndMaybeRebuild(bool force=false);

  std::string   model_path_;
  Options       opts_;
  bool          dirty_ = false;

  Ort::Env                          env_;
  Ort::SessionOptions               sessionOptions_;
  std::unique_ptr<Ort::Session>     session_;
  Ort::AllocatorWithDefaultOptions  allocator_;
  Ort::MemoryInfo                   memory_info_{Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault)};

  std::unique_ptr<Ort::IoBinding>   binding_;
  bool                              binding_cache_valid_ = false;
  std::vector<float*>               last_input_ptrs_;
  std::vector<float*>               last_output_ptrs_;
  std::vector<std::vector<int64_t>> last_input_shapes_;
  std::vector<std::vector<int64_t>> last_output_shapes_;

  std::vector<std::string>             input_names_;
  std::vector<std::vector<int64_t>>    input_shapes_;
  std::vector<std::string>             output_names_;
  std::vector<std::vector<int64_t>>    output_shapes_;

  std::string active_provider_ = "CPUExecutionProvider";
};
