from typing import Iterable, Any, Tuple, List

from src.board.board import Board
from src.board.test_board import TestBoard
from src.player.abstract_player import Player
from src.player.human_player import HumanPlayer
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType
from src.player.random_player import RandomPlayer

PlayerEntry = Tuple[PlayerColor, PlayerType]


class PlayerFactory:
    """Factory to create PlayerFacade instances by requested type and color."""

    @staticmethod
    def _make_entry(color: PlayerColor, ptype: PlayerType, board: Board) -> PlayerEntry:
        if ptype == PlayerType.HUMAN:
            player = HumanPlayer(color, TestBoard(board))
        elif ptype == PlayerType.RANDOM:
            player = RandomPlayer(color, TestBoard(board))
        return (player, (color, ptype))

    @staticmethod
    def _parse_item(item: Any, board: Board) -> PlayerEntry:
        color = None
        ptype = None

        if isinstance(item, tuple) and len(item) == 2:
            first, second = item
            color = PlayerColor.to_player_color(first)
            ptype = PlayerType.to_player_type(second)

        return PlayerFactory._make_entry(color, ptype, board)

    @staticmethod
    def create_players(configs: Iterable[Any], board: Board) -> List[PlayerEntry]:
        """
        Accepts an iterable of up to N player config entries and returns exactly two players.
        Supported input entry forms (per-item):
          - (color: PlayerColor, type: PlayerType | str)
          - (type: PlayerType | str)  -- interpreted as type, name defaulted
        Returns a list with two entries: [(facade, color, type), (facade, color, type)]
        """
        cfgs = list(configs) if configs else []
        entries: dict[Player, PlayerEntry] = {}

        # build up to two entries from provided configs
        for i, cfg in enumerate(cfgs[:2]):
            entry = PlayerFactory._parse_item(cfg, board)
            entries[entry[0]] = entry[1]

        # fill missing players to reach two
        i = len(entries)
        while i < 2:
            # use defaults: Red -> human, Black -> random
            entries.append(PlayerFactory._make_entry(PlayerColor.RED if i == 0 else PlayerColor.BLACK, board))
            i += 1

        return entries
