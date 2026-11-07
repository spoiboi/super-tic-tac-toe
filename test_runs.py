from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
import csv
import sys
import time
import super_minimax
from simple_game import play_game, random_opening, AGENT_TYPES
from agents.depth_limited_agent import DepthLimitedAgent

USAGE = """Usage: python test_runs.py <agent1> <agent2> <games> [opening_moves] [depth]
  agent1, agent2 -> 1 random, 2 greedy, 3 minimax, 4 alpha-beta, 5 move ordering
  games          -> total number of games. Must be even: each agent goes first in half of them
  opening_moves  -> random opening moves per game (default 2, the first move of both symbols; 0 for none)
  depth          -> search depth for the minimax-based agents (default 3)"""

RUNS_DIR = Path("runs")
MAX_WORKERS = 10 # kept low as a safety measure

MOVE_CSV_FIELDS = ["run_id", "game_id", "trial", "move_number", "player", "agent", "agent_slot", "opening",
                   "g_row", "g_col", "l_row", "l_col", "value", "nodes_explored", "time_seconds"]
GAME_CSV_FIELDS = ["run_id", "game_id", "trial", "agent1", "agent2", "agent1_depth", "agent2_depth",
                   "x_agent", "o_agent", "winner", "winner_agent", "total_moves", "opening_moves"]


def make_agent(agent_number, depth):
  agent_type = AGENT_TYPES[agent_number]
  return agent_type(depth) if issubclass(agent_type, DepthLimitedAgent) else agent_type()


def write_win_counts(heading, agent_names, p1wins, p2wins, draws, title):
  if p1wins > p2wins:
    winner = agent_names[0]
  elif p2wins > p1wins:
    winner = agent_names[1]
  else:
    winner = "Tie"
  with open(RUNS_DIR / f"{title}Results.txt", "a") as g:
    g.write(heading + "\n")
    g.write(f"Winner: {winner}\n")
    g.write(f"Total games: {p1wins + p2wins + draws}\n")
    g.write(f"Agent 1 wins: {p1wins}\n")
    g.write(f"Agent 2 wins: {p2wins}\n")
    g.write(f"Ties: {draws}\n\n")


"""Each agent's stats across all games: depth, average and total nodes explored,
average and total time per move. Also writes the average game length (used for H8 and H9)"""
def write_search_stats(agent_names, depths, total_nodes, total_time, total_moves, total_game_moves, game_count, opening_length, title):
  with open(RUNS_DIR / f"{title}Results.txt", "a") as g:
    g.write("Search stats:\n")
    g.write(f"Random opening moves per game: {opening_length} (not included in agent stats)\n")
    for i in range(2):
      depth = str(depths[i]) if depths[i] is not None else "n/a"
      moves = max(total_moves[i], 1)
      g.write(f"Agent {i + 1} ({agent_names[i]}, depth: {depth})\n")
      g.write(f"  Avg nodes/move: {total_nodes[i] / moves:.1f}\n")
      g.write(f"  Avg time/move: {total_time[i] / moves:.6f} s\n")
      g.write(f"  Total nodes: {total_nodes[i]}\n")
      g.write(f"  Total time: {total_time[i]:.3f} s\n")
    avg_game_length = total_game_moves / game_count if game_count > 0 else 0 # includes opening moves
    g.write(f"Avg game length: {avg_game_length:.1f} moves\n\n")


"""Appends rows (list of dicts) to a CSV file in runs/, writing the header first if the file is new"""
def write_csv(rows, fieldnames, file_name):
  path = RUNS_DIR / file_name
  is_new_file = not path.exists()
  with open(path, "a", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    if is_new_file:
      writer.writeheader()
    writer.writerows(rows)



def play_one_game(job):
  agent1, agent2, order, opening_moves = job
  x_agent, o_agent = (agent1, agent2) if order == 0 else (agent2, agent1)
  move_log = []
  winner = play_game(x_agent, o_agent, move_log, opening_moves)
  return winner, move_log


"""Plays trial_count pairs of games between two agents (each agent goes first once per pair, from the same
random opening) and writes the results to runs/: win counts and search stats to {title}Results.txt,
one row per game to {title}Games.csv, and one row per move to {title}Moves.csv"""
def run_test(agent1, agent2, trial_count, opening_length=2, depth=super_minimax.DEFAULT_MAX_DEPTH):
  agents = [make_agent(agent1, depth), make_agent(agent2, depth)]
  agent_names = [type(agent).__name__ for agent in agents]
  depths = [getattr(agent, "depth", None) for agent in agents] # None for agents without a depth limit
  title = "VS".join(name.replace("Agent", "") for name in agent_names)

  # One random opening per trial, shared by both games of the trial (each agent goes first once from the
  # same start), so neither agent gets a luckier set of openings than the other
  openings = {trial: random_opening(opening_length) for trial in range(1, trial_count + 1)}
  games = [(trial, order) for trial in range(1, trial_count + 1) for order in range(2)]
  jobs = [(agents[0], agents[1], order, openings[trial]) for trial, order in games]

  with ProcessPoolExecutor(max_workers=MAX_WORKERS) as executor:
    results = list(executor.map(play_one_game, jobs))

  # Index 0 is agent 1, index 1 is agent 2
  wins = [[0, 0], [0, 0]] # wins[order][agent index]
  draws = [0, 0] # draws[order]
  total_nodes = [0, 0]
  total_time = [0.0, 0.0]
  total_moves = [0, 0]
  total_game_moves = 0

  run_id = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  game_rows = []
  move_rows = []

  # executor.map returns results in the same order as jobs, so zip pairs each result with its game
  for game_id, ((trial, order), (winner, move_log)) in enumerate(zip(games, results), start=1):
    x_index, o_index = (0, 1) if order == 0 else (1, 0)
    total_game_moves += len(move_log)
    for move in move_log:
      agent_index = x_index if move["player"] == "X" else o_index
      g_row, g_col, l_row, l_col = move["move"]
      move_rows.append({
        "run_id": run_id, "game_id": game_id, "trial": trial, "move_number": move["move_number"],
        "player": move["player"], "agent": move["agent"],
        "agent_slot": "opening" if move["opening"] else agent_index + 1,
        "opening": move["opening"], "g_row": g_row, "g_col": g_col, "l_row": l_row, "l_col": l_col,
        "value": move["value"], "nodes_explored": move["nodes_explored"], "time_seconds": move["time_seconds"],
      })
      if move["opening"]:
        continue # random opening moves aren't the agents' decisions
      total_nodes[agent_index] += move["nodes_explored"]
      total_time[agent_index] += move["time_seconds"]
      total_moves[agent_index] += 1

    winner_index = {1: x_index, 2: o_index}.get(winner) # None for a tie
    if winner_index is None:
      draws[order] += 1
    else:
      wins[order][winner_index] += 1

    game_rows.append({
      "run_id": run_id, "game_id": game_id, "trial": trial,
      "agent1": agent_names[0], "agent2": agent_names[1], "agent1_depth": depths[0], "agent2_depth": depths[1],
      "x_agent": agent_names[x_index], "o_agent": agent_names[o_index],
      "winner": "Tie" if winner_index is None else f"agent{winner_index + 1}",
      "winner_agent": "Tie" if winner_index is None else agent_names[winner_index],
      "total_moves": len(move_log),
      "opening_moves": " ".join(f"{a}{b}{c}{d}" for a, b, c, d in openings[trial]), # each move as g_row g_col l_row l_col
    })

  for order in range(2):
    write_win_counts(f"First move: {agent_names[order]}", agent_names, wins[order][0], wins[order][1], draws[order], title)
  write_win_counts("Final results:", agent_names, wins[0][0] + wins[1][0], wins[0][1] + wins[1][1], sum(draws), title)
  write_search_stats(agent_names, depths, total_nodes, total_time, total_moves, total_game_moves, len(results), opening_length, title)
  write_csv(game_rows, GAME_CSV_FIELDS, f"{title}Games.csv")
  write_csv(move_rows, MOVE_CSV_FIELDS, f"{title}Moves.csv")


"""Reads and checks the command line arguments. Returns (agent1, agent2, games, opening_length, depth)"""
def parse_args(args):
  if len(args) < 3 or len(args) > 5:
    raise ValueError("expected 3 to 5 arguments")
  agent1, agent2, games = int(args[0]), int(args[1]), int(args[2])
  opening_length = int(args[3]) if len(args) > 3 else 2
  depth = int(args[4]) if len(args) > 4 else super_minimax.DEFAULT_MAX_DEPTH
  if agent1 not in AGENT_TYPES or agent2 not in AGENT_TYPES:
    raise ValueError("agents must be a number from 1 to 5")
  if games < 2 or games % 2 != 0:
    raise ValueError("games must be a positive even number, so each agent goes first in half of them")
  if opening_length < 0:
    raise ValueError("opening_moves can't be negative")
  if depth < 1:
    raise ValueError("depth must be at least 1")
  return agent1, agent2, games, opening_length, depth


if __name__ == "__main__":
  try:
    agent1, agent2, games, opening_length, depth = parse_args(sys.argv[1:])
  except ValueError as error:
    print(f"Error: {error}\n{USAGE}")
    sys.exit(1)

  RUNS_DIR.mkdir(parents=True, exist_ok=True)
  start_time = time.perf_counter()
  run_test(agent1, agent2, games // 2, opening_length, depth)
  end_time = time.perf_counter()
  print(f"Total time: {round(end_time - start_time, 1)} seconds")
  print("Completed.")
