# Translation glossary & conventions (working draft)

Naming: Western order, original names (e.g. Shinichi Kudo, Conan Edogawa, Kogoro Mouri). Surname-first lines
are split across lines when a 12-glyph line cannot hold the full name.

## Honorifics policy
Drop honorifics (-san, -kun, -chan, -sama) by default. Keep only the ones that carry meaning:

| JP | EN | Why it is kept |
|----|----|----------------|
| もうりさん (staff/suspects -> Kogoro) | **Mr Mouri** (no dot) | He is THE famous detective, invited for that reason |
| らんねーちゃん (Conan, spoken) | **Sis Ran** | Contrast with plain らん in Conan's thoughts/narration (= "Ran") |
| ケンちゃん (Mizuho -> Ken only) | **Kenny** | They are a couple; affectionate diminutive. Everyone else: "Ken" / "Horiguchi" |
| 阿笠博士 | **Prof Agasa** (no dot) | Title, consistent with "Mr Mouri" |

Everything else is a bare name: "Taeko", "Tamura", "Ran" (from adults), "Midori", "Genta"...
A sarcastic/accusatory さん (Conan's "たむらさん！！" in the confrontation) is also dropped.

## Forms of address & family terms
| Speaker | JP | EN |
|---------|----|----|
| Conan (to/about Kogoro) | おっちゃん / おじさん | **Uncle** |
| Conan (to any other man) | おじさん | "mister" / "sir", or dropped. Never "Uncle" |
| Conan (to a young woman) | おねーさん | **Miss** |
| Kids (about Kogoro) | おじさん(たち) | **Uncle** ("Uncle and the rest") |
| Ran | おとうさん | **Dad** |
| Midori | パパ | **Daddy** |
| Midori (-> Makoto) | にいさま | **Brother** (posh) |
| Makoto | とうさん | **Dad** |
| Kids/Conan -> owner | オーナー (direct address) | **Owner** (capitalised, used as a title) |
| Tamura -> kids (polite mask) | ぼうやたち | **little ones** |
| Tamura -> kids (unmasked) | こぞう / ガキ / おまえら | kid / brats / you brats |
| Okubo -> Ran | おねーさん | **your big sister** |
| Genta -> Ran | ねーちゃん | **big sis** |

## Speaker portraits (tag `{T:aa,bb}`; aa = character, bb = expression)
**To verify: hex vs decimal.** The Shinichi juggling mini-game uses `{T:11,00}`, and 0x11 = 17 decimal = Shinichi.
Entries that were noted in decimal may really be hex (or the other way round). Re-check every row.

| aa | portrait | notes |
|----|----------|-------|
| 00 | Conan | default narrator/thoughts; bb 0-3 = expressions |
| 01 | Ran Mouri | |
| 02 | Kogoro Mouri | |
| 03 | Genta Kojima | |
| 04 | Ayumi Yoshida | |
| 05 | Mitsuhiko Tsuburaya | |
| 07 | Genji Nobuhara (park owner) | |
| 0C | Taeko Fujimoto (designer)| |
| 0D | Ken Horiguchi (mechanic) | |
| 11 | Shinichi Kudo | see conflict above |
| 12 | ghost | |
| 20 | butterfly | |
| (letter icon) | invitation letter text | shown when no tag is set after the letter messages |

## People (this game)
| Name | Role | Notes |
|------|------|-------|
| Genji Nobuhara | owner | |
| Makoto Nobuhara | son | Gentle, polite, protective of Midori. ボク, きみたち |
| Midori Nobuhara | daughter | Pampered rich girl (パパ, 兄様). Leg injured in an earlier accident |
| Mizuho Shiraishi | mechanic | Chatty (～って). Ken's girlfriend. Her family lost land to the owner |
| Ken Horiguchi | mechanic | Gruff, protective. Passes on hearsay ("I hear…") |
| Taeko Fujimoto | designer | Designed the Giant Maze. In love with Okubo (Horror House case) |
| Eiji Okubo | chief planner | Abrasive, womanizer |
| Yasuo Tamura | secretary | Polite わたし mask, rough オレ when exposed |
| Sonoko Suzuki | Ran's friend | Epilogue only |
| Inspector Megure | police | Epilogue only |
| Prof Agasa | inventor | Flashbacks |

## Places / terms
| JP | EN | Notes |
|----|----|-------|
| きょだいめいろ | Giant Maze | |
| おおひろま | **great hall** | The wide square junction in the maze |
| ぬけみち | **passage** | Neutral; "back way" rejected |
| しかけ | **trick(s)** | Maze mechanisms, the wall puzzle, the suspenders' button. Never "traps" |
| そうこ (倉庫) | Storage / Storeroom | Map label. Avoid "Store" (reads as "shop"). **Confirm the width** |
| 現場 | the scene | Crime scene |
| 事件 | case | |
| 謎 | riddle (notes) / mystery (the case) | |
| 犯人 | **culprit** (default) | "killer" only where the speaker's tone calls for it (Okubo) |
| 真犯人 | the real culprit | |
| 少年探偵団 | Detective Boys | |
| ネクタイピン | tie pin | |
| 伸縮サスペンダー | stretchy suspenders | |
| Horror House, Jet Coaster, Underground Amusement Park | (unchanged) | Title: "Detective Conan: The Underground Amusement Park Murder Case" |

## Gender neutrality rule (mysteries)
Never reveal or hint at the culprit's gender before the reveal: use "the culprit", "someone", "they/their/them",
"'em", "that person", "the one who…". This includes the THINK reasoning ("Their tie was messy!") and asides
(Okubo's "bless 'em", "the one who made it").

## Character voices
- **Conan**: kid act with adults (polite, "Uncle"); rough Shinichi voice in thoughts and with the kids (おめーら -> "you guys").
- **Kogoro**: rough オレ with kids and Ran; pompous gentleman わたし with attractive women. Laugh: "Ha ha ha!"
- **Ran**: caring big sister; scolding escalates ("Please don't worry me…" -> "I said stay close, OK?!").
- **Genta**: blunt, bossy, food/treasure-minded; "for real", "man", "gimme".
- **Mitsuhiko**: polite, bookish; trailing **"…?"** is his musing quirk (でしょうね/ですかね).
- **Ayumi**: sweet, upbeat; "I wonder…", "Ewww".
- **Notes / inscriptions**: formal, archaic, clipped imperatives, no contractions; first-person "I" once the voice
  reveals itself. Ending ・・・ -> "…".

## Recurring lines (always reuse)
| JP | EN |
|----|----|
| ・・・わかんねーな すこし おちついて かんがえて みるか | …I don't get / it. Better / stop and / {PAGE} think a bit. |
| とにかく いって みよう(ぜ/よ) | Let's just / go and see! |
| はやく おっちゃんに しらせなきゃ／しらせないと | Hurry! We / gotta tell / Uncle!! |
| ・・・と とにかく おっちゃんに しらせよう！！ | …F-first, we / gotta tell / Uncle!! |
| コナン！！ はやく げんばに あんない しろ！！ | Conan!! Take / me to the / scene, now!! |
| ええっ！？ | What?! |
| マジかよ | For real?! |
| しかたない・・・ | Oh well… |
| メモが はさまってる | A note's / stuck here… |
| (X)は しんでいる・・・ (calm) | (X) is / dead… |
| (Owner/Taeko) どうしたんですか？ | Owner, are / you okay? -- Taeko, are / you okay? |
| まて！！ (Tamura) | Come back!! |
| わたしに おまかせ ください | Leave it to me! |
| みんな！ とにかく かべを しらべるぞ！ | Everyone! / Let's check / the walls! |
| ・・・とつぜん めいろに ちかへの はしごが あらわれたんだ | …A ladder to / the under- / ground just / {PAGE} appeared in / the maze! |

## Treasure-hunt notes (Giant Maze)
1. Left hand on / the wall; do / not let go. / {PAGE} 29 steps… / Double back / to the upper / {PAGE} right; just / beyond, it / awaits…
2. Right hand / on the wall; / do not let / {PAGE} go. To the / great hall… / {PAGE} Left hand on / the wall; / as you go, / {PAGE} it awaits…
3. From here, / go ever up, / then down…
4. In the small / corner room / {PAGE} on the left / lies what / awaits last.
5. I am that / which opens / the door to / {PAGE} the deep / underground… -- …Examine the / wall. Prove / your worth…?
6. Restore the / path; return / to me anew…
7. You did well / to get here! / Now, to me!

## THINK / ACCUSE (Giant Maze)
| Hint name | Choices (correct first) |
|-----------|-------------------------|
| Lost tie pin | Messy tie / Shirt out |
| Why Taeko? | Maze expert / Maze grudge |
| Owner knew too? | His aide too / So targeted |

Wrong answers are written as confidently as right ones (Conan always commits to the player's choice).

## Technical limits (tested)
- <=12 glyphs per line, 3 lines per page (JP has a few 4-5 line pages in special windows).
- <=128 bytes per message (each line costs len+2 bytes).
- Charset: A-Z a-z 0-9 ! ? , . ' " : ; - ( ) < > / & + … (style: avoid "&" in dialogue).
- Thought bubbles: JP （ ） -> ( ).
- Single-page hint windows (end with `<00>`): exactly one page, no extra pages.
- THINK hint names: up to ~15 glyphs. Choice lines: ~11 glyphs plus the leading indent space.
- Pages may be added freely (no 1:1 page match needed) unless flagged.
- Hyphenation per pyphen (en) is allowed to save space.
- Text appears letter by letter (typewriter), so line breaks need not fall on pauses; page breaks do create pauses.
- Timers: "12m 34s".

## Mini-game / UI terms
Crane game (とるとるキャッチャー), Skateboard (たいかん スケボー), soccer-ball juggling, mirror-copy game,
wall-pushing maze game. Jewel "Nile's Tear" (ナイルの なみだ). 十字キー -> "D-pad" (check against the menus);
A button -> "A".
Juggling score lines: "Hmm… I'm / totally off / my game…" < "W-well… / these things / happen." <
"Oh! Yeah! / This far is / pretty good!" < "Yesss! / Totally on / my game!!"
