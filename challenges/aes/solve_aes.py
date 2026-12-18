#!/usr/bin/env python3
# Breaks "constant-time AES" where the S-box's nonlinear GF(2^8) inversion step
# was removed, leaving sbox(x) = x ^ rotl(x,1) ^ rotl(x,2) ^ rotl(x,3) ^ rotl(x,4) ^ 0x63 -
# a pure GF(2)-linear/affine function. Every other stage (ShiftRows, MixColumns,
# AddRoundKey, key schedule) is also linear/affine, so for a FIXED key the whole
# cipher reduces to: ciphertext = A . plaintext XOR D(key), where A is a fixed
# 128x128 GF(2) matrix that does NOT depend on the key at all.
#
# 1. Build A using an arbitrary throwaway key (bit-flip method).
# 2. Recover D from the known memo.txt / memo.txt.enc pair (same real key as vault).
# 3. Decrypt vault.txt.enc with P = A^-1 . (C XOR D). No key recovery needed.
import importlib.util

spec = importlib.util.spec_from_file_location("ctaes", "ctaes.py")
ctaes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ctaes)


def bytes_to_bits(b):
    return [(byte >> i) & 1 for byte in b for i in range(8)]


def bits_to_bytes(bits):
    out = bytearray(16)
    for i, bit in enumerate(bits):
        if bit:
            out[i // 8] |= (1 << (i % 8))
    return bytes(out)


def apply_matrix(M, bits):
    out = []
    for row in M:
        v = 0
        for coef, bit in zip(row, bits):
            if coef and bit:
                v ^= 1
        out.append(v)
    return out


rk = ctaes.expand_key(bytes(16))
base_bits = bytes_to_bits(ctaes.encrypt_block(bytes(16), rk))
columns = []
for i in range(128):
    p = bytearray(16)
    p[i // 8] |= (1 << (i % 8))
    c_bits = bytes_to_bits(ctaes.encrypt_block(bytes(p), rk))
    columns.append([c_bits[j] ^ base_bits[j] for j in range(128)])

n = 128
A = [[columns[c][r] for c in range(n)] for r in range(n)]
aug = [A[r] + [1 if i == r else 0 for i in range(n)] for r in range(n)]
for col in range(n):
    pivot = next(row for row in range(col, n) if aug[row][col])
    aug[col], aug[pivot] = aug[pivot], aug[col]
    for row in range(n):
        if row != col and aug[row][col]:
            aug[row] = [a ^ b for a, b in zip(aug[row], aug[col])]
Ainv = [row[n:] for row in aug]

memo_pt = open('memo.txt', 'rb').read()
memo_ct = open('memo.txt.enc', 'rb').read()
pad_n = 16 - len(memo_pt) % 16
padded = memo_pt + bytes([pad_n]) * pad_n
Ds = set()
for i in range(0, len(padded), 16):
    p_bits = bytes_to_bits(padded[i:i + 16])
    Ap_bits = apply_matrix(A, p_bits)
    c_bits = bytes_to_bits(memo_ct[i:i + 16])
    Ds.add(bits_to_bytes([a ^ b for a, b in zip(Ap_bits, c_bits)]))
print("distinct D values across all memo blocks (must be exactly 1):", len(Ds))
D = next(iter(Ds))
print("D =", D.hex())

vault_ct = open('vault.txt.enc', 'rb').read()
d_bits = bytes_to_bits(D)
pt = b""
for i in range(0, len(vault_ct), 16):
    xored = [a ^ b for a, b in zip(bytes_to_bits(vault_ct[i:i + 16]), d_bits)]
    pt += bits_to_bytes(apply_matrix(Ainv, xored))
n = pt[-1]
print("valid PKCS#7 padding:", 1 <= n <= 16 and pt[-n:] == bytes([n]) * n)
print()
print(pt[:-n].decode(errors='replace'))
