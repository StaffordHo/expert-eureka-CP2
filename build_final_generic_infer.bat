@echo off
setlocal

rem ==============================================================================
rem Build Script for final_generic_infer.exe using copied optimization sources
rem Assumes execution in Visual Studio "Developer Command Prompt" (cl.exe available)
rem ==============================================================================

set WORK_DIR=%~dp0
set DEPS_DIR=%WORK_DIR%deps

set ONNXRUNTIME_DIR=%DEPS_DIR%\onnxruntime
set OPENCV_DIR=%DEPS_DIR%\opencv\build

if not exist "%ONNXRUNTIME_DIR%" (
   echo [ERROR] ONNX Runtime not found at "%ONNXRUNTIME_DIR%".
   exit /b 1
)
if not exist "%OPENCV_DIR%" (
   echo [ERROR] OpenCV not found at "%OPENCV_DIR%".
   exit /b 1
)

echo [BUILD] Compiling final_generic_infer.exe ...
echo [INFO] Using ONNX Runtime: %ONNXRUNTIME_DIR%
echo [INFO] Using OpenCV:       %OPENCV_DIR%

set CV_LIB=opencv_world490.lib

cl /O2 /EHsc /Fe:final_generic_infer.exe ^
   main_opt_yoloxopt.cpp ONNXInference_opt_yoloxopt.cpp ^
   /I "%ONNXRUNTIME_DIR%\include" ^
   /I "%OPENCV_DIR%\include" ^
   /link ^
   /LIBPATH:"%ONNXRUNTIME_DIR%\lib" ^
   /LIBPATH:"%OPENCV_DIR%\x64\vc16\lib" ^
   onnxruntime.lib %CV_LIB%

if %errorlevel% neq 0 (
   echo [ERROR] Build failed.
   exit /b %errorlevel%
) else (
   echo [SUCCESS] Created final_generic_infer.exe
)

endlocal
