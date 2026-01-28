# AeroGuard Test Runner
# Runs end-to-end tests with proper setup

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AeroGuard End-to-End Test Suite" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if API server is running
Write-Host "Checking API server..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:8000/health" -Method GET -TimeoutSec 2 -ErrorAction Stop
    Write-Host "✓ API server is running" -ForegroundColor Green
} catch {
    Write-Host "✗ API server is not running!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please start the API server first:" -ForegroundColor Yellow
    Write-Host "  cd packages\api" -ForegroundColor White
    Write-Host "  .\.venv\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host "  uvicorn main:app --host 127.0.0.1 --port 8000" -ForegroundColor White
    Write-Host ""
    exit 1
}

# Check if test dependencies are installed
Write-Host "Checking test dependencies..." -ForegroundColor Yellow
$pipList = pip list 2>&1
if ($pipList -notmatch "pytest") {
    Write-Host "✗ pytest not installed" -ForegroundColor Red
    Write-Host "Installing test dependencies..." -ForegroundColor Yellow
    pip install -r requirements-test.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "✓ Test dependencies installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "Running tests..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Run tests
pytest tests\test_e2e.py -v -s

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "✓ All tests passed!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "✗ Some tests failed" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "See TESTING.md for troubleshooting guidance" -ForegroundColor Yellow
}

exit $LASTEXITCODE
