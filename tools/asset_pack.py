"""FORK TOOL: builds upstream_assets/upstream_assets.pck, the models / textures / data the upstream repo does not contain.

    python tools/asset_pack.py v0.706.0 [already downloaded ChakraWarriors.pck]

Downloads the released game data from upstream's GitHub release (every block is SHA-256 checked against the release index) and
copies ONLY non-code files that are absent from that version's public source. Never copied: the exe, DLLs, scripts (.gd / .gdc),
project settings, shaders or anything else whose source is in git. So all code that runs is built from the source in this repo.
The output folder is git-ignored. files.txt beside the pack lists every file in it with its size and MD5."""
import bisect, gzip, hashlib, os, re, struct, subprocess, sys, threading, time, urllib.request, zlib
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'upstream_assets')
PART = 1024 * 1048576
# the only file types that may be copied; everything else is refused
DATA = ('.scn', '.ctex', '.ctexarray', '.res', '.mesh', '.sample', '.oggvorbisstr', '.mp3str', '.bin', '.dat', '.json', '.import', '.remap')


def get(url, a=None, b=None):
    h = {'User-Agent': 'python-urllib'}
    if a is not None:
        h['Range'] = 'bytes=%d-%d' % (a, b - 1)
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
                d = r.read()
            if a is not None and len(d) != b - a:
                raise IOError('short read')
            return d
        except OSError:
            if t == 3:
                raise
            time.sleep(1 + t)


def download(tag, out):
    base = 'https://github.com/Sokucushindo/Chakra-Warriors/releases/download/%s/ChakraWarriors_%s' % (tag, tag)
    size, blocks, on = 0, [], False
    for l in gzip.decompress(get(base + '.cwm')).decode('utf-8').splitlines()[1:]:
        q = l.split(' ', 3 if l[0] == 'f' else 4)
        if q[0] == 'f':
            on = q[3].endswith('.pck')
            size = int(q[1]) if on else size
        elif on:
            blocks.append((q[1], int(q[2]), int(q[3]), int(q[4])))
    off = [0]
    for b in blocks:
        off.append(off[-1] + b[1])
    groups = []
    for i in sorted(range(len(blocks)), key=lambda i: blocks[i][3]):
        p, e = blocks[i][3], blocks[i][3] + blocks[i][2]
        if groups and groups[-1][2] >= p and e - groups[-1][1] <= 16 << 20:
            groups[-1][0].append(i)
            groups[-1][2] = max(groups[-1][2], e)
        else:
            groups.append([[i], p, e])
    lock = threading.Lock()
    with open(out + '.partial', 'wb') as f:
        f.truncate(size)

        def job(g):
            z, a = b'', g[1]
            while a < g[2]:
                k = a // PART
                e = min(g[2], (k + 1) * PART)
                z += get('%s.cwp.%03d' % (base, k + 1), a - k * PART, e - k * PART)
                a = e
            for i in g[0]:
                sha, n, c, p = blocks[i]
                d = z[p - g[1]:p - g[1] + c]
                d = d if c == n else zlib.decompress(d, -15)
                if hashlib.sha256(d).hexdigest() != sha:
                    raise IOError('checksum mismatch in block %d' % i)
                with lock:
                    f.seek(off[i])
                    f.write(d)
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(job, groups))
    os.replace(out + '.partial', out)


def read_dir(f):
    h = f.read(40)
    assert h[:4] == b'GDPC' and struct.unpack('<I', h[4:8])[0] == 4, 'unknown pck format'
    base, dr = struct.unpack('<2Q', h[24:40])
    f.seek(dr)
    d = f.read()
    p, L = 4, {}
    for _ in range(struct.unpack('<I', d[:4])[0]):
        k = struct.unpack('<I', d[p:p + 4])[0]
        name = d[p + 4:p + 4 + k].rstrip(b'\0').decode('utf-8').replace('res://', '')
        o, z = struct.unpack('<2Q', d[p + 4 + k:p + 20 + k])
        L[name] = (o + base, z, d[p + 20 + k:p + 36 + k], struct.unpack('<I', d[p + 36 + k:p + 40 + k])[0])
        p += 40 + k
    return h, L


def main():
    tag = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, 'download.pck')
    if not os.path.exists(src):
        download(tag, src)
    tree = subprocess.run(['git', '-c', 'core.quotepath=off', 'ls-tree', '-r', '--name-only', tag, 'godot/'], cwd=ROOT, capture_output=True, check=True)
    have = {x[6:] for x in tree.stdout.decode('utf-8').splitlines()}
    with open(src, 'rb') as f:
        head, L = read_dir(f)
        keep = set()
        for n in L:
            s = os.path.splitext(n)[0] if n.endswith(('.import', '.remap')) else n
            if n.startswith('.godot/') or not n.startswith(('assets/', 'data/')) or s in have or n == 'data/build.json' or not n.endswith(DATA):
                continue
            if s.endswith(('.gd', '.gdc', '.gdextension', '.dll')):
                continue
            keep.add(n)
            if n != s:   # the converted file(s) it points to
                f.seek(L[n][0])
                for t in re.findall(r'"res://(\.godot/(?:imported|exported)/[^"]+)"', f.read(L[n][1]).decode('utf-8')):
                    if t in L and t.endswith(DATA):
                        keep.add(t)
        tmp = os.path.join(OUT, 'upstream_assets.pck')
        names, D = sorted(keep), []
        with open(tmp + '.partial', 'wb') as o:
            o.write(b'\0' * 128)
            for n in names:
                a, z, md5, fl = L[n]
                f.seek(a)
                d = f.read(z)
                if hashlib.md5(d).digest() != md5:
                    raise IOError('MD5 mismatch: ' + n)
                o.write(b'\0' * (-o.tell() % 32))
                D.append((n, o.tell() - 128, z, md5, fl))
                o.write(d)
            o.write(b'\0' * (-o.tell() % 32))
            dr = o.tell()
            o.write(struct.pack('<I', len(D)))
            for n, a, z, md5, fl in D:
                b = n.encode('utf-8')
                b += b'\0' * (-len(b) % 4)
                o.write(struct.pack('<I', len(b)) + b + struct.pack('<2Q', a, z) + md5 + struct.pack('<I', fl))
            o.seek(0)
            o.write(head[:24] + struct.pack('<2Q', 128, dr))
        os.replace(tmp + '.partial', tmp)
    with open(os.path.join(OUT, 'files.txt'), 'w', encoding='utf-8', newline='\n') as t:
        t.write('# from upstream release %s\n' % tag + ''.join('%s %d %s\n' % (m.hex(), z, n) for n, a, z, m, fl in D))
    print('%d files, %d MB -> %s' % (len(D), os.path.getsize(tmp) >> 20, tmp))


if __name__ == '__main__':
    main()
