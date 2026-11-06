from superttt import SuperTTT
from space import Space
from agents.random_agent import RandomAgent
from agents.greedy_agent import GreedyAgent
from agents.minimax_agent import MinimaxAgent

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
      

def play_game(player_1, player_2):
    game = SuperTTT()
    player_1_turn = True
    while game.can_still_play:
            if player_1_turn:
                g_row, g_col, l_row, l_col = player_1.get_move(game, Space.X)
            else:
                g_row, g_col, l_row, l_col = player_2.get_move(game, Space.O)
    
            
            game = game.apply_next_move(l_row, l_col, g_row, g_col, Space.X if player_1_turn else Space.O)
            player_1_turn = not player_1_turn
        
    print_board(game)
    winner = 1 if game.winner == Space.X else 2 if game.winner == Space.O else 0
    print(f"Winner: p{winner}" if winner != 0 else "Winner: Tie")
    return winner



if __name__ == "__main__":
    game = SuperTTT()
    AGENT_MAP = {"1": RandomAgent, "2": GreedyAgent, "3": MinimaxAgent}
    print("Agent Types, Type Number associated with Agent: 1 - Random Agent 2 - Greedy Agent 3 - Minimax Agent")
    p1_agent_type = input("Choose Player 1 Agent: ")
    player_1 = AGENT_MAP.get(p1_agent_type)()
    p2_agent_type = input("Choose Player 2 Agent: ")
    player_2 = AGENT_MAP.get(p2_agent_type)()
    player_1_turn = True

    play_game(player_1, player_2)
