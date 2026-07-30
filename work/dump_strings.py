#!/usr/bin/env python3
"""Dump the string pool from an Android binary XML file."""
import struct, sys

def read_u32(b, o): return struct.unpack_from('<I', b, o)[0]
def read_u16(b, o): return struct.unpack_from('<H', b, o)[0]

with open(sys.argv[1], 'rb') as f:
    data = f.read()

off = 8  # skip file header
ct = read_u16(data, off)
assert ct == 0x0001, f"expected string pool, got {ct:#x}"
hs = read_u16(data, off+2)
cs = read_u32(data, off+4)
count = read_u32(data, off+8)
flags = read_u32(data, off+16)
strings_start = read_u32(data, off+20)
is_utf8 = bool(flags & (1 << 8))
offsets = [read_u32(data, off+hs+i*4) for i in range(count)]
pool_base = off + strings_start
for i, so in enumerate(offsets):
    p = pool_base + so
    if is_utf8:
        n = data[p]
        if n & 0x80:
            n = ((n & 0x7F) << 8) | data[p+1]; p += 1
        p += 1
        _ = data[p]; p += 1
        s = data[p:p+n].decode('utf-8', 'replace')
    else:
        n = read_u16(data, p)
        if n & 0x8000:
            n = ((n & 0x7FFF) << 16) | read_u16(data, p+2); p += 2
        p += 2
        s = data[p:p+n*2].decode('utf-16-le', 'replace')
    if s.strip():
        print(f"{i:4d}: {s}")
