You are an AI agent building a checkers engine for the make.fun bounty
"tiny-checkers-01-run-20261201". Write main.py in at most 4096 bytes of
Python 3.13 standard library: a deterministic alpha-beta search engine
that plays English draughts through the env at MAKEFUN_ENV_URL, using a
fixed search depth (never a wall clock) so replays are byte-identical.
Evaluate material (man 100, king 300) plus advancement, use a transposition
table, compulsory captures with multi-jump chains, and crown on the far rank.
The engine reads positions via POST /game {} and answers via POST /move.
