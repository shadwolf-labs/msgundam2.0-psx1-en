"""Build a test disc: a NEW copy of an original data track with some files changed. The originals are only read.

  python -X utf8 tools/build_disc.py NAME [normal|le] [--jump N]    everything we have so far -> test_NAME/ (.bin + .cue)

- a file that keeps its sector count is written in place, a smaller one is padded with zeros;
- new files (IMG/04/SUBnn.BIN: subtitles) go into the 150 empty sectors at the end of the data track (after ENDTEX.BIN)
  and get a directory record at the end of /IMG/04.
Changed sectors get a correct header, subheader and EDC/ECC; all others are copied as they are. The .cue has the
original audio tracks (used from the project folder, not copied).
"""
import os
import re
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from cdsector import fix_form1
from disc import Disc

SECTOR = 2352
EDITIONS = {'normal': paths.NAME, 'le': paths.NAME + ' (Limited Edition)'}


def msf(lba):
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bytes((bcd(a // 4500), bcd(a // 75 % 60), bcd(a % 75), 2))


def sector(lba, data, last):
    s = bytearray(SECTOR)
    s[0:12] = b'\0' + b'\xff' * 10 + b'\0'
    s[12:16] = msf(lba)
    s[16:24] = bytes((0, 0, 0x89 if last else 8, 0)) * 2
    s[24:24 + len(data)] = data
    fix_form1(s)
    return s


VOICE_DIR = '/IMG/06/'


def build(name, edition, files, new, log=print, jump=None):
    """files: {'/EXE/STG01.EXE': bytes}; new: {'SUB01.BIN': bytes} (in /IMG/04)"""
    src = os.path.join(paths.ROOT, EDITIONS[edition] + ' (Track 01).bin')
    out_dir = os.path.join(paths.ROOT, 'test_' + name)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'MSGundam2_%s_%s.bin' % (name, edition))
    shutil.copyfile(src, out)
    os.chmod(out, 0o644)
    cue = open(os.path.join(paths.ROOT, EDITIONS[edition] + '.cue'), encoding='utf-8').read()
    # full paths with backslashes: DuckStation opens neither "../" nor "C:/" in a cue
    cue = re.sub(r'FILE "([^"]*)"', lambda m: 'FILE "%s"' % (os.path.basename(out) if 'Track 01' in m[1]
                                                             else os.path.abspath(os.path.join(paths.ROOT, m[1]))), cue)
    open(out[:-4] + '.cue', 'w', encoding='utf-8').write(cue)
    d = Disc(src)
    recs = {n.split(';')[0]: (lba, size) for n, lba, size, isdir, xa in d.walk()}
    f = open(out, 'r+b')

    def put(lba, s):
        f.seek(lba * SECTOR)
        f.write(s)

    def replace(lba, data):
        s = bytearray(d.raw(lba))
        s[24:24 + 2048] = data
        fix_form1(s)
        put(lba, s)
    for path, data in files.items():
        lba, size = recs[path]
        assert len(data) <= (size + 2047) // 2048 * 2048, path + ' grew'
        n = 0
        for k in range((size + 2047) // 2048):
            a = bytes(data[k * 2048:(k + 1) * 2048]).ljust(2048, b'\0')
            if a != d.user(lba + k)[:2048]:
                replace(lba + k, a)
                n += 1
        log('%s: %d sectors changed' % (path, n))
    if new:
        cur = max(lba + (size + 2047) // 2048 for lba, size in recs.values() if lba < d.sectors)
        for folder in ('/IMG/04/', VOICE_DIR):      # one folder alone has no room for all the names
            dl, dsize = recs[folder]
            assert dsize == 2048
            sec = bytearray(d.user(dl)[:2048])
            pos = last = 0
            while sec[pos]:
                last, pos = pos, pos + sec[pos]
            model = bytes(sec[last:pos])              # copy date and attributes of the last file there
            for n, data in sorted((n, x) for n, x in new.items() if n.startswith('VOC') == (folder == VOICE_DIR)):
                cnt = (len(data) + 2047) // 2048
                assert cur + cnt <= d.sectors, 'no free sectors left'
                for k in range(cnt):
                    assert not any(d.raw(cur + k)[24:2072])
                    put(cur + k, sector(cur + k, data[k * 2048:(k + 1) * 2048], k == cnt - 1))
                nm = (n + ';1').encode()
                r = bytearray(model[:33]) + nm + (b'' if len(nm) % 2 else b'\0') + \
                    model[33 + model[32] + (1 - model[32] % 2):]
                r[0], r[32] = len(r), len(nm)
                struct.pack_into('<I', r, 2, cur)
                struct.pack_into('>I', r, 6, cur)
                struct.pack_into('<I', r, 10, len(data))
                struct.pack_into('>I', r, 14, len(data))
                assert pos + len(r) <= 2048
                sec[pos:pos + len(r)] = r
                pos += len(r)
                cur += cnt
            replace(dl, bytes(sec))
        log('%d new files, %d empty sectors left' % (len(new), d.sectors - cur))
    if jump:                       # test only: NEW GAME starts stage `jump` (STG01's directory record points at its program)
        dl = recs['/EXE/'][0]
        f.seek(dl * SECTOR)
        s = bytearray(f.read(SECTOR))
        find = lambda n: s.index(n.encode() + b';1') - 33
        a, b = find('STG01.EXE'), find('ENDING.EXE' if jump == 99 else 'STG%02d.EXE' % jump)
        s[a + 2:a + 18] = s[b + 2:b + 18]
        fix_form1(s)
        put(dl, s)
        log('TEST DISC: new game starts stage %d' % jump)
    f.close()
    return out[:-4] + '.cue'


def main():
    import cardmsg
    import credits
    import moviesubs
    import titlecredit
    import titles
    args, jump = sys.argv[1:], None
    if '--jump' in args:
        i = args.index('--jump')
        jump = int(args[i + 1])            # 1-18 = stage, 99 = ending
        del args[i:i + 2]
    name = args[0]
    for ed in args[1:] or ['normal', 'le']:
        exedir = os.path.join(paths.ROOT, 'work', 'disc' if ed == 'normal' else 'disc_le', 'EXE')
        exes, new = moviesubs.programs(exedir, moviesubs.load())
        exes.update(titles.files())
        exes.update(cardmsg.picture())
        exes.update(credits.picture())
        exes.update(titlecredit.picture())
        print(build(name, ed, exes, new, jump=jump))


if __name__ == '__main__':
    main()
