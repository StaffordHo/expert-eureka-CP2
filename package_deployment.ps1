$DeployDir = "OMRON_FHL551_Deployment"
$ZipFile = "OMRON_FHL551_Deployment.zip"

If (Test-Path $DeployDir) { Remove-Item -Recurse -Force $DeployDir }
If (Test-Path $ZipFile) { Remove-Item -Force $ZipFile }

New-Item -ItemType Directory -Path $DeployDir | Out-Null

$FilesToInclude = @(
    "optimized_generic_infer.exe",
    "onnxruntime.dll",
    "onnxruntime_providers_shared.dll",
    "opencv_world490.dll",
    "opencv_videoio_ffmpeg490_64.dll",
    "det.onnx",
    "rec.onnx",
    "yolox_s.onnx",
    "keys.txt",
    "images.txt",
    "images_coco.txt",
    "sample1.jpg",
    "sample2.jpg",
    "sample3.jpg",
    "coco_037777.jpg",
    "coco_252219.jpg",
    "coco_397133.jpg"
)

foreach ($File in $FilesToInclude) {
    if (Test-Path $File) {
        Copy-Item -Path $File -Destination $DeployDir
        Write-Host "Copied $File"
    } else {
        Write-Host "WARNING: Could not find $File" -ForegroundColor Yellow
    }
}

Compress-Archive -Path "$DeployDir\*" -DestinationPath $ZipFile
Write-Host ""
Write-Host "✅ Deployment package successfully created: $ZipFile" -ForegroundColor Green

Remove-Item -Recurse -Force $DeployDir
