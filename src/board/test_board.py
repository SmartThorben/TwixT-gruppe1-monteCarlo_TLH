from copy import deepcopy

from .board import Board


class TestBoard(Board):
    """
    Entity: Testbrett
    Spielerindividuelles Brett zur Zugermittlung und Validierung.
    Erbt von Board und kann lokal synchronisiert werden.
    """

    def __init__(self, board: Board):
        """
        Initialisiert das TestBoard durch Kopie des zentralen Bretts.
        """
        super().__init__(board.size)

        self.model_board: Board = board
        self.sync()

    def sync(self) -> None:
        """
        Synchronisiert das TestBoard mit dem zentralen Brett.
        """
        self.pegs = deepcopy(self.model_board.pegs)
        self.links = deepcopy(self.model_board.links)
        self.size = self.model_board.size

    def reset(self) -> None:
        """
        Setzt das TestBoard zurück.
        """
        super().reset()