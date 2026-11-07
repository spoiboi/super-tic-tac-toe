from concurrent.futures import ProcessPoolExecutor
import time
import sys
from simple_game import play_game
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
def write_search_stats(preface, depths, total_nodes, total_time, total_moves, game_count, title):
  with open(f"runs\\{title}Results.txt", "a") as g:
    g.write("Search stats:\n")
    for i in range(2):
      depth = str(depths[i]) if depths[i] is not None else "n/a"
      moves = max(total_moves[i], 1)
      g.write(f"Agent {i + 1} ({preface[i]}, depth: {depth})\n")
      g.write(f"  Avg nodes/move: {total_nodes[i] / moves:.1f}\n")
      g.write(f"  Avg time/move: {total_time[i] / moves:.6f} s\n")
      g.write(f"  Total nodes: {total_nodes[i]}\n")
      g.write(f"  Total time: {total_time[i]:.3f} s\n")
    avg_game_length = sum(total_moves) / game_count if game_count > 0 else 0
    g.write(f"Avg game length: {avg_game_length:.1f} moves\n\n")



def one_run(agent1, agent2, run_inputs, round, order):
  p1wins = 0
  p2wins = 0
  rounddraws = 0
  move_log = []
  if order == 0:
    winner = play_game(agent1, agent2, move_log)
  else:
    winner = play_game(agent2, agent1, move_log)
 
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
  return p1wins, p2wins, rounddraws, move_log



def game_run(job):
  agent1, agent2, test_inputs, trial, order = job
  p1wins = 0
  p2wins = 0
  draws = 0
  run_inputs = test_inputs[order]
  p1wins, p2wins, draws, move_log = one_run(agent1, agent2, run_inputs, trial, order)

  return order, p1wins, p2wins, draws, move_log


def run_test(agent1, agent2, trial_count):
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
  
  jobs = [
    (the_agent1, the_agent2, test_inputs, trial, final_value)
    for trial in range(1, trial_count + 1)
    for final_value in range(2)
  ]

  # Search stats per agent. Index 0 is agent 1, index 1 is agent 2
  p1depth = getattr(the_agent1, "depth", None) # only search agents with a depth limit have this
  p2depth = getattr(the_agent2, "depth", None)
  total_nodes = [0, 0]
  total_time = [0.0, 0.0]
  total_moves = [0, 0]

  results = []
  with ProcessPoolExecutor(max_workers=10) as executor:
    results = list(executor.map(game_run, jobs))
  for order, p1wins, p2wins, draws, move_log in results:
    for move in move_log:
      agent_index = 0 if (move["player"] == "X") == (order == 0) else 1
      total_nodes[agent_index] += move["nodes_explored"]
      total_time[agent_index] += move["time_seconds"]
      total_moves[agent_index] += 1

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
  write_search_stats([AGENT_MAP[agent1], AGENT_MAP[agent2]], [p1depth, p2depth], total_nodes, total_time, total_moves, len(results), round_name)


"""To run, state the first agent the second agent, and the number of trials to run"""
if __name__ == "__main__":
  Path("runs").mkdir(parents=True, exist_ok=True)
  start_time = time.perf_counter()
  # random is 1, greedy is 2, minimax is 3, alpha-beta is 4, move ordering is 5
  # the code tests both agents going first

  agent1 = int(sys.argv[1])
  agent2 = int(sys.argv[2])
  trial_count = round(int(sys.argv[3])/2)
  run_test(agent1, agent2, trial_count)

  # random and greedy
  # run_test(1, 2, 25)

  # random and minimax
  # run_test(1, 3, 25)

  end_time = time.perf_counter()
  print(f"Total time: {round(end_time - start_time, 1)} seconds")
  print("Completed.")
