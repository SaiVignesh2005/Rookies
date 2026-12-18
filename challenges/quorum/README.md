# Proactive secret sharing with a biased RNG (GF(256) Shamir, 3-of-5)

quorum.py refreshes each key byte's degree-2 polynomial every hour with
`coeffs = [byte] + [1 + secrets.randbelow(255) for _ in range(2)]` - fresh
random coefficients, but constrained to {1..255}, NEVER 0.

Meera (custodian x=2) and Kabir (custodian x=5) kept all 1080 hourly shares.
Normally 2-of-3 shares reveal nothing, across any number of independent
re-deals - that's the whole point of proactive secret sharing. But since the
real coefficients can provably never be 0, for each byte we can brute-force
all 256 possible secret values; for a WRONG guess, the two implied
coefficients (solved from the two known points) are shifted by a fixed offset
from the true ones and will eventually land on 0 at least once across 1080
hours; for the CORRECT guess they never can. Exactly one surviving guess per
byte, all 32 bytes, no ambiguity.

Fed the recovered 32-byte key to quorum.py's own unseal() - AES-GCM tag
verified, confirming the key with cryptographic certainty.

Result: Shaastra{never.zero.is.never.random.c58e}
