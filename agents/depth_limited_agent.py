from agents.agent import Agent
import super_minimax

# Shared base for the agents that search to a depth limit (MinimaxAgent, AlphaBetaAgent, MoveOrderingAgent)
class DepthLimitedAgent(Agent):
    # depth -> number of moves to look ahead before evaluation function
    def __init__(self, depth=super_minimax.DEFAULT_MAX_DEPTH):
        if depth < 1:
            raise ValueError("depth must be at least 1")
        self.depth = depth
