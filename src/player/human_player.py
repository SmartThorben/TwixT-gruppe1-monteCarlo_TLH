from .abstract_player import Player
from .move import Move
from .player_color import PlayerColor
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard
from ..twixt_board.twixt_board_data_structures import position


class HumanPlayer(Player):
    """ Proxy player for a human player, that inputs the actions within a move via the user interface

        The class has to collect these actions while ensuring the correct order i.e. removing links before setting
        a peg and setting a peg before adding links and finishing the move.
     """

    def __init__(self, color: PlayerColor, board: TwixtTestBoard):
        """ Setup of a new player that uses the UI for input of actions with the given color. """

        from src.player.player_type import PlayerType
        super().__init__(color, PlayerType.HUMAN, board)
        self._new_peg_position: position | None = None
        self._peg_set = False

        self._reset()

    def save_remove_link(self, link: tuple[position,position]) -> bool:
        """ Add a link to the list of links that are to be removed in the next move

         This is only allowed, if no peg was added yet and the link can be removed from the test_board.
         """
        peg1,peg2 = link
        if not self._peg_set and self._twixt_test_board.remove_link(peg1, peg2, self._color):
            self._remove_links.append(Player._position_tupel_to_tupel(link))
            return True

        return False

    def save_add_link(self, link: tuple[position, position]) -> bool:
        """ Add a link to the list of links that are to be added in the next move

        This is only allowed, if a peg was already added and the link can be added to the test_board.
        """
        peg1,peg2 = link
        if self._peg_set and self._twixt_test_board.add_link(peg1, peg2, self._color):
            self._add_links.append(Player._position_tupel_to_tupel(link))
            return True

        return False

    def save_set_peg(self, pos: position) -> bool:
        """ Add a peg for the next move

         This is only allowed, if no peg was added yet and the peg can be set on the test_board.
         """

        if not self._peg_set and self._twixt_test_board.set_peg(pos, self._color):
            self._new_peg_position = pos
            self._peg_set = True
            return True

        return False

    def get_move(self) -> Move:
        """ Returns the next move for the current player assembling the collected actions from the user interface."""

        if not self._peg_set:
            raise ValueError("No peg was added yet. It is not possible to get a move")

        move = Move(self._color.as_char, self._new_peg_position, self._remove_links, self._add_links)

        self._reset()

        return move

    def _reset(self):
        self._peg_set = False
        self._add_links = []
        self._remove_links = []
        self._new_peg_position = None
