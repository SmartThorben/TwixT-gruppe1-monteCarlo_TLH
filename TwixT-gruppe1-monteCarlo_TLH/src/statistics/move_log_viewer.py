"""
Utility script for loading and displaying move logs from TwixT games.
Supports both text display and graphical visualization with interactive replay.
"""
import argparse
import json
from pathlib import Path
from typing import Dict, Any, Optional

from .move_log_visualizer import MoveLogVisualizer
from .move_logger import MoveLogger


def load_move_log(file_path: str) -> Dict[str, Any]:
    """
    Load a move log from a JSON file.
    
    Args:
        file_path: Path to the move log file
        
    Returns:
        Dictionary containing move log data
    """
    return MoveLogger.load(file_path)


def display_move_log(log_data: Dict[str, Any]) -> None:
    """
    Display a move log in a readable text format.
    
    Args:
        log_data: Move log dictionary
    """
    print("=" * 80)
    print(f"Move Log: {log_data.get('game_id', 'Unknown')}")
    print(f"Timestamp: {log_data.get('timestamp', 'Unknown')}")
    print("=" * 80)
    
    # Show summary
    print("\n📊 SUMMARY:")
    print(f"  Total Moves: {len(log_data.get('moves', []))}")
    print(f"  Board Size: {log_data.get('board_size', 'Unknown')}")
    print(f"  Winner: {log_data.get('winner', 'None')}")
    print(f"  Game End: {log_data.get('game_end_reason', 'Unknown')}")
    
    # Show moves
    moves = log_data.get('moves', [])
    if moves:
        print(f"\n♟️  MOVES ({len(moves)} total):")
        print("-" * 80)
        
        for move in moves:
            turn = move.get('turn', '?')
            player = move.get('player', '?')
            position = move.get('peg_position', [None, None])
            links_added = move.get('links_added', [])
            links_removed = move.get('links_removed', [])
            
            print(f"Turn {turn:3d} | {player:5s} | Peg: {position} | "
                  f"Links +{len(links_added)} -{len(links_removed)}")
            
            if links_added:
                print(f"         | Links added: {links_added}")
            if links_removed:
                print(f"         | Links removed: {links_removed}")
    
    print("\n" + "=" * 80)


def find_move_logs(directory: str = "out") -> list:
    """
    Find all move log files in a directory.
    
    Args:
        directory: Directory to search
        
    Returns:
        List of move log file paths
    """
    out_dir = Path(directory)
    if not out_dir.exists():
        return []
    
    # Search in moves/ subdirectory - all statistics sessions and their moves
    moves_dir = out_dir / "moves"
    if moves_dir.exists():
        return sorted(moves_dir.glob("*/*_moves.json"))
    
    return []


def visualize_move_log(
    file_path: str,
    output_dir: Optional[str] = None,
    mode: str = "final",
    interactive: bool = False
) -> None:
    """
    Create visualizations of a move log or start interactive replay.
    
    Args:
        file_path: Path to the move log file
        output_dir: Directory to save visualizations (if None and not interactive, displays interactively)
        mode: Visualization mode ("final", "all", "summary", "replay")
        interactive: If True, launches interactive UI with replay controls
    """
    try:
        log_data = load_move_log(file_path)
        visualizer = MoveLogVisualizer(log_data)
        
        game_dir = Path(file_path).parent
        
        if interactive or mode == "replay":
            print(f"\n🎮 Starting interactive replay for game: {log_data['game_id']}")
            print("   Use buttons to navigate through moves")
            visualizer.create_replay_ui()
            
        elif mode == "final":
            output_path = str(game_dir / f"{log_data['game_id']}_final.png") if output_dir else None
            visualizer.plot_final_state(output_path)
            
        elif mode == "all":
            output_path = str(game_dir) if output_dir else None
            saved_files = visualizer.plot_all_states(output_path)
            print(f"Saved {len(saved_files)} frame(s)")
            
        elif mode == "summary":
            output_path = str(game_dir / f"{log_data['game_id']}_summary.png") if output_dir else None
            visualizer.plot_summary(output_path)
            
    except FileNotFoundError:
        print(f"Error: Move log file not found: {file_path}")
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in file: {file_path}")
    except Exception as e:
        print(f"Error during visualization: {e}")
        import traceback
        traceback.print_exc()


def main():
    parser = argparse.ArgumentParser(
        description="View and visualize TwixT move logs"
    )
    parser.add_argument("file", nargs="?", help="Path to move log file")
    parser.add_argument("--list", action="store_true", help="List all move logs")
    parser.add_argument("--text", action="store_true", help="Display move log as text")
    parser.add_argument("--plot", choices=["final", "all", "summary", "replay"], 
                       default="final",
                       help="Visualization mode (default: final)")
    parser.add_argument("--save", action="store_true", help="Save visualizations to disk")
    parser.add_argument("-i", "--interactive", action="store_true", 
                       help="Start interactive replay UI")
    
    args = parser.parse_args()
    
    if args.list:
        logs = find_move_logs()
        if not logs:
            print("No move logs found in 'out/moves' directory")
            return
        
        print("Found move logs:")
        for i, log_file in enumerate(logs, 1):
            print(f"  {i}. {log_file}")
        return
    
    if not args.file:
        print("Usage: python -m src.statistics.move_log_viewer <move_log_file>")
        print("  or : python -m src.statistics.move_log_viewer --list")
        print("\nOptions:")
        print("  --text              Display as text")
        print("  --plot {mode}       Create visualization (final|all|summary|replay)")
        print("  --save              Save visualizations to disk")
        print("  -i, --interactive   Start interactive replay UI")
        return
    
    # Load the move log
    try:
        log_data = load_move_log(args.file)
        
        # Display text if requested
        if args.text:
            display_move_log(log_data)
        
        # Create visualization or start interactive replay
        if args.interactive or args.plot == "replay":
            visualize_move_log(args.file, None, "replay", interactive=True)
        elif args.plot:
            output_dir = "out/moves" if args.save else None
            visualize_move_log(args.file, output_dir, args.plot, interactive=False)
        elif not args.text:
            # Default: show text if no other option specified
            display_move_log(log_data)
            
    except FileNotFoundError:
        print(f"Error: Move log file not found: {args.file}")
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in file: {args.file}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
