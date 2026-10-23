import random
from agents.agent import Agent

class RandomAgent(Agent):

    def get_move(self, state, symbol):
        symbol 
        return random.choice(state.all_legal_moves())
