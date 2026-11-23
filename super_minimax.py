# Minimax for Super TTT, used by agent
from space import Space
from superttt import SuperTTT

POSSIBLE_WINS = (
  ((0, 0), (0, 1), (0, 2)),
  ((1, 0), (1, 1), (1, 2)),
  ((2, 0), (2, 1), (2, 2)),
  ((0, 0), (1, 0), (2, 0)),
  ((0, 1), (1, 1), (2, 1)),
  ((0, 2), (1, 2), (2, 2)),
  ((0, 0), (1, 1), (2, 2)),
  ((0, 2), (1, 1), (2, 0)),
)

WIN_UTILITY = 100_000

def winner_to_utility(space):
  if space == Space.X:
    return WIN_UTILITY
  elif space == Space.O:
    return -WIN_UTILITY
  else:
    return 0

DEFAULT_MAX_DEPTH = 3

nodes_explored = 0

def MINIMAX_DECISION(game: SuperTTT, player=Space.X, max_depth=DEFAULT_MAX_DEPTH):
  global nodes_explored
  if max_depth < 1:
    raise ValueError("max_depth must be at least 1, otherwise no move can be chosen")
  nodes_explored = 1 # root state
  value, move = MAX_VALUE(game, True, max_depth) if player==Space.X else MIN_VALUE(game, True, max_depth)
  return move, value, nodes_explored

def MAX_VALUE(game: SuperTTT, doReturnAction=False, max_depth=DEFAULT_MAX_DEPTH):
  global nodes_explored
  if not game.can_still_play:
    value = winner_to_utility(game.winner)
    return (value, None) if doReturnAction else value
  
  if max_depth <= 0:
    return heuristic_evaluation(game)
  
  value = float('-inf')
  possible_moves = game.all_legal_moves()
  move_to_return = None
  for move in possible_moves:
    g_row, g_col, l_row, l_col = move
    successor = game.apply_next_move(l_row, l_col, g_row, g_col, Space.X)
    nodes_explored += 1
    successor_value = MIN_VALUE(successor, doReturnAction=False, max_depth=max_depth-1)
    if successor_value > value:
      value = successor_value
      move_to_return = move

  if doReturnAction:
    return value, move_to_return
  return value

def MIN_VALUE(game: SuperTTT, doReturnAction=False, max_depth=DEFAULT_MAX_DEPTH):
  global nodes_explored
  if not game.can_still_play:
    value = winner_to_utility(game.winner)
    return (value, None) if doReturnAction else value

  if max_depth <= 0:
    return heuristic_evaluation(game)

  value = float('inf')
  possible_moves = game.all_legal_moves()
  move_to_return = None
  for move in possible_moves:
    g_row, g_col, l_row, l_col = move
    successor = game.apply_next_move(l_row, l_col, g_row, g_col, Space.O)
    nodes_explored += 1
    successor_value = MAX_VALUE(successor, doReturnAction=False, max_depth=max_depth-1)
    if successor_value < value:
      value = successor_value
      move_to_return = move

  if doReturnAction:
    return value, move_to_return
  return value

def heuristic_evaluation(game: SuperTTT):
  score = 0

  for g_row, row in enumerate(game.board):
    for g_col, local_game in enumerate(row):
      if local_game.winner == Space.X:
        score += 10
      elif local_game.winner == Space.O:
        score -= 10

      if (g_row, g_col) in ((0, 0), (0, 2), (2, 0), (2, 2)):
        if local_game.winner == Space.X:
          score += 5
        elif local_game.winner == Space.O:
          score -= 5

  for win in POSSIBLE_WINS:
    winners = [game.board[row][col].winner for row, col in win]
    x_wins = winners.count(Space.X)
    o_wins = winners.count(Space.O)
    open_games = sum(game.board[row][col].can_still_play for row, col in win)

    if x_wins == 2 and open_games == 1:
      score += 30
    if o_wins == 2 and open_games == 1:
      score -= 30
    if o_wins == 2 and x_wins == 1:
      score += 20
    if x_wins == 2 and o_wins == 1:
      score -= 20
  return score
