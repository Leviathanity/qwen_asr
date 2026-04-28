import wave
import subprocess
import time
import concurrent.futures
import json
import os

files = ['/tmp/real_0.wav', '/tmp/real_1.wav', '/tmp/real_2.wav']

# Check each file
for i, f in enumerate(files):
    if os.path.exists(f):
        with wave.open(f, 'r') as w:
            duration = w.getnframes() / w.getframerate()
            print(f"File {i}: {f} - {duration:.1f}s, {w.getnchannels()}ch, {w.getframerate()}Hz", flush=True)
    else:
        print(f"File {i}: {f} - NOT FOUND!", flush=True)

def transcribe(idx):
    fpath = files[idx]
    start = time.time()
    result = subprocess.run([
        'curl', '-s', '-X', 'POST',
        'http://localhost:8000/v1/audio/transcriptions',
        '-F', 'model=Qwen3-ASR',
        '-F', f'file=@{fpath}',
        '-F', 'language=zh',
        '-F', 'temperature=0.0',
    ], capture_output=True, text=True, timeout=120)
    elapsed = time.time() - start
    text = ""
    try:
        resp = json.loads(result.stdout)
        text = resp.get('text', '')
    except:
        text = result.stdout[:200]
    return {'idx': idx, 'elapsed': round(elapsed, 2), 'text': text}

# Single warmup
print("\nWarmup...", flush=True)
r0 = transcribe(0)
print(f"Warmup: {r0['elapsed']}s - text: {r0['text'][:100]}", flush=True)

# 3 concurrent - Round 1
print("\n=== Round 1: 3 concurrent ===", flush=True)
start_all = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(transcribe, i) for i in range(3)]
    results = [f.result() for f in futures]
total_elapsed = time.time() - start_all

for r in results:
    print(f"  Req {r['idx']}: {r['elapsed']}s", flush=True)
    print(f"  Text: {r['text'][:150]}", flush=True)

throughput = 3 / total_elapsed
print(f"Total time: {round(total_elapsed, 2)}s", flush=True)
print(f"Throughput: {round(throughput, 2)} req/s", flush=True)

# 3 concurrent - Round 2
print("\n=== Round 2: 3 concurrent ===", flush=True)
start_all2 = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
    futures2 = [executor.submit(transcribe, i) for i in range(3)]
    results2 = [f.result() for f in futures2]
total_elapsed2 = time.time() - start_all2

for r in results2:
    print(f"  Req {r['idx']}: {r['elapsed']}s", flush=True)
    print(f"  Text: {r['text'][:150]}", flush=True)

throughput2 = 3 / total_elapsed2
print(f"Total time: {round(total_elapsed2, 2)}s", flush=True)
print(f"Throughput: {round(throughput2, 2)} req/s", flush=True)

avg_throughput = (throughput + throughput2) / 2
print(f"\n=== Summary ===", flush=True)
print(f"Avg throughput: {round(avg_throughput, 2)} req/s", flush=True)
print(f"Avg latency: {round(1/avg_throughput if avg_throughput > 0 else 0, 2)}s/req", flush=True)
