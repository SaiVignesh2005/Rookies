data = open('bananino', 'rb').read()
table1 = data[0x2020:0x2020 + 11]
table2 = data[0x2040:0x2040 + 32]

def is_alnum(b):
    return (ord('A') <= b <= ord('Z')) or (ord('0') <= b <= ord('9'))

solutions = []
for b0 in range(256):
    if not is_alnum(b0):
        continue
    buf = [b0]
    ok = True
    for i in range(11):
        nb = (table1[i] - 3 * buf[i]) % 256
        if not is_alnum(nb):
            ok = False
            break
        buf.append(nb)
    if ok and len(buf) == 12:
        xorsum = 0
        for b in buf:
            xorsum ^= b
        if xorsum == 0x09:
            solutions.append(bytes(buf))
print("valid keys:", [s.decode() for s in solutions])
