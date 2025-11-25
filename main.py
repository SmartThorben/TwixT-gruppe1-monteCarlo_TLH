import argparse
from src.play_controller.play_controller import PlayController

def parse_arguments():
    parser = argparse.ArgumentParser(description="Run PlayController")
    parser.add_argument("-s", "--size", type=int, default=PlayController.DEFAULT_BOARD_SIZE,
                        help="board size (default: %(default)s)")
    parser.add_argument("--max-turns", type=int, default=PlayController.MAX_TURNS,
                        help="maximum turns to run (default: %(default)s)")
    parser.add_argument("--disable_ui", action="store_true", default=False,
                        help="disable UI (default: ui mode)")
    parser.add_argument("--games", type=int, default=1,
                        help="number of games to play")
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_arguments()

    for game_num in range(args.games):
        if args.games > 1:
            print(f"\n--- Game {game_num + 1}/{args.games} ---")
        
        ctrl = PlayController(enable_ui=not args.disable_ui)
        ctrl.initialize(size=args.size, player_configs=PlayController.DEFAULT_PLAYER_CONFIG)
        winner = ctrl.run(max_turns=args.max_turns)
        
