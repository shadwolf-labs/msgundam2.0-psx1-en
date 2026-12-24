# Mobile Suit Gundam Version 2.0 (PlayStation) — English Translation

An English fan translation of *Kidou Senshi Gundam Version 2.0* (機動戦士ガンダム Ver.2.0, Bandai, 1996) for the Sony
PlayStation, by **shadwolf-labs**. Both editions are supported: the normal edition and the Limited Edition.

**Also known as:** Kidou Senshi Gundam Ver. 2.0. **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0** (22 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![A stage with its radio voice subtitled](screenshots/stage_voice.png)

![The first stage's movie](screenshots/movie.png)
![The desert movie](screenshots/movie_desert.png)

![A stage title card](screenshots/stage_title.png)
![A memory card message](screenshots/memory_card.png)

## Translated

- English subtitles for the speech in the movies; songs are not subtitled
- English subtitles for the voices in the stages (radio lines) and the narration after the stages
- The adverts under OPTIONS > SPECIAL MOVIE, subtitled
- The stage title cards
- The memory card messages and the save's name on the console's memory card screen
- The ending credits
- The original's own misspelt names in Latin letters (AMURO REY, ZIONG, GRUBLO ...)
- The title screen (with a credit line)

Names follow the official English names of *Mobile Suit Gundam* (Amuro Ray, Char Aznable, Bright Noa, Sayla Mass ...).

## Patching

Only Track 01 changes; the music tracks stay as they are. Choose the patch for your edition:

| Your copy (Redump) | Patch |
|---|---|
| `Mobile Suit Gundam - Version 2.0 (Japan) (Track 01).bin` | `Mobile.Suit.Gundam.Version.2.0.Normal.Edition.English.1.0.xdelta` |
| `Mobile Suit Gundam - Version 2.0 (Japan) (Limited Edition) (Track 01).bin` | `Mobile.Suit.Gundam.Version.2.0.Limited.Edition.English.1.0.xdelta` |

Apply it with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher. Give the patched file
the original Track 01's name (or edit the `.cue` to match) and start the game from the original `.cue`. The patch refuses a
file that is not the right dump.

Checksums of Track 01 before patching (Redump):

| Edition | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Normal | 447,298,656 | 955432EA | b1b9932cbf2f1f798bc60ad2a8dc70bf | 35b81a2fdfbc54498569439bf863b7c9e83f6487 |
| Limited | 447,244,560 | 0B962CFB | 834d7fa526717fd9e6b03d72008d11f0 | eddb21b185eef96e029a9577b1af6fa77a9f6b99 |

After patching (English 1.0):

| Edition | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Normal | 447,298,656 | C1990DEF | f34ff7208ae3f5253ab3bcf2087a73c5 | aa7814ab215c3b79d7a1d865df084dbd087a5351 |
| Limited | 447,244,560 | 8108A558 | 91d54d09b2208371a6bd7c646f0247c3 | 3d3dcce366df3d31bd177bf8a3a400ffc00be494 |

The patched game is meant to run on a real PlayStation; the emulators used in making it were PCSX-Redux and DuckStation.

## Notes

- The game does not give the reading of some staff names in the ending; those use the most likely one.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow). No game data is
included in this repository. Put the Redump files in the project folder and extract the disc files to `work/disc` (normal
edition) and `work/disc_le` (Limited Edition); then `python -X utf8 tools/release.py 1.0 normal` (or `le`) makes the patch.
[`NOTES.md`](NOTES.md) describes the game's formats and the techniques used.

## Credits

Translation and tools by shadwolf-labs. Fonts: Cabin (SIL Open Font Licence) and DejaVu (Bitstream Vera licence), see
[`tools/fonts`](tools/fonts).

*Mobile Suit Gundam* © SOTSU AGENCY / SUNRISE, game © BANDAI 1996. This is an unofficial fan translation; it contains no game data.
