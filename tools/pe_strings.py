# -*- coding: utf-8 -*-
"""Dump printable runs from a byte range of a binary.

Usage:
    python tools/pe_strings.py <exe> <start-hex> <end-hex>
"""
import sys

if len(sys.argv) < 4:
    sys.exit(__doc__)

p = sys.argv[1]
start, end = int(sys.argv[2], 16), int(sys.argv[3], 16)
d = open(p, 'rb').read()[start:end]
cur = bytearray(); off = start
for i, c in enumerate(d):
    if 32 <= c < 127 or c >= 0x80:
        if not cur:
            cur_start = start + i
        cur.append(c)
    else:
        if len(cur) >= 4:
            s = bytes(cur)
            try:
                t = s.decode('utf-8')
            except UnicodeDecodeError:
                t = s.decode('latin1')
            print('%08x  %s' % (cur_start, t))
        cur = bytearray()
if len(cur) >= 4:
    print('%08x  %s' % (cur_start, bytes(cur).decode('utf-8', 'replace')))
