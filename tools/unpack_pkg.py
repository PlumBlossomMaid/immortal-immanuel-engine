# -*- coding: utf-8 -*-
"""LuaSTG Sub 资源包解包器（BYO：需用户自备口令）。

用法:
    python unpack_pkg.py <包.pkg> <输出目录> [--key KEY]

口令也可通过环境变量 ZZS_PKG_KEY 提供；未加密的包不需要口令。
"""
import struct
import hashlib
import hmac
import os
import sys
import zlib
import time
import argparse

from Crypto.Cipher import AES
from Crypto.Util import Counter


def ctr(key, data):
    c = Counter.new(128, little_endian=True, initial_value=1)
    return AES.new(key, AES.MODE_CTR, counter=c).decrypt(data)


def entries(data):
    eocd = data.rfind(b'PK\x05\x06')
    if eocd < 0:
        raise SystemExit('no eocd')
    total, cdsize, cdoff = struct.unpack_from('<HII', data, eocd + 10)
    p = cdoff
    for _ in range(total):
        if data[p:p+4] != b'PK\x01\x02':
            raise SystemExit('bad cd sig at %d' % p)
        (ver, vneed, flags, method, t, d, crc, csize, usize,
         nlen, elen, clen, disk, iattr, eattr, off) = struct.unpack_from(
            '<HHHHHHIIIHHHHHII', data, p + 4)
        name = data[p+46:p+46+nlen].decode('utf-8' if flags & 0x800 else 'gbk', 'replace')
        yield dict(name=name, flags=flags, method=method, csize=csize,
                   usize=usize, crc=crc, off=off)
        p += 46 + nlen + elen + clen


def extract(pkg, outdir, password):
    t0 = time.time()
    data = open(pkg, 'rb').read()
    n = 0
    failed = []
    for e in entries(data):
        name = e['name']
        if name.endswith('/'):
            continue
        li = e['off']
        if data[li:li+4] != b'PK\x03\x04':
            failed.append((name, 'local sig'))
            continue
        nlen, elen = struct.unpack_from('<HH', data, li + 26)
        payload = li + 30 + nlen + elen
        extra = data[li+30+nlen:li+30+nlen+elen]
        blob = data[payload:payload+e['csize']]
        if e['flags'] & 1 and e['method'] == 99:
            if not password:
                failed.append((name, 'encrypted: supply --key or ZZS_PKG_KEY'))
                continue
            j = extra.find(b'\x01\x99')
            ez = struct.unpack_from('<H', extra, j + 2)[0]
            av, vendor, strength, realm = struct.unpack('<HHBH', extra[j+4:j+4+ez])
            klen = {1: 16, 2: 24, 3: 32}[strength]
            dk = hashlib.pbkdf2_hmac('sha1', password, blob[:16], 1000, 2*klen+2)
            key, mkey, ver = dk[:klen], dk[klen:2*klen], dk[2*klen:]
            if blob[16:18] != ver:
                failed.append((name, 'password mismatch'))
                continue
            cipher = blob[18:-10]
            if hmac.new(mkey, cipher, hashlib.sha1).digest()[:10] != blob[-10:]:
                failed.append((name, 'hmac mismatch'))
                continue
            raw = ctr(key, cipher)
            method = realm
        else:
            raw = blob
            method = e['method']
        if method == 8:
            try:
                raw = zlib.decompress(raw, -15)
            except Exception as ex:
                failed.append((name, 'inflate %s' % ex))
                continue
        elif method != 0:
            failed.append((name, 'method %d' % method))
            continue
        if e['crc'] and zlib.crc32(raw) & 0xffffffff != e['crc']:
            failed.append((name, 'crc'))
            continue
        dst = os.path.join(outdir, name.replace('/', os.sep))
        os.makedirs(os.path.dirname(dst) or outdir, exist_ok=True)
        with open(dst, 'wb') as f:
            f.write(raw)
        n += 1
    print('%s -> %s : %d files, %d failed, %.1fs' % (pkg, outdir, n, len(failed), time.time() - t0))
    for f in failed[:20]:
        print('   FAIL', f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pkg')
    ap.add_argument('outdir')
    ap.add_argument('--key', default=os.environ.get('ZZS_PKG_KEY', ''))
    args = ap.parse_args()
    extract(args.pkg, args.outdir, args.key.encode('utf-8') if args.key else b'')


if __name__ == '__main__':
    main()
