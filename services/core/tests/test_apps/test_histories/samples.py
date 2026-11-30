"""Invented hand histories and summaries in the format of GG, for tests."""

from typing import Final

from server.apps.histories.logic.summary_text import BOM

FINAL_TABLE: Final = """\
Poker Hand #BR1000000001: Tournament #200000001, Mystery Battle Royale $25 \
Hold'em No Limit - Level10(600/1,200(150)) - 2026/10/18 20:15:04
Table '7' 9-max Seat #3 is the button
Seat 1: a1b2c3d4 (12,500 in chips)
Seat 3: Hero (18,000 in chips)
Seat 5: e5f6a7b8 (9,350 in chips)
Seat 8: c9d0e1f2 (6,150 in chips)
a1b2c3d4: posts the ante 150
Hero: posts the ante 150
e5f6a7b8: posts the ante 150
c9d0e1f2: posts the ante 150
e5f6a7b8: posts small blind 600
c9d0e1f2: posts big blind 1,200
*** HOLE CARDS ***
Dealt to a1b2c3d4
Dealt to Hero [Ah Kd]
Dealt to e5f6a7b8
Dealt to c9d0e1f2
a1b2c3d4: folds
Hero: raises 16,650 to 17,850 and is all-in
e5f6a7b8: folds
c9d0e1f2: calls 4,800 and is all-in
Uncalled bet (11,850) returned to Hero
c9d0e1f2: shows [9s 9c]
Hero: shows [Ah Kd]
*** FLOP *** [Qd 8d Jc]
*** TURN *** [Qd 8d Jc] [5s]
*** RIVER *** [Qd 8d Jc 5s] [Ac]
*** SHOWDOWN ***
Hero collected 13,200 from pot
*** SUMMARY ***
Total pot 13,200 | Rake 0 | Jackpot 0 | Bingo 0 | Fortune 0 | Tax 0
Board [Qd 8d Jc 5s Ac]
Seat 1: a1b2c3d4 folded before Flop
Seat 3: Hero (button) showed [Ah Kd] and won (13,200)
Seat 5: e5f6a7b8 (small blind) folded before Flop
Seat 8: c9d0e1f2 (big blind) showed [9s 9c] and lost
"""

HEADS_UP: Final = """\
Poker Hand #BR1000000002: Tournament #200000001, Mystery Battle Royale $25 \
Hold'em No Limit - Level11(700/1,400(175)) - 2026/10/18 20:21:40
Table '7' 9-max Seat #3 is the button
Seat 3: Hero (31,000 in chips)
Seat 5: e5f6a7b8 (5,000 in chips)
Hero: posts the ante 175
e5f6a7b8: posts the ante 175
Hero: posts small blind 700
e5f6a7b8: posts big blind 1,400
*** HOLE CARDS ***
Dealt to Hero [7c 2d]
Dealt to e5f6a7b8
Hero: folds
Uncalled bet (700) returned to e5f6a7b8
e5f6a7b8 collected 2,050 from pot
*** SUMMARY ***
Total pot 2,050 | Rake 0 | Jackpot 0 | Bingo 0 | Fortune 0 | Tax 0
Seat 3: Hero (small blind) folded before Flop
Seat 5: e5f6a7b8 (big blind) collected (2,050)
"""

FORCED: Final = """\
Poker Hand #BR1000000003: Tournament #200000001, Mystery Battle Royale $25 \
Hold'em No Limit - Level11(700/1,400(175)) - 2026/10/18 20:22:10
Table '7' 9-max Seat #5 is the button
Seat 1: a1b2c3d4 (9,000 in chips)
Seat 3: Hero (20,000 in chips)
Seat 5: e5f6a7b8 (6,000 in chips)
Seat 8: c9d0e1f2 (800 in chips)
a1b2c3d4: posts the ante 175
Hero: posts the ante 175
e5f6a7b8: posts the ante 175
c9d0e1f2: posts the ante 175
c9d0e1f2: posts small blind 625 and is all-in
a1b2c3d4: posts big blind 1,400
*** HOLE CARDS ***
Dealt to Hero [Ts Th]
Hero: raises 18,425 to 19,825 and is all-in
e5f6a7b8: folds
a1b2c3d4: folds
Uncalled bet (18,425) returned to Hero
c9d0e1f2: shows [4s 3s]
Hero: shows [Ts Th]
*** FLOP *** [2c 7h Kd]
*** TURN *** [2c 7h Kd] [9d]
*** RIVER *** [2c 7h Kd 9d] [Qs]
*** SHOWDOWN ***
Hero collected 4,125 from pot
*** SUMMARY ***
Total pot 4,125 | Rake 0 | Jackpot 0 | Bingo 0 | Fortune 0 | Tax 0
"""

RUSH: Final = """\
Poker Hand #RC1000000004: Tournament #200000001, Mystery Battle Royale $25 \
Hold'em No Limit - Level3(150/300(40)) - 2026/10/18 19:20:00
Table '33' 6-max Seat #2 is the button
Seat 1: 0a1b2c3d (10,000 in chips)
Seat 2: Hero (10,000 in chips)
Seat 4: 4e5f6a7b (10,000 in chips)
0a1b2c3d: posts the ante 40
Hero: posts the ante 40
4e5f6a7b: posts the ante 40
4e5f6a7b: posts small blind 150
0a1b2c3d: posts big blind 300
*** HOLE CARDS ***
Dealt to Hero [Qc Jc]
Hero: raises 300 to 600
4e5f6a7b: folds
0a1b2c3d: calls 300
*** FLOP *** [2h 5d 9s]
0a1b2c3d: checks
Hero: bets 800
0a1b2c3d: folds
Uncalled bet (800) returned to Hero
Hero collected 1,470 from pot
*** SUMMARY ***
Total pot 1,470 | Rake 0 | Jackpot 0 | Bingo 0 | Fortune 0 | Tax 0
"""

SUMMARY: Final = """\
Tournament #200000001, Mystery Battle Royale $25, Hold'em No Limit
Buy-in: $12.5+$2+$10.5
18 Players
Total Prize Pool: $414
Tournament started 2026/10/18 19:00:00
2nd : Hero, $75.6
You finished the tournament in 2nd place.
You received a total of $75.6.
"""

HISTORY_FILE: Final = f'{BOM}{FINAL_TABLE}\n\n{HEADS_UP}\n\n{RUSH}'

POSTFLOP: Final = """\
Poker Hand #RC1000000005: Tournament #200000002, Mystery Battle Royale $25 \
Hold'em No Limit - Level3(30/60(10)) - 2026/10/18 19:02:11
Table '12' 5-max Seat #2 is the button
Seat 1: a1b2c3d4 (1,000 in chips)
Seat 2: Hero (1,200 in chips)
Seat 4: e5f6a7b8 (950 in chips)
a1b2c3d4: posts the ante 10
Hero: posts the ante 10
e5f6a7b8: posts the ante 10
a1b2c3d4: posts small blind 30
e5f6a7b8: posts big blind 60
*** HOLE CARDS ***
Dealt to Hero [Qs Qh]
Hero: raises 60 to 120
a1b2c3d4: folds
e5f6a7b8: calls 60
*** FLOP *** [Td 7c 2s]
e5f6a7b8: checks
Hero: bets 150
e5f6a7b8: calls 150
*** TURN *** [Td 7c 2s] [3h]
e5f6a7b8: checks
Hero: bets 670 and is all-in
e5f6a7b8: folds
Uncalled bet (670) returned to Hero
Hero collected 600 from pot
*** SUMMARY ***
Total pot 600 | Rake 0 | Jackpot 0 | Bingo 0 | Fortune 0 | Tax 0
Board [Td 7c 2s 3h]
Seat 1: a1b2c3d4 (small blind) folded before Flop
Seat 2: Hero (button) collected (600)
Seat 4: e5f6a7b8 (big blind) folded on the Turn
"""
