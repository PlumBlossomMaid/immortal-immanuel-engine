# -*- coding: utf-8 -*-
import subprocess, re

REPO = r'D:\东方资志疏\engine'
EXE = r'D:\东方资志疏\game.exe'
tags = ['v0.21.2', 'v0.21.9', 'v0.21.13', 'v0.21.21', 'v0.21.24', 'v0.21.100', 'v0.21.129']
probes = ['ParticleGetn', 'ExtractRes', '发现配置文件', 'LoadModel', 'SetSwapChainScalingMode',
          'LoadArchive', '已加载主脚本', '已加载初始化脚本']

exe = open(EXE, 'rb').read()
print('%-28s %s' % ('probe', ' '.join('%-8s' % t.replace('v0.21.', '21.') for t in tags) + '  EXE'))
for s in probes:
    row = []
    for t in tags:
        r = subprocess.run(['git', '-C', REPO, 'grep', '-q', s, t, '--', 'LuaSTG'],
                           capture_output=True)
        row.append('Y' if r.returncode == 0 else '.')
    print('%-28s %s  %s' % (s, ' '.join('%-8s' % v for v in row),
                            'Y' if s.encode('utf-8') in exe else '.'))
