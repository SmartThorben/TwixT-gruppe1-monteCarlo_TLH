from typing import Any

from .abstract_AI_player import AIPlayer
from .abstract_player import Player
from .move import Move
from .player_color import PlayerColor
from .player_type import PlayerType
from ..evaluation.abstract_evaluation_function import EvaluationFunction
from ..evaluation.abstract_ordering import Ordering
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class AIRulePlayerCS(AIPlayer):
    """
    Implements a player that uses the min-max algorithm with alpha-beta pruning.
    The red player maximizes, black minimizes
    """

    def __init__(self, color: PlayerColor, board: TwixtTestBoard, eval_function: EvaluationFunction, ordering: Ordering,
                 no_of_future_moves: int):
        """
        set parameters for the player including the evaluation funktion parameters to be transferred to the result
        file, set own testboard for evaluation class and the recursion _depth (no_of_future_moves) for the
        minmax- algorithm
        """
        # add all parameters to params
        params: dict[str, Any] = {"no_of_future_moves": no_of_future_moves, "evaluation function": eval_function.name}
        if eval_function.eval_params:
            params["evaluation function parameters"] = eval_function.eval_params

        super().__init__(color, PlayerType.AIRULE, board, eval_function, ordering, params)

        self._depth: int = no_of_future_moves
        self._is_red: bool = (self.color == PlayerColor.RED)

    def get_move(self) -> Move | int:
        """ delivers a move consisting of a new peg and all possible additional links does not remove links"""

        best_peg = self._get_best_peg()

        new_links = self._do_move_on_testboard(best_peg, self.color)

        return Move(self._color.as_char, best_peg,
                    links_to_add=[Player._position_tupel_to_tupel(link) for link in new_links])

    def _all_new_links(self, color: PlayerColor) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """
        gets all possible links between existing pegs. Needed if playing against player, that might remove own links
        and therefore open the opportunity to place also links between previously existing pegs
        """
        new_links = []
        pegs = self._twixt_test_board.set_pegs[color]
        for first_peg in pegs:
            for second_peg in self._twixt_test_board.link_partner_candidates(first_peg, color):
                if self._twixt_test_board.add_link(first_peg, second_peg, color):
                    new_links.append((first_peg, second_peg))
        return new_links

    def _added_links(self, peg: tuple[int, int], color: PlayerColor) -> list[tuple[tuple[int, int], tuple[int, int]]]:
        """
        during minmax only new links between the candidate peg and own pegs in knight's move are possible.
        """
        new_links = []
        for old_peg in self._twixt_test_board.link_partner_candidates(peg, color):
            if self._twixt_test_board.add_link(old_peg, peg, color):
                new_links.append((old_peg, peg))
        return new_links

    def _get_best_peg(self) -> tuple[int, int]:
        """
        driver for minmax recursion. Uses minmax recursion to obtain the peg which belongs to the best scored
        board position, if all possible new links are added after the peg is placed.
        """
        next_color = self.color.other_player

        best_position_score = EvaluationFunction.MIN_SCORE if self.color == PlayerColor.RED else EvaluationFunction.MAX_SCORE

        # make sure adding and removing pegs does not interfere with the loop
        free = self._ordering.sort(self._twixt_test_board.empty_holes[self.color], self.color)
        best_peg = free[0]
        for peg in free:
            # set peg and possible links
            new_links = self._test_move_on_testboard(peg, self.color)

            alpha = EvaluationFunction.MIN_SCORE
            beta = EvaluationFunction.MAX_SCORE
            position_score = self._minmax(self._depth - 1, alpha, beta, next_color)
            # print(f"peg: {peg}: position_score: {position_score} , color {self.color}")
            if (self.color == PlayerColor.RED and position_score > best_position_score) or (
                    self.color == PlayerColor.BLACK and position_score < best_position_score):
                best_position_score = position_score
                best_peg = peg

            # prepare testboard for next move
            self._revert_move_on_testboard(new_links, peg, self.color)
        if best_peg is None:
            raise RuntimeError(f"Empty peg best {best_position_score, position_score}")
        return best_peg

    def _do_move_on_testboard(self, peg: tuple[int, int], color: PlayerColor) -> list[
        tuple[tuple[int, int], tuple[int, int]]]:
        """
        sets the peg and finds all possible links for the current player. takes all own pegs into account and returns
        the found possible links.
        """
        if not self._twixt_test_board.set_peg(peg, color):
            raise ValueError(
                f"_ get_best_peg Could not set peg {peg} for color {color}")

        # check pegs between all existing pegs
        new_links = self._all_new_links(color)
        return new_links

    def _test_move_on_testboard(self, peg: tuple[int, int], color: PlayerColor) -> list[
        tuple[tuple[int, int], tuple[int, int]]]:
        """
        sets the peg and finds all possible links to this peg for the current player and returns
        the possible links.
        """

        if not self._twixt_test_board.set_peg(peg, color):
            raise ValueError(
                f"_ get_best_peg Could not set peg {peg} for color {color}")

        # add links to the new peg
        new_links = self._added_links(peg, color)
        return new_links

    def _revert_move_on_testboard(self, new_links: list[tuple[tuple[int, int], tuple[int, int]]], peg: tuple[int, int],
                                  color):
        """
        reverts a move on the testboard that consists of the given links and peg
        """
        for link in new_links:
            peg1,peg2 = link
            self._twixt_test_board.remove_link(peg1, peg2, color)

        if not self._twixt_test_board.remove_peg(peg, color):
            raise ValueError(f"could not remove peg {peg} for color {color}")

    def _minmax(self, depth: int, alpha: float, beta: float, color: PlayerColor) -> float:
        """
        minmax recursion on depth level depth using alpha beta pruning. On level 0 the board is assessed and a score
        for the player with the given color returned.
        """

        # find color of previous or following player
        other_player = color.other_player

        # get free list and copy current state, as  the order may change after removing and adding pegs
        free_pegs = self._ordering.sort(self._twixt_test_board.empty_holes[color], color)

        if len(free_pegs) == 0:
            # board full game over without winner remis
            return 0

        # current position is leave, evaluate position
        if depth == 0:
            return self._eval_function.eval()

        # maximizing player
        if color == PlayerColor.RED:
            # check if current position is win position for previous player
            if self._twixt_test_board.check_won(other_player):
                # black player is minimizing and has won so minimal score
                return EvaluationFunction.MIN_SCORE

            best_score = EvaluationFunction.MIN_SCORE

            for peg in free_pegs:
                # set peg and links to it -> new board position
                new_links = self._test_move_on_testboard(peg, color)

                # get score for this position
                position_score = self._minmax(depth - 1, alpha, beta, other_player)

                # update best score and alpha
                best_score = max(best_score, position_score)
                alpha = max(alpha, position_score)

                # reset board for next attempt
                self._revert_move_on_testboard(new_links, peg, color)

                if beta <= alpha:
                    break

        # minimizing player i.e. black
        else:
            # check if current position is win position for previous player
            if self._twixt_test_board.check_won(other_player):
                # red player is maximizing and has won so maximal score
                return EvaluationFunction.MAX_SCORE

            best_score = EvaluationFunction.MAX_SCORE

            for peg in free_pegs:
                # set peg and links to it -> new board position
                new_links = self._test_move_on_testboard(peg, color)

                # get score for this position
                position_score = self._minmax(depth - 1, alpha, beta, other_player)

                # update best score and beta
                best_score = min(best_score, position_score)
                beta = min(beta, position_score)

                # reset board for next attempt
                self._revert_move_on_testboard(new_links, peg, color)

                if beta <= alpha:
                    break

        return best_score
