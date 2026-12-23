"""unusedfn.py: functions of 0xE0+ bytes that nothing refers to (no call, branch, jump, address pair or stored pointer), in STG15-18 of both editions"""
import bisect, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def unused(b, bs, size=0xE0):
    w = struct.unpack('<%dI' % (len(b) // 4), b[:len(b) & ~3])
    s = 0x200
    text = [i for i in range(s, len(w)) if w[i] == 0x03E00008]
    refs = set()
    hi = {}
    jumps, words = {}, set(w)
    for i in range(s, len(w)):
        x = w[i]
        op = x >> 26
        a = bs + 4 * i
        if op in (2, 3):
            t = 0x80000000 | (x & 0x3FFFFFF) << 2
            refs.add(t)
            jumps.setdefault(t, []).append(a)
        if op == 15:
            hi[x >> 16 & 31] = (x & 0xFFFF) << 16
        elif op in (9, 13, 8) or 32 <= op <= 46:
            r = x >> 21 & 31
            if r in hi:
                v = x & 0xFFFF
                refs.add((hi[r] + (v if op == 13 else v - ((v & 0x8000) << 1))) & 0xFFFFFFFF)
        if 0x80010000 <= x < 0x80200000:
            refs.add(x)
    refs.add(struct.unpack_from('<I', b, 16)[0])
    refs = sorted(refs)
    out = []
    for p, n in zip(text, text[1:]):
        a = p + 2
        while a < n and w[a] == 0:
            a += 1
        # a real function: sets up a stack frame at once and restores it at the end
        if w[a] >> 16 != 0x27BD or not w[a] & 0x8000 or (n - a) * 4 + 8 < size:
            continue
        lo, hi_ = bs + 4 * a, bs + 4 * n + 8
        if all(in_self(jumps, words, r, lo, hi_) for r in refs[bisect.bisect_left(refs, lo):bisect.bisect_left(refs, hi_)]):
            out.append((lo, hi_ - lo))
    return out


def in_self(jumps, words, r, lo, hi):
    """a jump target inside: fine if only the function itself jumps there"""
    return r != lo and r in jumps and all(lo <= a < hi for a in jumps[r]) and r not in words


if __name__ == '__main__':
    import moviesubs as M
    for ed in ('disc', 'disc_le'):
        for n in (15, 16, 17, 18):
            b = open('work/%s/EXE/STG%d.EXE' % (ed, n), 'rb').read()
            u = unused(b, M.base(b))
            print(ed, n, len(u), ' '.join('%x+%x' % x for x in u if x[0] < 0x80064000)[:700])
