"""Kana message strings in the programs (JIS X 0201 half-width kana, @f0 = katakana font, @f1 = hiragana font, \\n).
  python -X utf8 -I tools/kanatext.py EXE ...    -> address, slot size (bytes up to the next string), Japanese
"""
import re
import struct
import sys
import unicodedata


def decode(s):
    out, hira = '', False
    i = 0
    while i < len(s):
        if s[i:i + 2] == b'@f' and i + 2 < len(s):
            hira = s[i + 2:i + 3] == b'1'
            i += 3
            continue
        c = bytes([s[i]]).decode('shift_jis', 'replace')
        if s[i] >= 0xa1:
            c = c if s[i] in (0xde, 0xdf) else unicodedata.normalize('NFKC', c)
            if hira and 'ァ' <= c <= 'ヶ':
                c = chr(ord(c) - 0x60)
        out += c
        i += 1
    return unicodedata.normalize('NFC', out.replace('ﾞ', '\u3099').replace('ﾟ', '\u309a')).replace('\n', '|')


def strings(d):
    base = struct.unpack_from('<I', d, 24)[0] - 0x800
    for m in re.finditer(rb'(?<=\0)[\x0a\x20-\x7e\xa1-\xdf]{2,}\0+', d):
        s = m.group().rstrip(b'\0')
        k = sum(c >= 0xa1 for c in s)
        if (b'@f' in s and k >= 2) or (k >= 2 and s.endswith(b'\n')):
            yield base + m.start(), len(m.group()), s


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print('==', p)
        for a, n, s in strings(open(p, 'rb').read()):
            print('%08x\t%d\t%s' % (a, n, decode(s)))
