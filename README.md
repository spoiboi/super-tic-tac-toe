# Super Tic Tac Toe
CSCE 476 Final Project | Adversarial Minimax

By: Noah Bearden, Owen Addison, Zoe Kerchal, Kane Maly (Team TicTacFoe)

## Overview

Super Tic-Tac-Toe is an expansion of the traditional Tic-Tac-Toe game. The game consists of a global 3x3 grid in which each cell is its own local Tic-Tac-Toe game. Players win a small board by getting three in a row on it, and win the game by claiming three small boards in a row on the global grid. The twist is that each move decides where your opponent plays next: the cell you pick within a local board sends your opponent to the matching local board on the global grid. If that board is already won or full, the opponent can play anywhere. This forces players to think several moves ahead and makes the game much harder than standard tic-tac-toe.

### Agents

We implemented five agents, each using a different strategy:

- **Random agent:** Picks a random legal move and serves as the baseline.
- **Greedy agent:** Picks the best move in the local board without looking ahead.
- **Depth-limited minimax agent:** Searches the game tree to a fixed depth and scores positions at the limit with a heuristic.
- **Alpha-beta pruning agent:** Uses the same search as minimax but skips branches that can't change the final decision.
- **Alpha-beta pruning with move ordering agent:** Checks the most promising moves first, which lets alpha-beta prune more branches earlier.

### Evaluation Metrics

We compared agents using the following metrics:

- **Win rate:** The number of games each agent wins against their opponent.
- **Nodes explored per move:** How many game states an agent examines before choosing a move.
- **Branching factor:** The average number of legal moves available at each turn.
- **First-player vs. second-player impact:** How an agent's results change depending on whether it moves first or second.

## Requirements
- Python 3 (developed on 3.14)
- No external packages: only the Python standard library is used

## Running
Run all commands from the repository root.

### Run an experiment (batch of games)
```
python test_runs.py <agent1> <agent2> <games> [opening_moves] [depth]
```
| Argument | Meaning |
|---|---|
| `agent1`, `agent2` | `1` random, `2` greedy, `3` minimax, `4` alpha-beta, `5` move ordering |
| `games` | Total number of games. Must be even: each agent goes first in half of them |
| `opening_moves` | Optional. Random opening moves per game (default `2`, the first move of both symbols; `0` for none) |
| `depth` | Optional. Search depth for the minimax-based agents (default `3`) |

Examples (one per experiment in the proposal):
```
python test_runs.py 1 3 60       # Experiment 1: random vs minimax
python test_runs.py 2 4 60       # Experiment 2: greedy vs alpha-beta
python test_runs.py 3 4 30       # Experiment 3: minimax vs alpha-beta (H8)
python test_runs.py 4 5 30       # Experiment 4: alpha-beta vs move ordering (H9)
python test_runs.py 3 4 30 2 4   # Experiment 3 at depth 4
```
Games run in parallel (up to 10 worker processes). Run with no arguments to print the game options.

## Output files
Each run adds the results to three files in `runs/` (created automatically), and are named after the matchup (e.g., `MinimaxVSAlphaBeta`):

| File | Contents |
|---|---|
| `<Matchup>Results.txt` | Wins per agent (split by who moved first, then totals) and search stats per agent |
| `<Matchup>Games.csv` | One row per game: agents, depths, who played X, winner, number of moves, the random opening |
| `<Matchup>Moves.csv` | One row per move: player, agent, move, value, nodes explored, time taken |

Every CSV row has a `run_id` timestamp, so several runs in the same file can be told apart.
Random opening moves are logged with `agent = Opening` and are left out of the agents' search stats.
