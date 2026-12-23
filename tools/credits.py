r"""Ending credits in English (ENDING.EXE). NOTES.md "Ending credits".

The game's credits font already has narrow Latin letters (A-Z a-z ( ) &, 8 dots each), used by its own English lines. The strings are
reached through records (x, y, pointer) and pages (count, pointers to records): the English goes into the same string area, the records get
the new addresses, and the lines of a page move left together where they would leave the safe area.
Names: spelling of the staff roll of the 1995 game (already in Latin letters there) where the person is in it; cast = usual spelling;
the others are read from the characters. GUESS = readings that could be different.
  python -X utf8 -I tools/credits.py       print the pages
"""
import os
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

BASE = 0x8000F800
RIGHT = 304
CAST = """アムロ・レイ|Amuro Ray|Toru Furuya
シャア・アズナブル|Char Aznable|Shuichi Ikeda
ブライト・ノア|Bright Noa|Hirotaka Suzuoki
カイ・シデン|Kai Shiden|Toshio Furukawa
ハヤト・コバヤシ|Hayato Kobayashi|Kiyonobu Suzuki
ミライ・ヤシマ|Mirai Yashima|Fuyumi Shiraishi
セイラ・マス|Sayla Mass|You Inoue
フラウ・ボウ|Fraw Bow|Rumiko Ukai
ララァ・スン|Lalah Sune|Keiko Han
ガルマ・ザビ|Garma Zabi|Katsuji Mori
ドズル・ザビ|Dozle Zabi|Tessho Genda
スレッガー・ロウ|Sleggar Law|Makio Inoue
ランバ・ラル|Ramba Ral|Masashi Hirose
マ・クベ|M'Quve|Kaneto Shiozawa
シャリア・ブル|Challia Bull|Shojiro Kihara
デニム|Denim|Kenichi Ogata
ガイア|Gaia|Shinpachi Tsuji
オルテガ|Ortega|Issei Futamata
パイロット|Pilot|Koji Totani
ギレン・ザビ|Gihren Zabi|Banjo Ginga
ナレーション|Narrator|Ichiro Nagai"""
TEXT = """キャスト|Cast
スタッフ|Staff
プロデューサー|Producers
浅沼  誠|Makoto Asanuma
牛村  憲彦|Norihiko Ushimura
ゲームデザイン|Game Design
林  広幸|Hiroyuki Hayashi
佐々木  浩司|Kouji Sasaki
プログラムチーム|Program Team
大津  哲也|Tetsuya Ohtsu
宋  賢一|Kenichi Sou
霜垣  大助|Daisuke Shimogaki
木村  俊夫|Toshio Kimura
劉  條宇|Jou Ryu
グラフィックチーム|Graphic Team
高梨  誠|Makoto Takanashi
真野  仁志|Hitoshi Mano
横地  一頼|Kazuyori Yokochi
佐藤  裕子|Yuko Sato
サウンドチーム|Sound Team
山田  耕治|Koji Yamada
柳下  啓昭|Hiroaki Yagishita
ＣＧ制作|CG Production
ベックＣＧチーム|BEC CG Team
浅井  眞澄|Masazumi Asai
相原  高幸|Takayuki Aihara
岡田  義一|Yoshikazu Okada
八木  寛文|Hirofumi Yagi
徳島  雅彦|Masahiko Tokushima
小野崎  武|Takeshi Onozaki
五月女  晃久|Akihisa Saotome
内掘  利広|Toshihiro Uchibori
平  正昭|Masaaki Taira
瀬下  裕幸|Hiroyuki Seshita
神野  道子|Michiko Kamino
渡辺  正志|Masashi Watanabe
名越  輝幸|Teruyuki Nagoshi
市山  康二(協力)|Kouji Ichiyama (Cooperation)
青映社|Seieisha
上坂  浩光|Hiromitsu Kousaka
児玉  正男|Masao Kodama
旗豊  直喜|Naoki Hatatoyo
日高  肇|Hajime Hidaka
藤吉  清美|Kiyomi Fujiyoshi
伊藤  雅紀|Masaki Ito
高橋  伸幸|Nobuyuki Takahashi
ストーリーボード|Storyboard
橋本  正紀|Masanori Hashimoto
ＩＭＡＧＩＣＡ|IMAGICA
笠原  由起|Yuki Kasahara
福本  正紀|Masanori Fukumoto
小野  栄造|Eizo Ono
今村  和宏|Kazuhiro Imamura
早川  治久  @B|Haruhisa Hayakawa  @B
山中  紀昌  @C|Kishou Yamanaka  @C
小島  久政|Hisamasa Kojima
外山  昭彦(TP)|Akihiko Toyama (TP)
長田  雄二(TP)|Yuji Osada (TP)
橋本  住明(Tb)|Sumiaki Hashimoto (Tb)
菅原  伸行|Nobuyuki Sugawara
勝田  耕史|Koji Katsuta
ＪＵＬＩＯ  ＤＥＲＴＯＮＩ|JULIO DERTONI
音響監督|Sound Director
浦上  靖夫|Yasuo Urakami
効果|Sound Effects
フィズサウンドクリエイション|Fizz Sound Creation
松田  昭彦|Akihiko Matsuda
整音|Sound Mixing
大城  久典|Hisanori Oshiro
録音スタジオ|Recording Studio
ＡＰＵスタジオ|APU Studio
音響制作|Sound Production
オーディオ・プランニング・ユー|Audio Planning U
タイトルロゴ|Title Logo
＆|&
パッケージビジュアルクリエイト|Package Visuals
田島  照久|Teruhisa Tajima
宣伝担当|Sales Promotion
渡辺  ひろたか|Hirotaka Watanabe
大塚  賢一郎|Kenichiro Otsuka
スペシャルサンクス|Special Thanks
佐藤  剛司|Takeshi Sato
河阪  由美子|Yumiko Kawasaka
飯島  佐知子|Sachiko Iijima
(バンダイビジュアル)|(Bandai Visual)
伊藤  秀一|Shuichi Ito
桃井  博之|Hiroyuki Momoi
クリエイティブ・ノア|Creative Noah
飯草  良花|Yoshika Iigusa
福住  雅広|Masahiro Fukuzumi
制作|Developed by
株式会社ベック|BEC
製作|Produced by
株式会社バンダイ|BANDAI"""
GUESS = ('Jou Ryu', 'Takayuki Aihara', 'Michiko Kamino', 'Naoki Hatatoyo', 'Masanori Hashimoto', 'Yuji Osada', 'Sumiaki Hashimoto',
         'Takeshi Sato', 'Yoshika Iigusa', 'Yumiko Kawasaka', 'Kiyomi Fujiyoshi', 'Yuki Kasahara', 'Koji Katsuta')


def tables(b):
    """-> [[(record address, x, y, text address, text)]] = pages, start and end of the string area"""
    k = b.find('キャスト\0'.encode('cp932'))
    assert k > 0
    start = k
    q = b.find(b'@G\0\0', k)
    a = q + 4
    u = lambda o: struct.unpack_from('<I', b, o)[0]
    pages = []
    while 0 < u(a) < 20:
        page = []
        for i in range(u(a)):
            r = u(a + 4 + 4 * i)
            x, y, t = struct.unpack_from('<hhI', b, r - BASE)
            page.append((r, x, y, t, b[t - BASE:b.index(b'\0', t - BASE)].decode('cp932')))
        pages.append(page)
        a += 4 + 4 * len(page)
    return pages, start, q


def english():
    d = dict(l.split('|') for l in TEXT.split('\n'))
    c = {j: (e, n) for j, e, n in (l.split('|') for l in CAST.split('\n'))}
    return d, c


def layout(pages):
    d, c = english()
    out = []
    for page in pages:
        cast = [c.get(t.split('  ')[0]) if '  ' in t else None for *_, t in page]
        w = max((len(x[0]) for x in cast if x), default=0) + 2
        new = []
        for (r, x, y, _, t), k in zip(page, cast):
            if k:
                e = k[0].ljust(w) + k[1]
            else:
                e = d.get(t, t)
                assert all(ch < '\x7f' for ch in e), t
            new.append([r, x, y, e])
        for x0 in {n[1] for n in new}:                     # lines that start together stay together
            grp = [n for n in new if n[1] == x0]
            m = max(len(n[3].split('  @')[0]) + (4 if '  @' in n[3] else 0) for n in grp)
            for n in grp:
                n[1] = max(16, min(x0, RIGHT - 8 * m))
        for l in new:                                      # two columns too close: the left one goes to the heading's x
            if any(0 < r[1] - l[1] and abs(r[2] - l[2]) < 16 and l[1] + 8 * len(l[3]) > r[1] - 16 for r in new if len(r[3]) > 3 < len(l[3])):
                for n in [n for n in new if n[1] == l[1]]:
                    n[1] = min(32, n[1])
        out.append(new)
    return out


def patch(b):
    pages, start, end = tables(b)
    out = bytearray(b)
    out[start:end] = bytes(end - start)
    p, seen = start, {}
    for page in layout(pages):
        for r, x, y, e in page:
            if e not in seen and e != '@G':
                s = e.encode('ascii') + b'\0'
                assert p + len(s) <= end, 'credits too long'
                out[p:p + len(s)] = s
                seen[e], p = p + BASE, p + len(s)
            struct.pack_into('<hh', out, r - BASE, x, y)
            if e != '@G':
                struct.pack_into('<I', out, r - BASE + 4, seen[e])
    m = b.find(b'XYZ      abc') + 3                        # the font's letter list: first empty cell behind Z = our apostrophe
    assert m > 3
    out[m] = ord("'")
    return bytes(out)


PICTURE = '/IMG/06/ENDTEX.BIN'


def picture():
    """the credits font with an apostrophe in the cell behind Z (M'Quve)"""
    import lz
    raw = open(os.path.join(paths.ROOT, 'work', 'disc', *PICTURE.split('/')), 'rb').read()
    u = bytearray(lz.unpack(raw)[0])
    p = 0x40 + 8
    p += struct.unpack_from('<I', u, p)[0]
    assert struct.unpack_from('<4H', u, p + 4) == (960, 0, 64, 256)
    d = p + 12
    cell = lambda c: [d + y * 128 + c * 4 for y in range(16)]
    assert not any(any(u[q:q + 4]) for q in cell(26))
    ink = [v for q in cell(8) for x in u[q:q + 4] for v in (x & 15, x >> 4) if v]      # the letter I
    ink = max(set(ink), key=ink.count)
    for q in cell(26)[2:6]:
        u[q + 1] = ink << 4                                # one dot wide, like the strokes of the letters
    out = lz.pack(bytes(u))
    assert len(out) <= (len(raw) + 2047) // 2048 * 2048
    return {PICTURE: out}


if __name__ == '__main__':
    for ed in ('disc', 'disc_le'):
        b = open(os.path.join(paths.ROOT, 'work', ed, 'EXE', 'ENDING.EXE'), 'rb').read()
        P = tables(b)[0]
        o = patch(b)
        if ed == 'disc':
            for old, new in zip(P, layout(P)):
                print('---')
                for a, n in zip(old, new):
                    print('%4d,%3d -> %4d  %-34s %s' % (a[1], a[2], n[1], n[3], a[4]), '' if 8 * len(n[3]) + n[1] <= 312 else '<<< wide')
        print(ed, len(P), 'pages', sum(map(len, P)), 'lines')
