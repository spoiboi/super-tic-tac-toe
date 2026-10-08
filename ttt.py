from enum import Enum

class Space(Enum):
  BLANK = 0
  X = 1
  O = 2


class TTT():
  board = []
  winner = None
  last_move = None
  can_still_play = True

  def __init__(self):
    self.board=[[Space.BLANK,Space.BLANK,Space.BLANK],[Space.BLANK,Space.BLANK,Space.BLANK],[Space.BLANK,Space.BLANK,Space.BLANK]]
    self.winner = None
    self.last_move = None
    self.can_still_play = True
    

  def check_if_full(self) -> bool:
    for row in self.board:
      for i in row:
        if i == Space.BLANK:
          return False
    return True

  def check_if_won(self):
    for row in self.board:
      if row[0] == row[1] and row[1]==row[2] and row[1] != Space.BLANK:
        return True, row[0]
    for i in range(3):
      if self.board[0][i] == self.board[1][i] and self.board[1][i] == self.board[2][i] and  self.board[0][i] != Space.BLANK:
        return True, self.board[0][i]
    if self.board[0][0] == self.board[1][1] and self.board[1][1] == self.board[2][2] and  self.board[0][0] != Space.BLANK:
      return True, self.board[0][i]
    if self.board[0][2] == self.board[1][1] and self.board[1][1] == self.board[2][0] and  self.board[1][1] != Space.BLANK:
          return True, self.board[0][i]
    return False, None

  def apply_next_move(self, row, col):
      if self.can_still_play:
        if self.last_move == None or self.last_move == Space.O:
          self.board[row][col] = Space.X
          self.last_move = Space.X
        else:
          self.board[row][col] = Space.O
          self.last_move = Space.O
        if self.check_if_full():
          self.can_still_play = False
        over, winner = self.check_if_won()
        if over:
          self.can_still_play = False
          self.winner = winner
    


    


