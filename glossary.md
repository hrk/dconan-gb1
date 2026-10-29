# Translation glossary & conventions (working draft)

Naming: Western order, original names (e.g. Shinichi Kudo, Conan Edogawa, Kogoro Mouri). Surname-first lines
are split across lines when a 12-glyph line cannot hold the full name.

## Speaker portraits (tag `{T:aa,bb}`; aa = character, bb = expression)  -- verified in-game
| aa | portrait | notes |
|----|----------|-------|
| 00 | Conan | default narrator/thoughts; bb 0-3 = expressions |
| 01 | Ran Mouri | |
| 02 | Kogoro Mouri | JP "おっちゃん" = Conan's name for him -> "Uncle" |
| 03 | Genta Kojima | |
| 04 | Ayumi Yoshida | |
| 05 | Mitsuhiko Tsuburaya | |
| 07 | Genji Nobuhara (park owner) | |
| 11 | Taeko Fujimoto (designer; the culprit) -- verified streams 9/10 | |
| 12 | Ken Horiguchi (mechanic) -- verified in stream 7 | also used by the mirror-room taunter in stream 1 |
| 17 | Shinichi Kudo (playable in the juggling mini-game) | |
| 18 | ghost | |
| 20 | butterfly | |
| (letter icon) | invitation letter text | shown when no tag is set after the letter messages |

## People (this game)
Genji Nobuhara (owner), Makoto Nobuhara (son), Midori Nobuhara (daughter), Mizuho Shiraishi (mechanic),
Ken Horiguchi (mechanic), Taeko Fujimoto (designer), Eiji Okubo (chief planner), Yasuo Tamura (secretary).

## Places / terms
Horror House, Giant Maze, Coaster Ride, Underground Amusement Park (title: "Detective Conan: The Underground
Amusement Park Murder Case").

## Technical limits (tested)
<=12 glyphs per line, 3 lines per page (JP has a few 4-5 line pages in special windows), <=128 bytes per message
(each line costs len+2 bytes). Charset: A-Z a-z 0-9 ! ? , . ' " : ; - ( ) / & + …
Thought bubbles in the JP are wrapped in （ ）; use ( ) in English.

## Mini-game / UI terms (stream 11)
Crane game (とるとるキャッチャー), Skateboard (たいかん スケボー), soccer-ball juggling, mirror-copy game. Jewel "Nile's Tear" (ナイルの なみだ, worth several hundred million yen -- price dropped for space).
