@echo off
setlocal

rem ==============================================================================
rem Optimized Build Script for generic_infer_opt.exe (Local Deps)
rem Assumes execution in Visual Studio "Developer Command Prompt" (cl.exe available)
rem ==============================================================================

set WORK_DIR=%~dp0
set DEPS_DIR=%WORK_DIR%deps

rem Paths relative to the script location
set ONNXRUNTIME_DIR=%DEPS_DIR%\onnxruntime
set OPENCV_DIR=%DEPS_DIR%\opencv\build

if not exist "%ONNXRUNTIME_DIR%" (
   echo [ERROR] ONNX Runtime not found at "%ONNXRUNTIME_DIR%". Did you run setup_deps.ps1?
   exit /b 1
)
if not exist "%OPENCV_DIR%" (
   echo [ERROR] OpenCV not found at "%OPENCV_DIR%". Did you run setup_deps.ps1?
   exit /b 1
)

echo [BUILD] Compiling optimized_generic_infer.exe ...
echo [INFO] Using ONNX Runtime: %ONNXRUNTIME_DIR%
echo [INFO] Using OpenCV:       %OPENCV_DIR%

rem Note: opencv_world490.lib might differ based on version (4.9.0 => 490). 
rem We try to detect it or assume 490.
set CV_LIB=opencv_world490.lib

cl /O2 /EHsc /Fe:optimized_generic_infer.exe ^
   main_opt.cpp ONNXInference_opt.cpp ^
   /I "%ONNXRUNTIME_DIR%\include" ^
   /I "%OPENCV_DIR%\include" ^
   /link ^
   /LIBPATH:"%ONNXRUNTIME_DIR%\lib" ^
   /LIBPATH:"%OPENCV_DIR%\x64\vc16\lib" ^
   onnxruntime.lib %CV_LIB%

if %errorlevel% neq 0 (
   echo [ERROR] Build failed.
) else (
   echo [SUCCESS] Created optimized_generic_infer.exe
)
endlocal
