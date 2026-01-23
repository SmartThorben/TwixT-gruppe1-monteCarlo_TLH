from .abstract_network_model_board import NetworkModelBoard
from .combined_network_board import CombinedNetworkBoard
from ..player.move import Move
from ..player.player_color import PlayerColor
from ..twixt_board.abstract_twixt_board_observer import TwixtBoardObserver
from ..twixt_board.abstract_twixt_model_board import TwixtModelBoard
from ..twixt_board.twixt_board_data_structures import peg_sets, nets, link_sets
from ..twixt_board.twixt_board_type import TwixtBoardType


class CombinedNetworkModelBoard(TwixtModelBoard,NetworkModelBoard):

    def __init__(self, size:int):
        self._net_board: CombinedNetworkBoard = CombinedNetworkBoard(size)
        self._observers = []

    @property
    def board_type(self) -> TwixtBoardType:
        return self._net_board.board_type

    @property
    def size(self) -> int:
        return self._net_board.size

    @property
    def set_pegs(self) -> peg_sets:
        return self._net_board.set_pegs

    @property
    def links(self):
        return self._net_board.links

    def move_possible(self, color: PlayerColor) -> bool:
        return self._net_board.move_possible(color)

    def check_won(self, color: PlayerColor) -> bool:
        return self._net_board.check_won(color)

    def copy_set_pegs(self) -> peg_sets:
        return { col : s.copy() for col, s in self._net_board._set_pegs.items()}

    def copy_empty_holes(self) -> peg_sets:
        return {col: s.copy() for col, s in self._net_board._empty_holes.items()}

    def copy_networks(self) -> nets:
        return {col : {p : adj.copy() for p, adj in p_dict.items()} for col, p_dict in self._net_board.networks.items()}

    def copy_sources(self) -> peg_sets:
        return {col: s.copy() for col, s in self._net_board._sources.items()}

    def copy_targets(self) -> peg_sets:
        return {col: s.copy() for col, s in self._net_board._targets.items()}

    def copy_links(self) -> link_sets:
        return {col: s.copy() for col, s in self._net_board._links.items()}

    def do_move(self, move: Move) -> bool:
        color = PlayerColor.from_char(move.player_color_char)
        # only go on if link removal was successful
        if self._remove_links(color, move.links_to_remove):
            # only go on if set peg was successful
            if self._net_board.set_peg(move.position_of_peg, color):
                # notify only if move was successful, if added links where rolled back, return false
                if self._add_links(color, move.links_to_add):
                    self._notify_observer()
                    return True
                else:
                    return False
            else:
                # try to set back successful removed links, if this works only return False else raise error
                if self._add_links(color, move.links_to_remove):
                    return False
                else:
                    raise RuntimeError(f"Could not set peg {move.position_of_peg} and not revert already removed links")
        # rolled back link removal
        return False

    def _remove_links(self, color: PlayerColor, links_to_remove: list[tuple[int, int, int, int]]) -> bool:
        """ removes links (returns true), rolls back, if not completely successful (returns false) or
        raises a RuntimeError if rollback is unsuccessful.
        """
        undo = set()
        for links in links_to_remove:
            if self._net_board.remove_link((links[0], links[1]), (links[2], links[3]), color):
                undo.add(links)
            else:
                for link in undo:
                    if not self._net_board.add_link((link[0], link[1]), (link[2], link[3]), color):
                        raise RuntimeError(f"cannot revert (set again) partially done move (link removal) for link {link} ")
                return False
        return True

    def _add_links(self, color: PlayerColor, links_to_add: list[tuple[int, int, int, int]]) -> bool:
        """ adds links (returns true), rolls back, if not completely successful (returns false) or
        raises a RuntimeError if rollback is unsuccessful.
        """
        undo = set()
        for links in links_to_add:
            if self._net_board.add_link((links[0], links[1]), (links[2], links[3]), color):
                undo.add(links)
            else:
                for link in undo:
                    if not self._net_board.remove_link((link[0], link[1]), (link[2], link[3]), color):
                        raise RuntimeError(
                            f"cannot revert (remove again) partially done move (link adding) for link {link}")
                return False
        return True

    def register_observer(self, observer:TwixtBoardObserver) -> None:
        self._observers.append(observer)

    def _notify_observer(self) -> None:
        for observer in self._observers:
            observer.update()