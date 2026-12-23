# Technical notes - Mobile Suit Gundam Version 2.0 (PS1, 1996)

First survey 2026-12-22 (from the Claude app, scripts in tools/survey/).

## Discs
- Normal: Track 01 MODE2/2352 data, volume MOBILE_SUIT_GUNDAM2, 286,041 sectors (447,298,656 bytes).
  Limited Edition: 286,018 sectors (447,244,560 bytes) - the same files at slightly different positions
  (e.g. BGM\SE00\S01BGM00.SQD at LBA 184202 vs 184179). Tracks 02-12 (CD audio) are byte-identical in size
  between the two. **Both Redump-verified 2026-12-22** (below).
- Programs: EXE\BOOT.EXE, ENDING.EXE, STG01-STG15.EXE (0.7-0.8 MB each), 21 EXE in all (14 MB).
- Folders: BGM\ (SE00/SE01 .SQD sequences, VB00/VB01 .BOD, VH00/VH01), BIN\ (0, 00-02, SE00-02), IMG\00-06
  (83 .IMG pictures), STR\ (19 movies, 338 MB), STREAM\00-06 (streamed data - voice? check), TMD\00-05 (models),
  plus .VEW 27, .HED 52, .LMD 67, .TTL 18 (title cards? check).

## Text (first survey - superseded by "Survey 2")
- Plain Japanese only in ENDING.EXE (staff credits: 機動戦士ガンダムｖｅｒｓｉｏｎ２．０, cast names 古谷徹 ...). Everything else
  on screen is in pictures (IMG, TTL, TIM inside archives) and the voiced STR movies (~19 minutes, estimate from
  338 MB) + possibly STREAM\ voice.
- Size: small text; the work is movie subtitles + pictures + ending credits, twice (two images).

## Related English work
- None found.

## Survey 2, Claude Code (2026-12-22)
### Discs
- Data tracks = Redump exactly (libretro mirror of the DAT): normal SLPS-00280 SHA-1 35B81A2FDFBC54498569439BF863B7C9E83F6487;
  Limited Edition SLPS-00281 SHA-1 EDDB21B185EEF96E029A9577B1AF6FA77A9F6B99. Audio tracks 02-12 have the same SHA-1 in both
  editions (work/hashes.txt); not compared with Redump (the mirror lists only the data track).
- Normal vs Limited: only the 21 EXEs, BIN/0/LOAD00.IMG (loading picture) and SYSTEM.CNF differ (the two boot files
  SLPS_002.80/.81 are identical). The movies have the same content (only sector addresses in the headers differ).
  Pictures, voices, movies, messages: one job for both. Extracted: work/disc (normal), work/disc_le (only differing files).
- Track 01 = 190,178 sectors (the 286,041 of the first survey was size/2048... wrong). Files end at sector 190,027.
### Compression (tools/lz.py, tested on every packed file: unpacks to the last byte, repacks no bigger)
- IMG TTL VEW BIN HED LMD: u16 token count, flag bytes MSB first (1 = copy: 6 bits length-1, 10 bits distance-1).
### Japanese on screen
- 14 stage-title cards IMG/02/TITLE01-14.TTL (16-bit TIM, white on black, 32 high, up to 288 wide).
- Ending credits: IMG/06/ENDTEX.BIN font + full-width text in ENDING.EXE.
- Menu / memory-card messages: ~45 strings, half-width kana, "@f0" katakana font, "@f1" hiragana font (font picture in
  BIN/00/OPTTEX00.BIN); the same list is in every EXE (tools/kanatext.py -> work/kana_*.txt); TITLE = BOOT, both editions.
- Memory-card save title (Shift-JIS) in the EXEs: "SC" block, 機動戦士ガンダムＶｅｒｓｉｏｎ２．０.
- Everything else is English or has no text: menus, options, HUD, loading pictures, stage textures, MS viewer (VEW).
- Menu buttons: Circle = confirm (Cross does nothing).
### Movies (320x240, 15 fps, 24-bit colour, 37.8 kHz stereo XA)
- Speech in OP, ST01-07, 09, 10, 12, 13, 14, END2, CM (OPTIONS > SPECIAL MOVIE). ST08, ST11, END1: only Whisper's stock
  phrases (music) - to confirm.
### Voices: STREAM/*.VH + .VB (Sony VAB, 1 sample each; tools/vab.py)
- 71 clips, 769 s at 11025 Hz. They ARE speech without text on screen: SnnCLR (13) = narration after each stage
  over the STCLR pictures; SnnCxx = character cut-ins (IMG/00-01), SnnCQx / CEx / CTx = other in-stage lines.
  Rate 11025 Hz judged from a Whisper speed test (16000/22050 too fast): confirm from the SPU pitch in the game.
### Program (addresses: STG01.EXE, normal edition; every EXE has the same code at other addresses)
- Movie record 0x60 bytes: name, +0x44 last frame, +0x48 position. Table 0x8009162C. Player 0x80017848(movie), called at
  0x80017810 inside 0x800177B8; frame number 0x800BF124; decode state 0x800BF0E8.
- Strip callback 0x80017EA0 (16 x 240, 24-bit = 0x2D00 bytes; two buffers 0x80151800 / 0x8017A840): LoadImage at
  0x800180E0 with a0 = rect, a1 = strip. Subtitles can be drawn into the strip before it is uploaded.
- File record 0x5C bytes: name (0x40), +0x40 destination, +0x44 position, +0x48 size. 0x80059868(rec, n) looks files up by
  name; 0x80059954(rec, n, mode) reads (via 0x800E3A18) and unpacks them to their destination.
- Code is unoptimised (-O0): the player's start (0x80017920-0x800179E0) and 0x80017C70 can be rewritten shorter, which
  gives room for a hook without touching anything else.
- Zero in every dump so far (movie and after): 0x801EFF60-0x801FE020 (stack top 0x801FFF00) - candidate for subtitle code.

### Movie subtitles (tools/moviesubs.py, text script/movies.json)
- One packed file per movie, \IMG\04\SUBnnX.BIN, loaded by the game's own loader just before the movie.
- Memory: player buffer A + 0x10000. The buffer is 0x25800 bytes, the largest unpacked picture of all movies is 0xF304
  (tools/survey/vlcmax.py), and the player clears it before every movie, so nothing of the game's is lost there.
- Do NOT use 0x801F0000: stage 10 has its sound effect table (from 0x801EE9C0) there before the movie.
- Do NOT use the loader's scratch buffer (0x11000 bytes): the movie player uses it as its CD ring buffer.
- Timing = picture number in the stream header, taken over only at the first strip of a picture (else a subtitle switches in
  mid-picture; seen in DuckStation, not in PCSX-Redux).
- Two player versions: normal STG09-12 lack the clearing of field 0x3C; STG05 has its buffers at 0x80140000. find() follows calls.
- mipsasm now refuses a load in a branch delay slot (cost us a memory-trashing bug).
### Test discs
- build_disc.py NAME normal|le --jump N: NEW GAME starts stage N (test only).
- DuckStation opens neither "../" nor "C:/" in a cue: full paths with backslashes. ds_run.ps1 now stops with its error text.
- The white noise in stage 10's cockpit is the game's own effect (also on an unsubtitled disc).
### Stage titles (tools/titles.py): IMG/02/TITLE01-14.TTL, 16-bit TIM, screen position in the TIM; size may change.

### Voices: how the game plays them (addresses STG01.EXE, normal edition) - for the voice subtitles
- 0x8005CB64(n) starts voice n: n = index into the \STREAM records (VH + VB, 2 x 0x5C bytes each) at 0x800A3088. Every voice goes
  through it: cut-ins, in-stage radio, stage narration (SnnCLR, always the last record).
- 0x8005CBC4 is called every frame; state halfword 0x800BE1E8: 0 idle, 1-9 loading, 10 playing, 11 ending. 0x8005D744() -> 3 when finished.
- 0x8005A48C = the screen after a stage: STCLR picture (2 textured quads), fade, voice n = 3, START stops it.
- 0x80013B40 = end of frame (buffer flip). Voice data streams through 0x80166080-0x80169E80.

### Voice subtitles (tools/stagevoice.py)
- One packed file per stage program, \IMG\06\VOCnn.BIN (code, small font, text; ~1.5-2.7 KB packed), unpacked just below 0x801FDE00.
  Smallest free room: stage 8, 2 KB to spare. (/IMG/04's directory sector is full, so the files are in /IMG/06.)
- Loaded right after the game's own "load all files" call (jal to the pattern of 0x80059B3C) by a small loader put in the place of a
  function that nothing refers to (tools/unusedfn.py proves it: no call, address pair, stored pointer). Works in all 18 stage
  programs, also those without a movie (15-18). The loader then writes the two hooks: voice start and the last DrawOTag of a frame.
- Text is drawn from a strip of video memory right of the screen (x 384-447, y 256-303, colours at 384,304): only movies use it.
  First tried 896,256: stages 2, 3, 4, 8 have pictures there.
- Voice number = order of the \STREAM records in the program. Time = vertical blanks since the state became 10.
- In stages at the top (y 40, under the monitors), narration (SnnCLR) at the bottom, up to 3 lines.
- Tests: tools/survey/voccheck.py (memory untouched, hooks there); a stage is ended at once by changing the main loop's call into
  "ori v0,zero,2" (needs -interpreter: -dynarec does not see changed code).
- mipsasm: .ascii cannot hold ';' (comment) - a file name without ";1" makes the game search for ever.

### Memory-card messages (tools/cardmsg.py)
- One function (BOOT 0x8002BC78) shows message 0-27 through the printer 0x8003CAF0 (font object: style 0 = 8x8 capitals, 1 = katakana,
  2 = hiragana, each with a table u, v, width). One object has one letter size for everything. Our letters are in the free
  lower rows of the kana picture (BIN/00/OPTTEX00.BIN, the same file in both editions), reached through the hiragana table.
- ENDING.EXE has the function too but never loads the picture: left alone.
- Save title: Shift-JIS, 64 bytes, behind "SC" 13 01, once in every program.

### Ending credits (ENDING.EXE)
- Strings 0x80069970-0x8006A22C (names, jobs), reached by 8-byte records from 0x80072E14 on; pages (count, records) from 0x8006A22C.
  Font: IMG/06/ENDTEX.BIN; it has 8-dot Latin letters A-Z a-z ( ) & already used by the English lines.

### CM movie (OPTIONS > SPECIAL MOVIE)
- 1214 pictures, 81 s. Subtitled disc, PCSX-Redux, same start state: 2 of 3 runs played to the end; the first stopped at about 42 s, went
  back to OPTIONS and started the movie again without a scripted key press. Cause not proven (guess: START and Circle from a real
  controller reaching the emulator). Look for it again in DuckStation / other movies.
### Credits check
- build_disc.py --jump 99 starts the ending; first page at ~frame 780, a page about every 5 s, end at ~frame 14500.
  The apostrophe (M'Quve) is our own letter in the font cell behind Z (ENDTEX.BIN).
