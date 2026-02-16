import unittest

from src.evaluation.central_distance_eval_cs import CentralDistanceEval
from src.player.player_color import PlayerColor
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


class TestCentralEvalFunction(unittest.TestCase):
    def setUp(self):
        self.board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("board",24))
        self.center_eval = CentralDistanceEval(PlayerColor.RED)
        self.center_eval.test_board = self.board
        self.is_red = True

    def test_create_eval(self):
        self.assertEqual(self.center_eval.name, 'central_distance')
        self.assertEqual(self.center_eval.test_board, self.board)
        self.assertEqual(self.center_eval._center, (self.board.size - 1) / 2)

    def test_no_use_without_board(self):
        eval = CentralDistanceEval(PlayerColor.RED)

        with self.assertRaises(ValueError):
            board = eval.test_board
        with self.assertRaises(ValueError):
            eval.eval()

    def test_eval_empty_board(self):
        val = self.center_eval.eval()
        self.assertEqual(val, 0)

    def test_eval_one_red_peg(self):
        self.board.set_peg((11, 11),PlayerColor.RED)
        val = self.center_eval.eval()
        self.assertEqual(val, -0.5)

    def test_eval_one_black_peg(self):
        self.board.set_peg((11, 11), PlayerColor.RED.other_player)
        val = self.center_eval.eval()
        self.assertEqual(val, 0.5)

    def test_eval_one_black_peg_one_red(self):
        self.board.set_peg((11, 11), PlayerColor.RED)
        self.board.set_peg((11, 12), PlayerColor.RED.other_player)
        val = self.center_eval.eval()
        self.assertEqual(val, 0)


if __name__ == '__main__':
    unittest.main()
