# Open points (to verify when playing the English ROM)

Format: [ID] where -- issue -- what to check / who can answer. Status: OPEN / DONE.

## Engine / technical
- [T1] OPEN  Inline inserts: terminator `<08>` prints a NAME and `<07>` a NUMBER on the SAME ROW; the next line continues that row; a raw `{R:01}` forces a new row. English rows are written so prefix+value+suffix <= 12 (e.g. "So <08>" + " is"). Check long names (Horiguchi=9 letters) -- which name strings does `08` print and how wide? (S05 M37/41/42/43, S08 M02/M34/M45/M46.)
- [T2] OPEN  Pages with 4 lines (S05 M01, M37) kept as in the JP structure. Check rendering (does the 4th line show, scroll, or clip?).
- [T3] OPEN  `<07>` number insert (S01 M46/M48: "me <07> times!"): check 1 vs 2 digits fit on the row.
- [T4] OPEN  Control codes `{R:0F}{R:02}`, `{R:03}`, `{R:0C}`, `{R:13}{R:00}`, `{R:16}{R:0A}` precede choice prompts / special windows. Semantics unknown, preserved verbatim.
- [T5] OPEN  Choice prompts (leading space + `<0A>` last line): S02 M17, S03 M05/M15/M23, S06 M29/M30/M32/M34/M42. Check layout/cursor position and that options are readable.
- [T6] OPEN  Evidence label messages (S03 M00-M02: `{R:01}` + 1 line). Check the window width/height.
- [T7] OPEN  Lines ending `<00>` (S02, S03, S05 M00/M08/M17/M27): unknown window type (monologue?). Check one-page limit.

- [T8] OPEN  Culprit-accusation strings are a fixed table in bank 3 (file 0x1D262, 8-byte entries: 0x86 + 6 chars + 00): "Tamura!", "Owner!", "Makoto!", "Midori!", "Okubo!", "Taeko!", "Horiguchi!", "Mizuho!". English must fit 6 glyphs ("Horiguchi" will need a short form, e.g. "Ken"). Not translated yet.
- [T9] NOTE  Messages containing `<08>`, `<00>`, or special `{R:..}` codes can HANG a preview harness when placed out of context (needs game state). Don't test them in isolation; test in the real game.

## Speakers / story context
- [S1] OPEN  S05 M15-M16: who is accused as "not really father and child" and who answers ("my brother and I")? Wording may need changing.
- [S2] DONE/PARTLY  Portrait 11 = Taeko, 12 = Ken Horiguchi, 17 = Shinichi (verified). Still check: S01 mirror-room taunter also uses tag 12 -- is it Horiguchi?
- [S3] OPEN  S04 M10/M36/M37: Midori ("Daddy") vs Makoto ("Father") assignments are guesses.
- [S4] OPEN  S05 M34: culprit's gender unknown -> neutral "they/their". Replace once known.
- [S5] OPEN  S01 mirror-room taunter (tag 12) wording ("Hee hee hee!") -- tone check.
- [S6] OPEN  Pronoun/gender for unnamed speakers throughout (no tags in many messages).

- [L1] OPEN  Some lines were shortened for space; please flag any that lose meaning: S09 M02/M24/M29, S10 M00/M05, S11 M10 ("Nile's Tear, priceless!?" -- the JP states the jewel is worth several hundred million yen).
- [L2] OPEN  Stream 11 mini-game menus use many raw control codes ({R:..}); check the crane / skateboard / juggling / mirror games' prompts and result messages in context (S11 M00-M44).
- [L3] OPEN  The single-glyph ellipsis (…) is tiny on screen; I used it only where a line was 1 glyph too long. Consider redrawing it.

## Not yet done
- [N1] Title/menu/config strings (bank 3, uncompressed): GAME START, PASSWORD ENTRY, QUIT, etc.
- [N2] Staff credits (bank 2).
- [N3] Text baked into graphics (backgrounds, title logo, menu scrolls) -- later MVP.
- [N4] Streams 12-36 (in progress; streams 0-11 done, see translation/ folder).
