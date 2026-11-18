from space import Space
from superttt import SuperTTT
from agents.depth_limited_agent import DepthLimitedAgent
import super_minimax

class MinimaxAgent(DepthLimitedAgent):
    def get_move(self, state:SuperTTT, symbol:Space):
        move, value, nodes = super_minimax.MINIMAX_DECISION(state, symbol, self.depth)
        self.last_move_value = value
        self.last_nodes_explored = nodes
        return move
