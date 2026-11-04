from space import Space
from superttt import SuperTTT

def winner_to_utility(space):
  if space == Space.X:
    return 10
  elif space == Space.O:
    return -10
  else: 
    return 0


def MINIMAX_DECISION(game: SuperTTT, player=Space.X):
  value, move = MAX_VALUE(game, True) if player==Space.X else MIN_VALUE(game, True)
  return move, value


def MAX_VALUE(game: SuperTTT, doReturnAction=False, max_depth=3):
  if not game.can_still_play:
    value = winner_to_utility(game.winner)
    return (value, None) if doReturnAction else value
  
  if max_depth <= 0:
    return heuristic_evaluation(game)
  
  value = -9999
  possible_moves = game.all_legal_moves()
  move_to_return = None
  for move in possible_moves:
    g_row, g_col, l_row, l_col = move
    successor = game.apply_next_move(l_row, l_col, g_row, g_col, Space.X)
    successor_value = MIN_VALUE(successor, doReturnAction=False, max_depth=max_depth-1)
    if successor_value > value:
      value = successor_value
      move_to_return = move

  if doReturnAction:
    return value, move_to_return
  return value


def MIN_VALUE(game: SuperTTT, doReturnAction=False, max_depth=3):
  if not game.can_still_play:
    value = winner_to_utility(game.winner)
    return (value, None) if doReturnAction else value

  if max_depth <= 0:
    return heuristic_evaluation(game)

  value = 9999
  possible_moves = game.all_legal_moves()
  move_to_return = None
  for move in possible_moves:
    g_row, g_col, l_row, l_col = move
    successor = game.apply_next_move(l_row, l_col, g_row, g_col, Space.O)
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

  return score
