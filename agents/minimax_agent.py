from space import Space
from superttt import SuperTTT
from agents.agent import Agent
import random
import super_minimax

class MinimaxAgent(Agent):
    def get_move(self, state:SuperTTT, symbol:Space):
        move, _ = super_minimax.MINIMAX_DECISION(state, symbol)
        return move