r"""Writes script/MSGundam2_script.xlsx: the whole translation (Japanese, English, where used). Game text: not in git.
Speech has no written Japanese on the disc: that column is the speech recognition's (Whisper large-v3), unchecked wording.
  python -X utf8 tools/script_xlsx.py"""
import glob
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cardmsg
import credits
import paths
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

R = paths.ROOT
load = lambda n: json.load(open(os.path.join(R, 'script', n + '.json'), encoding='utf-8'))


def srt(*pat):
    out = []
    for f in sorted(glob.glob(os.path.join(R, 'work', 'asr', *pat))):
        for b in open(f, encoding='utf-8').read().replace('\r', '').split('\n\n'):
            m = re.search(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)\n(.+)', b, re.S)
            if m:
                g = [int(x) for x in m.groups()[:8]]
                t = [g[i] * 3600 + g[i + 1] * 60 + g[i + 2] + g[i + 3] / 1000 for i in (0, 4)]
                out.append((t[0], t[1], m.group(9).strip().replace('\n', ' ')))
    return out


def speech(cards, heard):
    """each heard segment goes to the card it overlaps most"""
    if not cards:
        return [('', '', ' '.join(h[2] for h in heard), '(no subtitle)')]
    ja = [[] for _ in cards]
    for a, b, t in heard:
        best = max(range(len(cards)), key=lambda i: min(b, cards[i][1]) - max(a, cards[i][0]))
        ja[best].append(t)
    return [(round(c[0], 1), round(c[1], 1), ' '.join(j), c[2].replace('|', ' ')) for c, j in zip(cards, ja)]


def main():
    wb = Workbook()
    wb.remove(wb.active)

    def sheet(name, heads, widths, rows):
        ws = wb.create_sheet(name)
        ws.append(heads)
        for r in rows:
            ws.append(r)
        for i, w in enumerate(widths):
            ws.column_dimensions[get_column_letter(i + 1)].width = w
        for c in ws[1]:
            c.font, c.fill = Font(bold=True, color='FFFFFF'), PatternFill('solid', fgColor='1F3864')
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical='top')
        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = ws.dimensions
        print(name, ws.max_row - 1)

    sp, w = ['File', 'From (s)', 'To (s)', 'Japanese (as heard by speech recognition)', 'English'], [14, 9, 9, 60, 60]
    sheet('Movies', sp, w, [(k, *r) for k, c in sorted(load('movies').items()) for r in speech(c, srt('str_v3', k + '.srt'))])
    sheet('Voices', sp, w, [(k, *r) for k, c in sorted(load('voices').items()) for r in speech(c, srt('voice_v3', k + '_*.srt'))])
    sheet('Stage titles', ['File', 'Japanese', 'English'], [16, 40, 40], [(k, *v) for k, v in load('titles').items()])
    sheet('Memory card', ['No.', 'English'], [6, 70], [(i, t.replace(cardmsg.YN, '  [Yes / No]').replace('\n', ' ')) for i, t in enumerate(cardmsg.TEXT)])
    cast = [l.split('|') for l in credits.CAST.strip().split('\n')]
    rows = [(j, e, a) for j, e, a in cast] + [(*l.split('|')[:2], '') for l in credits.TEXT.strip().split('\n') if '|' in l]
    sheet('Ending credits', ['Japanese', 'English', 'Actor'], [40, 40, 26], rows)
    sheet('Names in menus', ['Original', 'Now'], [20, 20], cardmsg.NAMES)
    wb.save(os.path.join(R, 'script', 'MSGundam2_script.xlsx'))


main()
