from abc import ABC, abstractmethod

class Agent(ABC):
    last_nodes_explored = 0
    last_move_value = None

    @abstractmethod
    def get_move(self, state, symbol):
        pass
