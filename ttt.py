# Models the state of a game of TTT as a class, so many copies can be made
from space import Space
import copy

class TTT:
  board: list 
  winner = None
  last_move = None
  can_still_play = True
  
  def __init__(self):
    self.board=[[Space.BLANK,Space.BLANK,Space.BLANK],[Space.BLANK,Space.BLANK,Space.BLANK],[Space.BLANK,Space.BLANK,Space.BLANK]]
    self.winner = None
    self.last_move = None
    self.can_still_play = True
    
  def __check_if_full(self) -> bool:
    for row in self.board:
      for i in row:
        if i == Space.BLANK:
          return False
    return True

  def __check_if_won(self):
    for row in self.board:
      if row[0] == row[1] and row[1]==row[2] and row[1] != Space.BLANK:
        return True, row[0]

    for i in range(3):
      if self.board[0][i] == self.board[1][i] and self.board[1][i] == self.board[2][i] and  self.board[0][i] != Space.BLANK:
        return True, self.board[0][i]

    if self.board[0][0] == self.board[1][1] and self.board[1][1] == self.board[2][2] and  self.board[0][0] != Space.BLANK:
      return True, self.board[0][0]
      
    if self.board[0][2] == self.board[1][1] and self.board[1][1] == self.board[2][0] and  self.board[1][1] != Space.BLANK:
      return True, self.board[1][1]
      
    return False, None

  def apply_next_move(self, row, col, symbol=Space.BLANK):
    if symbol == Space.BLANK:
      symbol_to_play = Space.X if (self.last_move != Space.X) else Space.O
    else:
      symbol_to_play = symbol
    successor = copy.deepcopy(self)
    # Check for overwriting a nonblank space
    if successor.board[row][col] != Space.BLANK:
      print("You can't play here, nonblank space")
      return self
    if successor.can_still_play:
      successor.board[row][col] = symbol_to_play
      successor.last_move = symbol_to_play
      if successor.__check_if_full():
        successor.can_still_play = False
      over, winner = successor.__check_if_won()
      if over:
        successor.can_still_play = False
        successor.winner = winner

    return successor

  """Returns a list of tuples. Each tuple is (int, int) corresponding to the row, col of a blank space"""
  def all_legal_moves(self):
    moves=[]
    for r_index, row in enumerate(self.board):
      for c_index, space in enumerate(row):
        if space == Space.BLANK:
          moves.append((r_index, c_index))
    return moves
