import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import ClassVar

from .play_measurements import PlayMeasurements
from .suite_parameters import SuiteParameters


@dataclass
class StatisticsCollector:
    """
    Collects measurements for several plays with the same parameters,
    calculates statistics data and writes it to a file.
    """
    # list of results for the individual plays
    _play_data: list[PlayMeasurements] = field(default_factory=list)
    _play_counter: int = -1

    # directory the files are saved to
    _data_dir: ClassVar[str] = "out"

    # calculated statistics data
    _stats: dict = field(default_factory=dict)

    # parameters for all plays e.g. boardsize, type of player
    _suite_parameters: SuiteParameters | None = None

    def start_measurement_suite(self, suite_params: SuiteParameters):
        """
        starts the measurement suite i.e. several plays with the same SuiteParameters (board size, player type...)
        and resets internal collection of play results
         """

        self._suite_parameters = suite_params
        self._reset_collection()

    def send_play_measurements(self, play_no: int, play_measurements: PlayMeasurements) -> None:
        """
        collect data from one play run play_no is the number of the run starting at 0.
        if the play is won,
        send measurements for winner, if not send PlayMeasurements(), i.e. default Object
        """
        if not self._suite_parameters:
            raise RuntimeError("No mesurement suite initialized")

        if self._play_counter + 1 != play_no:
            raise ValueError(
                f"Wrong play no, play missed, doubled or wrong order got {play_no}, expected {self._play_counter + 1}")

        self._play_counter = play_no
        self._play_data.append(play_measurements)

    def save_total_statistics(self, new_file: bool = True, file_name: str = "") -> bool:
        """calculates statistics for all plays so far and writes them out"""
        if self._play_counter == -1:
            return False

        self._calculate_statistics_data()
        self._write_to_output(new_file, file_name)
        self._reset_collection()

        return True

    def _reset_collection(self):
        """ reset counter and list of play data"""
        self._play_counter = -1
        self._play_data = list()

    def _calculate_statistics_data(self) -> None:
        """calculate statistics data:
        - rate of won plays per playertype (i.e. not finished without winner or not won by other player)
        - average time per move per winner
        - average number of moves per won play
        - distribution of first peg
        """
        number_of_plays: int = len(self._play_data)
        if number_of_plays == 0:
            raise ValueError("No play data collected. cannot calculate statistics")

        number_of_won_plays: dict = dict()
        time_per_move: dict = dict()
        total_moves: dict = dict()
        peg_distribution: dict = dict()
        node_count_sum: dict = dict()

        # aggregating
        play_no: int = 0
        for play in self._play_data:
            if play.winner:
                winner_name = play.winner.name
                number_of_won_plays[winner_name] = number_of_won_plays.get(winner_name, 0) + 1

                if play.winner_measurements:
                    measurements = play.winner_measurements
                    if measurements.no_of_moves == 0:
                        raise ValueError(
                            f"You cannot win a play with 0 moves: Here is something very wrong Play {play_no}, winner:{play.winner}, total time: {measurements.total_move_time}, first peg: {measurements.first_peg_position}. Check implementation.")

                    time_per_move[winner_name] = time_per_move.get(winner_name, 0) + measurements.total_move_time / measurements.no_of_moves
                    total_moves[winner_name] = total_moves.get(winner_name, 0) + measurements.no_of_moves

                    no_pegs = peg_distribution.get(winner_name, dict())
                    no_pegs[str(measurements.first_peg_position)] = no_pegs.get(str(measurements.first_peg_position), 0) + 1
                    peg_distribution[winner_name] = no_pegs

                    # Knotenzahl aufsummieren
                    node_count_sum[winner_name] = node_count_sum.get(winner_name, 0) + getattr(measurements, "node_count", 0)
            play_no += 1

        # averages etc. per winner
        self._stats = dict()
        for winner_name in number_of_won_plays:
            if number_of_won_plays[winner_name] < 1:
                raise ValueError(f"There cannot be {number_of_won_plays[winner_name]} won plays for {winner_name}, as you don't send data if a play is not won. Check implementation")

            self._stats[winner_name] = dict()
            self._stats[winner_name]["rate_of_won_plays"] = number_of_won_plays[winner_name] / number_of_plays

            self._stats[winner_name]["average_time_per_move"] = time_per_move.get(winner_name,0) / number_of_won_plays[winner_name]
            self._stats[winner_name]["average_number_of_moves"] = total_moves.get(winner_name,0) / number_of_won_plays[winner_name]
            self._stats[winner_name]["peg_distribution"] = peg_distribution.get(winner_name,dict())

            # Durchschnittliche Knotenzahl
            if winner_name in node_count_sum:
                self._stats[winner_name]["average_node_count"] = node_count_sum[winner_name] / number_of_won_plays[winner_name]
            else:
                self._stats[winner_name]["average_node_count"] = None

    def _write_to_output(self, new_file: bool, file_name: str) -> None:
        """creates the file, and writes statistics to it and the console"""

        self._write_statistics_to_console()

        #generate output file path
        out_file = self._output_file(file_name)

        if new_file:
            print(f"Saving statistics to {out_file}")
            with (open(out_file, "w") as file):
                self._write_statistics_to_file_json(file)
        else:
            print(f"Appending statistics to {out_file}")
            with (open(out_file, "r") as file):
                old_data = json.load(file)

            with (open(out_file, "w") as file):
                self._write_statistics_to_file_json(file, old_data)

    def _write_statistics_to_file_json(self, file, data=[]) -> None:
        """writes the statistics data to a file in json format"""
        header = asdict(self._suite_parameters)
        header["number of plays"] = self._play_counter + 1
        
        # Convert non-serializable types to strings
        header = self._make_serializable(header)

        new_data = header | self._stats
        data.append(new_data)
        json.dump(data, file, indent=2)
    
    def _make_serializable(self, obj):
        """Recursively convert non-JSON-serializable types to strings."""
        if isinstance(obj, dict):
            return {k: self._make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._make_serializable(item) for item in obj]
        elif isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        else:
            # Convert any other type to string
            return str(obj)

    def _write_statistics_to_console(self):
        print("parameters for all plays:")
        print(f"name of the configuration: {self._suite_parameters.name}")
        print(f"size of the board: {self._suite_parameters.board_size}")

        red_info = f"type of red player:{self._suite_parameters.player_red_type_name}"
        black_info = f"type of black player:{self._suite_parameters.player_black_type_name}"

        if self._suite_parameters.player_red_params:
            red_params = ", ".join(f"{k}:{v}" for k,v in self._suite_parameters.player_red_params.items())
            red_info += f", parameters: {red_params}"

        if self._suite_parameters.player_black_params:
            black_params = ", ".join(f"{k}:{v}" for k,v in self._suite_parameters.player_black_params.items())
            black_info += f", parameters: {black_params}"

        print(red_info)
        print(black_info)
        print(f"values from {self._play_counter+1} plays:")

        for player in self._stats.keys():
            info = ", ".join(f"{k}:{str(v)}" for k,v in self._stats[player].items())
            print(f"{player}: {info}")

    def _output_file(self, file_name: str) -> Path:
        """generates the output file path"""
        if not file_name:
            file_name = f"TwixT_statistics-{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        out_file = Path.cwd()/self._data_dir / file_name
        out_file.parent.mkdir(parents=True, exist_ok=True)
        return out_file
