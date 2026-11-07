from space import Space
from superttt import SuperTTT
from agents.depth_limited_agent import DepthLimitedAgent
import super_alphabeta

# Alpha-beta search that explores the most promising moves first, ordered by the proposal's h(n)
# Same search as AlphaBetaAgent apart from the ordering (H9).
class MoveOrderingAgent(DepthLimitedAgent):
    def get_move(self, state:SuperTTT, symbol:Space):
        move, value, nodes = super_alphabeta.ALPHA_BETA_DECISION(state, symbol, self.depth, order_moves=True)
        self.last_move_value = value
        self.last_nodes_explored = nodes
        return move
