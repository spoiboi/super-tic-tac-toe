# Discrete and unambiguous way for all components to differentiate between symbols
from enum import Enum

class Space(Enum):
    BLANK = 0
    X = 1
    O = 2