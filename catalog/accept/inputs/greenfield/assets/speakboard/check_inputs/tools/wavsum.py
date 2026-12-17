"""wavsum.py FILE.wav : rate, number of samples and a checksum of the samples (so that the way the header is written does not matter)"""
import sys, wave, hashlib
try:
    w = wave.open(sys.argv[1]); d = w.readframes(w.getnframes())
    print(f'{w.getframerate()} Hz, {w.getnchannels()} channel, {w.getsampwidth() * 8} bit, {len(d) // w.getsampwidth()} samples, {hashlib.sha256(d).hexdigest()[:20]}')
except (OSError, EOFError, wave.Error) as e: print('no recording that can be read:', e)
