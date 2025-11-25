from abc import ABC
from src.board.model_board import ModelBoard
from src.player.player_factory import PlayerFactory
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.ui.UI import UI


class SetupController(ABC):
    """
    Handles setup and initialization of the game.
    Manages observer relationships between ModelBoard, UI, and Players.
    """

    def __init__(self):
        self._board: ModelBoard = None
        self._ui: UI = None
        self.red_player = None
        self.black_player = None
        self._player_entries: dict = {}
        self._player_factory = PlayerFactory()

    # --------------------------------------------------------
    # BOARD SETUP
    # --------------------------------------------------------

    def setup_board(self, size: int = 24) -> None:
        """Create the ModelBoard"""
        self._board = ModelBoard(size)

    # --------------------------------------------------------
    # PLAYER SETUP
    # --------------------------------------------------------

    def create_players(self, player_configs, board: ModelBoard) -> None:
        """Create players based on configuration"""
        self._player_entries = self._player_factory.create_players(player_configs, board)

        for player, (player_color, player_type) in self._player_entries.items():
            if player_color == PlayerColor.RED:
                self.red_player = player
            elif player_color == PlayerColor.BLACK:
                self.black_player = player

            

    # --------------------------------------------------------
    # UI SETUP
    # --------------------------------------------------------

    def setup_ui(self, ui: UI) -> None:
        """Create and setup UI"""
        self._ui = ui

    # --------------------------------------------------------
    # OBSERVATION SETUP
    # --------------------------------------------------------

    def setup_observers(self) -> None:
        """Register PlayController as observer of ModelBoard"""
        self._board.register_observer(self)