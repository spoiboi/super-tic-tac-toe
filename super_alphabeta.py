from space import Space
from superttt import SuperTTT
# Reuse the same utility, evaluation function, and default depth as minimax (H8)
from super_minimax import winner_to_utility, heuristic_evaluation, DEFAULT_MAX_DEPTH

nodes_explored = 0


"""Returns (move, value, nodes_explored) for the player"""
def ALPHA_BETA_DECISION(game: SuperTTT, player=Space.X, max_depth=DEFAULT_MAX_DEPTH):
  global nodes_explored
  if max_depth < 1:
    raise ValueError("max_depth must be at least 1, otherwise no move can be chosen")
  nodes_explored = 1 # root state
  alpha, beta = float('-inf'), float('inf')
  if player == Space.X:
    value, move = MAX_VALUE(game, alpha, beta, True, max_depth)
  else:
    value, move = MIN_VALUE(game, alpha, beta, True, max_depth)
  return move, value, nodes_explored


def MAX_VALUE(game: SuperTTT, alpha, beta, doReturnAction=False, max_depth=DEFAULT_MAX_DEPTH):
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
    successor_value = MIN_VALUE(successor, alpha, beta, doReturnAction=False, max_depth=max_depth-1)
    if successor_value > value:
      value = successor_value
      move_to_return = move
    if value >= beta:
      break
    alpha = max(alpha, value)

  if doReturnAction:
    return value, move_to_return
  return value


def MIN_VALUE(game: SuperTTT, alpha, beta, doReturnAction=False, max_depth=DEFAULT_MAX_DEPTH):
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
    successor_value = MAX_VALUE(successor, alpha, beta, doReturnAction=False, max_depth=max_depth-1)
    if successor_value < value:
      value = successor_value
      move_to_return = move
    if value <= alpha:
      break
    beta = min(beta, value)

  if doReturnAction:
    return value, move_to_return
  return value
