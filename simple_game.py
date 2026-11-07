import time
from superttt import SuperTTT
from space import Space
from agents.random_agent import RandomAgent
from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent
from agents.alpha_beta_agent import AlphaBetaAgent
from agents.move_ordering_agent import MoveOrderingAgent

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
      

"""One game: player_1 is X and moves first. Returns 1 if X wins, 2 if O wins, 0 for a tie.
move_log -> if given, one dict per move is appended to it with the per-move statistics: move, its value, 
nodes explored, and time taken."""
def play_game(player_1, player_2, move_log=None):
    game = SuperTTT()
    player_1_turn = True
    move_number = 1
    while game.can_still_play:
            current_player = player_1 if player_1_turn else player_2
            symbol = Space.X if player_1_turn else Space.O

            start_time = time.perf_counter()
            g_row, g_col, l_row, l_col = current_player.get_move(game, symbol)
            move_time = time.perf_counter() - start_time

            if move_log is not None:
                move_log.append({
                    "move_number": move_number,
                    "player": symbol.name,
                    "agent": type(current_player).__name__,
                    "move": (g_row, g_col, l_row, l_col),
                    "value": current_player.last_move_value,
                    "nodes_explored": current_player.last_nodes_explored,
                    "time_seconds": move_time,
                })

            game = game.apply_next_move(l_row, l_col, g_row, g_col, symbol)
            player_1_turn = not player_1_turn
            move_number += 1
        
    print_board(game)
    winner = 1 if game.winner == Space.X else 2 if game.winner == Space.O else 0
    print(f"Winner: p{winner}" if winner != 0 else "Winner: Tie")
    return winner



if __name__ == "__main__":
    game = SuperTTT()
    AGENT_MAP = {"1": RandomAgent, "2": GreedyAgent, "3": MinimaxAgent, "4": AlphaBetaAgent, "5": MoveOrderingAgent}
    print("Agent Types, Type Number associated with Agent: 1 - Random Agent 2 - Greedy Agent 3 - Minimax Agent 4 - Alpha-Beta Agent 5 - Move Ordering Agent")
    p1_agent_type = input("Choose Player 1 Agent: ")
    player_1 = AGENT_MAP.get(p1_agent_type)()
    p2_agent_type = input("Choose Player 2 Agent: ")
    player_2 = AGENT_MAP.get(p2_agent_type)()

    play_game(player_1, player_2)
