import time
import random
from superttt import SuperTTT
from space import Space
from agents.random_agent import RandomAgent
from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent
from agents.alpha_beta_agent import AlphaBetaAgent
from agents.move_ordering_agent import MoveOrderingAgent

# Agent number -> agent class. Used by the menu below and by test_runs.py
AGENT_TYPES = {1: RandomAgent, 2: GreedyAgent, 3: MinimaxAgent, 4: AlphaBetaAgent, 5: MoveOrderingAgent}

def print_board(game):
    char_map = {Space.BLANK: ".", Space.X: "X", Space.O: "O"}

    for gr in range(3):
        for r in range(3):
            curr_arr = []
            for gc in range(3):
                for c in range(3):
                    curr_arr.append(char_map[game.board[gr][gc].board[r][c]])
                if gc < 2:
                    curr_arr.append('|')
            print(' '.join(curr_arr))
        if gr < 2:
            print("-" * 21)

"""Returns a list of random legal moves played from an empty board (alternating X and O)"""
def random_opening(num_moves):
    game = SuperTTT()
    moves = []
    symbol = Space.X
    while len(moves) < num_moves and game.can_still_play:
        g_row, g_col, l_row, l_col = random.choice(game.all_legal_moves())
        moves.append((g_row, g_col, l_row, l_col))
        game = game.apply_next_move(l_row, l_col, g_row, g_col, symbol)
        symbol = Space.O if symbol == Space.X else Space.X
    return moves

def play_game(player_1, player_2, move_log=None, opening_moves=None, verbose=False):
    game = SuperTTT()
    player_1_turn = True
    move_number = 1

    def log_move(agent_name, move, value, nodes, move_time, opening):
        if move_log is not None:
            move_log.append({
                "move_number": move_number,
                "player": symbol.name,
                "agent": agent_name,
                "move": move,
                "value": value,
                "nodes_explored": nodes,
                "time_seconds": move_time,
                "opening": opening,
            })

    for g_row, g_col, l_row, l_col in (opening_moves or []):
        symbol = Space.X if player_1_turn else Space.O
        log_move("Opening", (g_row, g_col, l_row, l_col), None, 0, 0.0, True)
        game = game.apply_next_move(l_row, l_col, g_row, g_col, symbol)
        player_1_turn = not player_1_turn
        move_number += 1

    while game.can_still_play:
        current_player = player_1 if player_1_turn else player_2
        symbol = Space.X if player_1_turn else Space.O

        start_time = time.perf_counter()
        g_row, g_col, l_row, l_col = current_player.get_move(game, symbol)
        move_time = time.perf_counter() - start_time

        log_move(type(current_player).__name__, (g_row, g_col, l_row, l_col), current_player.last_move_value,
                 current_player.last_nodes_explored, move_time, False)

        game = game.apply_next_move(l_row, l_col, g_row, g_col, symbol)
        player_1_turn = not player_1_turn
        move_number += 1

    winner = 1 if game.winner == Space.X else 2 if game.winner == Space.O else 0
    if verbose:
        print_board(game)
        print(f"Winner: p{winner}" if winner != 0 else "Winner: Tie")
    return winner

"""Asks for an agent number until a valid one is entered, then returns a new agent of that type"""
def choose_agent(prompt):
    while True:
        choice = input(prompt).strip()
        if choice.isdigit() and int(choice) in AGENT_TYPES:
            return AGENT_TYPES[int(choice)]()
        print(f"Please enter a number from 1 to {len(AGENT_TYPES)}")

if __name__ == "__main__":
    print("Agent Types, Type Number associated with Agent: 1 - Random Agent 2 - Greedy Agent 3 - Minimax Agent 4 - Alpha-Beta Agent 5 - Move Ordering Agent")
    player_1 = choose_agent("Choose Player 1 Agent: ")
    player_2 = choose_agent("Choose Player 2 Agent: ")

    play_game(player_1, player_2, verbose=True)
