from ttt import TTT
from space import Space
import copy

# Recall this class models a specific state! That means we do not mutate the state when a move is taken.
# We instead create a new state (a duplicate with a small change)
class SuperTTT():
    board : list
    winner = None
    last_move = None
    can_still_play : bool
    next_local_game = None # Turns into a tuple of the form (row:int, col:int)

    def __init__(self):
        self.board = [[TTT(), TTT(), TTT()],[TTT(), TTT(), TTT()],[TTT(), TTT(), TTT()]]
        self.winner = None
        self.last_move = None
        self.can_still_play = True
        self.next_local_game = None
        self.empty_spaces = {(g_row, g_col, l_row, l_col) for g_row in range(3) for g_col in range(3) for l_row in range(3) for l_col in range(3)}

    def __check_if_won(self):
        over = False
        winner = None

        #check 3 in a row
        for row in self.board:
            if row[0].winner == row[1].winner and row[1].winner == row[2].winner and row[0].winner != None:
                return True, row[0].winner
        #check 3 in a col
        for i in range(3):
            if self.board[0][i].winner == self.board[1][i].winner and self.board[1][i].winner == self.board[2][i].winner and  self.board[0][i].winner != None:
                return True, self.board[0][i].winner
        # Check Diaganols
        if self.board[0][0].winner == self.board[1][1].winner and self.board[1][1].winner == self.board[2][2].winner and  self.board[0][0].winner != None:
            return True, self.board[0][0].winner
        if self.board[0][2].winner == self.board[1][1].winner and self.board[1][1].winner == self.board[2][0].winner and  self.board[1][1].winner != None:
            return True, self.board[1][1].winner
        return False, None

    """Helper Method. Returns True if every local game is finished (won or full), and False otherwise"""
    def __check_if_full(self) -> bool:
        for row in self.board:
            for local_game in row:
                if local_game.can_still_play:
                    return False
        return True


    """ This is a bit tricky. 
    l_row & l_col -> local game row & col
    g_row & g_col -> global (big grid) row & col. Optional to allow the player to not type them
    in the case that the next local game is decided for them (which is most of the time)
    symbol -> The implementation of basic TTT allows for you to not enter a symbol, because players take turns 
    so it's obvious which symbol is next. However, some local grids will have unbalanced ratios of symbols in Super TTT. 
    It's purely an extra element of control for debugging.

    Similar to standard TTT, this returns a new and distinct SuperTTT object. Each object is a distinct state.
    """
    def apply_next_move(self, l_row, l_col, g_row=None, g_col=None, symbol=Space.BLANK):
        if not self.can_still_play:
            print("The game is over, no more moves can be made")
            return self
        if symbol == Space.BLANK:
            symbol_to_play = Space.X if (self.last_move!=Space.X) else Space.O
        else:
            symbol_to_play = symbol
        successor = copy.deepcopy(self)
        
        if successor.next_local_game == None:
            if g_row == None or g_col == None:
                print("You can move in any local game this turn. You must specify the g_row/g_col you wish to play in")
                return self
            if not successor.board[g_row][g_col].can_still_play:
                print("You can't move in this local game, it is already finished")
                return self
            if (successor.board[g_row][g_col].board)[l_row][l_col] != Space.BLANK:
                print("You can't move in this space on the local board (nonblank)")
                return self
            successor.board[g_row][g_col] = successor.board[g_row][g_col].apply_next_move(l_row, l_col, symbol_to_play)
            successor.empty_spaces.remove((g_row, g_col, l_row, l_col))
            if not successor.board[g_row][g_col].can_still_play:
                successor.empty_spaces = {s for s in successor.empty_spaces if not (s[0] == g_row and s[1] == g_col)}
            successor.last_move = symbol_to_play
            successor.next_local_game = (l_row, l_col) if successor.board[l_row][l_col].can_still_play else None         
        else:
            if (successor.board[successor.next_local_game[0]][successor.next_local_game[1]].board)[l_row][l_col] != Space.BLANK:
                print("You can't move in this space on the local board (nonblank)")
                return self
            target_g_row, target_g_col = successor.next_local_game
            successor.board[successor.next_local_game[0]][successor.next_local_game[1]] = successor.board[successor.next_local_game[0]][successor.next_local_game[1]].apply_next_move(l_row, l_col, symbol_to_play)
            successor.empty_spaces.remove((target_g_row, target_g_col, l_row, l_col))
            if not successor.board[target_g_row][target_g_col].can_still_play:
                successor.empty_spaces = {s for s in successor.empty_spaces if not (s[0] == target_g_row and s[1] == target_g_col)}
            successor.last_move = symbol_to_play
            successor.next_local_game = (l_row, l_col) if successor.board[l_row][l_col].can_still_play else None
        
        over, winner = successor.__check_if_won()
        if over:
            successor.winner = winner
            successor.can_still_play = False
        elif successor.__check_if_full():
            successor.can_still_play = False

        return successor
    
    def all_legal_moves(self):
        if self.next_local_game is None:
            return list(self.empty_spaces)
        
        g_row, g_col = self.next_local_game
        current_board = self.board[g_row][g_col]
        return [(g_row, g_col, move[0], move[1]) for move in current_board.all_legal_moves()]
  
