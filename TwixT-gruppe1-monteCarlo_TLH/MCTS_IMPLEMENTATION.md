# MCTS Implementation — Zusammenfassung

Kurz: Ich habe eine Monte-Carlo-Tree-Search-Implementierung (MCTS) mit der Standard-Selection-Policy
"Upper Confidence Bound (UCB1)" hinzugefügt, ins Player-Subsystem integriert und eine einfache Testdatei erstellt.

**Was wurde hinzugefügt**

- **Code:** `src/player/mcts_player.py` — komplette MCTS-Implementierung (Selection, Expansion, Simulation, Backpropagation). Sie verwendet UCB1 als Standard-Selection und zufällige Rollouts als Default-Policy.
- **Integration:** `src/player/player_factory.py` wurde erweitert, damit `MCTSPlayer` erzeugt wird, wenn `params['algorithm']=='mcts'`.
- **Export:** `src/player/__init__.py` exportiert jetzt `MCTSPlayer`.
- **Test:** `tests/player/test_mcts_player.py` — kleiner smoke-test, der Konstruktion und Rückgabe eines `Move` prüft.

**Wichtige Dateien & Orte**

- Implementierung: [src/player/mcts_player.py](src/player/mcts_player.py)
- Factory-Integration: [src/player/player_factory.py](src/player/player_factory.py)
- Player-Paket-Export: [src/player/__init__.py](src/player/__init__.py)
- Test: [tests/player/test_mcts_player.py](tests/player/test_mcts_player.py)

**Parameter / Konfiguration**

- `params['algorithm'] = 'mcts'` in `PlayerFactory` wählt MCTS beim Erstellen eines AI-Spielers.
- Im Konstruktor von `MCTSPlayer` (Parameter via `params`):
  - `iterations` (int): Anzahl MCTS-Iterationen, Standard 500
  - `exploration_constant` (float): UCB-Explorationskonstante, Standard sqrt(2)

Beispiel (in einer Player-Konfig):

```
params = {"algorithm": "mcts", "iterations": 1000, "exploration_constant": 1.414}
```

