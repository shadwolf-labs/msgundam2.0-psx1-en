"""voccheck.py EDITION STAGE DIR...: is the voice routine in memory untouched, and the texture page free besides our lines?"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image
import moviesubs as M, stagevoice as S
ed, st = sys.argv[1], int(sys.argv[2])
b = open('work/%s/EXE/STG%02d.EXE' % ({'normal': 'disc', 'le': 'disc_le'}[ed], st), 'rb').read()
if len(sys.argv) == 3:              # the main loop's "what next" call, for the test that ends a stage at once
    call = 0x0C000000 | (S.one(b, M.search, S.LOADALL) >> 2) & 0x3FFFFFF
    c = [0x8000F800 + i for i in range(0x800, len(b) - 3, 4) if int.from_bytes(b[i:i + 4], 'little') == call][0]
    print(next(c + k for k in range(0, 0x80, 4) if int.from_bytes(b[c + k + 8 - 0x8000F800:][:4], 'little') == 0xAFC20010)); sys.exit()
v = S.stage(b, M.search, M.base)
o, d = v['org'] & 0x1FFFFF, v['data']
for path in sys.argv[3:]:
    for n in ('pre', 'stage'):
        f = '%s/%s.ram' % (path, n)
        if not os.path.exists(f): continue
        r = open(f, 'rb').read()[o:o + len(d)]
        bad = [i for i in range(24, len(d)) if r[i] != d[i]]
        hooks = open(f, 'rb').read()
        w = lambda a: int.from_bytes(hooks[a & 0x1FFFFF:][:4], 'little')
        im = np.array(Image.open('%s/%s.vram.png' % (path, n)).convert('RGB')).sum(2) > 0
        print(ed, st, os.path.basename(path), n, 'changed bytes:', len(bad), 'from', hex(bad[0]) if bad else '-', 'to', hex(bad[-1]) if bad else '-',
              'below+buffer used by others:', sum(1 for x in open(f, 'rb').read()[o + len(d) + 2048:0x1FDE00] if x), 'hooks', w(v['VSITE']) == v['VJAL'], w(v['DSITE']) == v['DJAL'],
              'page: lines', int(im[256:304, 384:448].sum()), 'below', int(im[305:512, 384:448].sum()))
