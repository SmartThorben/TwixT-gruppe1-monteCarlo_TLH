import unittest
from src.player.player_configuration import PlayerConfiguration
from src.player.player_color import PlayerColor
from src.player.player_type import PlayerType


class TestPlayerConfiguration(unittest.TestCase):
    
    def test_from_json_with_dict(self):
        data = {
            "name": "Test Config",
            "red_player_type": "human",
            "black_player_type": "random"
        }
        config = PlayerConfiguration.from_json(data)
        self.assertEqual(config.name, "Test Config")
        self.assertEqual(config.red_player_type, PlayerType.HUMAN)
        self.assertEqual(config.black_player_type, PlayerType.RANDOM)
        self.assertEqual(config.red_player_params, {})
        self.assertEqual(config.black_player_params, {})
    
    def test_from_json_with_params(self):
        data = {
            "name": "AI Config",
            "red_player_type": "airule",
            "black_player_type": "random",
            "red_player_params": {"depth": 3, "eval_strategy": "dummy"}
        }
        config = PlayerConfiguration.from_json(data)
        self.assertEqual(config.red_player_type, PlayerType.AIRULE)
        self.assertEqual(config.red_player_params, {"depth": 3, "eval_strategy": "dummy"})
    
    def test_get_player_type(self):
        config = PlayerConfiguration(
            name="Test",
            red_player_type=PlayerType.HUMAN,
            black_player_type=PlayerType.RANDOM
        )
        self.assertEqual(config.get_player_type(PlayerColor.RED), PlayerType.HUMAN)
        self.assertEqual(config.get_player_type(PlayerColor.BLACK), PlayerType.RANDOM)
    
    def test_get_player_params(self):
        config = PlayerConfiguration(
            name="Test",
            red_player_type=PlayerType.RANDOM,
            black_player_type=PlayerType.RANDOM,
            red_player_params={"depth": 3},
            black_player_params={"depth": 5}
        )
        self.assertEqual(config.get_player_params(PlayerColor.RED), {"depth": 3})
        self.assertEqual(config.get_player_params(PlayerColor.BLACK), {"depth": 5})

if __name__ == '__main__':
    unittest.main()
