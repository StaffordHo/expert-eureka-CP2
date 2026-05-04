# setup_deps.ps1
$ErrorActionPreference = "Stop"

$depsDir = Join-Path $PSScriptRoot "deps"
if (-not (Test-Path $depsDir)) { New-Item -ItemType Directory -Force -Path $depsDir | Out-Null }

# --- ONNX Runtime ---
$ortVer = "1.17.1"
$ortZip = "onnxruntime-win-x64-$ortVer.zip"
$ortUrl = "https://github.com/microsoft/onnxruntime/releases/download/v$ortVer/$ortZip"
$ortDest = Join-Path $depsDir "onnxruntime"

if (-not (Test-Path $ortDest)) {
    Write-Host "[INFO] Downloading ONNX Runtime $ortVer..."
    $zipPath = Join-Path $depsDir $ortZip
    Invoke-WebRequest -Uri $ortUrl -OutFile $zipPath
    
    Write-Host "[INFO] Extracting ONNX Runtime..."
    Expand-Archive -Path $zipPath -DestinationPath $depsDir
    
    # Rename for simpler path Access
    # The zip usually contains a folder "onnxruntime-win-x64-1.17.1"
    $extractedFolder = Join-Path $depsDir "onnxruntime-win-x64-$ortVer"
    Rename-Item -Path $extractedFolder -NewName "onnxruntime"
    
    Remove-Item $zipPath
    Write-Host "[INFO] ONNX Runtime installed to $ortDest"
} else {
    Write-Host "[INFO] ONNX Runtime already exists."
}

# --- OpenCV ---
# Using the self-extracting exe is annoying. 
# We'll try to use a trusted NuGet package extract OR search for a zip distribution.
# Official OpenCV releases are .exe (7z sfx). 
# We can use 7z to extract if available, or just rely on '7zip' in powershell if possible? No built-in.
# Alternative: Use "opencv-4.8.0-windows.exe" and run it? It allows CLI extraction.
# opencv-4.X.X-windows.exe -o"path" -y

$ocvVer = "4.9.0"
$ocvExe = "opencv-$ocvVer-windows.exe"
$ocvUrl = "https://github.com/opencv/opencv/releases/download/$ocvVer/$ocvExe"
$ocvDest = Join-Path $depsDir "opencv"

if (-not (Test-Path $ocvDest)) {
    Write-Host "[INFO] Downloading OpenCV $ocvVer (this may take a while)..."
    $exePath = Join-Path $depsDir $ocvExe
    Invoke-WebRequest -Uri $ocvUrl -OutFile $exePath
    
    Write-Host "[INFO] Extracting OpenCV (executing SFX)..."
    # The -o switch specifies output dir. -y is assume yes.
    # Note: OpenCV SFX extracts a "opencv" folder inside the target.
    # So we extract to $depsDir, and it will create $depsDir\opencv
    Start-Process -FilePath $exePath -ArgumentList "-o`"$depsDir`" -y" -Wait -NoNewWindow
    
    # Check if 'build' exists
    if (Test-Path (Join-Path $ocvDest "build")) {
        Write-Host "[INFO] OpenCV installed to $ocvDest"
        Remove-Item $exePath
    } else {
        Write-Error "[ERROR] OpenCV extraction failed or unexpected structure."
    }
} else {
    Write-Host "[INFO] OpenCV already exists."
}

Write-Host "[SUCCESS] All dependencies ready in $depsDir"
