from ttt import TTT, Space
import copy


class SuperTTT():
    board : list
    winner = None
    last_move = None
    can_still_play : bool
    next_local_game = None # or tuple

    def __init__(self):
        self.board = [[TTT(), TTT(), TTT()],[TTT(), TTT(), TTT()],[TTT(), TTT(), TTT()]]
        self.winner = None
        self.last_move = None
        self.can_still_play = True
        self.next_local_game = None

    def apply_next_move(self, l_row, l_col, g_row=None, g_col=None, symbol=Space.BLANK):
        if symbol == Space.BLANK:
            symbol_to_play = Space.X if (self.last_move==Space.O) else Space.O
        else:
            symbol_to_play == symbol
        successor = copy.deepcopy(self)
        
        if successor.next_local_game == None:
            if g_row == None or g_col == None:
                print("You can move in any local game this turn. You must specify the g_row/g_col you wish to play in")
                return self
            if (successor.board[g_row][g_col].board)[l_row][l_col] != Space.BLANK:
                print("You can't move in this space on the local board (nonblank)")
                return self
            successor.board[g_row][g_col].apply_next_move(l_row, l_col, symbol_to_play)
            successor.last_move = symbol_to_play
            successor.next_local_game = (l_row, l_col) if successor.board[l_row][l_col].can_still_play() else None         
        else:
            if (successor.board[successor.next_local_game[0]][successor.next_local_game[1]].board)[l_row][l_col] != Space.BLANK:
                print("You can't move in this space on the local board (nonblank)")
                return self
            successor.board[successor.next_local_game[0]][successor.next_local_game[1]].apply_next_move(l_row, l_col, symbol_to_play)
            successor.last_move = symbol_to_play
            successor.next_local_game = (l_row, l_col) if successor.board[l_row][l_col].can_still_play() else None
        
        over, winner = successor.__check_if_won()
        if over:
            successor.winner = winner

        return successor
  
