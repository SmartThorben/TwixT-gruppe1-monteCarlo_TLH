import math
import unittest
from unittest import mock
from unittest.mock import Mock

from src.board import TestBoard, ModelBoard
from src.evaluation.abstract_evaluation_function import EvaluationFunction
from src.evaluation.central_distance_eval_cs import CentralDistanceEval
from src.evaluation.central_ordering import CentralOrdering
from src.network.combined_network_model_board import CombinedNetworkModelBoard
from src.network.combined_network_test_board import CombinedNetworkTestBoard
from src.player.abstract_player import Player
from src.player.ai_rule_player_cs import AIRulePlayerCS
from src.player.move import Move
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.twixt_board.twixt_board_factory import TwixtBoardFactory


class TestAIPlayer(unittest.TestCase):
    def setUp(self) -> None:
        size = 5
        self.model_board = TwixtBoardFactory.create_model("board", size)
        self.network_board = TwixtBoardFactory.create_model("network",size)
        self.board = TwixtBoardFactory.create_test(self.model_board)
        self.network_test_board = TwixtBoardFactory.create_test(self.network_board)
        self.eval = CentralDistanceEval(PlayerColor.RED)
        self.ordering = CentralOrdering(size)
        self.depth = 2
        self.player = AIRulePlayerCS(PlayerColor.RED, self.network_test_board, self.eval,self.ordering,self.depth)
        self.player_board =AIRulePlayerCS(PlayerColor.RED, self.board, self.eval,self.ordering,self.depth)

    def test_create_player(self):
        p = self.player
        self.assertEqual(PlayerColor.RED, p.color)
        self.assertEqual(PlayerType.AIRULE, p.player_type)
        self.assertEqual(p.twixt_test_board, self.network_test_board)
        self.assertEqual(self.eval, p.eval_function)
        params = {'no_of_future_moves': self.depth, 'evaluation function': self.eval.name}
        self.assertEqual(params, p.parameters)

    def test_get_move_with_mocks(self):
        best_player = Mock()
        my_peg = (1, 2)
        best_player.return_value = my_peg
        self.player._get_best_peg = best_player
        self.assertEqual(my_peg, self.player._get_best_peg())

        new_links = Mock()
        my_link = ((1, 2), (3, 3))
        new_links.return_value = [my_link]
        self.player._all_new_links = new_links

        self.assertEqual([my_link], self.player._all_new_links())
        expected_move = Move(self.player.color.as_char, position_of_peg=my_peg,
                             links_to_add=[Player._position_tupel_to_tupel(my_link)])
        move = self.player.get_move()
        print(move)

        self.assertEqual(expected_move, move)

    def test_new_links(self):
        peg1 = (1, 2)
        self.assertTrue(self.player._twixt_test_board.set_peg(peg1, self.player._color))
        peg2 = (2, 4)
        self.assertTrue(self.player._twixt_test_board.set_peg(peg2, self.player._color))

        new_links = self.player._all_new_links(self.player.color)
        new_links = {frozenset(link) for link in new_links}
        link =frozenset((peg1,peg2))
        expected_list = set()
        expected_list.add(link)
        print(expected_list)
        self.assertSetEqual(expected_list, new_links)

    def test_get_move_with_mock_best_player_only(self):
        self.player._twixt_test_board.set_peg((3, 3), self.player._color)
        best_player = Mock()
        my_peg = (1, 2)
        best_player.return_value = my_peg
        self.player._get_best_peg = best_player
        self.assertEqual(my_peg, self.player._get_best_peg())
        my_link1 = (3, 3, 1, 2)
        my_link2 = (1,2,3,3)
        move = self.player.get_move()

        self.assertEqual(my_peg,move.position_of_peg)
        self.assertEqual(self.player.color.as_char,move.player_color_char)
        self.assertIn(move.links_to_add[0],{my_link1,my_link2})

    @mock.patch('src.player.ai_rule_player_cs.AIRulePlayerCS._minmax')
    def test_get_best_peg_mock_minmax(self, minmax_mock):
        # best score from minmax for last peg in free_list
        minmax_mock.side_effect = [x for x in range(self.board.size * self.board.size)]

        black_free = self.player._twixt_test_board.empty_holes[PlayerColor.BLACK].copy()
        red_free = self.player._twixt_test_board.empty_holes[PlayerColor.RED].copy()

        black_pegs = self.player._twixt_test_board.set_pegs[PlayerColor.BLACK].copy()
        red_pegs = self.player._twixt_test_board.set_pegs[PlayerColor.RED].copy()

        last_peg = CentralOrdering(self.player.twixt_test_board.size).sort(
            self.player._twixt_test_board.empty_holes[self.player.color],self.player.color,None)[-1]
        # assert last peg is returned as best
        self.assertEqual(last_peg, self.player._get_best_peg())

        # assert cleanup pegs works
        black_free_after = self.player._twixt_test_board.empty_holes[PlayerColor.BLACK]
        red_free_after = self.player._twixt_test_board.empty_holes[PlayerColor.RED]

        black_pegs_after = self.player._twixt_test_board.set_pegs[PlayerColor.BLACK]
        red_pegs_after = self.player._twixt_test_board.set_pegs[PlayerColor.RED]

        self.assertSetEqual(set(black_free), set(black_free_after))
        self.assertSetEqual(set(red_free), set(red_free_after))

        self.assertSetEqual(set(black_pegs), set(black_pegs_after))
        self.assertSetEqual(set(red_pegs), set(red_pegs_after))

    def test_minmax_returns_zero_no_free_peg(self):
        # mock empty free list
        free = Mock()
        free.return_value = []
        self.player._twixt_test_board.free_list = free

        score = self.player._minmax(1, -math.inf, math.inf, PlayerColor.BLACK)
        self.assertEqual(0, score)

    def test_minmax_returns_extreme_score_if_won(self):
        # mock won board
        won = Mock()
        won.return_value = True
        self.player._twixt_test_board.check_won = won

        # black has won, call minmax
        score = self.player._minmax(1,EvaluationFunction.MIN_SCORE,EvaluationFunction.MAX_SCORE, PlayerColor.RED)
        self.assertEqual(EvaluationFunction.MIN_SCORE, score)

        # red has won
        score = self.player._minmax(1,EvaluationFunction.MIN_SCORE, EvaluationFunction.MAX_SCORE, PlayerColor.BLACK)
        self.assertEqual(EvaluationFunction.MAX_SCORE, score)

    def test_scores_in_leave(self):
        # set one peg, no links
        self.player._twixt_test_board.set_peg((3, 6), self.player._color)

        eval_result = self.eval.eval()
        score = self.player._minmax(0, EvaluationFunction.MIN_SCORE, EvaluationFunction.MAX_SCORE, PlayerColor.BLACK)

        self.assertEqual(eval_result, score)

    def test_get_move_pegs(self):
        # create players self, as odd number is needed for easy check
        size = 5
        model = ModelBoard(size)
        net = CombinedNetworkModelBoard(size)
        board_red = TestBoard(model)
        network_test_board_red = CombinedNetworkTestBoard(net)
        eval_red = CentralDistanceEval(PlayerColor.RED)
        board_black = TestBoard(model)
        network_test_board_black = CombinedNetworkTestBoard(net)
        eval_black = CentralDistanceEval(PlayerColor.RED)

        player_red = AIRulePlayerCS(PlayerColor.RED, network_test_board_red, eval_red, CentralOrdering(size),2)
        player_black = AIRulePlayerCS(PlayerColor.BLACK, network_test_board_black, eval_black, CentralOrdering(size),2)

        center = ((model.size - 1) / 2, (model.size - 1) / 2)
        x, y = center
        best_peg = center
        next_best_pegs = {(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)}
        move = player_red.get_move()

        self.assertEqual(center, move.position_of_peg)
        model.do_move(move.position_of_peg[0], move.position_of_peg[1], PlayerColor.RED.as_bool)
        net.do_move(move)
        player_red.sync_test_board()
        player_black.sync_test_board()

        move = player_black.get_move()
        self.assertIn(move.position_of_peg, next_best_pegs)

        model.do_move(move.position_of_peg[0], move.position_of_peg[1], PlayerColor.BLACK.as_bool)
        self.network_board.do_move(Move(PlayerColor.BLACK.as_char, move.position_of_peg, [],[]))
        player_red.sync_test_board()
        player_black.sync_test_board()

        move = player_red.get_move()
        self.assertIn(move.position_of_peg, next_best_pegs)


if __name__ == '__main__':
    unittest.main()
