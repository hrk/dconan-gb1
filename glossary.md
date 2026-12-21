# Translation glossary & conventions

Naming: Western order, original names (e.g. Shinichi Kudo, Conan Edogawa, Kogoro Mouri). Surname-first lines
are split across lines when a 12-glyph line cannot hold the full name.

## Honorifics policy
Drop honorifics (-san, -kun, -chan, -sama) by default. Keep only the ones that carry meaning:

| JP | EN | Why it is kept |
|----|----|----------------|
| もうりさん (staff/suspects -> Kogoro) | **Mr Mouri** (no dot) | He is THE famous detective, invited for that reason |
| もうり たんてい | **Detective Mouri** | Title used pointedly (e.g. Makoto's "I misjudged you, Detective Mouri…") |
| らんねーちゃん (Conan, spoken) | **Sis Ran** | Contrast with plain らん in Conan's thoughts, narration, or when the real Shinichi slips out ("Ran?!") |
| ケンちゃん (Mizuho -> Ken only) | **Kenny** | They are a couple. Everyone else: "Ken" / "Horiguchi" |
| 阿笠博士 | **Prof Agasa** (no dot) | Title |

Everything else is a bare name: "Taeko", "Tamura", "Ran" (from adults), "Midori", "Genta"...
A sarcastic/accusatory さん is also dropped.

## Forms of address & family terms
| Speaker | JP | EN |
|---------|----|----|
| Conan (to/about Kogoro) | おっちゃん / おじさん | **Uncle** |
| Conan (to any other man) | おじさん | **mister** / "sir", or dropped. Never "Uncle" |
| Ken (correcting Conan) | おにいさん だろ？ | adapted: "…Do I look that old?" |
| Conan (to a young woman) | おねーさん | **Miss** |
| Kids (about Kogoro) | おじさん(たち) | **Uncle** ("Uncle and the rest") |
| Ran | おとうさん | **Dad** |
| Midori | パパ | **Daddy** |
| Midori (-> Makoto) | にいさま | **Brother** (posh) |
| Makoto | とうさん | **Dad** (revise "Father" in the other two cases) |
| Makoto (formal, to strangers) | ちち | **my father** |
| Kids/Conan -> owner | オーナー (direct address) | **Owner** (capitalised, used as a title) |
| Tamura -> kids (polite mask) | ぼうやたち | **little ones** |
| Tamura -> kids (unmasked) | こぞう / ガキ / おまえら | kid / brats / you brats |
| Okubo -> Ran | おねーさん | **your big sister** |
| Genta -> Ran | ねーちゃん | **big sis** |
| Taeko -> Kogoro (sarcastic) | めいたんていさん | **great detective** (lowercase) |

## Speaker portraits (tag `{T:aa,bb}`)
**The tags are hexadecimal.**
aa = character, bb = expression (or, for Agasa, which invention is shown).

Standard bb values:

| tag bb (hex) | decimal | expression |
|--------------|---------|------------|
| 00 | 0 | normal |
| 01 | 1 | shocked |
| 02 | 2 | smiling/laughing |

| tag aa (hex) | decimal | portrait | notes |
|--------------|---------|----------|-------|
| 00 | 0 | Conan | default narrator/thoughts; bb 03-??; 03=bowtie, 04=pondering |
| 01 | 1 | Ran Mouri | 03=angry |
| 02 | 2 | Kogoro Mouri | 03=drowzy|
| 03 | 3 | Genta Kojima | |
| 04 | 4 | Ayumi Yoshida | |
| 05 | 5 | Mitsuhiko Tsuburaya | |
| 06 | 6 | Yasuo Tamura | 03=provocking, 04=flustered |
| 07 | 7 | Genji Nobuhara (owner) | |
| 08 | 8 | Makoto Nobuhara | 02=sad |
| 09 | 9 | Midori Nobuhara | 02=sad |
| 0A | 10 | Eiji Okubo | 03=provocking |
| 0B | 11 | Taeko Fujimoto | 03=provocking, 04=flustered |
| 0C | 12 | Ken Horiguchi | |
| 0D | 13 | Mizuho Shiraishi | |
| 0E | 14 | Hiroshi Agasa | only bb=00 |
| 0F | 15 | Inspector Megure | only bb=00 |
| 10 | 16 | Sonoko Suzuki | only bb=00 |
| 11 | 17 | Shinichi Kudo | juggling mini-game, bonus epilogue, only bb=00 |
| 12 | 18 | Ghost | Horror House mirror-game, only bb=00 |
| 13 | 19 | Letter | shown when no tag is set after the letter messages |
| 14 | 20 | Agasa's inventions | 00=bowtie, 01=shoes, 02=badge, 03=watch&needle, 04=suspenders, 05=glasses |


## People (this game)
| Name | Role | Voice / notes |
|------|------|---------------|
| Genji Nobuhara | owner | Polite to guests, rough with Tamura. Sore loser; invited Mouri because he feared for his life |
| Makoto Nobuhara | son | Gentle, polite, protective of Midori. ボク, きみたち |
| Midori Nobuhara | daughter | Pampered rich girl (パパ, 兄様). Leg injured in a traffic accident |
| Mizuho Shiraishi | mechanic | Chatty (～って). Ken's girlfriend. Her family lost land to the owner. Badmouthed Okubo (he hit on her) |
| Ken Horiguchi | mechanic | Gruff, protective. Passes on hearsay ("I hear…", "so I heard") |
| Taeko Fujimoto | designer | Designed the Giant Maze. Cool, hard to read. Loved Okubo |
| Eiji Okubo | chief planner | Abrasive, glib flirt; dislikes Tamura; owner pushed an arranged match on him |
| Yasuo Tamura | secretary | Stiff polite わたし mask, rough オレ when exposed. Superstitious ("a curse…") |
| Sonoko Suzuki | Ran's friend | Bonus epilogue only |
| Inspector Megure | police | Bad endings, bonus epilogue |
| Prof Agasa | inventor | Flashbacks only. Folksy じゃ voice ("This here's…", "It's got…") |

## Profile screen (START menu, one page each)
Name rule: full name if it fits in 12; otherwise keep in full the part the dialogue uses and abbreviate the
other. Description lines keep the leading space (11 glyphs).

| Line 1 | Line 2 | Line 3 |
|--------|--------|--------|
| Yasuo Tamura | Secretary | Seems meek |
| G. Nobuhara | Underground | park owner |
| Makoto N. | Owner's son | Well-bred |
| Midori N. | Daughter | Injured leg |
| Eiji Okubo | Planner | Seems glib |
| Taeko F. | Designer | Seems stern |
| K. Horiguchi | Mechanic | Looks tough |
| Mizuho S. | Mechanic | Seems kind |

## Places / terms
| JP | EN | Notes |
|----|----|-------|
| ゆうえんち | amusement park | Title: "Detective Conan: The Underground Amusement Park Murder Case" |
| ホール | **the Hall** | The park's main plaza (capitalised, as on the map) |
| きょだいめいろ / ジェットコースター / ホラーハウス | **Giant Maze / Jet Coaster / Horror House** | Proper names; ALL CAPS on signs, Title Case in dialogue, "the Horror House" |
| コースターのりば | coaster platform | Boarding area, not the attraction name |
| おおひろま | **the Great Hall** | The big square junction inside the maze (capitalised, distinct from the Hall) |
| ぬけみち | **passage** | Neutral; "Path" in the map, constrained to 4 chars |
| しかけ | **trick(s)** | Maze mechanisms, wall puzzle, the suspenders' button. Never "traps" |
| はしご / かいだん | ladder / stairs | Maze trapdoor = ladder; Horror House = stairs |
| そうこ | **storeroom** (map: Storage) | Never "Store" (reads as "shop") |
| きっさしつ | cafe | Where the survivors gather (no é in the charset) |
| けんばいき | ticket machines | Not snack/drink vending machines |
| 現場 | the scene | Crime scene |
| 事件 | case | |
| 謎 | riddle (notes) / mystery (the case) | |
| 犯人 | **culprit** (default) | "killer" only where the speaker's tone calls for it (Okubo) |
| 真犯人 | the real culprit | |
| 共犯 | accomplices | |
| 少年探偵団 | Detective Boys | |
| 探偵バッジ | Detective Badge | Built-in "radio" (トランシーバー) |
| ネクタイピン | tie pin | |
| 伸縮サスペンダー | stretchy suspenders | |
| とるとるキャッチャー | crane game | |
| にもつ / はこ (package scene) | package / box | Returned item, labelled as a new doll for the exit |
| はこ (Horror House stand) | **the box** / "the box of heads" | ONE hole only (the heart of the trick) |
| 断頭台 | **the block** | Vague, ominous term |
| ギロチン | **guillotine** | Specific term; Conan: "The block? You mean the guillotine?" |
| 古井戸 | old well | The ghost lives in it |
| おばけ | **ghost** | Playful spook ("ghost hunt", "beat the ghost") |
| ユーレイ | **spirit** | The "real" kind that possesses people (Ayumi's TV logic) |
| 墓地 | graveyard / the graves | "A grudge over using the graves?" |
| のろい | curse | |
| 恨み / 恨む | grudge / resent / hated | |
| 見合い | arranged match | Okubo and Taeko both use it |
| 仇を討つ | avenge | Midori ("avenge Daddy"), Okubo ("avenge her… For Taeko!"), Ken |
| 迷宮入り | the case went cold | |

## Style rules
- **Gender neutrality:** never reveal or hint at the culprit's gender before the reveal ("the culprit",
  "someone", "they/their/them", "'em", "that person", "the one who…", "Whoever it is…"). Shared bad-end
  messages for several accused people also use "they".
- **No religious exclamations** unless the Japanese invokes something (神様, 仏...). なんてこった -> "Oh, man…";
  なんてことだ -> "Oh no!". ばちが当たる -> secular ("I'm paying for…"). Mild secular "Damn it!!" is fine.
- **Sound effects** go in angle brackets: くどくど -> `<nag, nag, nag…>`, ブツブツ -> `<mutter, mutter…>`,
  ホッ -> `<phew>`, グサッ -> `<Stab!!>`.
- **Stutters** are kept ("Th-the", "N-no way!!").
- **Mitsuhiko's quirk:** trailing "…?" for でしょうね / ですかね.
- **Kogoro's accusation voice** (Conan speaking as Kogoro): adult, polite, "Give up now!".
- Prefer the version that keeps the nuances; extra pages are fine. Compress only when the 128-byte limit or a
  single-page window forces it.
- Count plurals safely when a number is inserted ("Times you copied me: <07>!").

## Control codes (practical notes)
- Never move text across control codes unless strictly necessary (and validated in-game).
- `{R:08}` prints the name on its own line; `{R:01}` adds a further break. No characters may be placed between them.
  Build the sentence around a bare middle line ("It was you… / Makoto / …right?").
- `<08>` must stay exactly where the Japanese has it (replacing it with something else broke the screen).
- `{R:0C}` often works as a page break before a change of expression.
- `<00>` = single-page special window (hint/ACCUSE/THINK titles); `<0A>` = choice; `<03>` = wait.

## Recurring lines (always reuse)
| JP | EN |
|----|----|
| ・・・わかんねーな すこし おちついて かんがえて みるか | …I don't get / it. Better / stop and / {PAGE} think a bit. |
| (…おちついて かんがえてみる ひつようが あるな) | …I'd better / stop and / think a bit. |
| とにかく いって みよう(ぜ/よ) | Let's just / go and see! |
| はやく おっちゃんに しらせなきゃ／しらせないと | Hurry! We / gotta tell / Uncle!! |
| コナン！！ はやく げんばに あんない しろ！！ | Conan!! Take / me to the / scene, now!! |
| とにかく けいさつに れんらく | First, call / the police. |
| ええっ！？ | What?! |
| マジかよ | For real?! |
| そ そんな！！ | N-no way!! |
| きゃあああっ！！ | Eeeeek!! |
| しかたない・・・ (Conan) | Oh well… |
| まあ いいか (Conan) | Whatever. |
| おとうさんたら・・・ (Ran) | Honestly, Dad… |
| もう・・・ (Ran) | Honestly… |
| メモが はさまってる | A note's / stuck here… |
| (X)は しんでいる・・・ (calm) | (X) is / dead… |
| (Owner/Taeko) どうしたんですか？ | Owner, are / you okay? -- Taeko, are / you okay? |
| まて！！ (Tamura) | Come back!! |
| わたしに おまかせ ください (Kogoro) | Leave it to me! |
| ハッハッハ (Kogoro) | Ha ha ha! |
| さあ かんねんして (Kogoro voice) | Give up now! |
| あぶない ことは オトナに まかせ… (Mitsuhiko) | Let's leave / risky stuff / to adults. |
| なーんだ つまんないの (Ayumi) | Aww, you're / no fun. |
| みんな！ とにかく かべを しらべるぞ！ | Everyone! / Let's check / the walls! |
| ・・・とつぜん めいろに ちかへの はしごが あらわれたんだ | …A ladder to / the under- / ground just / {PAGE} appeared in / the maze! |
| スタートボタンを おして あたらしい コマンドを つかってみよう | Press START / and try the / new command! |
| けいびいんが みっしつに きづいて けいさつを よんでくれた | Eventually, / guards found / us locked in / {PAGE} and called / the police. |
| けっきょく なにも わからず この じけんは めいきゅういり | but in the / end, nothing / turned up, / {PAGE} and the case / went cold… |
| やってみな (ghost) | …Try it! |

## Treasure-hunt notes (Giant Maze)
1. Left hand on / the wall; do / not let go. / {PAGE} 29 steps… / Double back / to the upper / {PAGE} right; just / beyond, it / awaits…
2. Right hand / on the wall; / do not let / {PAGE} go. To the / Great Hall… / {PAGE} Left hand on / the wall; / as you go, / {PAGE} it awaits…
3. From here, / go ever up, / then down…
4. In the small / corner room / {PAGE} on the left / lies what / awaits last.
5. I am that / which opens / the door to / {PAGE} the deep / underground… -- …Examine the / wall. Prove / your worth…?
6. Restore the / path; return / to me anew…
7. You did well / to get here! / Now, to me!

## THINK
**Giant Maze**
| Topic | Choices |
|-------|---------|
| Lost tie pin | Messy tie / Shirt out |
| Why Taeko? | Maze expert / Maze grudge |
| Owner knew too? | Aide too / A target |

**Horror House**
| Topic | Choices |
|-------|---------|
| Owner's head | Not cut off / A good fake |
| Two bodies | A survivor? / A 3rd body? |
| Okubo's body | Is special? / Revealing? |

Wrong answers are written as confidently as right ones (Conan always commits to the player's choice).

## Technical limits (tested)
- <=12 glyphs per line, 3 lines per page (JP has a few 4-5 line pages in special windows).
- <=128 bytes per message (each line costs len+2 bytes).
- Charset: A-Z a-z 0-9 ! ? , . ' " : ; - ( ) < > / & + … (style: avoid "&" in dialogue; no accented letters).
- Thought bubbles: JP （ ） -> ( ).
- Single-page windows (end with `<00>`): exactly one page.
- THINK topic names: up to ~15 glyphs. Choice lines: ~11 glyphs plus the leading indent space.
- Hyphenation per pyphen (en) is allowed to save space.
- Text appears letter by letter (typewriter): line breaks needn't fall on pauses; page breaks do create pauses.
- Timers: "12m 34s".

## Mini-games / UI
- Crane game (とるとるキャッチャー): gives the soccer ball (changes the Giant Maze ending).
- Soccer-ball juggling (Shinichi): "Drop it, and / game's over! / A to start!". Scores: "Hmm… I'm / totally off /
  my game…" < "W-well… / these things / happen." < "Oh! Yeah! / This far is / pretty good!" < "Yesss! /
  Totally on / my game!!"
- Mirror-copy game (ghost): "Copy me like / a mirror / would!"; result "Times you / copied me: / <07>!"
- Wall-pushing maze game: timer "Whoa! / 12m 34s / to solve it!"
- Box-pushing (Horror House package): "We can push, / not pull." / "Don't shove / it into a / corner!"
- 十字キー -> "D-pad" (check against the menus); A button -> "A".
- Jewel "Nile's Tear" (ナイルの なみだ).
