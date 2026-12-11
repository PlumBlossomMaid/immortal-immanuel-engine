# -*- coding: utf-8 -*-
"""LuaSTG Sub 资源包打包器（BYO / 本地开发用）。

用法:
    python pack_pkg.py <输入目录> <输出.pkg> [--key KEY] [--deflate] [--no-verify]

不传 --key（且环境变量 ZZS_PKG_KEY 为空）时输出普通未加密 ZIP。
传 --key 时输出 WinZip AE-2 / AES-256 加密 ZIP，与原版 scripts.pkg 同格式。
"""
import os
import sys
import zlib
import time
import struct
import hashlib
import hmac
import argparse
import zipfile

from Crypto.Cipher import AES
from Crypto.Util import Counter


def dos_datetime():
    t = time.localtime()
    dos_time = (t.tm_hour << 11) | (t.tm_min << 5) | (t.tm_sec // 2)
    dos_date = ((t.tm_year - 1980) << 9) | (t.tm_mon << 5) | t.tm_mday
    return dos_time, dos_date


def aes_ctr(key, data):
    counter = Counter.new(128, little_endian=True, initial_value=1)
    return AES.new(key, AES.MODE_CTR, counter=counter).encrypt(data)


def encrypt_entry(data, key_bytes, deflate):
    if deflate:
        co = zlib.compressobj(9, zlib.DEFLATED, -15)
        payload = co.compress(data) + co.flush()
        real_method = 8
    else:
        payload = data
        real_method = 0

    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac('sha1', key_bytes, salt, 1000, 66)
    ek, mk, ver = dk[:32], dk[32:64], dk[64:66]
    cipher = aes_ctr(ek, payload)
    auth = hmac.new(mk, cipher, hashlib.sha1).digest()[:10]
    blob = salt + ver + cipher + auth

    extra = (struct.pack('<HHH', 0x9901, 7, 2) + b'AE'
             + struct.pack('<BH', 3, real_method))
    return blob, extra, len(payload)


def write_aes_zip(root, out_path, key_bytes, deflate):
    dos_time, dos_date = dos_datetime()
    entries = []
    offset = 0
    with open(out_path, 'wb') as f:
        for name, full in iter_files(root):
            data = open(full, 'rb').read()
            blob, extra, usize = encrypt_entry(data, key_bytes, deflate)
            name_b = name.encode('utf-8')
            flags = 0x0001 | 0x0800  # encrypted + UTF-8
            f.write(struct.pack('<IHHHHHIIIHH', 0x04034b50, 51, flags, 99,
                                dos_time, dos_date, 0, len(blob), usize,
                                len(name_b), len(extra)))
            f.write(name_b)
            f.write(extra)
            f.write(blob)

            central = struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 51, 51,
                                  flags, 99, dos_time, dos_date, 0,
                                  len(blob), usize, len(name_b), len(extra),
                                  0, 0, 0, 0, offset)
            entries.append(central + name_b + extra)
            offset += 30 + len(name_b) + len(extra) + len(blob)

        cd_offset = offset
        for e in entries:
            f.write(e)
        cd_size = sum(len(e) for e in entries)
        f.write(struct.pack('<IHHHHIIH', 0x06054b50, 0, 0,
                            len(entries), len(entries), cd_size, cd_offset, 0))


def write_plain_zip(root, out_path, deflate):
    method = zipfile.ZIP_DEFLATED if deflate else zipfile.ZIP_STORED
    with zipfile.ZipFile(out_path, 'w', method, allowZip64=True) as z:
        for name, full in iter_files(root):
            z.write(full, arcname=name)


def iter_files(root):
    items = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, root).replace('\\', '/')
            items.append((rel, full))
    items.sort(key=lambda x: x[0])
    return items


def read_entries(path):
    data = open(path, 'rb').read()
    eocd = data.rfind(b'PK\x05\x06')
    if eocd < 0:
        raise RuntimeError('not a zip')
    total, cd_size, cd_offset = struct.unpack_from('<HII', data, eocd + 10)
    p = cd_offset
    out = []
    for _ in range(total):
        if data[p:p+4] != b'PK\x01\x02':
            raise RuntimeError('bad central directory')
        (ver, vneed, flags, method, t, d, crc, csize, usize,
         nlen, elen, clen, disk, iattr, eattr, off) = struct.unpack_from(
            '<HHHHHHIIIHHHHHII', data, p + 4)
        name = data[p + 46:p + 46 + nlen].decode('utf-8' if flags & 0x800 else 'gbk')
        extra = data[p + 46 + nlen:p + 46 + nlen + elen]
        out.append(dict(name=name, flags=flags, method=method, csize=csize,
                        usize=usize, off=off, extra=extra))
        p += 46 + nlen + elen + clen
    return data, out


def verify(path, root, key_bytes):
    data, entries = read_entries(path)
    expected = dict(iter_files(root))
    if len(entries) != len(expected):
        raise RuntimeError('entry count mismatch: %d vs %d' % (len(entries), len(expected)))
    for e in entries:
        name = e['name']
        if name not in expected:
            raise RuntimeError('unexpected entry ' + name)
        li = e['off']
        nlen, elen = struct.unpack_from('<HH', data, li + 26)
        payload = li + 30 + nlen + elen
        blob = data[payload:payload + e['csize']]
        if e['flags'] & 1 and e['method'] == 99:
            j = e['extra'].find(b'\x01\x99')
            ez = struct.unpack_from('<H', e['extra'], j + 2)[0]
            av, vendor, strength, realm = struct.unpack('<HHBH', e['extra'][j+4:j+4+ez])
            klen = {1: 16, 2: 24, 3: 32}[strength]
            dk = hashlib.pbkdf2_hmac('sha1', key_bytes, blob[:16], 1000, 2*klen + 2)
            ek, mk, ver = dk[:klen], dk[klen:2*klen], dk[2*klen:]
            if ver != blob[16:18]:
                raise RuntimeError('password mismatch on ' + name)
            cipher = blob[18:-10]
            if hmac.new(mk, cipher, hashlib.sha1).digest()[:10] != blob[-10:]:
                raise RuntimeError('hmac mismatch on ' + name)
            raw = aes_ctr(ek, cipher)
            method = realm
        else:
            raw = blob
            method = e['method']
        if method == 8:
            raw = zlib.decompress(raw, -15)
        elif method != 0:
            raise RuntimeError('bad method')
        if raw != open(expected[name], 'rb').read():
            raise RuntimeError('content mismatch on ' + name)
    return len(entries)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--key', default=os.environ.get('ZZS_PKG_KEY', ''))
    ap.add_argument('--deflate', action='store_true')
    ap.add_argument('--no-verify', action='store_true')
    args = ap.parse_args()

    if not os.path.isdir(args.src):
        raise SystemExit('not a directory: ' + args.src)

    key_bytes = args.key.encode('utf-8') if args.key else b''
    if key_bytes:
        write_aes_zip(args.src, args.out, key_bytes, args.deflate)
        mode = 'AES-256'
    else:
        write_plain_zip(args.src, args.out, args.deflate)
        mode = 'plain'

    n = 0
    if not args.no_verify:
        n = verify(args.out, args.src, key_bytes)
    print('%s: %d files, mode=%s, size=%d' % (args.out, n, mode, os.path.getsize(args.out)))


if __name__ == '__main__':
    main()
