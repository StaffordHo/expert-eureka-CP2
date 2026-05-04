// ONNXInference_opt.cpp
#include "ONNXInference_opt_yoloxopt.h"

#include <stdexcept>
#include <codecvt>
#include <chrono>
#include <iostream>
#include <thread>
#include <algorithm>
#include <numeric> // accumulate

namespace {
#ifdef _WIN32
inline std::wstring to_wpath(const std::string& s){
  return std::wstring_convert<std::codecvt_utf8<wchar_t>>{}.from_bytes(s);
}
#endif
}

ONNXInference::ONNXInference(const std::string& model_path, const Options& opts)
  : model_path_(model_path),
    opts_(opts),
    env_(ORT_LOGGING_LEVEL_WARNING, "ONNXInference"),
    sessionOptions_(),
    session_(nullptr),
    allocator_(),
    memory_info_(Ort::MemoryInfo::CreateCpu(OrtArenaAllocator, OrtMemTypeDefault)) {

  applySessionOptions();
  loadModel(model_path_);
  inspectIO();
}

std::vector<Tensor> ONNXInference::infer(const std::vector<std::vector<float>>& inTensors) {
  // Legacy copy-based impl
  if (!session_) throw std::runtime_error("infer(): session not initialized");
  if (inTensors.size() != input_names_.size())
    throw std::runtime_error("infer(): input count mismatch");

  std::vector<Ort::Value> ortInputs;
  ortInputs.reserve(inTensors.size());

  for (size_t i = 0; i < inTensors.size(); ++i) {
    const auto &st = input_shapes_[i];
    size_t prodKnown = 1; int dyn = 0;
    for (auto d : st) { if (d > 0) prodKnown *= static_cast<size_t>(d); else ++dyn; }

    const size_t blobSz = inTensors[i].size();
    std::vector<int64_t> runShape = st;
    if (dyn > 0) {
      if (prodKnown == 0 || (blobSz % prodKnown) != 0)
        throw std::runtime_error("infer(): cannot infer dynamic dimension");
      size_t fill = blobSz / prodKnown;
      bool filled = false;
      for (auto &d : runShape) { if (d <= 0) { d = static_cast<int64_t>(fill); filled = true; break; } }
      if (!filled) throw std::runtime_error("infer(): internal error");
    } else {
      if (blobSz != prodKnown) throw std::runtime_error("infer(): size mismatch");
    }

    ortInputs.push_back(
      Ort::Value::CreateTensor<float>(
        memory_info_, const_cast<float*>(inTensors[i].data()), blobSz,
        runShape.data(), runShape.size()
      )
    );
  }

  std::vector<const char*> inNames, outNames;
  inNames.reserve(input_names_.size());
  outNames.reserve(output_names_.size());
  for (auto &n : input_names_)  inNames.push_back(n.c_str());
  for (auto &n : output_names_) outNames.push_back(n.c_str());

  const auto t0 = std::chrono::high_resolution_clock::now();
  auto ortOut = session_->Run(
    Ort::RunOptions{nullptr},
    inNames.data(),  ortInputs.data(), static_cast<size_t>(ortInputs.size()),
    outNames.data(), static_cast<size_t>(outNames.size())
  );
  const auto t1 = std::chrono::high_resolution_clock::now();
  const double elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
  // std::cout << "[TIMING] ORT Run took " << elapsed_ms << " ms\n";

  std::vector<Tensor> results;
  results.reserve(ortOut.size());
  for (auto &o : ortOut) {
    Tensor t;
    auto info = o.GetTensorTypeAndShapeInfo();
    t.shape = info.GetShape();
    size_t cnt = info.GetElementCount();
    float* p = o.GetTensorMutableData<float>();
    t.data.assign(p, p + cnt);
    results.push_back(std::move(t));
  }
  return results;
}

// ==== NEW: Zero-Copy Implementation ====

void ONNXInference::prepareBinding() {
  if (!session_) throw std::runtime_error("prepareBinding: session is null");
  binding_ = std::make_unique<Ort::IoBinding>(*session_);
  binding_cache_valid_ = false;
}

void ONNXInference::inferFixed(const std::vector<float*>& inputPtrs, 
                               const std::vector<std::vector<int64_t>>& inputShapes,
                               const std::vector<float*>& outputPtrs,
                               const std::vector<std::vector<int64_t>>& outputShapes) {
  if (!binding_) prepareBinding();
  if (inputPtrs.size() != input_names_.size()) throw std::runtime_error("inferFixed: input count mismatch");
  if (inputShapes.size() != input_names_.size()) throw std::runtime_error("inferFixed: input shape count mismatch");
  if (outputPtrs.size() != output_names_.size()) throw std::runtime_error("inferFixed: output count mismatch");
  if (outputShapes.size() != output_names_.size()) throw std::runtime_error("inferFixed: output shapes mismatch");

  const bool binding_unchanged =
      binding_cache_valid_ &&
      last_input_ptrs_ == inputPtrs &&
      last_output_ptrs_ == outputPtrs &&
      last_input_shapes_ == inputShapes &&
      last_output_shapes_ == outputShapes;

  if (!binding_unchanged) {
    binding_->ClearBoundInputs();
    binding_->ClearBoundOutputs();

    // Rebind only when the fixed-shape zero-copy buffers change.
    for (size_t i = 0; i < inputPtrs.size(); ++i) {
      const auto& shape = inputShapes[i];
      size_t numel = 1;
      for (auto d : shape) {
        if (d <= 0) throw std::runtime_error("inferFixed: input shape must be fixed/resolved (no negatives)");
        numel *= (size_t)d;
      }
      Ort::Value in_tensor = Ort::Value::CreateTensor<float>(memory_info_, inputPtrs[i], numel, shape.data(), shape.size());
      binding_->BindInput(input_names_[i].c_str(), in_tensor);
    }

    for (size_t i = 0; i < outputPtrs.size(); ++i) {
      const auto& shape = outputShapes[i];
      size_t numel = 1;
      for (auto d : shape) {
        if (d <= 0) throw std::runtime_error("inferFixed: output shape must be fixed (no negatives)");
        numel *= (size_t)d;
      }
      Ort::Value out_tensor = Ort::Value::CreateTensor<float>(memory_info_, outputPtrs[i], numel, shape.data(), shape.size());
      binding_->BindOutput(output_names_[i].c_str(), out_tensor);
    }

    last_input_ptrs_ = inputPtrs;
    last_output_ptrs_ = outputPtrs;
    last_input_shapes_ = inputShapes;
    last_output_shapes_ = outputShapes;
    binding_cache_valid_ = true;
  }

  session_->Run(Ort::RunOptions{nullptr}, *binding_);
}

// ==========================================

void ONNXInference::fixDynamicHW(int newH, int newW) {
  for (auto &shp : input_shapes_) {
    if (shp.size() >= 4) {
      if (shp[0] <= 0) shp[0] = 1; // Fix dynamic batch size
      shp[2] = newH;
      shp[3] = newW;
    }
  }
}

void ONNXInference::fixExactInputShape(size_t index, const std::vector<int64_t>& shape) {
  if (index >= input_shapes_.size()) throw std::runtime_error("fixExactInputShape: bad index");
  input_shapes_[index] = shape;
}

void ONNXInference::setThreads(int n){ setIntraOpThreads(n); }
void ONNXInference::setIntraOpThreads(int n){ if(opts_.intra_threads!=n){ opts_.intra_threads=n; markDirtyAndMaybeRebuild(true); } }
void ONNXInference::setInterOpThreads(int n){ if(opts_.inter_threads!=n){ opts_.inter_threads=n; markDirtyAndMaybeRebuild(true); } }
void ONNXInference::setGraphOptimization(GraphOptimizationLevel lvl){ if(opts_.graph_opt!=lvl){ opts_.graph_opt=lvl; markDirtyAndMaybeRebuild(true); } }
void ONNXInference::enableArena(bool on){ if(opts_.enable_arena!=on){ opts_.enable_arena=on; markDirtyAndMaybeRebuild(true); } }
void ONNXInference::enableMemPattern(bool on){ if(opts_.enable_mem_pattern!=on){ opts_.enable_mem_pattern=on; markDirtyAndMaybeRebuild(true); } }
void ONNXInference::useOpenVINO(bool on, const std::string& device){ if(opts_.use_openvino_ep!=on || (on && opts_.openvino_device!=device)){ opts_.use_openvino_ep=on; opts_.openvino_device=device; markDirtyAndMaybeRebuild(true); } }

void ONNXInference::rebuild(){
  binding_.reset(); // Invalidate old binding
  binding_cache_valid_ = false;
  last_input_ptrs_.clear();
  last_output_ptrs_.clear();
  last_input_shapes_.clear();
  last_output_shapes_.clear();
  applySessionOptions();
  loadModel(model_path_);
  inspectIO();
  dirty_ = false;
}

void ONNXInference::warmup(const std::vector<std::vector<float>>& inputs){
  try { (void)infer(inputs); } catch (...) {}
}

void ONNXInference::markDirtyAndMaybeRebuild(bool force){
  dirty_ = true;
  if (force) rebuild();
}

void ONNXInference::applySessionOptions(){
  sessionOptions_ = Ort::SessionOptions();
  sessionOptions_.SetGraphOptimizationLevel(opts_.graph_opt);
  sessionOptions_.SetExecutionMode(ExecutionMode::ORT_SEQUENTIAL);
  sessionOptions_.SetIntraOpNumThreads(std::max(1, opts_.intra_threads));
  sessionOptions_.SetInterOpNumThreads(std::max(1, opts_.inter_threads));
  if (!opts_.enable_arena)      sessionOptions_.DisableCpuMemArena();
  if (!opts_.enable_mem_pattern) sessionOptions_.DisableMemPattern();
  active_provider_ = "CPUExecutionProvider";
#if defined(USE_ORT_OPENVINO_EP)
  if (opts_.use_openvino_ep) {
    OrtSessionOptionsAppendExecutionProvider_OpenVINO(sessionOptions_, opts_.openvino_device.c_str());
    active_provider_ = std::string("OpenVINOExecutionProvider(") + opts_.openvino_device + ")";
  }
#endif
}

void ONNXInference::loadModel(const std::string& model_path) {
#ifdef _WIN32
  std::wstring wpath = to_wpath(model_path);
  session_ = std::make_unique<Ort::Session>(env_, wpath.c_str(), sessionOptions_);
#else
  session_ = std::make_unique<Ort::Session>(env_, model_path.c_str(), sessionOptions_);
#endif
}

void ONNXInference::inspectIO() {
  if (!session_) throw std::runtime_error("inspectIO(): session null");
  size_t nIn = session_->GetInputCount();
  input_names_.resize(nIn); input_shapes_.resize(nIn);
  for (size_t i = 0; i < nIn; ++i) {
    auto np = session_->GetInputNameAllocated(i, allocator_);
    input_names_[i] = np.get();
    input_shapes_[i] = session_->GetInputTypeInfo(i).GetTensorTypeAndShapeInfo().GetShape();
  }
  size_t nOut = session_->GetOutputCount();
  output_names_.resize(nOut); output_shapes_.resize(nOut);
  for (size_t i = 0; i < nOut; ++i) {
    auto np = session_->GetOutputNameAllocated(i, allocator_);
    output_names_[i] = np.get();
    output_shapes_[i] = session_->GetOutputTypeInfo(i).GetTensorTypeAndShapeInfo().GetShape();
  }
}
