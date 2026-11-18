from space import Space
from superttt import SuperTTT
from agents.depth_limited_agent import DepthLimitedAgent
import super_alphabeta

class AlphaBetaAgent(DepthLimitedAgent):
    def get_move(self, state:SuperTTT, symbol:Space):
        move, value, nodes = super_alphabeta.ALPHA_BETA_DECISION(state, symbol, self.depth)
        self.last_move_value = value
        self.last_nodes_explored = nodes
        return move
