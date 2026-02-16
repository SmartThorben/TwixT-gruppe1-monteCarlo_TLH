import time

from .abstract_AI_player import AIPlayer
from ..statistics.player_measurements import PlayerMeasurements


class MeasuredPlayer(AIPlayer):
    """ Wrapper Klasse für Automaten, die die Messungen vornimmt"""

    def __init__(self, player: AIPlayer):

        if not isinstance(player, AIPlayer):
            raise TypeError("Wrapper does only accept AI players")

        super().__init__(player.color, player.player_type, player.twixt_test_board, None, player.parameters)
        self._player: AIPlayer = player

        self._measurements: PlayerMeasurements = PlayerMeasurements(total_move_time=0, first_peg_position=None,
                                                                    no_of_moves=0)
        self._start_time: int = 0

    @property
    def measurements(self) -> PlayerMeasurements:
        return self._measurements

    def _start_measurement(self) -> None:
        """takes time before get_move"""
        self._start_time = time.process_time_ns()

    def _end_measurement(self, pos: tuple[int, int]) -> None:
        """records measurements after get_move"""
        if self._start_time == 0:
            raise RuntimeError("no started measurement")

        current_time = time.process_time_ns()
        self._measurements.total_move_time += current_time - self._start_time
        self._start_time = 0

        self._measurements.no_of_moves += 1

        if self._measurements.no_of_moves == 1:
            self._measurements.first_peg_position = pos

        # Anzahl expandierter Knoten übernehmen, falls MinimaxPlayer
        if hasattr(self._player, "_node_count"):
            self._measurements.node_count = getattr(self._player, "_node_count", 0)

    def get_move(self):
        """ Returns the next move of the current player """

        self._start_measurement()
        move = self._player.get_move()
        self._end_measurement(move.position_of_peg)

        return move

    def sync_test_board(self):
        self._player.sync_test_board()
