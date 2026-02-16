# Document Verification Test Script
# Tests document upload and verification

Write-Host "🧪 Testing Document Verification Service" -ForegroundColor Green
Write-Host ""

# Check if service is running
Write-Host "📡 Checking if service is running..." -ForegroundColor Cyan
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "✅ Service is running: $($health.status)" -ForegroundColor Green
    Write-Host "   Version: $($health.version)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Service is not running! Please start it first." -ForegroundColor Red
    Write-Host "   Run: .\start-service.ps1" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Create a test image file
Write-Host "📄 Creating test medical document..." -ForegroundColor Cyan
$testFile = "E:\health-chain\document-verification-service\test_medical_bill.png"

# Create a simple test image using .NET
Add-Type -AssemblyName System.Drawing
$bitmap = New-Object System.Drawing.Bitmap(800, 600)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.Clear([System.Drawing.Color]::White)
$font = New-Object System.Drawing.Font("Arial", 16)
$brush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::Black)

$graphics.DrawString("MEDICAL REPORT", $font, $brush, 250, 50)
$graphics.DrawString("HealthCare Clinic", $font, $brush, 250, 100)
$graphics.DrawString("Date: 2025-10-29", $font, $brush, 250, 150)
$graphics.DrawString("Patient: John Doe", $font, $brush, 250, 200)
$graphics.DrawString("Total Amount: `$1,250.00", $font, $brush, 250, 250)

$bitmap.Save($testFile, [System.Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose()
$bitmap.Dispose()

Write-Host "✅ Test document created: $testFile" -ForegroundColor Green
Write-Host ""

# Upload document
Write-Host "📤 Uploading document..." -ForegroundColor Cyan

$boundary = [System.Guid]::NewGuid().ToString()
$LF = "`r`n"

$bodyLines = @(
    "--$boundary",
    "Content-Disposition: form-data; name=`"file`"; filename=`"test_medical_bill.png`"",
    "Content-Type: image/png$LF",
    [System.IO.File]::ReadAllBytes($testFile),
    "$LF--$boundary",
    "Content-Disposition: form-data; name=`"claim_id`"$LF",
    "CLM-TEST-001",
    "$LF--$boundary",
    "Content-Disposition: form-data; name=`"document_type`"$LF",
    "medical_bill",
    "$LF--$boundary",
    "Content-Disposition: form-data; name=`"patient_id`"$LF",
    "PAT-001",
    "$LF--$boundary",
    "Content-Disposition: form-data; name=`"consent_given`"$LF",
    "true",
    "$LF--$boundary--$LF"
)

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/upload/document" `
        -Method Post `
        -ContentType "multipart/form-data; boundary=$boundary" `
        -InFile $testFile `
        -Form @{
            claim_id = "CLM-TEST-001"
            document_type = "medical_bill"
            patient_id = "PAT-001"
            consent_given = "true"
        }
    
    Write-Host "✅ Document uploaded successfully!" -ForegroundColor Green
    Write-Host "   Document ID: $($response.document_id)" -ForegroundColor Gray
    Write-Host "   File Hash: $($response.file_hash)" -ForegroundColor Gray
    Write-Host "   Status: $($response.status)" -ForegroundColor Gray
    
    $documentId = $response.document_id
    
} catch {
    Write-Host "❌ Upload failed: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "⏳ Waiting for verification to complete (15 seconds)..." -ForegroundColor Cyan
Start-Sleep -Seconds 15

# Check status
Write-Host ""
Write-Host "🔍 Checking verification status..." -ForegroundColor Cyan

try {
    $status = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/upload/document/$documentId/status" -Method Get
    
    Write-Host "✅ Verification Status Retrieved:" -ForegroundColor Green
    Write-Host "   Document ID: $($status.document_id)" -ForegroundColor Gray
    Write-Host "   Status: $($status.status)" -ForegroundColor Yellow
    Write-Host "   Uploaded At: $($status.uploaded_at)" -ForegroundColor Gray
    Write-Host "   Verified At: $($status.verified_at)" -ForegroundColor Gray
    Write-Host "   Risk Level: $($status.risk_level)" -ForegroundColor Gray
    
} catch {
    Write-Host "⚠️  Status check failed: $_" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "✅ Test Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Next Steps:" -ForegroundColor Cyan
Write-Host "   1. Check logs: .\logs\app.log" -ForegroundColor Gray
Write-Host "   2. View API docs: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host "   3. Check MongoDB for full report" -ForegroundColor Gray
