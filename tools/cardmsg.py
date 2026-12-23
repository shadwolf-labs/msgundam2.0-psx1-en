r"""Memory-card messages in English, in every program. NOTES.md "Memory-card messages".

One function (BOOT.EXE 0x8002BC78, normal edition) shows message a0 (0-27) with 1-3 calls of the printer. Its part behind the
"set position" call is replaced by: style 2 on (was hiragana), print one string from a table. The strings and the table take the
room of the Japanese strings and of the old jump table.
Letters: the subtitle font (Cabin Condensed Bold) in the free lower rows of the kana picture in \\BIN\\00\\OPTTEX00.BIN; the kana
are blanked (nothing else shows them) so that the packed file stays in its place. Code 0xA1 + n = nth letter used; the hiragana
table (u, v, width) of every program is filled anew. ENDING.EXE has the function but never loads the picture: left alone.
YN = the "yes   no" line, at the places of the Japanese words (the game's cursor).
  python -X utf8 tools/cardmsg.py       check all programs of both editions      (needs Pillow: no -I)
"""
import os
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import lz
from mipsasm import assemble

BASE = 0x8000F800
YN = '\n\1'                                               # \1: place of "Yes", see encode()
TEXT = [
    'Checking the memory card.',
    'Creating a new file.',
    'No memory card is inserted.',
    'The memory card is not formatted.\nFormat it?' + YN,
    'There are not enough free blocks\nto save.',
    'Insert another memory card, or\ndelete unneeded data on the\nmemory card screen.',
    'Load complete.',
    'Save complete.',
    'Format complete.',
    'Load failed.',
    'Save failed.',
    'Format failed.',
    'A memory card error occurred.',
    'Select a file to load.',
    'Select a file to save.',
    'Load this file?\n' + YN,
    'Save to this file?\n' + YN,
    'Loading.',
    'Loading will be canceled.\nIs that OK?' + YN,
    'Saving will be canceled.\nIs that OK?' + YN,
    'Saving.',
    'Formatting.',
    'Loading was canceled.',
    'Saving was canceled.',
    'Formatting was canceled.',
    'The memory card is not\nformatted.',
    'There are no files.',
    'This is not the same\nmemory card.',
]
CHARS = sorted({c for t in TEXT for c in t if c >= ' '} | set('YesNo'))
assert len(CHARS) <= 63
TABLE = bytes.fromhex('c09008 80a008 90a008 b09008 a0180f 70a00f 10b00a 20b00a')      # start of the hiragana table
PICTURE = '/BIN/00/OPTTEX00.BIN'


def font():
    """-> [(width, [16 rows of 16 palette numbers])] for CHARS; 1 = brightest, 14 = darkest, 0 = transparent"""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(paths.ROOT, 'tools', 'fonts', 'CabinCondensed-Bold.ttf'), 15)
    out = []
    for c in CHARS:
        im = Image.new('L', (16, 20), 0)
        ImageDraw.Draw(im).text((0, -3), c, fill=255, font=f)
        assert not any(im.crop((0, 16, 16, 20)).tobytes()) and f.getlength(c) <= 16, c
        out.append((round(f.getlength(c)), [[0 if v < 24 else 15 - round(v / 255 * 14) for v in
                                             (im.getpixel((x, y)) for x in range(16))] for y in range(16)]))
    return out


FONT = font()


def width(t):
    return sum(FONT[CHARS.index(c)][0] for c in t)


def encode(t):
    enc = lambda x: bytes(10 if c == '\n' else 0xA1 + CHARS.index(c) for c in x)
    t, yn, _ = t.partition('\1')
    assert t.count('\n') < 3 and all(width(l) <= 268 for l in t.split('\n')), t
    out = enc(t)
    if yn:                                                 # a true space is 9 dots: "Yes" at 63, "No" at 133
        out += b' ' * 7 + enc('Yes') + b' ' * round((133 - 63 - width('Yes')) / 9) + enc('No')
    return out + b'\0'


def picture():
    """the font picture file with our letters"""
    raw = open(os.path.join(paths.ROOT, 'work', 'disc', *PICTURE.split('/')), 'rb').read()
    u = bytearray(lz.unpack(raw)[0])
    p = 0x40 + 8
    p += struct.unpack_from('<I', u, p)[0]
    assert struct.unpack_from('<4H', u, p + 4) == (768, 256, 64, 256)
    d = p + 12
    assert not any(u[d + 192 * 128:d + 256 * 128])
    u[d:d + 192 * 128] = bytes(192 * 128)
    for i, (_, rows) in enumerate(FONT):
        for y, r in enumerate(rows):
            q = d + (192 + i // 16 * 16 + y) * 128 + i % 16 * 8
            u[q:q + 8] = bytes(r[2 * x] | r[2 * x + 1] << 4 for x in range(8))
    # versus mode's machine picture: ZIONG -> ZEONG (O N G three dots to the right, E in the same lettering)
    p = 0x8088
    p += struct.unpack_from('<I', u, p)[0]
    assert struct.unpack_from('<4H', u, p + 4) == (640, 256, 128, 256)
    d = p + 12
    for y in range(131, 138):
        q = d + y * 256
        row = u[q + 85:q + 108]
        assert row[0] == row[22] == 0xCB and u[q + 108] == 0x0D
        e = {132: '####', 133: '#...', 134: '###.', 135: '#...', 136: '####'}.get(y, '....')
        u[q + 91:q + 95] = bytes(0x3D if c == '#' else 0xCB for c in e)
        u[q + 95:q + 111] = row[7:]
    out = lz.pack(bytes(u))
    assert len(out) <= (len(raw) + 2047) // 2048 * 2048
    return {PICTURE: out}


def names(b):
    """the game's own Latin spellings of names -> the official ones (time attack ranking, machine viewer)"""
    assert b.count(b'AMURO REY\0\0\0') == b.count(b'KAY.SIDEN\0\0\0') == 1
    out = bytearray(b)
    for old, new in NAMES:
        old, new, i = old.encode(), new.encode(), -1
        while (i := out.find(old, i + 1)) >= 0:
            e = out.index(0, i)                            # the string's end; it may grow into the zeros behind it
            tail = new + bytes(out[i + len(old):e])
            room = e
            while not out[room]:
                room += 1
            room = min(room, (e + 4) & ~3)
            assert i + len(tail) < room, (old, new)
            out[i:room] = tail.ljust(room - i, b'\0')
    return bytes(out)


NAMES = [('AMURO REY', 'AMURO RAY'), ('KAY.SIDEN', 'KAI.SHIDEN'), ('ZIONG', 'ZEONG'), ('AZZEM', 'ADZAM'), ('GRUBLO', 'GRABRO'),
         ('ZUGOCK', "Z'GOK"), ('ZGOG', "Z'GOK"), (' GOG ', ' GOGG '), ('BYGRO', 'BIGRO'), ('BYGZAM', 'BIG ZAM'), ('RICKDOM', 'RICK DOM'),
         (' GANN ', ' GYAN '), ('BRAWBRO', 'BRAW BRO'), ('VALCAN', 'VULCAN'), ('BEAM SPLAY', 'BEAM SPRAY'), ('SMALE', 'SMALL')]


CODE = """
    lh t0, 0x10(fp)
    nop
    sltiu t1, t0, 28
    beq t1, zero, DONE
    sll t0, t0, 1
    la t1, TAB
    addu t0, t0, t1
    lhu t0, 0(t0)
    nop
    addu s0, t0, t1
    jal STYLE
    ori a0, zero, 2
    jal PRINT
    move a0, s0
    b DONE
    nop
"""


def title(b):
    """the save's name on the console's memory card screen (Shift-JIS full-width, 64 bytes)"""
    old, new = (t.encode('cp932') for t in ('機動戦士ガンダムｖｅｒｓｉｏｎ２．０', 'Ｍｏｂｉｌｅ　Ｓｕｉｔ　Ｇｕｎｄａｍ　２．０'))
    k = b.find(old)
    assert k > 0 and b.find(old, k + 1) < 0 and not any(b[k + len(old):k + 64])
    return b[:k] + new.ljust(64, b'\0') + b[k + 64:]


def patch(b):
    """-> patched program, or None when the function is not there"""
    k = b.find(struct.pack('<2I', 0x2404FF78, 0x34050035))
    if k < 0 or b'OPTTEX00' not in b:
        return None
    assert b.find(struct.pack('<2I', 0x2404FF78, 0x34050035), k + 4) < 0
    f = k + BASE - 0x34                                    # start of the function
    w = lambda a: struct.unpack_from('<I', b, a - BASE)[0]
    jal = lambda a: 0x80000000 | (w(a) & 0x3FFFFFF) << 2
    pair = lambda a: ((w(a) & 0xFFFF) << 16) + ((w(a + 4) & 0xFFFF) ^ 0x8000) - 0x8000
    assert w(f) == 0x27BDFFD8 and w(f + 0x44) == 0x87C20010 and w(f + 0x84) >> 26 == 3
    prn, jumps, text = jal(f + 0x84), pair(f + 0x5C), pair(f + 0x7C)
    done = f + 0x44C                                       # the common end behind the 28 cases
    style = prn - 0x194
    assert w(style) == 0x27BDFFD0 and w(style + 0x58) >> 26 == 3 and w(prn) == 0x27BDFFC8
    assert w(f + 0x50) >> 16 == 0x1060 and f + 0x54 + (w(f + 0x50) & 0xFFFF) * 4 == done
    assert jumps - text == 0x360 and b[text - BASE:text - BASE + 5] == b'@f1\xc4\xde', 'strings elsewhere'
    a = f + 0x44
    end = jumps + 28 * 4
    strs, off, p = b'', [], 56
    for t in TEXT:
        off.append(p)
        s = encode(t)
        strs += s
        p += len(s)
    assert text + p <= end, 'too long: %d of %d' % (p, end - text)
    code, _ = assemble(CODE, a, dict(TAB=text, STYLE=style, PRINT=prn, DONE=done))
    assert len(code) <= done - a
    out = bytearray(b)
    out[a - BASE:a - BASE + len(code)] = code
    out[text - BASE:end - BASE] = (struct.pack('<28H', *off) + strs).ljust(end - text, b'\0')
    t = b.find(TABLE)
    assert t > 0 and b.find(TABLE, t + 1) < 0
    for i, (n, _) in enumerate(FONT):                      # the printer adds one dot after each letter
        out[t + 3 * i:t + 3 * i + 3] = bytes((i % 16 * 16, 192 + i // 16 * 16, n - 1))
    return bytes(out)


if __name__ == '__main__':
    print(len(CHARS), 'letters;', 'picture', len(picture()[PICTURE]))
    for ed in ('disc', 'disc_le'):
        d = os.path.join(paths.ROOT, 'work', ed, 'EXE')
        print(ed, ' '.join('%s:%s' % (n[:-4], 'ok' if patch(open(os.path.join(d, n), 'rb').read()) else '-') for n in sorted(os.listdir(d))))
