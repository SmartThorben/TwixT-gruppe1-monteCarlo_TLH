import random

from src.board.test_board import TestBoard
from src.player.abstract_player import Player
from src.player.move import Move
from src.player.player_color import PlayerColor


class RandomPlayer(Player):
    """ Automatic player that places pegs randomly and creates all possible links."""

    def __init__(self, color: PlayerColor, board: TestBoard) -> None:
        """ Setup of a new random player with the given color."""

        super().__init__(color, board)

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
        if not self._test_board.move_possible():
            raise RuntimeError(f"No possible move, since no peg can be set for player {self._color.name}")

        while not peg_position_found:
            x = random.randrange(self._test_board.size)
            y = random.randrange(self._test_board.size)
            new_peg = (x, y)

            peg_position_found = self._test_board.set_peg(new_peg)

        # add new peg to own pegs
        self._pegs.append(new_peg)

        # add all possible links. test all, since link removal of other player may lead to new possibilities

        add_links = []
        for i in range(len(self._pegs)):
            fist_peg = self._pegs[i]
            for second_peg in self._pegs[i + 1:]:
                link = (fist_peg, second_peg)
                if self._test_board.add_link(link):
                    add_links.append(Player._position_tupel_to_tupel(link))

        return Move(self._color.as_char, new_peg, links_to_add=add_links)
