from .player_color import PlayerColor
from ..board.test_board import TestBoard
from ..twixt_board.abstract_twixt_test_board import TwixtTestBoard


class TestBoardFacade:
    """ Compatibility between Player and TestBoard Syntax"""

    def __init__(self, player_color: PlayerColor, board: TestBoard, net_board: TwixtTestBoard):
        self._player_color = player_color
        self._is_red: bool = player_color.as_bool
        self._test_board: TestBoard = board
        self._net_board: TwixtTestBoard =net_board

    @property
    def size(self):
        return self._test_board.size

    def remove_my_link(self, link: tuple[tuple[int, int], tuple[int, int]]) -> bool:
        return self.remove_link(link, self._player_color)

    def remove_link(self, link: tuple[tuple[int, int], tuple[int, int]], color:PlayerColor) -> bool:
        ((x1, y1), (x2, y2)) = link

        ok_old = self._test_board.remove_link(x1, y1, x2, y2, color.as_bool)
        ok_net = self._net_board.remove_link((x1, y1), (x2, y2), color)
        if ok_old != ok_net:
            message = f"remove_link:  different outcome from net {ok_net} and board {ok_old}"
            print(message)
            raise RuntimeError(message)

        return ok_old & ok_net

    def add_my_link(self, link: tuple[tuple[int, int], tuple[int, int]]) -> bool:
        return self.add_link(link,self._player_color)

    def add_link(self, link: tuple[tuple[int, int], tuple[int, int]],color:PlayerColor) -> bool:
        ((x1, y1), (x2, y2)) = link

        ok_old = self._test_board.add_link(x1, y1, x2, y2, color.as_bool)
        ok_net = self._net_board.add_link((x1, y1), (x2, y2), color)

        if ok_old != ok_net:
            message = f" add_link: different outcome from net {ok_net} and board {ok_old}"
            print(message)
            raise RuntimeError(message)

        return ok_old & ok_net

    def set_my_peg(self, position: tuple[int, int]) -> bool:
        return self.set_peg(position, self._player_color)

    def set_peg(self, position: tuple[int, int], color: PlayerColor) -> bool:
        x, y = position
        ok_old = self._test_board.set_peg(x, y, color.as_bool)
        ok_net = self._net_board.set_peg( position, color)
        if ok_old != ok_net:
            message = f"set_peg: different outcome from net {ok_net} and board {ok_old}"
            print(message)
            raise RuntimeError(message)
        return ok_old & ok_net

    def remove_peg(self, position: tuple[int, int], color: PlayerColor) -> bool:
        x, y = position
        ok_old = self._test_board.remove_peg(x, y, color.as_bool)
        ok_net = self._net_board.remove_peg( position, color)

        if ok_old != ok_net:
            message = f"remove_peg: different outcome from net {ok_net} and board {ok_old}"
            print(message)
            raise RuntimeError(message)

        return ok_old & ok_net

    def free_list(self,color: PlayerColor) -> list[tuple[int, int]]:
        old = self._test_board.get_free_positions(color.as_bool)
        net = self._net_board.empty_holes[color]

        if set(old) != net:
            message = f" free_list different outcome from net {net} and board {old}"
            print(message)
            raise RuntimeError(message)
        return old

    def peg_list(self,color: PlayerColor) -> list[tuple[int, int]]:
        old = self._test_board.get_peg_positions(color.as_bool)
        net = self._net_board.set_pegs[color]

        if set(old)-net:
            message = f" peg_list: different outcome from net {net} and board {old}"
            print(message)
            raise RuntimeError(message)
        return old

    def sync(self):
        self._test_board.sync()
        self._net_board.sync()

    def move_possible(self):
        old = self._test_board.move_possible(self._is_red)
        net = self._net_board.move_possible(self._player_color)

        if old != net:
            message = f" move_possible: different outcome from net {net} and board {old}"
            print(message)
            raise RuntimeError(message)
        return old & net

    def check_won(self,color:PlayerColor):
        old = self._test_board.check_win(color.as_bool)
        net = self._net_board.check_won(self._player_color)

        if old != net:
            message = f"check_won: different outcome from net {net} and board {old}"
            print(message)
            raise RuntimeError(message)
        return old & net

    def link_partner_candidates(self,peg:tuple[int, int], color:PlayerColor) -> list[tuple[int, int]]:
        x,y = peg
        old = self._test_board.link_partner_candidates(x,y, color.as_bool)
        net = self._net_board.link_partner_candidates(peg,color)
        if set(old) != net:
            for p in set(old) -net :
                if self._test_board.add_link(p[0],p[1],x,y,color.as_bool):
                    message = f"{__name__} different outcome from net {net} and board {old}"
                    print(message)
                    raise RuntimeError(message)
        return old