# -*- coding: utf-8 -*-
import sys
d = open(r'D:\东方资志疏\game.exe', 'rb').read()
items = sys.argv[1:]
for s in items:
    b = s.encode('utf-8')
    i = d.find(b)
    print('%-24s %s' % (s, hex(i) if i >= 0 else 'MISS'))
