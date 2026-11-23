import unittest

from space import Space
from superttt import SuperTTT
from ttt import TTT


class TestTTT(unittest.TestCase):
    def test_new_game_has_nine_legal_moves(self):
        game = TTT()

        self.assertEqual(len(game.all_legal_moves()), 9)
        self.assertIsNone(game.winner)
        self.assertTrue(game.can_still_play)

    def test_players_alternate_turns(self):
        game = TTT()

        game = game.apply_next_move(0, 0)
        game = game.apply_next_move(1, 0)

        self.assertEqual(game.board[0][0], Space.X)
        self.assertEqual(game.board[1][0], Space.O)

    def test_cannot_play_in_an_occupied_space(self):
        game = TTT().apply_next_move(0, 0)
        next_game = game.apply_next_move(0, 0)

        self.assertEqual(next_game.board, game.board)
        self.assertEqual(next_game.last_move, game.last_move)

    def test_three_in_a_row_wins_the_local_game(self):
        game = TTT()
        for row, col in [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]:
            game = game.apply_next_move(row, col)

        self.assertEqual(game.winner, Space.X)
        self.assertFalse(game.can_still_play)

    def test_cannot_make_a_move_after_a_win(self):
        game = TTT()
        for row, col in [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]:
            game = game.apply_next_move(row, col)

        next_game = game.apply_next_move(2, 2)

        self.assertEqual(next_game.board, game.board)
        self.assertEqual(next_game.winner, Space.X)


class TestSuperTTT(unittest.TestCase):
    def test_move_routes_opponent_to_matching_local_board(self):
        game = SuperTTT().apply_next_move(2, 1, 0, 0)

        self.assertEqual(game.next_local_game, (2, 1))
        for move in game.all_legal_moves():
            self.assertEqual(move[:2], (2, 1))

    def test_finished_destination_allows_a_free_move(self):
        game = SuperTTT()
        game.board[2][1].can_still_play = False
        game.empty_spaces = {
            move for move in game.empty_spaces if move[:2] != (2, 1)
        }

        game = game.apply_next_move(2, 1, 0, 0)
        legal_moves = game.all_legal_moves()

        self.assertIsNone(game.next_local_game)
        self.assertTrue(legal_moves)
        for move in legal_moves:
            self.assertNotEqual(move[:2], (2, 1))


if __name__ == "__main__":
    unittest.main()
