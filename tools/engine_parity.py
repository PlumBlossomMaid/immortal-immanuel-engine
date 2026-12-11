# -*- coding: utf-8 -*-
"""引擎一致性检测：归一化字符串比对 + Lua API 覆盖检查。"""
import os, re, sys, json, collections

EXE = r'D:\东方资志疏\game.exe'
SRC = r'D:\东方资志疏\engine'
GAME_SRC = r'D:\东方资志疏\src'
TEXT_EXT = {'.cpp', '.h', '.hpp', '.c', '.cc', '.lua', '.rc', '.manifest', '.txt',
            '.md', '.cmake', '.json', '.yml', '.yaml', '.ps1', '.py', '.bat', '.inl'}

def unescape(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c != '\\' or i + 1 >= n:
            out.append(c); i += 1; continue
        e = s[i+1]
        if e == 'n': out.append('\n'); i += 2
        elif e == 't': out.append('\t'); i += 2
        elif e == 'r': out.append('\r'); i += 2
        elif e == '0': out.append('\0'); i += 2
        elif e in '\\"\'': out.append(e); i += 2
        elif e == 'x' and i + 3 < n:
            try:
                out.append(chr(int(s[i+2:i+4], 16))); i += 4
            except ValueError:
                out.append(c); i += 1
        elif e == 'u' and i + 5 < n:
            try:
                out.append(chr(int(s[i+2:i+6], 16))); i += 6
            except ValueError:
                out.append(c); i += 1
        else:
            out.append(c); i += 1
    return ''.join(out)

def norm(s):
    return re.sub(r'\s+', '', s)

def source_literals(root):
    lits = set()
    files = 0
    for dp, dn, fn in os.walk(root):
        if '.git' in dp.split(os.sep):
            continue
        for f in fn:
            if os.path.splitext(f)[1].lower() not in TEXT_EXT:
                continue
            p = os.path.join(dp, f)
            try:
                txt = open(p, encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            files += 1
            for m in re.finditer(r'(?:u8|L|u|U)?R?"((?:[^"\\]|\\.)*)"', txt):
                lits.add(norm(unescape(m.group(1))))
    return lits, files

def exe_runs(path, minlen=6):
    data = open(path, 'rb').read()
    text = data.decode('utf-8', 'ignore')
    pat = re.compile(r'[\x20-\x7e\u4e00-\u9fff\u3000-\u303f\uff00-\uffef\n\r\t]{6,}')
    out = set()
    for m in pat.finditer(text):
        s = m.group(0).strip()
        if len(s) >= minlen:
            out.add(norm(s))
    return out

def is_meaningful(s):
    cjk = sum(1 for ch in s if '\u4e00' <= ch <= '\u9fff')
    ascii_words = len(re.findall(r'[A-Za-z]{3,}', s))
    return ('[luastg]' in s or '[core]' in s or '[lua' in s
            or cjk >= 4 or ascii_words >= 2 and len(s) >= 12)

def main():
    lits, nfiles = source_literals(SRC)
    print('source files:', nfiles, '| unique literals:', len(lits))
    ex = exe_runs(EXE)
    print('exe normalized strings:', len(ex))

    miss = [s for s in ex if s not in lits and is_meaningful(s)]
    print('meaningful exe strings absent from source:', len(miss))
    for s in sorted(miss, key=len, reverse=True)[:50]:
        print('  MISS |', s[:150])

    # 反向：源码字面量不在 exe（只统计引擎日志类）
    ex_joined = ''
    src_only = [s for s in lits if ('[luastg]' in s or '[core]' in s) and len(s) > 10 and s not in ex]
    print('\nsource log literals absent from exe:', len(src_only))
    for s in sorted(src_only, key=len, reverse=True)[:30]:
        print('  SRCONLY |', s[:150])

    # Lua API 覆盖
    apis = collections.Counter()
    for dp, dn, fn in os.walk(GAME_SRC):
        for f in fn:
            if not f.endswith('.lua'):
                continue
            txt = open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read()
            for m in re.finditer(r'\blstg\.([A-Za-z_][A-Za-z0-9_]*)', txt):
                apis[m.group(1)] += 1
    engine_text = '\n'.join(open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read()
                            for dp, dn, fn in os.walk(SRC) for f in fn
                            if os.path.splitext(f)[1].lower() in TEXT_EXT and '.git' not in dp.split(os.sep))
    missing_api = sorted(a for a in apis if a not in engine_text)
    print('\nlstg.* APIs used by game:', len(apis), '| absent from engine source:', len(missing_api))
    print('  missing:', missing_api[:40])

if __name__ == '__main__':
    main()
