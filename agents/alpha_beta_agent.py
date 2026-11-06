from space import Space
from superttt import SuperTTT
from agents.agent import Agent
import super_alphabeta

class AlphaBetaAgent(Agent):
    # depth -> number of moves to look ahead before evaluation function
    def __init__(self, depth=super_alphabeta.DEFAULT_MAX_DEPTH):
        if depth < 1:
            raise ValueError("depth must be at least 1")
        self.depth = depth

    def get_move(self, state:SuperTTT, symbol:Space):
        move, value, nodes = super_alphabeta.ALPHA_BETA_DECISION(state, symbol, self.depth)
        self.last_move_value = value
        self.last_nodes_explored = nodes
        return move
