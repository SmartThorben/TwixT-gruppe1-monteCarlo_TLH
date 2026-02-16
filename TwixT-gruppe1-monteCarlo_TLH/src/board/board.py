from ..rules.twixt_rules import TwixtRules

class Board:
    """
    Entity: Brett
    
    Das Board verwaltet den kompletten Spielzustand:
    - Größe, belegte Felder (Pegs), gesetzte Verbindungen (Links)
    - Konfiguration wie verbotene Felder (Ecken) und Zielkanten

    Mutationen (z. B. Peg setzen, Link hinzufügen) passieren hier im Board.
    Reine Regeln/Geometrie liegen in `TwixtRules` (zustandslos).

    Wird von ModelBoard und TestBoard verwendet oder erweitert.
    """

    def __init__(self, size: int = 24):
        """
        Erzeugt ein leeres size x size Board.

        Farbkodierung:
            True  = rot
            False = schwarz
            None  = leer
        """
        self.size = size

        # 2D-Peg-Array (wird von TwixtRules benötigt)
        self.pegs = [[None for _ in range(size)] for _ in range(size)]

        # Link-Liste
        self.links = []  # (x1, y1, x2, y2, color)

        # Verbotene Felder: die vier Ecken
        self.forbidden = {(0, 0), (0, size - 1), (size - 1, 0), (size - 1, size - 1)}
        self.red_targets = {(x, y) for x in range(size) for y in [0, size - 1]}
        self.black_targets = {(x, y) for x in [0, size - 1] for y in range(size)}

        # Optimierte Strukturen (aus TestBoard übernommen)
        self.peg_positions = {
            True: set(),   # Rot
            False: set()   # Schwarz
        }

        self.free_positions = {
            True: set(),
            False: set()
        }

        # Initialisierung der Sets
        self._init_sets()

    # --------------------------------------------------------
    # INITIALISIERUNG DER SETS
    # --------------------------------------------------------

    def _init_sets(self):
        """Initialisiert peg_positions und free_positions basierend auf pegs."""
        for x in range(self.size):
            for y in range(self.size):
                peg = self.pegs[x][y]

                if peg is None:
                    # Rot darf NICHT auf schwarze Ränder
                    if (x, y) not in self.black_targets:
                        self.free_positions[True].add((x, y))

                    # Schwarz darf NICHT auf rote Ränder
                    if (x, y) not in self.red_targets:
                        self.free_positions[False].add((x, y))

                else:
                    self.peg_positions[peg].add((x, y))

    # --------------------------------------------------------
    # BOUNDS
    # --------------------------------------------------------
    def in_bounds(self, x: int, y: int) -> bool:
        """
        Prüft, ob (x, y) innerhalb des Bretts liegt.
        Delegiert an die zustandslose Regelfunktion.
        """
        return TwixtRules.in_bounds(self.size, x, y)

    # --------------------------------------------------------
    # PEG SET/REMOVE
    # --------------------------------------------------------
    def can_set_peg(self, x: int, y: int, color: bool) -> bool:
        """
        Prüft, ob an (x, y) ein Peg der Farbe color gesetzt werden darf.
        Enthält Board-spezifische Prüfungen und nutzt TwixtRules für reine Regeln.
        """
        if not self.in_bounds(x, y):
            return False
        if (x, y) in self.forbidden:
            return False
        if self.pegs[x][y] is not None:
            return False
        if TwixtRules.is_opponent_target_row(self.size, x, y, color):
            return False
        return True

    def set_peg(self, row: int, col: int, color: bool) -> bool:
        """
        Setzt einen Peg (Mutation des Spielzustands).
        Gibt False zurück, wenn der Zug nicht erlaubt ist.
        """
        if not self.can_set_peg(row, col, color):
            return False
        
        self.pegs[row][col] = color

        # Peg-Set aktualisieren
        self.peg_positions[color].add((row, col))
        self.free_positions[color].discard((row, col))

        # Gegner darf hier nicht mehr setzen (außer Randregel)
        enemy = not color
        if (color and (col not in (0, self.size - 1))) or \
           ((not color) and (row not in (0, self.size - 1))):
            self.free_positions[enemy].discard((row, col))

        return True

    def remove_peg(self, row: int, col: int) -> bool:
        """
        Entfernt einen Peg an (row, col), falls vorhanden (Mutation).
        """
        if not self.in_bounds(row, col):
            return False

        color = self.pegs[row][col]
        if color is None:
            return False

        # Peg entfernen
        self.pegs[row][col] = None

        # Sets aktualisieren
        self.peg_positions[color].discard((row, col))
        self.free_positions[color].add((row, col))

        # Gegner darf hier wieder setzen (außer Randregel)
        enemy = not color
        if (color and (col not in (0, self.size - 1))) or \
           ((not color) and (row not in (0, self.size - 1))):
            self.free_positions[enemy].add((row, col))

        return True

    # --------------------------------------------------------
    # LINKS
    # --------------------------------------------------------

    def add_link(self, x1: int, y1: int, x2: int, y2: int, color: bool) -> bool:
        """
        Fügt einen Link hinzu, wenn er erlaubt ist.
        Ein Link wird in normaler und umgekehrter Richtung als identisch betrachtet.
        """
        if not self.allow_connection(x1, y1, x2, y2, color):
            return False

        link = (x1, y1, x2, y2, color)
        reverse = (x2, y2, x1, y1, color)

        if link not in self.links and reverse not in self.links:
            self.links.append(link)
            return True
        return False

    def remove_link(self, x1: int, y1: int, x2: int, y2: int, color: bool) -> bool:
        """
        Entfernt einen Link (falls vorhanden), unabhängig von Richtung.
        """
        link = (x1, y1, x2, y2, color)
        reverse = (x2, y2, x1, y1, color)

        if link in self.links:
            self.links.remove(link)
            return True
        if reverse in self.links:
            self.links.remove(reverse)
            return True
        return False
    
    def allow_connection(self, x1: int, y1: int, x2: int, y2: int, color: bool) -> bool:
        """
        Prüft, ob zwischen (x1,y1) und (x2,y2) ein Link der Farbe 'color' erlaubt ist.

        Enthält:
        1) reine Regelprüfungen (Bounds + Knight-Move) über TwixtRules
        2) Board-Konfiguration (verbotene Felder)
        3) Board-State (Pegs vorhanden, gleiche Farbe, Link existiert nicht, keine Kreuzung)
        """
        # 1) Reine Regel: korrekter Springerzug innerhalb des Bretts
        if not TwixtRules.correct_knight_move(self.size, x1, y1, x2, y2):
            return False

        # 2) Board-Konfiguration: keine Links über verbotene Felder (Ecken)
        if (x1, y1) in self.forbidden or (x2, y2) in self.forbidden:
            return False

        # 3) Board-State: beide Endpunkte müssen Pegs der passenden Farbe sein
        if self.pegs[x1][y1] != color or self.pegs[x2][y2] != color:
            return False

        # Link darf nicht doppelt existieren (auch nicht in umgekehrter Richtung)
        link = (x1, y1, x2, y2, color)
        rev  = (x2, y2, x1, y1, color)
        if link in self.links or rev in self.links:
            return False

        # Link darf keinen bestehenden Link schneiden (egal welche Farbe)
        for (lx1, ly1, lx2, ly2, _) in self.links:
            if TwixtRules.line_cross(x1, y1, x2, y2, lx1, ly1, lx2, ly2):
                return False

        return True

    # --------------------------------------------------------
    # WIN CHECK
    # --------------------------------------------------------

    def check_win(self, color: bool) -> bool:
        """
        Prüft, ob die Farbe color gewonnen hat.
        Delegiert die eigentliche Suchlogik an TwixtRules (zustandslos).
        """
        return TwixtRules.check_win(self.size, self.pegs, self.links, color)

    def is_start(self, pos, color: bool):
        """
        Wrapper für die Regelfunktion: Startkante der Farbe.
        (Optional: kann bleiben, wenn extern benutzt.)
        """
        return TwixtRules.is_start(self.size, pos, color)

    def is_goal(self, pos, color: bool):
        """
        Wrapper für die Regelfunktion: Zielkante der Farbe.
        (Optional: kann bleiben, wenn extern benutzt.)
        """
        return TwixtRules.is_goal(self.size, pos, color)

    def get_connected(self, pos, color: bool):
        """
        Wrapper für die Regelfunktion: Nachbarn über Links derselben Farbe.
        (Optional: kann bleiben, wenn extern benutzt.)
        """
        return TwixtRules.get_connected(pos, self.links, color)

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    def reset(self):
        """
        Setzt das Board auf einen leeren Zustand zurück (Mutation).
        """
        self.__init__(self.size)

    # --------------------------------------------------------
    # MOVE POSSIBLE
    # --------------------------------------------------------

    def move_possible(self, is_red: bool) -> bool:
        """
        Prüft, ob für die Farbe color mindestens ein legaler Peg-Zug möglich ist.
        Nutzt ausschließlich can_set_peg(), damit keine Logik dupliziert wird.
        """
        if is_red:
            for pos in self.red_targets:
                if pos not in self.forbidden:
                    if self.pegs[pos[0]][pos[1]] is None:
                        return True
        else:
            for pos in self.black_targets:
                if pos not in self.forbidden:
                    if self.pegs[pos[0]][pos[1]] is None:
                        return True

        for col in range(self.size):
            for row in range(self.size):
                if self.can_set_peg(row, col, is_red):
                    return True

        return False
    
    