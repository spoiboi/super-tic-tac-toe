from enum import Enum
import copy

class Space(Enum):
  BLANK = 0
  X = 1
  O = 2

""" A class modelling a state of a game of standardtic tac toe. Contains methods that describe information about
the state of the game.
TTT.board -> The 3x3 2D list of spaces, which can be Space.BLANK, Space.X, or Space.O (Space Enum)
TTT.winner -> The winner of the state (Space.X or Space.O) or None if there is no winner
TTT.last_move -> Which player (Space.X or Space.O) moved last
TTT.can_still_play -> True if the no winner has been declared and the board is not full. Calculated after every move."""
class TTT():
  board = []
  winner = None
  last_move = None
  can_still_play = True
  
  """Constructor takes no arguments and is initialized with 9 blank spaces"""
  def __init__(self):
    self.board=[[Space.BLANK,Space.BLANK,Space.BLANK],[Space.BLANK,Space.BLANK,Space.BLANK],[Space.BLANK,Space.BLANK,Space.BLANK]]
    self.winner = None
    self.last_move = None
    self.can_still_play = True

    
  """Helper Method. Returns True if none of the nine slots are blank, and False if at least one is blank"""
  def __check_if_full(self) -> bool:
    for row in self.board:
      for i in row:
        if i == Space.BLANK:
          return False
    return True

  """Helper Method. Checks if the game is won and returns the symbol of the winning player secondarily"""
  def __check_if_won(self):
    # Check 3-in-a-row
    for row in self.board:
      if row[0] == row[1] and row[1]==row[2] and row[1] != Space.BLANK:
        return True, row[0]
    # Check 3-in-a-col
    for i in range(3):
      if self.board[0][i] == self.board[1][i] and self.board[1][i] == self.board[2][i] and  self.board[0][i] != Space.BLANK:
        return True, self.board[0][i]
    # Check Diaganols
    if self.board[0][0] == self.board[1][1] and self.board[1][1] == self.board[2][2] and  self.board[0][0] != Space.BLANK:
      return True, self.board[0][0]
    if self.board[0][2] == self.board[1][1] and self.board[1][1] == self.board[2][0] and  self.board[1][1] != Space.BLANK:
      return True, self.board[1][1]
    return False, None

  """Creates a copy of the current state and applies a move given row and col indices. Returns this mutated copy (of type TTT). 
  If asked to make an illegal move (overwriting a nonblank position), it returns the original state object with no changes."""
  def apply_next_move(self, row, col, symbol=Space.BLANK):
      if symbol == Space.BLANK:
        symbol_to_play = Space.X if (self.last_move!=Space.X) else Space.O
      else:
        symbol_to_play = symbol
      successor = copy.deepcopy(self)
      # Check for overwriting a nonblank space
      if successor.board[row][col] != Space.BLANK:
        print("You can't play here, nonbank space")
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


    


    


