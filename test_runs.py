from concurrent.futures import ProcessPoolExecutor
import time
import sys
import csv
from datetime import datetime
from simple_game import play_game, random_opening
from agents.random_agent import RandomAgent
from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent
from agents.alpha_beta_agent import AlphaBetaAgent
from agents.move_ordering_agent import MoveOrderingAgent
from pathlib import Path


def count_wins(preface, p1wins, p2wins, p1depth, p2depth, draws, order, title, final: bool = False):

  winner = ""
  if p1wins > p2wins:
     winner = preface[0]
  elif p2wins > p1wins:
    winner = preface[1]
  elif p1wins == p2wins:
    winner = "Tie"
  with open(f"runs\\{title}Results.txt", "a") as g:
    if final:
      g.write("Final results:\n")
    elif order != -1:
      g.write("First move: " + preface[order] + "\n")
    g.write("Winner: " + winner + "\n")
    g.write("Total games: " + str(draws + p1wins + p2wins) + "\n")
    g.write("Agent 1 wins: " + str(p1wins) + "\n")
    g.write("Agent 2 wins: " + str(p2wins) + "\n")
    g.write("Ties: " + str(draws) + "\n\n")


"""Each agent's stats across all games: depth, average and total nodes explored,
average and total time per move. Also writes the average game length (used for H8 and H9)"""
def write_search_stats(preface, depths, total_nodes, total_time, total_moves, total_game_moves, game_count, opening_length, title):
  with open(f"runs\\{title}Results.txt", "a") as g:
    g.write("Search stats:\n")
    g.write(f"Random opening moves per game: {opening_length} (not included in agent stats)\n")
    for i in range(2):
      depth = str(depths[i]) if depths[i] is not None else "n/a"
      moves = max(total_moves[i], 1)
      g.write(f"Agent {i + 1} ({preface[i]}, depth: {depth})\n")
      g.write(f"  Avg nodes/move: {total_nodes[i] / moves:.1f}\n")
      g.write(f"  Avg time/move: {total_time[i] / moves:.6f} s\n")
      g.write(f"  Total nodes: {total_nodes[i]}\n")
      g.write(f"  Total time: {total_time[i]:.3f} s\n")
    avg_game_length = total_game_moves / game_count if game_count > 0 else 0 # includes opening moves
    g.write(f"Avg game length: {avg_game_length:.1f} moves\n\n")


MOVE_CSV_FIELDS = ["run_id", "game_id", "trial", "move_number", "player", "agent", "agent_slot", "opening",
                   "g_row", "g_col", "l_row", "l_col", "value", "nodes_explored", "time_seconds"]
GAME_CSV_FIELDS = ["run_id", "game_id", "trial", "agent1", "agent2", "agent1_depth", "agent2_depth",
                   "x_agent", "o_agent", "winner", "winner_agent", "total_moves", "opening_moves"]

"""Appends rows (list of dicts) to a CSV file in runs/"""
def write_csv(rows, fieldnames, file_name):
  path = Path("runs") / file_name
  is_new_file = not path.exists()
  with open(path, "a", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    if is_new_file:
      writer.writeheader()
    writer.writerows(rows)


def one_run(agent1, agent2, run_inputs, round, order, opening_moves):
  p1wins = 0
  p2wins = 0
  rounddraws = 0
  move_log = []
  if order == 0:
    winner = play_game(agent1, agent2, move_log, opening_moves)
  else:
    winner = play_game(agent2, agent1, move_log, opening_moves)
 
  winner_log = int(winner)
  if order == 0:
    if(winner_log == 1):
      p1wins += 1
    elif(winner_log == 2):
      p2wins += 1
    elif(winner_log == 0):
      rounddraws += 1
  else: 
    if(winner_log == 1):
      p2wins += 1
    elif(winner_log == 2):
      p1wins += 1
    elif(winner_log == 0):
      rounddraws += 1
  return p1wins, p2wins, rounddraws, move_log, winner



def game_run(job):
  agent1, agent2, test_inputs, trial, order, opening_moves = job
  p1wins = 0
  p2wins = 0
  draws = 0
  run_inputs = test_inputs[order]
  p1wins, p2wins, draws, move_log, winner = one_run(agent1, agent2, run_inputs, trial, order, opening_moves)

  return order, p1wins, p2wins, draws, move_log, winner


def run_test(agent1, agent2, trial_count, opening_length=2):
  round1p1wins = 0
  round1p2wins = 0
  round1draws = 0

  round2p1wins = 0
  round2p2wins = 0
  round2draws = 0

  total1wins = 0
  total2wins = 0
  totaldraws = 0

  AGENT_MAP = {1: "RandomAgent", 2: "GreedyAgent", 3: "MinimaxAgent", 4: "AlphaBetaAgent", 5: "MoveOrderingAgent"}
  AGENT__TYPE_MAP = {1: RandomAgent, 2: GreedyAgent, 3: MinimaxAgent, 4: AlphaBetaAgent, 5: MoveOrderingAgent}

  the_agent1 = AGENT__TYPE_MAP[agent1]()
  the_agent2 = AGENT__TYPE_MAP[agent2]()
  round_name = (AGENT_MAP[agent1].replace("Agent", "")) + "VS" + (AGENT_MAP[agent2].replace("Agent", ""))

  test_inputs = [f"{agent1}\n{agent2}\n", f"{agent2}\n{agent1}\n"]
  
  openings = {trial: random_opening(opening_length) for trial in range(1, trial_count + 1)}
  jobs = [
    (the_agent1, the_agent2, test_inputs, trial, final_value, openings[trial])
    for trial in range(1, trial_count + 1)
    for final_value in range(2)
  ]

  # Search stats per agent. Index 0 is agent 1, index 1 is agent 2
  p1depth = getattr(the_agent1, "depth", None) # only search agents with a depth limit have this
  p2depth = getattr(the_agent2, "depth", None)
  total_nodes = [0, 0]
  total_time = [0.0, 0.0]
  total_moves = [0, 0]
  total_game_moves = 0

  agent_names = [AGENT_MAP[agent1], AGENT_MAP[agent2]]
  run_id = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  game_rows = []
  move_rows = []

  results = []
  with ProcessPoolExecutor(max_workers=10) as executor:
    results = list(executor.map(game_run, jobs))
  for game_id, (job, result) in enumerate(zip(jobs, results), start=1):
    trial, opening_moves = job[3], job[5]
    order, p1wins, p2wins, draws, move_log, winner = result
    total_game_moves += len(move_log)
    for move in move_log:
      agent_index = 0 if (move["player"] == "X") == (order == 0) else 1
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

    # winner is 1 (X won), 2 (O won), or 0 (tie). Agent 1 is X when order is 0
    x_index, o_index = (0, 1) if order == 0 else (1, 0)
    winner_index = {1: x_index, 2: o_index}.get(winner)
    game_rows.append({
      "run_id": run_id, "game_id": game_id, "trial": trial,
      "agent1": agent_names[0], "agent2": agent_names[1], "agent1_depth": p1depth, "agent2_depth": p2depth,
      "x_agent": agent_names[x_index], "o_agent": agent_names[o_index],
      "winner": "Tie" if winner_index is None else f"agent{winner_index + 1}",
      "winner_agent": "Tie" if winner_index is None else agent_names[winner_index],
      "total_moves": len(move_log),
      "opening_moves": " ".join(f"{a}{b}{c}{d}" for a, b, c, d in opening_moves), # each move as g_row g_col l_row l_col
    })

    if order == 0:
      round1p1wins += p1wins
      round1p2wins += p2wins
      round1draws += draws
    else:
      round2p1wins += p1wins
      round2p2wins += p2wins
      round2draws += draws

  total1wins = round1p1wins + round2p1wins
  total2wins = round1p2wins + round2p2wins
  totaldraws = round1draws + round2draws

  count_wins([AGENT_MAP[agent1], AGENT_MAP[agent2]], round1p1wins, round1p2wins, p1depth, p2depth, round1draws, 0, round_name)
  count_wins([AGENT_MAP[agent1], AGENT_MAP[agent2]], round2p1wins, round2p2wins, p1depth, p2depth, round2draws, 1, round_name)
  count_wins([AGENT_MAP[agent1], AGENT_MAP[agent2]], total1wins, total2wins, p1depth, p2depth, totaldraws, -1, round_name, True)
  write_search_stats([AGENT_MAP[agent1], AGENT_MAP[agent2]], [p1depth, p2depth], total_nodes, total_time, total_moves, total_game_moves, len(results), opening_length, round_name)
  write_csv(game_rows, GAME_CSV_FIELDS, f"{round_name}Games.csv")
  write_csv(move_rows, MOVE_CSV_FIELDS, f"{round_name}Moves.csv")


"""To run, state the first agent the second agent, and the number of trials to run.
Optional 4th argument: number of random opening moves per game (default 2, the first move of both symbols; 0 for none)"""
if __name__ == "__main__":
  Path("runs").mkdir(parents=True, exist_ok=True)
  start_time = time.perf_counter()
  # random is 1, greedy is 2, minimax is 3, alpha-beta is 4, move ordering is 5
  # the code tests both agents going first

  agent1 = int(sys.argv[1])
  agent2 = int(sys.argv[2])
  trial_count = round(int(sys.argv[3])/2)
  opening_length = int(sys.argv[4]) if len(sys.argv) > 4 else 2
  run_test(agent1, agent2, trial_count, opening_length)

  # random and greedy
  # run_test(1, 2, 25)

  # random and minimax
  # run_test(1, 3, 25)

  end_time = time.perf_counter()
  print(f"Total time: {round(end_time - start_time, 1)} seconds")
  print("Completed.")
