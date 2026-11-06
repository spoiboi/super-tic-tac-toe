import random
from space import Space
import simple_minimax
from superttt import SuperTTT
from agents.agent import Agent

# Plays the best move it can in its assigned local game, no other reasoning
# Otherwise, picks random game and plays as best it can
# Makes decision using simple minimax. Maybe replace with something more performant?
class GreedyAgent(Agent): 

    def get_move(self, state:SuperTTT, symbol:Space):
        g_row, g_col = 0, 0
        if state.next_local_game is None:
            # random game if given a choice
            while(True):
                g_row = random.randint(0,2)
                g_col = random.randint(0,2)
                if state.board[g_row][g_col].can_still_play:
                    break
        else:
            g_row = state.next_local_game[0]
            g_col = state.next_local_game[1]
        move, value, nodes = simple_minimax.MINIMAX_DECISION(state.board[g_row][g_col], symbol)
        # Minimax value of the LOCAL board only (not global game)
        self.last_move_value = value
        self.last_nodes_explored = nodes
        l_row = move[0]
        l_col = move[1]
        return g_row, g_col, l_row, l_col