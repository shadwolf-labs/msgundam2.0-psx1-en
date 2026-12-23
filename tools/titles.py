"""Stage title cards IMG/02/TITLE01-14.TTL in English: white text on black, 16-bit TIM, centred like the original.
Text: script/titles.json {"TITLE01.TTL": ["Japanese", "English|second line"]}
  python -X utf8 tools/titles.py [OUT.png]     sizes, and a picture of all cards      (needs Pillow: no -I)
"""
import json
import os
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lz
import paths
from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(paths.ROOT, 'tools', 'fonts', 'CabinCondensed-Bold.ttf')
SIZE, LINE, LEVELS = 28, 34, 4
SRC = os.path.join(paths.ROOT, 'work', 'disc', 'IMG', '02')


def picture(text):
    font = ImageFont.truetype(FONT, SIZE)
    lines = text.split('|')
    w = (max(int(font.getlength(t)) for t in lines) + 4 + 3) & ~3
    assert w <= 288, (text, w)                       # TV-safe
    im = Image.new('L', (w, LINE * len(lines)), 0)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        d.text(((w - font.getlength(t)) / 2, i * LINE - 3), t, fill=255, font=font)
    for y in (0, im.height - 1):                     # nothing cut off at the edges
        assert not any(im.crop((0, y, w, y + 1)).tobytes()), (text, y)
    return im.point(lambda v: round(v / 255 * LEVELS) * 31 // LEVELS)


def tim(im):
    w, h = im.size
    px = struct.pack('<%dH' % (w * h), *(v * 0x421 for v in im.tobytes()))
    return struct.pack('<III4H', 0x10, 2, 12 + len(px), (320 - w) // 2, 120 - h // 2, w, h) + px


def files():
    out = {}
    for n, (_, en) in json.load(open(os.path.join(paths.ROOT, 'script', 'titles.json'), encoding='utf-8')).items():
        t = tim(picture(en))
        p = lz.pack(t)
        assert lz.unpack(p)[0] == t
        old = lz.unpack(open(os.path.join(SRC, n), 'rb').read())[0]
        assert old[:12][:8] == t[:8], n
        out['/IMG/02/' + n] = p
    return out


if __name__ == '__main__':
    f = files()
    sh = Image.new('L', (4 * 324, 4 * 90), 60)
    for i, (n, (_, en)) in enumerate(json.load(open(os.path.join(paths.ROOT, 'script', 'titles.json'), encoding='utf-8')).items()):
        a, b = len(f['/IMG/02/' + n]), os.path.getsize(os.path.join(SRC, n))
        print('%s %5d bytes, room %5d %s' % (n, a, (b + 2047) // 2048 * 2048, '' if a <= (b + 2047) // 2048 * 2048 else 'TOO BIG'))
        sh.paste(picture(en).point(lambda v: v * 8), (i % 4 * 324, i // 4 * 90))
    if len(sys.argv) > 1:
        sh.save(sys.argv[1])
