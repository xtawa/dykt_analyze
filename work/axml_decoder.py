#!/usr/bin/env python3
"""Minimal Android binary XML (AXML) decoder for AndroidManifest.xml inspection."""
import struct, sys

# Resource ID -> name map (only the ones we commonly need are filled from the string pool;
# attribute names are usually present in the string pool, so we rely on that).
RES_STRING_TYPE = 0x0001
RES_TABLE_TYPE = 0x0002

def read_u32(b, o):
    return struct.unpack_from('<I', b, o)[0]
def read_u16(b, o):
    return struct.unpack_from('<H', b, o)[0]

def decode(data):
    if data[:2] != b'\x03\x00':
        return "Not a valid AXML file (bad magic)"
    # Header: type(2)+headerSize(2)+size(4)
    # String pool chunk
    off = 8
    strings = []
    # ---- STRING POOL ----
    chunk_type = read_u16(data, off)
    if chunk_type != RES_STRING_TYPE:
        return f"Expected string pool, got {chunk_type:#x}"
    header_size = read_u16(data, off+2)
    chunk_size = read_u32(data, off+4)
    string_count = read_u32(data, off+8)
    style_count = read_u32(data, off+12)
    flags = read_u32(data, off+16)
    strings_start = read_u32(data, off+20)
    style_start = read_u32(data, off+24)
    is_utf8 = bool(flags & (1 << 8))
    str_offsets = [read_u32(data, off+header_size+i*4) for i in range(string_count)]
    pool_base = off + strings_start
    for so in str_offsets:
        p = pool_base + so
        if is_utf8:
            # u8 len (1 or 2 bytes) then u8 decoded len, then bytes
            n = data[p]
            if n & 0x80:
                n = ((n & 0x7F) << 8) | data[p+1]
                p += 1
            p += 1
            # decoded len (ignored)
            _ = data[p]
            p += 1
            s = data[p:p+n].decode('utf-8', 'replace')
        else:
            n = read_u16(data, p)
            if n & 0x8000:
                n = ((n & 0x7FFF) << 16) | read_u16(data, p+2)
                p += 2
            p += 2
            s = data[p:p+n*2].decode('utf-16-le', 'replace')
        strings.append(s)
    off += chunk_size

    # ---- Remaining chunks: RESOURCE MAP (0x0180), then XML START NAMESPACE/START TAG/etc ----
    out = []
    indent = 0
    # Skip resource map chunk
    while off < len(data):
        ct = read_u16(data, off)
        hs = read_u16(data, off+2)
        cs = read_u32(data, off+4)
        if ct == 0x0180:  # resource map
            off += cs
            continue
        if ct == 0x0100 or ct == 0x0101:  # start/end namespace
            off += cs
            continue
        if ct == 0x0102:  # start tag
            line = read_u32(data, off+8)
            ns_idx = read_u32(data, off+16)
            name_idx = read_u32(data, off+20)
            attr_start = read_u16(data, off+24+2)  # attributeStart
            attr_size = read_u16(data, off+24+4)   # attributeSize
            attr_count = read_u16(data, off+24+6)  # attributeCount
            name = strings[name_idx] if 0 <= name_idx < len(strings) else f'?{name_idx}'
            attrs = []
            base = off + 24 + attr_start
            for i in range(attr_count):
                aoff = base + i*20
                a_ns = read_u32(data, aoff)
                a_name = read_u32(data, aoff+4)
                a_raw = read_u32(data, aoff+8)
                a_type = data[aoff+15]
                a_val = read_u32(data, aoff+16)
                an = strings[a_name] if 0 <= a_name < len(strings) else f'?{a_name}'
                ns = strings[a_ns] if 0 <= a_ns < len(strings) else ''
                # type 0x03=String, 0x10=int dec, 0x12=int hex, 0x01=ref, 0x11=int bool, 0x17=float
                if a_type == 0x03:
                    # for STRING typed value, the data field holds the string-pool index
                    v = strings[a_val] if 0 <= a_val < len(strings) else (strings[a_raw] if 0 <= a_raw < len(strings) else '')
                elif a_type in (0x10,):
                    v = str(struct.unpack_from('<i', data, aoff+16)[0])
                elif a_type == 0x12:
                    v = hex(struct.unpack_from('<i', data, aoff+16)[0])
                elif a_type == 0x11:  # int dec (bool)
                    v = str(struct.unpack_from('<i', data, aoff+16)[0])
                elif a_type == 0x01:
                    v = '@' + hex(a_val)
                elif a_type == 0x17:
                    import struct as _s
                    v = repr(_s.unpack_from('<f', data, aoff+16)[0])
                else:
                    v = f'(type {a_type:#x} = {a_val:#x})'
                attrs.append((ns, an, v))
            attr_str = ''.join(f' {n}="{v}"' for (_, n, v) in attrs)
            out.append('  '*indent + f'<{name}{attr_str}>')
            indent += 1
            off += cs
        elif ct == 0x0103:  # end tag
            indent = max(0, indent-1)
            name_idx = read_u32(data, off+16+4)
            name = strings[name_idx] if 0 <= name_idx < len(strings) else f'?{name_idx}'
            out.append('  '*indent + f'</{name}>')
            off += cs
        else:
            off += cs
    return '\n'.join(out)

if __name__ == '__main__':
    with open(sys.argv[1], 'rb') as f:
        d = f.read()
    print(decode(d))
