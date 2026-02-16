import unittest

from src.evaluation.shortest_rest_network_eval import ShortestRestNetworkEval
from src.player.player_color import PlayerColor
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


class TestShortestRestEval(unittest.TestCase):
    def setUp(self):
        self.net_board = TwixtBoardFactory.create_test(TwixtBoardFactory.create_model("network", 24))
        self.eval = ShortestRestNetworkEval(PlayerColor.RED,"shortest rest")
        self.eval.test_board = self.net_board

    def test_something(self):
        self.net_board.set_peg((0, 1), PlayerColor.BLACK)
        self.net_board.set_peg((2, 2), PlayerColor.BLACK)
        self.net_board.add_link((0, 1), (2, 2), PlayerColor.BLACK)

        self.assertEqual(-1, self.eval.eval())

if __name__ == '__main__':
    unittest.main()
