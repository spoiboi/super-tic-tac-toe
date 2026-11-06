from ttt import TTT
from space import Space



# Tic Tac Toe by default has no real utility calculation.
def winner_to_utility(space):
  if space == Space.X:
    return 10
  elif space == Space.O:
    return -10
  else: 
    return 0



# Number of game states from the current search
# Reset at the start of each MINIMAX_DECISION()
nodes_explored = 0


"""Returns (move, value, nodes_explored)"""
def MINIMAX_DECISION(game: TTT, player = Space.X):
  global nodes_explored
  nodes_explored = 1 # root state
  value, move = MAX_VALUE(game, True) if player==Space.X else MIN_VALUE(game, True)
  return move, value, nodes_explored

# WTF is doReturnAction? Optionally pass it to allow MAX_VALUE to return max value AND the specific move you should make. 
# It's optional because on recursive calls, we don't care about the action. 
# It's only on MAX_VALUE() because we will only ever call MINIMAX_DECISION() to make a decision for the max player 
def MAX_VALUE(game: TTT, doReturnAction=False):
  global nodes_explored
  if not game.can_still_play:
    return winner_to_utility(game.winner)
  value = -9999
  possible_moves=game.all_legal_moves()
  move_to_return = None
  for move in possible_moves:
    value_before = value
    successor_state = game.apply_next_move(move[0], move[1], Space.X)
    nodes_explored += 1
    if winner_to_utility(successor_state.winner) == 0:
      value = max(value, MIN_VALUE(successor_state))
    else:
      value = max(value, winner_to_utility(successor_state.winner))
    if doReturnAction and value_before != value:
      move_to_return = move
  if doReturnAction:
    return value, move_to_return
  return value


def MIN_VALUE(game: TTT, doReturnAction=False):
  global nodes_explored
  if not game.can_still_play:
    return winner_to_utility(game.winner)
  move_to_return = None
  value = 9999
  possible_moves=game.all_legal_moves()
  for move in possible_moves:
    value_before = value
    successor_state = game.apply_next_move(move[0], move[1], Space.O)
    nodes_explored += 1
    if winner_to_utility(successor_state.winner) == 0:
      value = min(value, MAX_VALUE(successor_state))
    else:
      value = min(value, winner_to_utility(successor_state.winner))
    if doReturnAction and value_before != value:
      move_to_return = move
  if doReturnAction:
    return value, move_to_return
  return value


if __name__ == "__main__":
  sample_game=TTT()
  # Stack these to make an arbitrary board state!
  sample_game = sample_game.apply_next_move(0,0)
  sample_game = sample_game.apply_next_move(1,0)
  move, value, nodes = MINIMAX_DECISION(sample_game)
  print(f'Ideal Next Move for X: {move} Utility: {value} Nodes Explored: {nodes}')

