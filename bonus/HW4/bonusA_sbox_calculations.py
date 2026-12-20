S = [12,5,6,11,9,0,10,13,3,14,15,8,4,7,1,2]
def anf(values):
    out = values.copy()
    for i in range(4):
        for m in range(16):
            if m & (1 << i):
                out[m] ^= out[m ^ (1 << i)]
    return [m for m in range(16) if out[m]]

for i in range(4):
    v = [y >> i & 1 for y in S]
    terms = anf(v)
    print(i, ''.join(map(str,v)), terms,
          min((sum(t != (c ^ ((m & x).bit_count()%2))
                   for x,t in enumerate(v)), m,c)
              for m in range(16) for c in (0,1)))

for a in range(1,16):
    row = [0]*16
    for x in range(16):
        row[S[x] ^ S[x ^ a]] += 1
    print(format(a,'X'), *row)
