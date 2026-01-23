import random

from .abstract_player import Player
from .move import Move
from .player_color import PlayerColor
from .player_type import PlayerType
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class RandomPlayer(Player):
    """ Automatic player that places pegs randomly and creates all possible links."""

    def __init__(self, color: PlayerColor, board: TwixtTestBoard) -> None:
        """ Setup of a new random player with the given color."""

        super().__init__(color, PlayerType.RANDOM,board)

        self._pegs = []

    def get_move(self):
        """ Returns the next move for the current player according to the rules for an automatic random player.

        These rules are:
        1. No links are removed
        2. The peg is placed at random
        3. All possible (new) links are set
        """

        # no links to remove, start finding a free position for the peg
        random.seed()

        peg_position_found = False
        new_peg = None
        if not self._twixt_test_board.move_possible(self._color):
            raise RuntimeError(f"No possible move, since no peg can be set for player {self._color.name}")

        while not peg_position_found:
            x = random.randrange(self._twixt_test_board.size)
            y = random.randrange(self._twixt_test_board.size)
            new_peg = (x, y)

            peg_position_found = self._twixt_test_board.set_peg(new_peg, self._color)

        # add new peg to own pegs
        self._pegs.append(new_peg)

        # add all possible links. test all, since link removal of other player may lead to new possibilities

        add_links = []
        for i in range(len(self._pegs)):
            first_peg = self._pegs[i]
            for second_peg in self._pegs[i + 1:]:
                if self._twixt_test_board.add_link(first_peg, second_peg, self._color):
                    add_links.append(Player._position_tupel_to_tupel((first_peg, second_peg)))

        return Move(self._color.as_char, new_peg, links_to_add=add_links)
