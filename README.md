# Super Tic Tac Toe - Find the best move
CSCE 476 Final Project | Applying Adversarial Minimax (with alpha/beta pruning)
By: Noah Bearden, Owen Addison, Zoe Kerchal, Kane Maly (Team TicTacFoe)

We compare five Super Tic-Tac-Toe agents (random, greedy, depth-limited minimax, alpha-beta, and alpha-beta with move ordering)
on win rate, nodes explored per move, and time per move.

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
Games run in parallel (up to 10 worker processes). Run with no arguments to print the usage help.

### Watch a single game
```
python simple_game.py
```
Pick an agent number for each player. The final board and the winner are printed.

## Output files
Each run appends to three files in `runs/` (created automatically), named after the matchup, e.g. `MinimaxVSAlphaBeta`:

| File | Contents |
|---|---|
| `<Matchup>Results.txt` | Wins per agent (split by who moved first, then totals) and search stats per agent: depth, average/total nodes explored, average/total time per move, average game length |
| `<Matchup>Games.csv` | One row per game: agents, depths, who played X, winner, number of moves, the random opening |
| `<Matchup>Moves.csv` | One row per move: player, agent, move, value, nodes explored, time taken |

Every CSV row has a `run_id` timestamp, so several runs in the same file can be told apart.
Random opening moves are logged with `agent = Opening` and are left out of the agents' search stats.

## How experiments are run
- Each pair of games (a "trial") shares one random opening. Agent 1 goes first in one game, agent 2 in the other.
  The agents are deterministic, so without random openings every game between the same two agents would be identical.
- `nodes_explored` counts every game state a search generates (the root plus each successor created).
  Branches cut off by alpha-beta are never created, so they are never counted.
- `value` is always from X's point of view (positive is good for X). For the greedy agent it is the value of the
  local board only (+10 / -10 / 0).

## Repository layout
```
space.py               Space enum: BLANK, X, O
ttt.py                 TTT: one standard 3x3 tic-tac-toe board (a local game)
superttt.py            SuperTTT: the full game, a 3x3 grid of TTT boards
simple_minimax.py      Full minimax for a single 3x3 board (used by the greedy agent)
super_minimax.py       Depth-limited minimax for Super TTT + the evaluation function
super_alphabeta.py     Depth-limited alpha-beta (optionally with move ordering) + the move ordering heuristic
simple_game.py         play_game(), random openings, the agent list, and the single-game menu
test_runs.py           Experiment runner: plays batches of games in parallel and writes runs/
agents/
  agent.py                 Agent base class: get_move(state, symbol) -> (g_row, g_col, l_row, l_col)
  depth_limited_agent.py   Base class for agents with a search depth
  random_agent.py          RA:  random legal move
  greedy_agent.py          GA:  best move on the current local board only
  minimax_agent.py         MA:  depth-limited minimax
  alpha_beta_agent.py      ABA: MA + alpha-beta pruning
  move_ordering_agent.py   MOA: ABA + move ordering
runs/                  Experiment output (created by test_runs.py)
```

### Game engine
- Game states are immutable: `apply_next_move()` returns a new state and never changes the current one.
- `SuperTTT.apply_next_move(l_row, l_col, g_row, g_col, symbol)` takes the **local** cell first, then the global board.
  Moves everywhere else are tuples `(g_row, g_col, l_row, l_col)`.
- `next_local_game` is the local board the next player must play in, or `None` if they can play in any open board.

### Search
- **Evaluation function** (`super_minimax.heuristic_evaluation`), from X's point of view:
  +/-10 per local game won, +/-5 more for a corner, +/-30 per global line with two wins and the third board open,
  +/-20 per three-in-a-row blocked. A finished game scores +/-100,000, so a real win always beats a good-looking position.
- **Alpha-beta** (`super_alphabeta.py`) uses the same evaluation function and depth as minimax, so the only difference
  between MA and ABA is the pruning. It picks the same move as minimax with fewer nodes.
- **Move ordering heuristic** h(n) (`super_alphabeta.move_ordering_heuristic`): the number of the moving player's symbols
  in the local board the opponent is sent to, or 9 if the opponent can play anywhere. Moves with lower h(n) are searched first.
