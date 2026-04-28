import wave
import struct
import math
import subprocess
import sys

# Create a proper audio file (3 seconds)
sr = 16000
duration = 3
n_samples = sr * duration
data = b''
for i in range(n_samples):
    data += struct.pack('<h', int(1000 * math.sin(2 * math.pi * 440 * i / sr)))

wav_path = '/tmp/test3.wav'
with wave.open(wav_path, 'w') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(sr)
    f.writeframes(data)

print(f"Created {wav_path}: {duration}s, {n_samples} samples", flush=True)

# Test via curl
result = subprocess.run([
    'curl', '-s', '-X', 'POST',
    'http://localhost:8000/v1/audio/transcriptions',
    '-F', 'model=Qwen3-ASR',
    '-F', f'file=@{wav_path}',
    '-F', 'language=en'
], capture_output=True, text=True)
print("Response:", result.stdout, flush=True)
if result.stderr:
    print("Stderr:", result.stderr[:500], flush=True)
