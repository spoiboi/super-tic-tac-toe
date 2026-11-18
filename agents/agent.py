from abc import ABC, abstractmethod

class Agent(ABC):
    last_nodes_explored = 0 # number of game states generated
    last_move_value = None # value given to the chosen move (from X's POV) - None if no search

    @abstractmethod
    def get_move(self, state, symbol):
        pass
