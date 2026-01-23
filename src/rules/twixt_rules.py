
class TwixtRules:
    """
    Zustandslose Regellogik für TwixT.
    
    Diese Klasse enthält ausschließlich zustandslose Funktionen und arbeitet nur mit
    übergebenen Daten (z.B. size, pegs, links).

    Farbkodierung color: True = rot, False = schwarz
    """

    # Konstante: erlaubte Delta-Paare für einen Springerzug
    KNIGHT_MOVE_DELTAS = {(1, 2), (2, 1)}

    @staticmethod 
    def in_bounds(size: int, x: int, y: int) -> bool:
        """
        Prüft, ob (x, y) innerhalb eines size x size Bretts liegt.
        """
        return 0 <= x < size and 0 <= y < size
        
    @staticmethod
    def is_opponent_target_row(size: int, x: int, y: int, color: bool) -> bool:
        """
        Prüft, ob ein Stein der Farbe 'color' auf (x, y) NICHT gesetzt werden darf,
        weil das Feld auf der Zielkante des Gegners liegt.

        In dieser Implementierung:
        - Rot (True) verbindet oben <-> unten und darf daher NICHT auf die linken/rechten Ränder
        - Schwarz (False) verbindet links <-> rechts und darf daher NICHT auf die oberen/unteren Ränder
        """
        if color:
            # rot verbindet oben <-> unten → schwarz-Ziel ist links/rechts
            return x == 0 or x == size - 1
        else:
            # schwarz verbindet links <-> rechts → rot-Ziel ist oben/unten
            return y == 0 or y == size - 1

    @staticmethod
    def is_knight_move(x1: int, y1: int, x2: int, y2: int) -> bool:
        """
        Prüft, ob die beiden Punkte durch einen Springerzug (Schach-Knight-Move) verbunden sind:
        Differenzen (dx, dy) müssen (1, 2) oder (2, 1) sein.
        """
        dx = abs(x1 - x2)
        dy = abs(y1 - y2)
        return (dx, dy) in TwixtRules.KNIGHT_MOVE_DELTAS

    @staticmethod
    def line_cross(x1, y1, x2, y2, x3, y3, x4, y4) -> bool:
        """
        Prüft, ob sich zwei Strecken AB und CD schneiden.

        Regeln dieser Implementierung:
        - Ein echtes Kreuzen (proper intersection) zählt als Schnitt.
        - Kollineares Überlappen zählt als Schnitt.
        - Reine Endpunkt-Berührungen zählen NICHT als Schnitt
          (z. B. wenn zwei Links denselben Peg als Endpunkt teilen).
        """

        A = (x1, y1)
        B = (x2, y2)
        C = (x3, y3)
        D = (x4, y4)

        # 1. Endpunktberührung NICHT als Kreuzung werten
        if A == C or A == D or B == C or B == D:
            return False

        def orient(a, b, c):
            # Vorzeichen der orientierten Fläche
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        def on_segment_strict(a, b, p) -> bool:
            if p == a or p == b:
                return False
            return (min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and
                    min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))

        o1 = orient(A, B, C)
        o2 = orient(A, B, D)
        o3 = orient(C, D, A)
        o4 = orient(C, D, B)

        # General Case: strikt unterschiedliche Vorzeichen
        if ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0)) and \
           ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0)):
            return True

        # Collinear overlapping check
        # We count overlaps as intersection, but exclude endpoint-only touching.
        if o1 == 0 and on_segment_strict(A, B, C): 
            return True
        if o2 == 0 and on_segment_strict(A, B, D): 
            return True
        if o3 == 0 and on_segment_strict(C, D, A): 
            return True
        if o4 == 0 and on_segment_strict(C, D, B): 
            return True

        return False

    @staticmethod
    def correct_knight_move(size: int, x1: int, y1: int, x2: int, y2: int) -> bool:
        """
        Prüft, ob eine Verbindung zwischen (x1,y1) und (x2,y2) geometrisch korrekt ist:
        - beide Endpunkte liegen innerhalb des Bretts
        - Endpunkte sind verschieden
        - es handelt sich um einen Springerzug
        """
        if not TwixtRules.in_bounds(size, x1, y1) or not TwixtRules.in_bounds(size, x2, y2):
            return False
        if (x1, y1) == (x2, y2):
            return False
        return TwixtRules.is_knight_move(x1, y1, x2, y2)

    @staticmethod
    def check_win(size: int, pegs, links, color: bool) -> bool:
        """
        Prüft, ob die angegebene Farbe gewonnen hat, d. h. ob es einen zusammenhängenden
        Pfad von der Startkante zur Zielkante gibt.

        Vorgehen:
        - starte von allen Pegs der Farbe auf der Startkante
        - DFS/BFS über Links derselben Farbe
        - wenn ein Peg auf der Zielkante erreicht wird -> Gewinn
        """
        visited = set()
        stack = []

        if color: 
            targets = {(x, y) for x in range(size) for y in (0, size - 1)}
        else: 
            targets = {(x, y) for x in (0, size - 1) for y in range(size)}

        start_edges = [
            (x, y) for x in range(size) for y in range(size)
            if pegs[x][y] == color and (x, y) in targets
        ]

        for pos in start_edges:
            if TwixtRules.is_start(size, pos, color):
                stack.append(pos)

        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            if TwixtRules.is_goal(size, current, color):
                return True
            for neighbor in TwixtRules.get_connected(current, links, color):
                if neighbor not in visited:
                    stack.append(neighbor)

        return False

    @staticmethod
    def is_start(size: int, pos, color: bool) -> bool:
        """
        Startkante:
        - rot: y == 0 (oberer Rand)
        - schwarz: x == 0 (linker Rand)
        """
        x, y = pos
        return y == 0 if color else x == 0

    @staticmethod
    def is_goal(size: int, pos, color: bool) -> bool:
        """
        Zielkante:
        - rot: y == size-1 (unterer Rand)
        - schwarz: x == size-1 (rechter Rand)
        """
        x, y = pos
        return y == size - 1 if color else x == size - 1

    @staticmethod
    def get_connected(pos, links, color: bool):
        """
        Liefert alle Positionen, die über Links der angegebenen Farbe mit 'pos' verbunden sind.
        """
        x, y = pos
        connected = []
        for x1, y1, x2, y2, c in links:
            if c != color:
                continue
            if (x1, y1) == (x, y):
                connected.append((x2, y2))
            elif (x2, y2) == (x, y):
                connected.append((x1, y1))
        return connected
