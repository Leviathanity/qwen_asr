Write-Host "Starting Qwen3 ASR with vLLM..." -ForegroundColor Green

if (-not (Test-Path "Qwen3-ASR-1.7B")) {
    Write-Host "ERROR: Model directory Qwen3-ASR-1.7B not found!" -ForegroundColor Red
    exit 1
}

docker-compose up -d

Write-Host ""
Write-Host "Qwen3 ASR is starting..." -ForegroundColor Green
Write-Host "API available at http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Test transcription with:"
Write-Host '  curl -X POST http://localhost:8000/v1/audio/transcriptions \'
Write-Host '    -F "model=Qwen3-ASR" \'
Write-Host '    -F "file=@audio.wav" \'
Write-Host '    -F "response_format=text"'
Write-Host ""
Write-Host "View logs: docker logs -f qwen3-asr"
