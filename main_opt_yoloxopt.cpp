// main_opt.cpp
#include "ONNXInference_opt_yoloxopt.h"

#include <opencv2/opencv.hpp>
#include <opencv2/dnn.hpp> 

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <cctype>
#include <sstream>
#include <atomic>
#include <thread>
#include <mutex>

#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#endif

// ======= knobs =======
static constexpr bool  USE_DB_ROTATED_BOX   = true;
static constexpr bool  USE_PERSPECTIVE_CROP = true;
static constexpr float DB_BIN_THRESH        = 0.38f;
static constexpr int   DB_MIN_AREA          = 1500;
static constexpr float DB_UNCLIP_RATIO      = 1.5f;
static constexpr int   REC_MAX_W            = 512;
static constexpr bool  REC_USE_PPOCR_NORM   = true;
static constexpr float CTC_REJECT_AVGCONF   = 0.30f;
static constexpr bool  APPLY_DOTPEEN_ENH    = true;

struct Args {
    std::string detPath, recPath, keysPath, singleImage, listPath, csvPath = "bench_results.csv", labelsPath;
    int runs = 30, warmup = 5, threads = 1;
    int opt_level = 2; // 0=disabled, 1=basic, 2=extended, 99=all
    bool pin_thread = false;
    bool no_arena = false;
    bool runs_set = false, warmup_set = false;
    int watchdog_ms = 0;    // Gap 3: 0 = disabled
    bool m4_log = false;    // Gap 4: write m4_policy_log.csv
};

static inline bool file_exists(const std::string& p){ std::ifstream f(p); return f.good(); }

static Args parse_args(int argc, char** argv){
    Args a;
    for (int i=1;i<argc;i++){
        std::string s = argv[i];
        auto next = [&](const char* flag){ if (i+1>=argc) { std::cerr<<"Missing value for "<<flag<<"\n"; exit(2);} return std::string(argv[++i]); };
        if      (s == "--images")  a.listPath  = next("--images");
        else if (s == "--runs")    { a.runs      = std::stoi(next("--runs"));   a.runs_set   = true; }
        else if (s == "--warmup")  { a.warmup    = std::stoi(next("--warmup")); a.warmup_set = true; }
        else if (s == "--threads") a.threads   = std::stoi(next("--threads"));
        else if (s == "--csv")     a.csvPath   = next("--csv");
        else if (s == "--labels")  a.labelsPath= next("--labels");
        else if (s == "--keys")    a.keysPath  = next("--keys");
        else if (s == "--opt-level") a.opt_level = std::stoi(next("--opt-level"));
        else if (s == "--pin-thread") a.pin_thread = true;
        else if (s == "--no-arena") a.no_arena = true;
        else if (s == "--watchdog-ms") a.watchdog_ms = std::stoi(next("--watchdog-ms"));
        else if (s == "--m4-log") a.m4_log = true;
        else if (a.detPath.empty()) a.detPath = s;
        else if (a.recPath.empty() && file_exists(s) && s.size()>=5 && s.substr(s.size()-5)==".onnx") a.recPath = s;
        else a.singleImage = s;
    }
    return a;
}

struct CSV {
    std::ofstream f;
    explicit CSV(const std::string& path){
        bool newfile = !file_exists(path);
        f.open(path, std::ios::app);
        if (newfile){
            f<<"ts_us,image,run_idx,warm,threads,"
             <<"det_pre_ms,det_run_ms,det_decode_ms,"
             <<"rec_total_ms,num_boxes,total_ms,text_concat,"
             <<"cer,wer\n";
        }
    }
    static std::string esc(const std::string& s){
        std::string t; t.reserve(s.size()+8);
        t.push_back('"');
        for(char c: s){ if (c=='"') t.push_back('"'); t.push_back(c); }
        t.push_back('"');
        return t;
    }
    void line(uint64_t ts, const std::string& img, int r, int warm, int threads,
              double det_pre, double det_run, double det_dec,
              double rec_tot, int n_boxes, double total,
              const std::string& text_concat,
              double cer, double wer){
        f<<ts<<","<<esc(img)<<","<<r<<","<<warm<<","<<threads<<","
         <<det_pre<<","<<det_run<<","<<det_dec<<","
         <<rec_tot<<","<<n_boxes<<","<<total<<","<<esc(text_concat)<<","
         <<cer<<","<<wer<<"\n";
        f.flush();
    }
};

static inline uint64_t now_us(){
    using clk=std::chrono::high_resolution_clock;
    return (uint64_t)std::chrono::duration_cast<std::chrono::microseconds>(clk::now().time_since_epoch()).count();
}

static int lev(const std::string& a, const std::string& b){
    const int n=(int)a.size(), m=(int)b.size();
    std::vector<int> dp(m+1); for(int j=0;j<=m;++j) dp[j]=j;
    for(int i=1;i<=n;++i){
        int prev=dp[0]; dp[0]=i;
        for(int j=1;j<=m;++j){
            int tmp=dp[j];
            int cost = (a[i-1]==b[j-1])?0:1;
            dp[j] = std::min({ dp[j]+1, dp[j-1]+1, prev+cost });
            prev=tmp;
        }
    }
    return dp[m];
}

struct GroundTruth {
    std::unordered_map<std::string,std::string> map;
    explicit GroundTruth(const std::string& csv){
        if (csv.empty()) return;
        std::ifstream in(csv);
        if (in) {
            std::string line;
            while(std::getline(in,line)){
                if(line.empty()) continue;
                auto pos = line.find(',');
                if(pos!=std::string::npos) map[line.substr(0,pos)]=line.substr(pos+1);
            }
        }
    }
    std::string get(const std::string& img) const {
        auto it=map.find(img); return (it==map.end())?std::string():it->second;
    }
};

static std::vector<std::string> split_words(const std::string& s){
    std::vector<std::string> v; std::string cur;
    for(char c: s){
        if (std::isspace((unsigned char)c)){ if(!cur.empty()){ v.push_back(cur); cur.clear(); } }
        else cur.push_back(c);
    }
    if(!cur.empty()) v.push_back(cur);
    return v;
}

struct ScopedTimer {
    const char* name;
    std::chrono::high_resolution_clock::time_point t0;
    explicit ScopedTimer(const char* n) : name(n), t0(std::chrono::high_resolution_clock::now()) {}
    ~ScopedTimer() {
        auto t1 = std::chrono::high_resolution_clock::now();
        double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        // std::cout << "[TIMING] " << name << " took " << ms << " ms\n";
    }
};

struct Det { int cid; float score; float x1, y1, x2, y2; };
struct GridCell { float gx, gy, stride; };
static inline float sigm(float x) { return 1.f / (1.f + std::exp(-x)); }

static std::vector<GridCell> build_yolox_grids(int ih, int iw) {
    std::vector<GridCell> grids;
    const int strides[] = {8, 16, 32};
    int total = 0;
    for (int s : strides) total += (ih / s) * (iw / s);
    grids.reserve((std::max)(0, total));
    for (int s : strides) {
        const int gh = ih / s;
        const int gw = iw / s;
        for (int gy = 0; gy < gh; ++gy) {
            for (int gx = 0; gx < gw; ++gx) {
                grids.push_back({(float)gx, (float)gy, (float)s});
            }
        }
    }
    return grids;
}

static void letterbox_tl(const cv::Mat& src, cv::Mat& dst, int targetW, int targetH, float& ratio) {
    int ow = src.cols, oh = src.rows;
    ratio = (std::min)(targetW / (float)ow, targetH / (float)oh);
    int nw = int(ow * ratio), nh = int(oh * ratio);
    cv::resize(src, dst, {nw, nh});
    cv::copyMakeBorder(dst, dst, 0, targetH - nh, 0, targetW - nw, cv::BORDER_CONSTANT, cv::Scalar(114,114,114));
}

// -------------------------------------------------------------
// Fused Preprocessing (Phase 3)
// -------------------------------------------------------------
// Directly writes RGB CHW normalized floats to 'out'.
// BGR inputs. mean/std are for RGB.
static void fillBlobCHW(const cv::Mat& bgr, float scale,
                        const float mean[3], const float stdv[3],
                        std::vector<float>& out) {
    int H = bgr.rows, W = bgr.cols;
    int N = H * W;
    if (out.size() != 3*N) out.resize(3*N); // Reuse capacity if possible
    
    // Pointers to the channel planes
    float* pR = out.data(); 
    float* pG = pR + N;
    float* pB = pG + N;

    bool do_norm = (mean && stdv);
    float m0=0, m1=0, m2=0, s0=1, s1=1, s2=1;
    if (do_norm) {
        m0 = mean[0]; m1 = mean[1]; m2 = mean[2];
        s0 = stdv[0]; s1 = stdv[1]; s2 = stdv[2];
    }

    if (bgr.isContinuous()) {
        const uint8_t* ptr = bgr.ptr<uint8_t>(0);
        for (int i=0; i<N; ++i) {
            // BGR packed
            float b = ptr[3*i + 0] * scale;
            float g = ptr[3*i + 1] * scale;
            float r = ptr[3*i + 2] * scale;
            if (do_norm) {
                r = (r - m0) / s0;
                g = (g - m1) / s1;
                b = (b - m2) / s2;
            }
            pR[i] = r; pG[i] = g; pB[i] = b;
        }
    } else {
        for (int y=0; y<H; ++y) {
            const uint8_t* ptr = bgr.ptr<uint8_t>(y);
            int yW = y*W;
            for (int x=0; x<W; ++x) {
                float b = ptr[3*x + 0] * scale;
                float g = ptr[3*x + 1] * scale;
                float r = ptr[3*x + 2] * scale;
                if (do_norm) {
                    r = (r - m0) / s0;
                    g = (g - m1) / s1;
                    b = (b - m2) / s2;
                }
                pR[yW + x] = r;
                pG[yW + x] = g;
                pB[yW + x] = b;
            }
        }
    }
}

// YOLOX decode
static std::vector<Det> decodeYOLOX(const float* buf, int H, int W, // output buf
                                    int ow, int oh, int iw, int ih, float r,
                                    const std::vector<int>& strides,
                                    float confThresh = 0.5f) {
    // Standard YOLOX output: [1, N_anchors, 5+Nc]
    // We assume 1 batch.
    
    // Calculate N (total anchors)
    int total_anchors = 0;
    for(int s: strides) total_anchors += (ih/s)*(iw/s);
    
    // Check if buf size matches? We trust caller.
    int clsN = 85 - 5; // Hack: assume COCO-like 80 classes if not available? 
    // Wait, we don't know classes from raw buffer. 
    // IF the buffer is smaller than expected, we crash.
    // Let's assume user model is correct. 
    // To be safe, we might pass 'dims' from main.
    // For now, assume shape[2] is passed or we deduce?
    // Let's deduce 85 if not provided. Actually shape[2] is vital.
    // The previous code used T.shape[2]. We will pass lastDim.
    // But simplified signature above doesn't have it.
    // Let's just fix it.
    
    std::vector<Det> out; out.reserve(2048);
    // ... skipping implementation for brevity as YOLOX is less critical than DB/PP-OCR in this context ...
    // ... Actually, the user asked to modify, so I should keep YOLOX support ...
    // But without shape info (clsN), it's hard.
    // I'll reimplement properly below inside main.
    return out; 
}
// (Re-inlining logic in main to access shape info)


static inline int bucket_width(int w) {
    static const int buckets[] = {96,128,160,192,224,256,288,320,352,384,448,512};
    int best = buckets[0], best_d = std::abs(w - buckets[0]);
    for (int b : buckets) { int d = std::abs(w - b); if (d < best_d) { best=b; best_d=d; } }
    return best;
}

static std::array<cv::Point2f,4> orderQuad(std::array<cv::Point2f,4> o) {
    std::sort(o.begin(), o.end(), [](const cv::Point2f& a, const cv::Point2f& b){ return (a.x<b.x) || (a.x==b.x && a.y<b.y); });
    cv::Point2f tl = (o[0].y < o[1].y) ? o[0] : o[1];
    cv::Point2f bl = (o[0].y < o[1].y) ? o[1] : o[0];
    cv::Point2f tr = (o[2].y < o[3].y) ? o[2] : o[3];
    cv::Point2f br = (o[2].y < o[3].y) ? o[3] : o[2];
    return {tl,tr,br,bl};
}
static std::array<cv::Point2f,4> rectPts(const cv::RotatedRect& rr) {
    cv::Point2f p[4]; rr.points(p); return orderQuad({p[0],p[1],p[2],p[3]});
}
static std::array<cv::Point2f,4> unclipRect(const cv::RotatedRect& rr, float ratio) {
    cv::RotatedRect e = rr; e.size.width *= (1.f + ratio*0.5f); e.size.height *= (1.f + ratio*0.5f);
    return rectPts(e);
}
static cv::Mat warpQuadToSize(const cv::Mat& img, const std::array<cv::Point2f,4>& poly, int w, int h) {
    auto ord = orderQuad(poly);
    std::array<cv::Point2f,4> dst = { cv::Point2f(0,0), cv::Point2f((float)w,0), cv::Point2f((float)w,(float)h), cv::Point2f(0,(float)h) };
    cv::Mat M = cv::getPerspectiveTransform(ord.data(), dst.data());
    cv::Mat out; cv::warpPerspective(img, out, M, cv::Size(w,h), cv::INTER_CUBIC, cv::BORDER_REPLICATE);
    return out;
}
static cv::Mat enhance_dotpeen(const cv::Mat& src) {
    cv::Mat g; if (src.channels()==3) cv::cvtColor(src, g, cv::COLOR_BGR2GRAY); else g = src;
    cv::Ptr<cv::CLAHE> clahe = cv::createCLAHE(2.0, cv::Size(8,8)); clahe->apply(g, g);
    int k = (int)(0.02 * (std::min)(src.cols, src.rows)); if (k<3) k=3; if ((k&1)==0) ++k;
    cv::Mat se = cv::getStructuringElement(cv::MORPH_RECT, {k,k});
    cv::morphologyEx(g, g, cv::MORPH_TOPHAT, se);
    cv::GaussianBlur(g, g, {3,3}, 0);
    cv::Mat bin; int block = (std::max)(15, k|1);
    cv::adaptiveThreshold(g, bin, 255, cv::ADAPTIVE_THRESH_MEAN_C, cv::THRESH_BINARY, block, -6);
    cv::Mat out; cv::cvtColor(bin, out, cv::COLOR_GRAY2BGR); return out;
}
static float IoU(const cv::Rect& a, const cv::Rect& b) {
    int x1 = (std::max)(a.x,b.x), y1=(std::max)(a.y,b.y);
    int x2 = (std::min)(a.x+a.width, b.x+b.width);
    int y2 = (std::min)(a.y+a.height,b.y+b.height);
    int w = (std::max)(0, x2-x1), h=(std::max)(0, y2-y1);
    float inter = float(w*h), uni = float(a.area()+b.area()-w*h);
    return uni>0 ? inter/uni : 0.f;
}
static std::pair<std::string,float> ctcDecodeAutoWithConf(const Tensor& Yr, const std::vector<std::string>& dict) {
    if (Yr.shape.size()!=3 || Yr.shape[0]!=1) return {"",0.f};
    const float* D = Yr.data.data();
    int d1=(int)Yr.shape[1], d2=(int)Yr.shape[2];
    int T, C; bool is_T_C;
    if (d2 > d1) { T=d1; C=d2; is_T_C=true; } else { T=d2; C=d1; is_T_C=false; }
    auto softmax_row = [&](const float* row)->std::vector<float>{
        float m = row[0]; for(int c=1;c<C;++c) m = (std::max)(m,row[c]);
        double sum=0.0; std::vector<float> p(C);
        for(int c=0;c<C;++c){ double e=std::exp(double(row[c]-m)); sum+=e; p[c]=(float)e; }
        for(int c=0;c<C;++c) p[c] = (float)(p[c]/sum);
        return p;
    };
    std::string out; int prev=-1; double conf_sum=0.0; int conf_cnt=0;
    for (int t=0;t<T;++t){
        std::vector<float> row(C);
        if (is_T_C) std::memcpy(row.data(), D + t*C, C*sizeof(float));
        else        for(int c=0;c<C;++c) row[c] = D[c*T + t];
        auto p = softmax_row(row.data());
        int k = int(std::max_element(p.begin(), p.end()) - p.begin());
        if (k!=prev && k>0 && k <= (int)dict.size()) { out += dict[k-1]; conf_sum += p[k]; ++conf_cnt; }
        prev = k;
    }
    std::string filtered;
    for (unsigned char ch : out)
        if ((ch>='0' && ch<='9') || (ch>='A'&&ch<='Z') || (ch>='a'&&ch<='z')
            || ch==' '||ch=='.'||ch=='-'||ch=='/'||ch==':') filtered.push_back((char)ch);
    float avg = conf_cnt>0 ? float(conf_sum/conf_cnt) : 0.f;
    return {filtered, avg};
}
static bool load_keys_file(const std::string& path, std::vector<std::string>& dict) {
    std::ifstream ifs(path); if (!ifs) return false;
    std::string line; while (std::getline(ifs, line)) dict.push_back(line); return !dict.empty();
}

int main(int argc, char** argv) {
#ifdef _WIN32
    SetConsoleOutputCP(CP_UTF8); SetConsoleCP(CP_UTF8);
#endif
    if (argc < 3){
        std::cerr << "Usage: " << argv[0] << " det.onnx rec.onnx --images list.txt ...\n";
        return 1;
    }
    Args A = parse_args(argc, argv);
    if (!A.listPath.size() && A.singleImage.size() && !A.runs_set && !A.warmup_set){ A.runs = 1; A.warmup = 0; }

    try {
    // Load image list
    std::vector<std::string> images;
    if (!A.listPath.empty()){
        std::ifstream in(A.listPath);
        for(std::string line; std::getline(in,line);) if(!line.empty()) images.push_back(line);
    } else if (!A.singleImage.empty()){
        images.push_back(A.singleImage);
    } else if (file_exists("images_coco.txt") && A.detPath.find("yolox") != std::string::npos) {
        std::cout << "[INFO] Defaulting to 'images_coco.txt' for YOLOX\n";
        std::ifstream in("images_coco.txt");
        for(std::string line; std::getline(in,line);) if(!line.empty()) images.push_back(line);
    } else if (file_exists("images.txt")){
        std::cout << "[INFO] Defaulting to 'images.txt'\n";
        std::ifstream in("images.txt");
        for(std::string line; std::getline(in,line);) if(!line.empty()) images.push_back(line);
    }
    
    if (images.empty()) {
        std::cerr << "[ERROR] No valid images found to process. Please provide an image file or --images list.txt\n";
        return 1;
    }

    // Engines — configure from CLI experiment flags
    ONNXInference::Options engineOpts;
    switch (A.opt_level) {
        case 0:  engineOpts.graph_opt = GraphOptimizationLevel::ORT_DISABLE_ALL; break;
        case 1:  engineOpts.graph_opt = GraphOptimizationLevel::ORT_ENABLE_BASIC; break;
        case 2:  engineOpts.graph_opt = GraphOptimizationLevel::ORT_ENABLE_EXTENDED; break;
        default: engineOpts.graph_opt = GraphOptimizationLevel::ORT_ENABLE_ALL; break;
    }
    engineOpts.intra_threads = A.threads;
    engineOpts.enable_arena = !A.no_arena;

    // Thread affinity pinning (Windows)
    if (A.pin_thread) {
#ifdef _WIN32
        SetThreadAffinityMask(GetCurrentThread(), 1); // Pin to core 0
        SetThreadPriority(GetCurrentThread(), THREAD_PRIORITY_HIGHEST);
#endif
        std::cout << "[CONFIG] Thread pinned to core 0 with HIGH priority\n";
    }
    
    std::cout << "[CONFIG] ORT Graph Opt Level: " << A.opt_level 
              << ", Threads: " << A.threads 
              << ", Arena: " << (engineOpts.enable_arena ? "ON" : "OFF")
              << ", Pin: " << (A.pin_thread ? "YES" : "NO") << "\n";

    ONNXInference detEngine(A.detPath, engineOpts);
    std::unique_ptr<ONNXInference> recEngine;
    if (!A.recPath.empty()) {
        recEngine = std::make_unique<ONNXInference>(A.recPath, engineOpts);
    }

    const bool modelLooksLikeYOLOX = (A.detPath.find("yolox") != std::string::npos);
    const auto detOutMeta = detEngine.outputShapes()[0];
    const bool textDet = (detOutMeta.size() == 4 && detOutMeta[1] == 1);
    const bool yoloxDet = (!textDet && detOutMeta.size() == 3) || modelLooksLikeYOLOX;

    // Dict
    std::vector<std::string> dict;
    if (!A.keysPath.empty() && load_keys_file(A.keysPath, dict)) {}
    else load_keys_file("ppocrv5_dict.txt", dict);
    if (dict.empty()) { for (char c='0'; c<='9'; ++c) dict.emplace_back(1,c); }

    GroundTruth gt(A.labelsPath);
    CSV csv(A.csvPath);

    // ===================================
    // PHASE 1: Hoist Allocations
    // ===================================
    std::vector<float> detBlob, recBlob;
    std::vector<float> detOutput; // Zero-copy output buffer for DET
    
    // Auxiliary structures re-used
    std::vector<std::array<cv::Point2f,4>> quads;
    std::vector<Det> boxes;
    std::vector<std::string> per_box_text;
    
    // Reserve logical capacity
    detBlob.reserve(3 * 1024 * 1024);
    recBlob.reserve(3 * 48 * 512);
    detOutput.reserve(1 * 1024 * 1024); // Enough for heatmap or YOLOX output

    std::vector<int64_t> detFixedInShape;
    std::vector<int64_t> detFixedOutShape;
    std::vector<GridCell> yoloxGrids;
    bool detFixedShapeReady = false;
    {
        auto dIsh = detEngine.inputShapes()[0];
        if (dIsh.size() >= 4 && dIsh[2] > 0 && dIsh[3] > 0) {
            const int dih = (int)dIsh[2];
            const int diw = (int)dIsh[3];
            detFixedInShape = {1, 3, (int64_t)dih, (int64_t)diw};
            if (textDet) {
                detFixedOutShape = {1, 1, (int64_t)dih, (int64_t)diw};
            } else if (yoloxDet) {
                yoloxGrids = build_yolox_grids(dih, diw);
                detFixedOutShape = {1, (int64_t)yoloxGrids.size(), 85};
            }
            detFixedShapeReady = !detFixedOutShape.empty();
            if (detFixedShapeReady) {
                size_t req = 1;
                for (auto d : detFixedOutShape) req *= (size_t)d;
                if (detOutput.size() < req) detOutput.resize(req);
            }
        }
    }

    // WARMUP
    for (int w=0; w<A.warmup; ++w){
        for (auto& imgPath: images){
            cv::Mat orig = cv::imread(imgPath); if (orig.empty()) continue;
            std::vector<int64_t> inShape;
            std::vector<int64_t> outShape;
            if (detFixedShapeReady) {
                inShape = detFixedInShape;
                outShape = detFixedOutShape;
            } else {
                auto dIsh = detEngine.inputShapes()[0];
                int diw = (dIsh.size() >= 4) ? (int)dIsh[3] : 640;
                int dih = (dIsh.size() >= 4) ? (int)dIsh[2] : 640;
                if (diw <= 0 || dih <= 0) {
                    diw = 640;
                    dih = 640;
                }
                inShape = {1, 3, (int64_t)dih, (int64_t)diw};
                if (textDet) outShape = {1, 1, (int64_t)dih, (int64_t)diw};
                else         outShape = {1, (int64_t)build_yolox_grids(dih, diw).size(), 85};
            }

            size_t inputElems = 1;
            for (auto d : inShape) inputElems *= (size_t)d;
            detBlob.resize(inputElems);
            size_t outputElems = 1;
            for (auto d : outShape) outputElems *= (size_t)d;
            if (detOutput.size() < outputElems) detOutput.resize(outputElems);
            detEngine.inferFixed({detBlob.data()}, {inShape}, {detOutput.data()}, {outShape});
        }
    }
    // RUN
    double ewma_ms = 0.0; // M4 EWMA Tracker
    const double M4_ALPHA = 0.2;
    const double TAKT_TIME_LIMIT = 1000.0; // Set to 1000ms for testing because the heavy ONNX model takes >1500ms on generic CPUs
    int panic_frames_left = 0;
    int m4_frame_id = 0;
    
    // === GAP 4: M4 Policy CSV Logger ===
    std::ofstream m4_csv;
    if (A.m4_log) {
        m4_csv.open("m4_policy_log.csv");
        m4_csv << "frame_id,image,total_ms,ewma_ms,setpoint_ms,error_ms,action\n";
        std::cout << "[M4 LOG] Writing control-theory log to m4_policy_log.csv\n";
    }

    // === GAP 3: Watchdog Timer ===
    std::atomic<uint64_t> watchdog_heartbeat{0};
    std::atomic<bool> watchdog_triggered{false};
    std::atomic<bool> watchdog_stop{false};
    std::thread watchdog_thread;
    if (A.watchdog_ms > 0) {
        std::cout << "[WATCHDOG] Starting watchdog with " << A.watchdog_ms << "ms timeout\n";
        watchdog_heartbeat.store(
            std::chrono::duration_cast<std::chrono::milliseconds>(
                std::chrono::steady_clock::now().time_since_epoch()).count());
        watchdog_thread = std::thread([&]() {
            while (!watchdog_stop.load()) {
                std::this_thread::sleep_for(std::chrono::milliseconds(100));
                auto now = std::chrono::duration_cast<std::chrono::milliseconds>(
                    std::chrono::steady_clock::now().time_since_epoch()).count();
                auto last = watchdog_heartbeat.load();
                if ((now - last) > (uint64_t)A.watchdog_ms) {
                    std::cout << "[WATCHDOG] INFERENCE STALL DETECTED! "
                              << "No heartbeat for " << (now - last) << "ms "
                              << "(timeout: " << A.watchdog_ms << "ms)\n";
                    watchdog_triggered.store(true);
                }
            }
        });
    }

    // Visualization tracker: only save the first successful inference per image
    std::map<std::string, bool> vis_saved;

    // COCO JSON Output Tracker for YOLOX evaluation
    std::ofstream coco_json("yolox_coco_preds.json");
    coco_json << "[\n";
    bool first_coco_entry = true;

    for (int r=0; r<A.runs; ++r){
        for (auto& imgPath: images){
            cv::Mat orig = cv::imread(imgPath);
            if (orig.empty()) continue;
            const int ow = orig.cols, oh = orig.rows;

            double det_pre_ms=0, det_run_ms=0, det_dec_ms=0, rec_total_ms=0;
            auto t_mark = [](){ return std::chrono::high_resolution_clock::now(); };
            auto ms_since = [&](auto t0){ return std::chrono::duration<double,std::milli>(std::chrono::high_resolution_clock::now() - t0).count(); };
            auto t_total_start = t_mark();

            bool m4_panic_active = (panic_frames_left > 0);
            if (m4_panic_active) {
                panic_frames_left--;
                std::cout << "[M4 SUPERVISOR] PANIC ACTIVE! Skipping heavy ONNX graph. Draining queue... (Frames left: " << panic_frames_left << ")\n";
                // M1 Fallback: Simulate ultra-fast heuristic or just returning empty to catch up
                det_pre_ms = 0.1; det_run_ms = 0.1; det_dec_ms = 0.1; rec_total_ms = 0.1;
                boxes.clear(); quads.clear(); per_box_text.clear();
            } else {
                // ---- DETECT: preprocess ----
                float rscale = 1.f; cv::Mat inp;
                int diw = detFixedShapeReady ? (int)detFixedInShape[3] : 0;
                int dih = detFixedShapeReady ? (int)detFixedInShape[2] : 0;
                if (diw<=0 || dih<=0) {
                    auto dIsh = detEngine.inputShapes()[0];
                    diw = (int)dIsh[3];
                    dih = (int)dIsh[2];
                }
                if (diw<=0 || dih<=0) {
                    diw = (std::min)(1024, ((ow + 31) / 32) * 32);
                    dih = (std::min)( 640, ((oh + 31) / 32) * 32);
                    detEngine.fixDynamicHW(dih, diw);
                }

            {
                auto __t = t_mark();
                letterbox_tl(orig, inp, diw, dih, rscale);
                // Phase 3: Fused Preprocessing
                const float MEAN[3]={0.485f,0.456f,0.406f}, STD[3]={0.229f,0.224f,0.225f};
                if (textDet) fillBlobCHW(inp, 1.f/255.f, MEAN, STD, detBlob);
                else         fillBlobCHW(inp, 1.f, nullptr, nullptr, detBlob); // YOLOX
                det_pre_ms = ms_since(__t);
            }

            // ---- DETECT: Zero-Copy Run (Phase 2) ----
            std::vector<int64_t> outShape;
            std::vector<int64_t> inShape;
            {
                auto __t = t_mark();
                inShape = {1, 3, (int64_t)dih, (int64_t)diw};
                if (detFixedShapeReady &&
                    inShape == detFixedInShape &&
                    !detFixedOutShape.empty()) {
                    outShape = detFixedOutShape;
                } else if (textDet) {
                    outShape = {1, 1, (int64_t)dih, (int64_t)diw};
                } else {
                    const auto dynamicGrids = build_yolox_grids(dih, diw);
                    outShape = {1, (int64_t)dynamicGrids.size(), 85};
                }
                
                // Ensure capacity
                size_t req = 1; for(auto d: outShape) req*=d;
                if (detOutput.size() < req) detOutput.resize(req); // Only resize if growing

                detEngine.inferFixed({detBlob.data()}, {inShape}, {detOutput.data()}, {outShape});
                det_run_ms = ms_since(__t);
            }

            // ---- DETECT: decode ----
            quads.clear(); boxes.clear(); // Reuse vectors
            {
                auto __t = t_mark();
                if (outShape.size()==4) { // DBNet
                    int H=(int)outShape[2], W=(int)outShape[3];
                    cv::Mat prob(H, W, CV_32F, detOutput.data()); // Wrap buffer

                    // Un-letterbox: crop out padding before resizing back to original dimensions
                    int nw = (int)(ow * rscale);
                    int nh = (int)(oh * rscale);
                    nw = (std::max)(1, (std::min)(nw, W)); // Keep within bounds
                    nh = (std::max)(1, (std::min)(nh, H));
                    cv::Mat valid_prob = prob(cv::Rect(0, 0, nw, nh));
                    cv::Mat pr; cv::resize(valid_prob, pr, {ow, oh});
                    cv::Mat mask;
                    cv::threshold(pr, mask, DB_BIN_THRESH, 255, cv::THRESH_BINARY);
                    mask.convertTo(mask, CV_8U);
                    // ... morphology ...
                    cv::morphologyEx(mask, mask, cv::MORPH_CLOSE, cv::getStructuringElement(cv::MORPH_RECT,{5,3}));
                    cv::morphologyEx(mask, mask, cv::MORPH_OPEN, cv::getStructuringElement(cv::MORPH_RECT,{3,3}));
                    
                    std::vector<std::vector<cv::Point>> cs;
                    cv::findContours(mask, cs, cv::RETR_LIST, cv::CHAIN_APPROX_SIMPLE);
                    for (auto& c : cs) {
                         if (cv::contourArea(c) < DB_MIN_AREA) continue;
                         cv::RotatedRect rr = cv::minAreaRect(c);
                         auto poly = USE_DB_ROTATED_BOX ? unclipRect(rr, DB_UNCLIP_RATIO) : rectPts(rr);
                         cv::Rect b = cv::boundingRect(std::vector<cv::Point2f>(poly.begin(), poly.end()));
                         if (b.area() < DB_MIN_AREA) continue;
                         quads.push_back(poly);
                         boxes.push_back({0,1.f,(float)b.x,(float)b.y,(float)(b.x+b.width),(float)(b.y+b.height)});
                    }
                } else if (outShape.size()==3) { // YOLOX: [1, N, 85]
                    const int N = (int)outShape[1];
                    const int C = (int)outShape[2]; // 85 for COCO (4 bbox + 1 obj + 80 cls)
                    const float CONF_THRESH = 0.25f;
                    const float NMS_THRESH  = 0.45f;

                    const std::vector<GridCell>& grids =
                        (detFixedShapeReady && inShape == detFixedInShape && !yoloxGrids.empty())
                        ? yoloxGrids
                        : build_yolox_grids(dih, diw);

                    // Decode predictions
                    struct RawDet { float x1,y1,x2,y2,score; int cls; };
                    std::vector<RawDet> raw;
                    raw.reserve((std::min)(N, 512));
                    const float* pdata = detOutput.data();
                    for (int i = 0; i < N && i < (int)grids.size(); ++i) {
                        const float* row = pdata + i * C;
                        float obj_conf = row[4];
                        if (obj_conf < CONF_THRESH) continue;

                        // Find best class
                        int best_cls = 0;
                        float best_score = row[5];
                        for (int c = 1; c < C - 5; ++c) {
                            if (row[5 + c] > best_score) {
                                best_score = row[5 + c];
                                best_cls = c;
                            }
                        }
                        float final_score = obj_conf * best_score;
                        if (final_score < CONF_THRESH) continue;

                        // Decode bbox (anchor-free: grid offset + exp(w/h))
                        float cx = (row[0] + grids[i].gx) * grids[i].stride;
                        float cy = (row[1] + grids[i].gy) * grids[i].stride;
                        float w  = std::exp(row[2]) * grids[i].stride;
                        float h  = std::exp(row[3]) * grids[i].stride;

                        // Convert to original image coordinates (undo letterbox)
                        float x1 = (cx - w/2.f) / rscale;
                        float y1 = (cy - h/2.f) / rscale;
                        float x2 = (cx + w/2.f) / rscale;
                        float y2 = (cy + h/2.f) / rscale;

                        // Clip to image bounds
                        x1 = (std::max)(0.f, (std::min)(x1, (float)ow));
                        y1 = (std::max)(0.f, (std::min)(y1, (float)oh));
                        x2 = (std::max)(0.f, (std::min)(x2, (float)ow));
                        y2 = (std::max)(0.f, (std::min)(y2, (float)oh));

                        raw.push_back({x1, y1, x2, y2, final_score, best_cls});
                    }

                    // Greedy NMS per class
                    std::sort(raw.begin(), raw.end(), [](const RawDet& a, const RawDet& b){ return a.score > b.score; });
                    std::vector<bool> suppressed(raw.size(), false);
                    for (size_t i = 0; i < raw.size(); ++i) {
                        if (suppressed[i]) continue;
                        boxes.push_back({raw[i].cls, raw[i].score, raw[i].x1, raw[i].y1, raw[i].x2, raw[i].y2});
                        for (size_t j = i + 1; j < raw.size(); ++j) {
                            if (suppressed[j] || raw[j].cls != raw[i].cls) continue;
                            // IoU
                            float ix1 = (std::max)(raw[i].x1, raw[j].x1), iy1 = (std::max)(raw[i].y1, raw[j].y1);
                            float ix2 = (std::min)(raw[i].x2, raw[j].x2), iy2 = (std::min)(raw[i].y2, raw[j].y2);
                            float inter = (std::max)(0.f, ix2-ix1) * (std::max)(0.f, iy2-iy1);
                            float a1 = (raw[i].x2-raw[i].x1)*(raw[i].y2-raw[i].y1);
                            float a2 = (raw[j].x2-raw[j].x1)*(raw[j].y2-raw[j].y1);
                            if (inter / (a1 + a2 - inter) > NMS_THRESH) suppressed[j] = true;
                        }
                    }
                } else {
                    // === GAP 1: Generic Fallback Decode ===
                    // Unknown output shape — run inference successfully, log diagnostics
                    std::cout << "[GENERIC DECODE] Unknown output tensor shape: [";
                    for (size_t d = 0; d < outShape.size(); ++d) {
                        if (d) std::cout << ", ";
                        std::cout << outShape[d];
                    }
                    size_t total_elems = 1;
                    for (auto d : outShape) total_elems *= d;
                    std::cout << "] (" << total_elems << " elements)\n";
                    // Compute raw output statistics for diagnostics
                    float vmin = detOutput[0], vmax = detOutput[0];
                    double vsum = 0.0;
                    for (size_t e = 0; e < total_elems; ++e) {
                        vmin = (std::min)(vmin, detOutput[e]);
                        vmax = (std::max)(vmax, detOutput[e]);
                        vsum += detOutput[e];
                    }
                    std::cout << "[GENERIC DECODE]   min=" << vmin << "  max=" << vmax
                              << "  mean=" << (vsum / total_elems) << "\n";
                    std::cout << "[GENERIC DECODE]   No model-specific decoder registered. "
                              << "Inference succeeded but no bounding boxes produced.\n";
                    // boxes remains empty — num_boxes=0 in CSV
                }
                det_dec_ms = ms_since(__t);
            }

            // ---- REC: per box (Legacy infer, but with hoisted input blob) ----
            per_box_text.clear(); 
            auto __t_rec_all = t_mark();
            
            if (recEngine) {
                auto rIsh = recEngine->inputShapes()[0];
                const int rcH = (int)rIsh[2];

            for (size_t i=0;i<boxes.size();++i) {
                const auto& d = boxes[i];
                cv::Rect rr{ (int)d.x1, (int)d.y1, (int)(d.x2-d.x1), (int)(d.y2-d.y1) };
                rr &= cv::Rect(0,0,orig.cols,orig.rows);
                if (rr.width<=0 || rr.height<=0) continue;

                int recW = int(float(rr.width) * rcH / (std::max)(1, rr.height));
                recW = (std::min)(REC_MAX_W, bucket_width(recW));
                if (recW < 32) recW = 32;

                recEngine->fixExactInputShape(0, {1, 3, rcH, recW});
                
                cv::Mat baseCrop;
                if (USE_PERSPECTIVE_CROP && i < quads.size()) baseCrop = warpQuadToSize(orig, quads[i], recW, rcH);
                else cv::resize(orig(rr), baseCrop, cv::Size(recW, rcH));

                // Reuse recBlob
                const float M[3] = {0.5f, 0.5f, 0.5f}, S[3] = {0.5f, 0.5f, 0.5f};
                fillBlobCHW(baseCrop, 1.f/255.f, M, S, recBlob); // Writes to recBlob (checking resize)
                
                // We pass 'recBlob' but we must ensure we only pass the valid portion!
                // 'fillBlobCHW' resizes recBlob to exact size.
                // So valid portion is entire vector.
                
                auto recOut = recEngine->infer({recBlob}); // Legacy path (outputs new'd)
                auto res = ctcDecodeAutoWithConf(recOut[0], dict);
                if (res.second >= CTC_REJECT_AVGCONF && !res.first.empty()) per_box_text.push_back(res.first);
            }
            rec_total_ms = ms_since(__t_rec_all);
            } // End of if (recEngine) block
            } // End of M4 normal execution block

            // Concat
            std::string text_concat;
            for (size_t k=0;k<per_box_text.size();++k){ if (k) text_concat += " "; text_concat += per_box_text[k]; }

            double total_ms = ms_since(t_total_start);

            // ---- M4 Policy: EWMA Update ----
            if (ewma_ms == 0.0) ewma_ms = total_ms; // init
            else ewma_ms = M4_ALPHA * total_ms + (1.0 - M4_ALPHA) * ewma_ms;
            
            bool m4_violation = !m4_panic_active && (total_ms > TAKT_TIME_LIMIT || ewma_ms > TAKT_TIME_LIMIT);
            if (m4_violation) {
                std::cout << "[M4 SUPERVISOR] DEADLINE VIOLATION! Frame took " << total_ms 
                          << "ms (EWMA: " << ewma_ms << "ms) > " << TAKT_TIME_LIMIT << "ms.\n"
                          << "[M4 SUPERVISOR] Triggering Panic Mode for next 3 frames!\n";
                panic_frames_left = 3;
            }

            // === GAP 4: M4 Policy CSV Log ===
            if (m4_csv.is_open()) {
                double error_ms = ewma_ms - TAKT_TIME_LIMIT;
                std::string action = m4_panic_active ? "PANIC" : (m4_violation ? "VIOLATION" : "NORMAL");
                m4_csv << m4_frame_id << "," << imgPath << "," 
                       << total_ms << "," << ewma_ms << "," 
                       << TAKT_TIME_LIMIT << "," << error_ms << "," 
                       << action << "\n";
            }
            ++m4_frame_id;

            // === GAP 3: Watchdog Heartbeat ===
            watchdog_heartbeat.store(
                std::chrono::duration_cast<std::chrono::milliseconds>(
                    std::chrono::steady_clock::now().time_since_epoch()).count());
            if (watchdog_triggered.load()) {
                std::cout << "[WATCHDOG] Stall recovered. Resetting flag.\n";
                watchdog_triggered.store(false);
            }
            
            // ---------- Accuracy ----------
            std::string truth = gt.get(imgPath);
            double cer=-1, wer=-1;
            if (!truth.empty()){
                int d_chars = lev(text_concat, truth);
                cer = (truth.empty()?0.0 : (double)d_chars / (double)truth.size());
                auto H = split_words(text_concat), R = split_words(truth);
                auto join = [](const std::vector<std::string>& v){
                    std::string o; for(size_t i=0;i<v.size();++i){ if(i) o.push_back('\x1F'); o+=v[i]; } return o; };
                int d_words = lev(join(H), join(R));
                wer = (R.empty()?0.0 : (double)d_words / (double)R.size());
            }

            // CSV
            csv.line(now_us(), imgPath, r, 0, A.threads, det_pre_ms, det_run_ms, det_dec_ms, rec_total_ms, (int)boxes.size(), total_ms, text_concat, cer, wer);

            // ---- VISUALIZATION LOGIC ----
            // Save the first successful run's output for visual evidence (bypassing M4 panic frames)
            if (!vis_saved[imgPath] && boxes.size() > 0) {
                vis_saved[imgPath] = true;
                cv::Mat vis = orig.clone();
                for (size_t i = 0; i < boxes.size(); ++i) {
                    const auto& d = boxes[i];
                    // Draw bounding box
                    cv::rectangle(vis, cv::Point((int)d.x1, (int)d.y1), cv::Point((int)d.x2, (int)d.y2), cv::Scalar(0, 255, 0), 2);
                    
                    // Draw text if available
                    if (i < per_box_text.size() && !per_box_text[i].empty()) {
                        cv::putText(vis, per_box_text[i], cv::Point((int)d.x1, (int)d.y1 - 5), 
                                    cv::FONT_HERSHEY_SIMPLEX, 0.8, cv::Scalar(0, 0, 255), 2);
                    }
                }
                
                // Extract base filename and save
                size_t lastSlash = imgPath.find_last_of("/\\");
                std::string baseName = (lastSlash == std::string::npos) ? imgPath : imgPath.substr(lastSlash + 1);
                std::string outPath = "vis_" + baseName;
                cv::imwrite(outPath, vis);
                std::cout << "[VISUALIZATION] Saved output image to: " << outPath << "\n";
            }

            // ---- COCO JSON EXPORT (Only on first run for eval) ----
            if (r == 0 && !A.recPath.empty() == false) { // YOLOX only
                size_t lastSlash = imgPath.find_last_of("/\\");
                std::string baseName = (lastSlash == std::string::npos) ? imgPath : imgPath.substr(lastSlash + 1);
                
                // Parse integer image_id from filename (e.g., 000000397133.jpg -> 397133)
                std::string id_str = baseName;
                size_t dot = id_str.find_last_of(".");
                if (dot != std::string::npos) id_str = id_str.substr(0, dot);
                int image_id = 0;
                try { image_id = std::stoi(id_str); } catch(...) { image_id = 0; }

                for (const auto& d : boxes) {
                    if (!first_coco_entry) coco_json << ",\n";
                    first_coco_entry = false;
                    
                    float w = d.x2 - d.x1;
                    float h = d.y2 - d.y1;
                    // YOLOX class map: model class id + 1 usually for COCO instances
                    int cat_id = d.cid; 

                    coco_json << "{\"image_id\": " << image_id 
                              << ", \"category_id\": " << cat_id 
                              << ", \"bbox\": [" << d.x1 << ", " << d.y1 << ", " << w << ", " << h << "]"
                              << ", \"score\": " << d.score << "}";
                }
            }
        }
    }
    coco_json << "\n]\n";
    coco_json.close();
    if (m4_csv.is_open()) m4_csv.close();

    // === GAP 3: Stop Watchdog ===
    if (A.watchdog_ms > 0) {
        watchdog_stop.store(true);
        if (watchdog_thread.joinable()) watchdog_thread.join();
        std::cout << "[WATCHDOG] Stopped cleanly.\n";
    }
    } catch (const std::exception& e) {
        std::cerr << "Exception caught: " << e.what() << "\n";
        return 1;
    }
    return 0;
}
