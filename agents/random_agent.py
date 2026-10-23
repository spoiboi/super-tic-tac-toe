import random

class RandomAgent():

    def get_move(self, state):
        return random.choice(state.all_legal_moves())
