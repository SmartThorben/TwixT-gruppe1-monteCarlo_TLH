import argparse
import sys
from pathlib import Path
# Add parent directory to path so src can be imported as a package
sys.path.insert(0, str(Path(__file__).parent.parent))
from src.play.game_runner import GameRunner

def parse_arguments():
    parser = argparse.ArgumentParser(description="Run TwixT Game")
    parser.add_argument("-c", "--config", type=str, help="path to JSON configuration file or list of configurations")
    parser.add_argument("-p", "--parallel", type=int, default=1, help="number of games to run in parallel (default: 1)")
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_arguments()
    
    game_runner = GameRunner(parallel_games=args.parallel)
    game_runner.run_from_config(args.config)
