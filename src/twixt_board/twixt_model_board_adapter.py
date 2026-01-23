from .abstract_twixt_board_observer import TwixtBoardObserver
from .abstract_twixt_model_board import TwixtModelBoard
from .twixt_board_adapter_state import TwixtBoardAdapterState
from .twixt_board_data_structures import link_sets, peg_sets
from ..board import ModelBoard
from ..player.move import Move
from ..player.player_color import PlayerColor


class TwixtModelBoardAdapter(TwixtBoardAdapterState, TwixtModelBoard):
    """
    Has a ModelBoard and adapts is to the TwixtModelBoard Interface
    """

    def __init__(self,model:ModelBoard):
        super().__init__(model)
        self._model = model

    @property
    def model_board(self) -> ModelBoard:
        return self._model

    def register_observer(self, observer: TwixtBoardObserver) -> None:
        self._model.register_observer(observer)

    def do_move(self, move: Move) -> bool:
        x,y = move.position_of_peg
        is_red = PlayerColor.from_char(move.player_color_char).as_bool
        return self._model.do_move(x,y,is_red,move.links_to_remove,move.links_to_add)

    def copy_set_pegs(self) -> peg_sets:
        return {PlayerColor.from_bool(c): pegs.copy()  for c, pegs in self._model.peg_positions.items() }

    def copy_empty_holes(self) -> peg_sets:
        return {PlayerColor.from_bool(c): pegs.copy() for c, pegs in self._model.free_positions.items()}

    def copy_links(self) -> link_sets:
        return self.links
