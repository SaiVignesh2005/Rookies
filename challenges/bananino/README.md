# bananino keygen

Stripped PIE ELF, reads a 12-char license key (A-Z / 0-9 only).
Disassembly shows: 11-step checksum chain 3*key[i]+key[i+1] = TABLE1[i] (mod 256),
so the whole key is determined by its first character; only 36 candidates to try.
Also requires XOR of all 12 bytes == 0x09. Brute-forcing just the first character
gave exactly one valid key: R3V3RS3M4NGO.

Running `./bananino` with that key, the program itself prints:
"License accepted. Your reward: Shaastra{k3y_g3n_m4k3s_m3_d1zzy}"
