# Tiny checkers engine

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/ProgreYajin/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/ProgreYajin/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

A checkers engine (8x8 English draughts, OpenSpiel dialect) in one file of
Python 3.13 standard library, 4,028 bytes. It plays a trial of up to 24
games against the house ladder through the env at `MAKEFUN_ENV_URL`.

## How it plays

- Bitboard move generator: compulsory captures, multi-jumps, crowning ends
  the move, verified move-for-move against the env's `legal_moves` (0
  mismatches over 1,336 moves in a local practice trial).
- Principal-variation alpha-beta search with capture quiescence, a
  transposition table, killer moves and a history table.
- Evaluation: material (man 100, king 130), piece-square terms for men and
  kings, a bonus for the side ahead as pieces come off, and a king
  endgame term.
- Fixed node budget only (3,000–40,000 nodes a move from a 10M trial
  budget, spread over the games left): no clock, no unseeded randomness,
  so a replay plays the same moves. Local trial: mean 0.089 s a move,
  max 0.243 s, 119.5 s of thinking for 24 games.

## Local result

Practice trial-0, run locally against the kit env: 6 wins, 13 draws,
5 losses — about 1,236 Elo on the house ladder's scale.

## Files

- `main.py` — the whole engine (4,028 bytes)
- `LICENSE` — MIT
