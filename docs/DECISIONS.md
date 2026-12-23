# Decisions

User decisions are in docs/PLAN.md ("Decisions made by the user"). Decisions taken while working
unattended go here, each with how to reverse it.

## 2026-12-22 (unattended)
- Stage titles that are TV episode titles use the official English episode title (en.wikipedia.org "List of Mobile Suit Gundam
  episodes"): stages 2, 3, 6, 7, 10, 12, 13, 14. The others (1, 4, 5, 8, 9, 11) are our own translation.
  Reverse: edit script/titles.json, rebuild.
- Subtitles are drawn into the movie picture in memory (white, grey edge, black box behind every line).
  Reverse: colours in tools/moviesubs.py LEVEL / card().
- New files go into the 150 empty sectors at the end of the data track; nothing on the disc moves.
- CM movie (three Bandai adverts): the user decided on 2026-12-22 to subtitle it ("CM" in script/movies.json).
- Voice subtitles: loaded after the game's own files, drawn from the video memory strip x 384-447, y 256-303; in a stage at the top
  under the monitors, narration at the bottom. Reverse: leave stagevoice.patch out of tools/moviesubs.py programs().
- Two voice clips that are only screams (S07C01, S09C01) have no subtitle. Reverse: script/voices.json.
- Memory-card messages: our own mixed-case letters in the kana picture (the game's 8-dot capitals were hard to read).
  Reverse: leave cardmsg out of programs() / build_disc.py.
- Save title on the console's card screen: full-width "Mobile Suit Gundam 2.0". Reverse: cardmsg.title().
- The game's own Latin misspellings are corrected to the official names (AMURO REY, KAY.SIDEN, ZIONG, AZZEM, GRUBLO, ZUGOCK, BYGZAM ...;
  also VALCAN, SPLAY, SMALE): cardmsg.NAMES. Reverse: leave cardmsg.names out of programs().
- Ending credits: spelling from the developers' own Latin staff roll in the 1995 game where the name is there; the rest are usual
  readings, the uncertain ones listed in tools/credits.py GUESS. One difference on purpose: the 1995 roll has "Takafumi Aihara", but
  the name here is written with characters read Takayuki. Reverse: edit TEXT in tools/credits.py.
- Title credit stands above the logo: the menu and the copyright line take the room below. Reverse: BASE in tools/titlecredit.py.
