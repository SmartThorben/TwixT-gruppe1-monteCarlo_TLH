import json
import unittest
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.player.player_type import PlayerType
from src.statistics.play_measurements import PlayMeasurements
from src.statistics.player_measurements import PlayerMeasurements
from src.statistics.statistics_collector import StatisticsCollector
from src.statistics.suite_parameters import SuiteParameters


class TestStatisticsCollector(unittest.TestCase):
    def setUp(self) -> None:
        self._collector = StatisticsCollector()

    def test_create_instance(self):
        self.assertEqual(-1, self._collector._play_counter)
        self.assertListEqual(list(), self._collector._play_data)

    def test_create_player_measurements_with_data(self):
        player_data = PlayerMeasurements(first_peg_position=(1, 1), no_of_moves=10, total_move_time=123)

        self.assertEqual((1, 1), player_data.first_peg_position)
        self.assertEqual(10, player_data.no_of_moves)
        self.assertEqual(123, player_data.total_move_time)

    def test_create_default_play_measurements(self):
        player_data = PlayMeasurements(PlayerType.RANDOM)
        self.assertEqual(player_data.winner, PlayerType.RANDOM)

    def test_create_play_measurements_with_data(self):
        player_data = PlayerMeasurements(first_peg_position=(1, 1), no_of_moves=10, total_move_time=123)
        play_data = PlayMeasurements(PlayerType.AIRULE, player_data)

        self.assertEqual(play_data.winner, PlayerType.AIRULE)
        self.assertEqual((1, 1), play_data.winner_measurements.first_peg_position)
        self.assertEqual(10, play_data.winner_measurements.no_of_moves)
        self.assertEqual(123, play_data.winner_measurements.total_move_time)

    def test_start_suite(self):
        self._collector.start_measurement_suite(SuiteParameters("TestConfig", 3, "network","Random", "Bla", {"val": "red"}, {"val2": "black"}))
        self.assertEqual(3, self._collector._suite_parameters.board_size)
        self.assertEqual("Random", self._collector._suite_parameters.player_red_type_name)
        self.assertEqual("Bla", self._collector._suite_parameters.player_black_type_name)

        self.assertDictEqual({"val": "red"}, self._collector._suite_parameters.player_red_params)
        self.assertDictEqual({"val2": "black"}, self._collector._suite_parameters.player_black_params)


    def test_collect_datasets_wrong_order(self):
        data = PlayMeasurements(winner=PlayerType.RANDOM)
        params = SuiteParameters("TestConfig", 3, "network","RANDOM", "RANDOM")
        with self.assertRaises(RuntimeError):
            self._collector.send_play_measurements(1, data)
        self._collector.start_measurement_suite(params)
        with self.assertRaises(ValueError):
            self._collector.send_play_measurements(1, data)

    def test_collect_datasets(self):
        data = PlayMeasurements(winner=PlayerType.RANDOM, winner_measurements=PlayerMeasurements(first_peg_position=(1, 1), no_of_moves=5,total_move_time=2))
        more_data = PlayMeasurements(PlayerType.HUMAN)
        self._collector.start_measurement_suite(SuiteParameters("TestConfig", 3, "board","RANDOM", "RANDOM"))

        self._collector.send_play_measurements(0, data)
        self._collector.send_play_measurements(1, more_data)
        self.assertEqual(1, self._collector._play_counter)
        self.assertListEqual([data, more_data], self._collector._play_data)

    def test_calc_statistics(self):
        self._add_plays()

        # rate_of_won_plays, average_time_per_move, average_number_of_moves, peg_distribution
        self._collector._calculate_statistics_data()
        stats = self._collector._stats

        self.assertEqual(0.6, stats["RANDOM"]["rate_of_won_plays"])
        self.assertEqual(0.2, stats["AIRULE"]["rate_of_won_plays"])

        val = 7 / 3
        self.assertEqual(val, stats["RANDOM"]["average_time_per_move"])
        self.assertEqual(2, stats["AIRULE"]["average_time_per_move"])

        self.assertEqual(10, stats["RANDOM"]["average_number_of_moves"])
        self.assertEqual(15, stats["AIRULE"]["average_number_of_moves"])

        self.assertDictEqual({"(1, 1)": 2,"(1, 2)": 1}, stats["RANDOM"]["peg_distribution"])
        self.assertDictEqual({"(2, 2)": 1}, stats["AIRULE"]["peg_distribution"])

    def test_calculating_statistics_zero_plays(self):
        self._collector.start_measurement_suite(SuiteParameters("TestConfig", 3, "network",PlayerType.RANDOM.name, PlayerType.AIRULE.name))
        with self.assertRaises(ValueError):
            self._collector._calculate_statistics_data()

    def test_calculating_statistics_broken_play(self):
        self._add_plays()
        self._collector.send_play_measurements(5,
                                               PlayMeasurements(PlayerType.AIRULE,
                                                                PlayerMeasurements(first_peg_position=(2, 2),
                                                                no_of_moves=0, total_move_time=0)))
        with self.assertRaises(ValueError):
            self._collector._calculate_statistics_data()

    def test_file_output_to_file(self):
        filename = "test.json"
        path = self._setup_file(filename)
        data_dict = self._setup_collector_for_write(True,filename)

        data = [data_dict]
        with open(path, "r") as f:
            read_data = json.load(f)
        self.assertListEqual(data, read_data)

        data_dict = self._setup_collector_for_write(False, filename)
        data.append(data_dict)
        with open(path, "r") as f:
            read_data = json.load(f)

        self.assertListEqual(data, read_data)

    def _setup_collector_for_write(self, new_file:bool,filename:str) -> dict[str, Any]:

        no_of_plays = self._add_plays()
        self._collector.save_total_statistics(new_file,filename)

        header = asdict(self._collector._suite_parameters)
        header["number of plays"] = no_of_plays

        data_dict = header | self._collector._stats
        return data_dict

    def _setup_file(self, filename: str) -> Path:
        # böser hack
        self._collector._data_dir = "tests/statistics/tests_out"

        path = Path.cwd() / self._collector._data_dir / filename

        if path.exists():
            path.unlink()
        return path

    def _add_plays(self)-> int:
        self._collector.start_measurement_suite(SuiteParameters("TestConfig", 3,"network", PlayerType.RANDOM.name, PlayerType.AIRULE.name))
        self._collector.send_play_measurements(0,
                                               PlayMeasurements(winner=PlayerType.RANDOM,
                                                                winner_measurements= PlayerMeasurements(first_peg_position=(1, 1),
                                                                no_of_moves=5, total_move_time=10)))
        self._collector.send_play_measurements(1,
                                               PlayMeasurements(PlayerType.RANDOM, PlayerMeasurements(first_peg_position=(1, 1),
                                                                no_of_moves=15, total_move_time=45)))
        self._collector.send_play_measurements(2, PlayMeasurements(None))
        self._collector.send_play_measurements(3,
                                               PlayMeasurements(PlayerType.RANDOM, PlayerMeasurements(first_peg_position=(1, 2),
                                                                no_of_moves=10, total_move_time=20)))
        self._collector.send_play_measurements(4,
                                               PlayMeasurements(PlayerType.AIRULE, PlayerMeasurements(first_peg_position=(2, 2),
                                                                no_of_moves=15, total_move_time=30)))

        return self._collector._play_counter + 1


if __name__ == '__main__':
    unittest.main()
