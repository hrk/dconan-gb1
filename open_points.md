# Open points (to verify when playing the English ROM)

Format: [ID] where -- issue -- what to check / who can answer. Status: OPEN / DONE.

## Engine / technical
- [T1] **DONE** Inline inserts: terminator `<08>` prints a NAME and `<07>` a NUMBER on the SAME ROW; the next line continues that row; a raw `{R:01}` forces a new row. English rows are written so prefix+value+suffix <= 12 (e.g. "So <08>" + " is"). **RESOLUTION**: the `<08>` name table (bank 7 @0x1C6A3, 8 far pointers @0x1C68B) now holds Tamura / Owner / Makoto / Midori / Okubo / Taeko / Ken / Mizuho (max 6 letters, no honorifics), so the 12-glyph row budget can no longer overflow. Context: S05 M37/41/42/43, S08 M02/M34/M45/M46.
- [T2] **DONE**  Pages with 4 lines (S05 M01, M37) kept as in the JP structure. Check rendering (does the 4th line show, scroll, or clip?). **RESOLUTION**: they're all control codes.
- [T3] **DONE** `<07>` number insert (S01 M46/M48: "me <07> times!"): check 1 vs 2 digits fit on the row. **RESOLUTION**: `<07>` range is 1-20 (Mirror-copy game), at most two digits, fits the space.
- [T4] OPEN  Control codes `{R:0F}{R:02}`, `{R:03}`, `{R:13}{R:00}`, `{R:16}{R:0A}` precede choice prompts / special windows. Semantics unknown, preserved verbatim.
- [T5] **DONE** Choice prompts (leading space + `<0A>` last line): S02 M17, S03 M05/M15/M23, S06 M29/M30/M32/M34/M42. Check layout/cursor position and that options are readable. **RESOLUTION**: work fine in playthrough.
- [T6] **DONE** Evidence label messages (S03 M00-M02: `{R:01}` + 1 line). Check the window width/height. **RESOLUTION**: they're 15 glyps long, fixed in `translate_tool.py`
- [T7] **DONE** Lines ending `<00>` (S02, S03, S05 M00/M08/M17/M27): unknown window type (monologue?). Check one-page limit. **RESOLUTION**: they're mostly the final messages before the "END" label appears.
- [T8] **DONE** Culprit-accusation strings are a fixed table in bank 3 (file 0x1D262, 8-byte entries: 0x86 + 6 chars + 00): "Tamura!", "Owner!", "Makoto!", "Midori!", "Okubo!", "Taeko!", "Horiguchi!", "Mizuho!". English must fit 6 glyphs ("Horiguchi" will need a short form, e.g. "Ken"). Not translated yet. **RESOLUTION**: shortened Horiguchi to Ken.
- [T9] NOTE  Messages containing `<08>`, `<00>`, or special `{R:..}` codes can HANG a preview harness when placed out of context (needs game state). Don't test them in isolation; test in the real game.

## Speakers / story context
- [S1] **DONE** S05 M15-M16: who is accused as "not really father and child" and who answers ("my brother and I")? Wording may need changing. **RESOLUTION**: fixed in playthrough.
- [S2] **DONE** Portrait 11 = Taeko, 12 = Ken Horiguchi, 17 = Shinichi (verified). Still check: S01 mirror-room taunter also uses tag 12 -- is it Horiguchi? **RESOLUTION**: all portraits and expressions have been mapped. Initial assumption (decimal) was wrong; codes are in hex. The full map is in glossary.md.
- [S3] **DONE** S04 M10/M36/M37: Midori ("Daddy") vs Makoto ("Father") assignments are guesses. **RESOLUTION**: fixed in playthrough. Naming rules in glossary.md.
- [S4] **DONE** S05 M34: culprit's gender unknown -> neutral "they/their". Replace once known. **RESOLUTION**: fixed in playthrough, kept they/them until known or if the same dialogue is used for male/female characters. Check glossary.md.
- [S5] **DONE** S01 mirror-room taunter (tag 12) wording ("Hee hee hee!") -- tone check. **RESOLUTION**: fixed in playthrough.
- [S6] **DONE** Pronoun/gender for unnamed speakers throughout (no tags in many messages). **RESOLUTION**: fixed in playrhrough.

- [L1] **DONE** Some lines were shortened for space; please flag any that lose meaning: S09 M02/M24/M29, S10 M00/M05, S11 M10 ("Nile's Tear, priceless!?" -- the JP states the jewel is worth several hundred million yen). **RESOLUTION**: Fixed in playthrough. Kept messages 1:1 to the japanese length as much as possible, added pages where nuances could be lost or the compacted text didn't flow.
- [L2] **DONE/PARTLY** Stream 11 mini-game menus use many raw control codes ({R:..}); check the crane / skateboard / juggling / mirror games' prompts and result messages in context (S11 M00-M44). **RESOLUTION**: they all work, but I couldn't find the mental strength to play the skateboard game, lol.
- [L3] **DONE** The single-glyph ellipsis (…) is tiny on screen; I used it only where a line was 1 glyph too long. Consider redrawing it. **RESOLUTION**: redrawn to match the single dot positioning and added to our font table.

- [L4] **DONE** S12 M16 (puzzle solve time): structure `Oh! [num] min<09> [num] sec to / solve it!` -- guessed from raw codes {R:07}/<09>; check the real display (minutes/seconds numbers). **RESOLUTION**: fixed in playthrough. Check glossary.md.
- [L5] **DONE** `{R:0C}` standalone = page break, identical to `{PAGE}` (tested S13.M006: 3 lines + `{R:0C}` + 3 lines works; 4 lines before it corrupt the screen). `translate_tool.check_message` now treats it as a page end, so 3+3 passes. Optional: `{R:0C}` may be written as `{PAGE}` (same result).
- [L6] **DONE** S14 speakers are mostly untagged: lines assigned to Tamura (M02-03), Makoto/Midori (M05-07), Ken (M08, M12-14), Taeko (M12), Mizuho (M16-17) are inferred from content/voice. Please confirm when you see them in context. **RESOLUTION**: all tags have been fixed in playthrough.
- [L7] **DONE** Portrait tags 3/4/5 = Genta/Ayumi/Mitsuhiko confirmed by S12 M06-M08 voices. **RESOLUTION**: see S2 and glossary.md.

- [L8] **DONE** S15 M04/M17 (maze path memos) were split across 2-3 pages to keep the 'left/right hand on the wall' puzzle readable; please verify against the actual maze route (29 steps, turn at upper right, Great Hall). **RESOLUTION**: fixed in playthrough.
- [L9] **DONE** S17 M20 has a `<0D>` terminator in the middle of the message (JP structure kept: 3 lines, then 3 more). Check that the second half still shows. **RESOLUTION**: works fine in the playthrough.
- [L10] **DONE** S17 is mostly untagged chatter between the women/kids; speaker attributions inferred (Makoto M01/M26-28, Mizuho/Taeko-type staff M02-M04/M10-M19, Ayumi M06-M09/M33-M37). Please confirm in context. **RESOLUTION**: fixed in playthrough.
- [L11] **DONE** S16 M47-48: the 'ghost rumor' (mirror-copy ghost) -- check that it matches the mirror mini-game wording used in S01/S11. **RESOLUTION**: fixed in playthrough.

- [L12] **DONE** S18 (Conan's deduction) uses many `{R:02}/{R:0F}/{R:05}` prompts and 3 choice menus (M05, M12, M19): check option wording fits the menu (options are short on purpose: " Shirt out", " Maze grudge", " His aides"). **RESOLUTION**: fixed in playthrough.
- [L13] **DONE** S19/S20: the accusation lines use `"It's " + {R:08} + {R:01} + "You did it!"` (name on one row, then a new row). Check the name appears right after "It's " on the same row and nothing overflows (Horiguchi/Nobuhara are long). **RESOLUTION**: fixed in playthrough.
- [L14] **DONE** S20 M16: `"Then <08>" + {R:01}` -- same check for the inline name followed by a forced new row. **RESOLUTION**: checked/fixed in playthrough.
- [L15] **DONE** Culprit pronouns: where the culprit is unnamed in S18 I used neutral wording ("the culprit", "their job"); once you confirm who the culprit is in each branch we can make them specific. **RESOLUTION**: fixed in playthrough.

- [L16] **DONE** S21 M04/M14: the boosted-kick and karate moves use `<0F>` terminators and `{R:13}{R:00}` (mini-game / action prompts). Check the on-screen text timing in the fight scene. **RESOLUTION**: work good in the playthrough.
- [L17] ***DONE** S22 (roller coaster): tag-less dialogue between Ran, Kogoro, Tamura, Mizuho, Taeko and Ken -- speaker assignment inferred from content (M25-M28 Tamura/Ran, M35-M42 Mizuho/Taeko). **RESOLUTION**: fixed in playthrough.
- [L18] **DONE** S23 M38-M41 (Tamura's suicide note): wording is my reading of the bribery/forced-land-sale confession; please confirm against the scene when you see it (the note is addressed to Makoto and Midori). **RESOLUTION**: fixed in playthrough.
- [L19] **DONE** S23 M33-M34: the 'string trap' explanation is split across two messages; check it reads smoothly as one sentence. **RESOLUTION**: fixed in playthrough.


## SHOW-STOPPER (needs a dedicated fix)
- [P1] **DONE** Cipher puzzle adapted by `cipher.py`: posters 'FUN IS / FUNKY!' and 'BOOK / TICKETS!', answer ITISOKUBO (9 letters + 5 `!` switches = 14 picks), clue digits `1626 2128 16 / 17 2612 1428 / 1326 1112` updated in the grid screen and in the dialogue (S24 M33/M37, S25 M32). Tested in the emulator: the records match the game's expected tables and the confirm prompt appears. Played through.

- [L20] **DONE** S24-S26 are long chatty/deduction streams with many untagged lines; speaker attributions are inferred (S24 M07-M14 Ken/Taeko/Mizuho, M20 Genta, M21 Midori, M22-M27 Makoto/Conan; S25 M00-M07 Taeko/Ken/Mizuho, M28-M29 Midori). **RESOLUTION**: fixed in playthrough.
- [L21] **DONE** S26 M12/M24/M32 choice menus use short options (" Seatmate"/" Attendant", " Was killed"/" Had grudge", " Ride grudge"/" Skill pride"); verify they read correctly in the real menu. **RESOLUTION**: fixed in playthrough.

- [L22] **DONE** S27-S29 are the accusation branches. Name inserts used: S27 M26 (`It's you, [name]!`), S28 M43 (`[name] is dead!!`), S29 M02/M04/M22/M26/M30/M32/M33 (many raw `{R:08}`). Check each row displays the name without overflow (esp. Horiguchi, Nobuhara). **RESOLUTION**: fixed in playthrough.
- [L23] **DONE** S29 M02 adds an extra `{R:01}` to force the name onto its own row; S29 M30 uses a raw `{R:08}` where the Japanese used a `<08>` line terminator. Both are my redesigns for English word order. **RESOLUTION**: fixed in playthrough.
- [L24] **DONE** S27 M16-M17 (Tamura died in prison; poisoned pills) and S28 M25 are plot-critical wording; please confirm against the Japanese ending when you see it. **RESOLUTION**: fixed in playthrough.

- [P1b] **DONE** (the plan was wrong: it is a grid minigame, see WORKFLOW 7.9). Slogans/answer can be changed in `cipher.py` (POSTER1, POSTER2, PATH) plus the matching dialogue lines.
- [L25] **DONE** S30 M3/M25-M29 refer to 'ED 18' and to the typed answer; wording assumes the redesign above. S30 reveals Okubo as the culprit in the cipher branch (true ending path). **RESOLUTION**: fixed with the redesign of the cipher.

- [L26] **DONE** S33 M00-M07 (character profile cards): full names don't fit 12 glyphs, so the Nobuhara family and some staff use initials (Genji N., Makoto N., Midori N., T. Fujimoto, K. Horiguchi, M. Shiraishi). Cards dropped the JP leading indent. Tell me if you prefer another scheme (e.g. surname only). **RESOLUTION**: revised the wording, kept the indent and went for "relevant" name visible (e.g.: Ken instead of Horiguchi). Check glossary.md.
- [L27] **DONE** S35 M08 (button-guide menu): two-column options shortened to ' A Btn B Btn' / ' Start Sel.' to fit 12 glyphs; the original used two-space column gaps. Check the cursor lands on the right word. **RESOLUTION**: works good in the playthrough.
- [L28] **DONE** S32 M18-M19: the 'special rank' joke is cut off mid-sentence by the interruption (as in JP); check the pause/reaction reads naturally. **ESOLUTION**: fixed in playthrough-
- [L29] **DONE** S34 is hint/tutorial text and several lines are compressed; S34 M19 ('no planning') is a faithful rendering of a slightly contradictory JP line. **RESOLUTION**: fixed in playthrough.

## Not yet done
- [N1] **DONE** (needs playtest, see M-items)  Menus, config, password screen, attraction names, command window, accusation names, NAME-insert table, result/rank screen -- all in `nondialogue.py`.
- [N2] **DONE** Staff credits (bank 2). **RESOLUTION**: credits are already in English (!).
- [N3] **DONE** Text baked into graphics (backgrounds, title logo, menu scrolls) -- later MVP. **RESOLUTION**: all baked txt has been translated (`maps.py`, `nondialogue.py`)
- [N4] **DONE** All 37 dialogue streams translated: 1544/1565 messages; the other 21 are empty or control-only messages (kept as is). No Japanese glyph codes remain in dialogue.

## Menus / non-dialogue text -- all patched by nondialogue.py (in-place, same length, no pointers moved except the name table)
- [M1] **DONE** Title menu: "START" (JP: Game Start, 7 cells), "CODE" (Password, 5 cells), "SETUP" (Config, 5 cells). Password is shortened to CODE everywhere (title menu, password screen "ENTER CODE", results screen) because the JP label is only 5 cells wide. Tell me if you prefer PASS/PW. **RESOLUTION**: fixed in playthrough.
- [M2] **DONE** Config screen: "TEXT SPEED" with HI / MID / LOW (JP: fast / normal / slow, 3 cells each, so FAST/NORMAL/SLOW do not fit). **RESOLUTION**: changed to >>> >>, > for clarity.
- [M3] **DONE** Password screen cancel button reads END (JP: yameru = stop; 3 cells). Also END on the attraction OK/cancel prompts. **RESOLUTION**: changed all "yameru" to "ESC".
- [M4] **DONE** Attraction / mini-game select (cannot be reached by auto-play; please check each in the real screen): HORROR (Horror House), COASTER (Jet Coaster), MAZE (Giant Maze), "STORY / GAMES" (Story / Mini Game; second option kept at the same column so the cursor lines up), CRANE GAME, SKATING (Skateboard Experience), MIMIC (Mimic Ghost), PUZZLE (Wall-push puzzle), JUGGLING (Shinichi's Juggling). Names were cut to the JP cell widths; if a window has extra room I can lengthen them. **RESOLUTION**: works good in the playthrough.
- [M5] **DONE** Command window: "VIEW MAP  ACCUSE" / "PEOPLE  THINK" (JP: map / culprit deduction / profile / think). PEOPLE = JP "profile"; PROFILE (7) does not fit the 6-cell slot. Seen working in the emulator. **RESOLUTION**: works good in the playthrough.
- [M6] **DONE** Accusation name list (bank 3 @0xD262, 6 glyphs each): Tamura, Owner, Makoto, Midori, Okubo, Taeko, Ken, Mizuho. "Ken" stands for Horiguchi (9 letters do not fit); the JP "-da!" ending is dropped. Please check where this list shows. **RESOLUTION**: fixed in playthrough.
- [M7] **DONE** Results screen. Reported: stray marks from CODE (PA/DO) and the final ZU of S. HOLMES, and wrapped rank text. Cause: (1) two baked-dakuten tile variants behind CODE (replaced with the plain tile); (2) the rank text is placed through a 3x7 cell grid per rank that contained literal dakuten cells, and the old rows did not suit English. I rewrote all five grids: rank letter on top, then the name. D = DET. / BOYS, C = KOGORO, B = MEGURE, A = CONAN / EDOGAWA, S = HOLMES (the RANK label is already printed separately, so the title words were dropped). Not seen on screen yet: tell me how it looks. **RESOLUTION**: it... works.
- [M8] **DONE** Baked dakuten / handakuten marks above the old labels (title scrolls, password book page, config box) were separate tile variants; 7 tiles were replaced by their plain versions. Marks over other screens (attractions, results) may remain if those screens use the same trick.
- [M9] **DONE** Japanese baked into graphics, now confirmed visible in: title logo, map room labels (e.g. the "Hall" on the B2F map), possibly attraction signs. These belong to the graphics MVP (N3). **RESOLUTION**: check M3.
- [M10] NOTE  Name inserts (`<08>`) now print Tamura / Owner / Makoto / Midori / Okubo / Taeko / Ken / Mizuho. The Owner appears as just "Owner"; tell me if you want "Mr. Nobuhara" style (needs more bytes, would require relocating the table).

- [M11] **DONE** Title screen: banner and subtitle redrawn from the user's edited screenshot (47 tiles + 1 metatile repoint to the blank tile). Emulator render matches the edited image pixel for pixel. The コナン logo and the 名探偵 lettering are unchanged on purpose.
- [M12] **FIXED**  PUSH START lost its first letter: the importer had used tile 0x92 (the P of the blinking text) as a spare. It now reuses the blank tile; verified in the emulator.
- [M13] **DONE** Case cards (Horror House / Giant Maze / Jet Coaster: HORROR HOUSE / MURDER CASE etc.) and the password screen (CODE, PLAY GAMES?, YES / NO) redone with `screens.py`; card font read from fonts/serif8x16_bold_onblack_gb2bpp.txt. Per the user: "MURDER CASE" starts one tile to the right and the question is "MINIGAMES?" (one free tile on each side).
- [M14] **FIXED** Stray dakuten above the M of GAMES on the attraction page (reached after entering a code): it was the font's own mark glyph 0x0B used as a static tile; glyphs 0x0A/0x0B (handakuten/dakuten) are now blank. Verified in the emulator from your state.
- [M15] **DONE** Optional speedhack: `python3 build_patch.py --speedhack` builds conan_en_speedhack.ips (faster text: HI/MID/LOW = 1/2/3 frames per character instead of 3/4/5, default MID). Please playtest; the menu cursor placement was corrected on top of the original hack. **RESOLUTION**: done. Credits to kerneloops from GBATemp.
- [M16] **DONE** Map labels: B2F "Hall" and B1F "Gallery" use your pixel art (HALL.txt / GALLERY.txt, now variables in `maps.py`), written into the shared map tile block; checked on screen from your two states.
- [M17] **DONE** B3F labels from the user's pixel art (`PASSAGE`, `STOREROOM` in `maps.py`): 'Passage' vertical (9 cells, gap for the marker sprite) and 'Store / room' on two rows. They need more tiles/metatiles than the Japanese labels, so B3F got its own metatile table and 5 extra tiles in bank 20 (WORKFLOW 7.8). Seen in the emulator from `a_for_BF3`. The gap for the 16 px marker sprite is 2 cells (19 blank lines) so the 'a' of 'age' is not covered in the A-for-BF3 state.

- [P2] **DONE** The poster pictures baked into the park scenes (coaster ride entrance, S24 M0-M2 and M36/M39 are quoted) still show the Japanese slogans. Need save states of those scenes to redraw them as 'FUN IS HERE!' / 'BOOK TICKETS!'. **RESOLUTION**: there are no poster pictures in the game, yay.
- [P3] **DONE** S30 M3 now says 'IT IS OKUBO...' (the typed answer). Check the confirm prompt wording (これでいいか? OK) is translated in your build: it is not part of the tested cipher-only ROM. **RESOLUTION**: fixed in playthrough, works both when using the exact cipher sequence and when using a different sequence.
