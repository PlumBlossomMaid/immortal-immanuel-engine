# -*- coding: utf-8 -*-
"""Print the file offset of each UTF-8 string in a binary.

Usage:
    python tools/exe_probe.py <exe> <string> [<string> ...]
"""
import sys

if len(sys.argv) < 3:
    sys.exit(__doc__)

d = open(sys.argv[1], 'rb').read()
for s in sys.argv[2:]:
    b = s.encode('utf-8')
    i = d.find(b)
    print('%-24s %s' % (s, hex(i) if i >= 0 else 'MISS'))
