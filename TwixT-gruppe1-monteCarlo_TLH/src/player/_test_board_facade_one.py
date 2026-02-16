from .player_color import PlayerColor
from ..board.test_board import TestBoard
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard
from ..twixt_board.twixt_board_data_structures import position, peg_sets


class TestBoardFacade:
    """ Compatibility between Player and TestBoard Syntax"""
    USE_BOARD = False

    def __init__(self, player_color: PlayerColor, board: TestBoard, net_board: TwixtTestBoard):
        self._player_color = player_color
        self._is_red: bool = player_color.as_bool
        self._test_board: TestBoard = board
        self._net_board: TwixtTestBoard = net_board

    @property
    def size(self):
        return self._test_board.size

    @property
    def sources(self):
        if TestBoardFacade.USE_BOARD:
            raise NotImplementedError("This works only in network mode")
        return self._net_board.sources

    @property
    def targets(self):
        if TestBoardFacade.USE_BOARD:
            raise NotImplementedError("This works only in network mode")
        return self._net_board.targets

    @property
    def networks(self):
        if TestBoardFacade.USE_BOARD:
            raise NotImplementedError("This works only in network mode")
        return self._net_board.networks


    def remove_link(self, peg1:position,peg2:position, color:PlayerColor) -> bool:
        (x1, y1) = peg1
        (x2, y2) = peg2
        if TestBoardFacade.USE_BOARD:
            ok = self._test_board.remove_link(x1, y1, x2, y2, color.as_bool)
        else:
            ok = self._net_board.remove_link(peg1, peg2, color)

        return ok


    def add_link(self, peg1:position,peg2:position,color:PlayerColor) -> bool:
        (x1, y1) = peg1
        (x2, y2) = peg2

        if TestBoardFacade.USE_BOARD:
            ok = self._test_board.add_link(x1, y1, x2, y2, color.as_bool)
        else:
            ok = self._net_board.add_link(peg1, peg2, color)

        return ok

    def set_peg(self, pos: position, color: PlayerColor) -> bool:
        x, y = pos

        if TestBoardFacade.USE_BOARD:
            ok = self._test_board.set_peg(x, y, color.as_bool)
        else:
            ok = self._net_board.set_peg(pos, color)

        return ok

    def remove_peg(self, pos:position, color: PlayerColor) -> bool:
        x, y = pos
        if TestBoardFacade.USE_BOARD:
            ok = self._test_board.remove_peg(x, y, color.as_bool)
        else:
            ok = self._net_board.remove_peg(pos, color)

        return ok

    @property
    def empty_holes(self)->peg_sets:
        if TestBoardFacade.USE_BOARD:
            retval = dict()
            retval[PlayerColor.RED]= set(self._test_board.get_free_positions(PlayerColor.RED.as_bool))
            retval[PlayerColor.BLACK]= set(self._test_board.get_free_positions(PlayerColor.BLACK.as_bool))
        else:
            retval = self._net_board.empty_holes
        return retval

    @property
    def set_pegs(self)->peg_sets:
        if TestBoardFacade.USE_BOARD:
            retval = dict()
            retval[PlayerColor.RED] = set(self._test_board.get_peg_positions(PlayerColor.RED.as_bool))
            retval[PlayerColor.BLACK] = set(self._test_board.get_peg_positions(PlayerColor.BLACK.as_bool))
        else:
            retval = self._net_board.set_pegs

        return retval

    def sync(self):
        if TestBoardFacade.USE_BOARD:
            self._test_board.sync()
        else:
            self._net_board.sync()

    def move_possible(self,color:PlayerColor) -> bool:
        if TestBoardFacade.USE_BOARD:
            retval  = self._test_board.move_possible(color.as_bool)
        else:
            retval = self._net_board.move_possible(color)
        return retval

    def check_won(self,color:PlayerColor):
        if TestBoardFacade.USE_BOARD:
            retval = self._test_board.check_win(color.as_bool)
        else:
            retval = self._net_board.check_won(color)

        return retval

    def link_partner_candidates(self,peg:tuple[int, int], color:PlayerColor) -> set[tuple[int, int]]:
        x,y = peg

        if TestBoardFacade.USE_BOARD:
            retval = set(self._test_board.link_partner_candidates(x,y, color.as_bool))
        else:
            retval = self._net_board.link_partner_candidates(peg,color)
        return retval