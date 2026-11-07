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

def position_key(game, player):
  board = tuple(cell for row in game.board for cell in row)
  return board, player

"""Returns (move, value, nodes_explored)"""
def MINIMAX_DECISION(game: TTT, player = Space.X):
  global nodes_explored
  nodes_explored = 1 # root state
  cache = {}

  value, move = MAX_VALUE(game, cache, True) if player==Space.X else MIN_VALUE(game, cache, True)
  return move, value, nodes_explored

def MAX_VALUE(game: TTT, cache, doReturnAction=False):
  global nodes_explored

  key = position_key(game, Space.X)
  if key in cache and not doReturnAction:
    return cache[key]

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
      value = max(value, MIN_VALUE(successor_state, cache))
    else:
      value = max(value, winner_to_utility(successor_state.winner))
    if doReturnAction and value_before != value:
      move_to_return = move
  cache[key] = value
  if doReturnAction:
    return value, move_to_return
  return value

def MIN_VALUE(game: TTT, cache, doReturnAction=False):
  global nodes_explored

  key = position_key(game, Space.O)
  if key in cache and not doReturnAction:
    return cache[key]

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
      value = min(value, MAX_VALUE(successor_state, cache))
    else:
      value = min(value, winner_to_utility(successor_state.winner))
    if doReturnAction and value_before != value:
      move_to_return = move
  cache[key] = value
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
