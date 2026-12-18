# Constant-time AES without the S-box inversion

ctaes.py's commit message admits it: they removed the GF(2^8) multiplicative
inversion from the S-box ("the slow part"), leaving only the affine transform:

  sbox(x) = x ^ rotl(x,1) ^ rotl(x,2) ^ rotl(x,3) ^ rotl(x,4) ^ 0x63

That makes the S-box a pure GF(2)-linear function. ShiftRows, MixColumns,
AddRoundKey and the key schedule are all linear/affine too, so for a fixed key
the whole 10-round cipher collapses to one affine map:

  ciphertext = A . plaintext  XOR  D(key)

A is a fixed 128x128 GF(2) matrix that does NOT depend on the key - verified by
building it with two different arbitrary test keys and getting identical
matrices. D is a fixed 128-bit offset specific to the real (unknown) key.

Attack:
1. Build A with an arbitrary key via 128 single-bit-flip encryptions, invert it
   over GF(2) with Gaussian elimination.
2. Use the known memo.txt / memo.txt.enc pair (same real key as vault.txt) to
   solve D = C XOR A.P for every block - got the IDENTICAL D across all 11
   blocks, strong confirmation the linear model is correct.
3. Decrypt vault.txt.enc block-by-block with P = A^-1 . (C XOR D). Valid
   PKCS#7 padding, coherent plaintext. The real AES key was never recovered -
   it wasn't needed.

Result: Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}
