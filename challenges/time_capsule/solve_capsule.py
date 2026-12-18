# usage: python solve_capsule.py CAPSULE_BIN START_ISO_WITH_OFFSET SPAN_SECONDS
# Brute-forces the sealing millisecond: key = sha256(str(ms))[:16], AES-CBC, file = iv(16) + ct.
import sys, hashlib
from datetime import datetime
from Crypto.Cipher import AES

path, start_iso, span_s = sys.argv[1], sys.argv[2], int(sys.argv[3])
data = open(path, "rb").read()
iv, ct = data[:16], data[16:]
assert len(ct) % 16 == 0 and len(ct) > 0

start_ms = int(datetime.fromisoformat(start_iso).timestamp() * 1000)
print(f"searching {span_s*1000} candidates from {start_ms} ms ({start_iso})")

def printable(b):
    return all(c in (9, 10, 13) or 32 <= c < 127 for c in b)

hits = 0
for ms in range(start_ms, start_ms + span_s * 1000):
    key = hashlib.sha256(str(ms).encode()).digest()[:16]
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
    n = pt[-1]
    if not (1 <= n <= 16) or pt[-n:] != bytes([n]) * n:
        continue
    body = pt[:-n]
    if printable(body):
        hits += 1
        print(f"HIT ms={ms}")
        print(body.decode())
print(f"done, hits={hits}")
