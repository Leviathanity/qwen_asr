import wave
import struct
import math
import subprocess
import time
import concurrent.futures
import json
import os

# Create 3 test audio files (different frequencies for variety)
sr = 16000
duration = 3  # 3 seconds each

for idx in range(3):
    n_samples = sr * duration
    data = b''
    freq = 440 + idx * 100
    for i in range(n_samples):
        data += struct.pack('<h', int(500 * math.sin(2 * math.pi * freq * i / sr)))
    
    path = f'/tmp/test_batch_{idx}.wav'
    with wave.open(path, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sr)
        f.writeframes(data)
    print(f"Created {path}", flush=True)

def transcribe(idx):
    start = time.time()
    result = subprocess.run([
        'curl', '-s', '-X', 'POST',
        'http://localhost:8000/v1/audio/transcriptions',
        '-F', 'model=Qwen3-ASR',
        '-F', f'file=@{"/tmp/test_batch_%d.wav" % idx}',
        '-F', 'language=en',
        '-F', 'temperature=0.0',
    ], capture_output=True, text=True, timeout=120)
    elapsed = time.time() - start
    return {
        'idx': idx,
        'elapsed': round(elapsed, 2),
        'status': 'ok' if result.returncode == 0 else 'error',
        'response': result.stdout.strip()[:200],
    }

# Single warmup first
print("Warmup request...", flush=True)
transcribe(0)
print("Warmup done.", flush=True)

# 3 concurrent requests
print("\nStarting 3 concurrent requests...", flush=True)
start_all = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(transcribe, i) for i in range(3)]
    results = [f.result() for f in futures]
total_elapsed = time.time() - start_all

for r in results:
    print(f"  Request {r['idx']}: {r['elapsed']}s - {r['status']}", flush=True)

throughput = 3 / total_elapsed
print(f"\nTotal time: {round(total_elapsed, 2)}s", flush=True)
print(f"Throughput: {round(throughput, 2)} req/s", flush=True)

# Second round
print("\nStarting second round (3 concurrent)...", flush=True)
start_all2 = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    futures2 = [executor.submit(transcribe, i) for i in range(3)]
    results2 = [f.result() for f in futures2]
total_elapsed2 = time.time() - start_all2

for r in results2:
    print(f"  Request {r['idx']}: {r['elapsed']}s - {r['status']}", flush=True)

throughput2 = 3 / total_elapsed2
print(f"\nRound2 time: {round(total_elapsed2, 2)}s", flush=True)
print(f"Round2 throughput: {round(throughput2, 2)} req/s", flush=True)
print(f"Avg throughput: {round((throughput + throughput2) / 2, 2)} req/s", flush=True)
