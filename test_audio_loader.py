import io
import sys
import traceback

# Test loading with soundfile directly
try:
    import soundfile as sf
    with sf.SoundFile('/tmp/test3.wav') as f:
        print(f"soundfile: sr={f.samplerate}, channels={f.channels}, frames={f.frames}")
        y = f.read(dtype="float32", always_2d=False).T
        print(f"read: shape={y.shape}, min={y.min()}, max={y.max()}", flush=True)
except Exception as e:
    print(f"soundfile error: {e}", flush=True)
    traceback.print_exc()

# Test loading with PyAV  
try:
    import av
    with av.open('/tmp/test3.wav') as container:
        stream = container.streams.audio[0]
        print(f"pyav: sr={stream.rate}, channels={stream.channels}", flush=True)
except Exception as e:
    print(f"pyav error: {e}", flush=True)
    traceback.print_exc()

# Test the actual vllm load_audio function
try:
    from vllm.multimodal.media.audio import load_audio
    with io.BytesIO(open('/tmp/test3.wav', 'rb').read()) as buf:
        y, sr = load_audio(buf, sr=16000)
        print(f"vllm load_audio: sr={sr}, shape={y.shape}", flush=True)
except Exception as e:
    print(f"vllm load_audio error: {e}", flush=True)
    traceback.print_exc()
