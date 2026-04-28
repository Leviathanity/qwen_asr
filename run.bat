@echo off
echo Starting Qwen3 ASR with vLLM...

REM Check if model directory exists
if not exist "Qwen3-ASR-1.7B\" (
    echo ERROR: Model directory Qwen3-ASR-1.7B not found!
    exit /b 1
)

REM Start with docker-compose
docker-compose up -d

echo.
echo Qwen3 ASR is starting...
echo API available at http://localhost:8000
echo.
echo Test with:
echo   curl -X POST http://localhost:8000/v1/chat/completions ^
echo     -H "Content-Type: application/json" ^
echo     -d "{ \"model\": \"Qwen3-ASR\", \"messages\": [{ \"role\": \"user\", \"content\": \"Hello\" }] }"
echo.
echo View logs: docker logs -f qwen3-asr
