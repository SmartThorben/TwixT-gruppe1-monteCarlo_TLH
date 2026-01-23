# Architekturdokumentation

## Designkriterien Phase 1

* Es wurde ein MVC ähnlicher Entwurf für ein Spiel gewählt. Views sind UI und Spieler,
  Model ist das Spielbrett, Controller das Spiel.
* Der Controller ist Beobachter des Bretts.
* Die Logik und Regeln für die Spielzüge auf dem Brett sind im Spielbrett verortet,
  ebenso das Feststellen einer Gewinn- oder Endposition.
* Die Ablaufsteuerung des Spiels liegt im Spiel, dass mit UI, Spielern und Brett kommuniziert.
* Wichtig war einen Ablauf zu finden, bei dem die Schnittstellen und Abläufe sowohl für maschinelle als auch
  menschlichen Spieler in Einklang sind. Anders als bei einem Automatismus muss der Mensch die Elemente eines Zugs
  (Verbindungen lösen, Stein setzen, Verbindungen setzen, Zug abschließen) ggf. über eine GUI eingeben können,
  während ein automatischer Spieler den ganzen Zug bestimmt.
* Der Ablauf eines Spiels teilt sich in zwei Phasen s. a. im [Sequenzdiagramm](Twixt_sq.puml):
    * Initialisierung des Bretts mit der gewünschten Größe und Auswahl der Spielertypen für das Spiel. In Phase 1 stehen
      hier der Mensch und ein einfacher zufallsbasierter automatischer Spieler zu Auswahl. In Phase 2 und 3 kommen
      verschiedene KI basierte Spieler hinzu.
    * Das eigentliche Spiel, in dem die beiden Spieler, rot und schwarz, abwechselnd Züge setzen, bis einer gewonnen hat
      oder kein Zug mehr möglich ist.
* Ein Diagramm der wichtigsten Klassen, die sich hieraus ableiten, findet man
  hier: [Twixt_class.puml](class_diagrams/Twixt_class_phase1.puml).
  Da Phyton keine Interfaces kennt, wurden stattdessen abstrakte Klassen verwendet.

# Erweiterungen Phase 2 und Vorbereitung  Phase 3

Für Phase 2 und 3 ist es notwendig, die KIs zu trainieren bzw. mehrfach mit einer Parametriesierung laufen zu lassen,
um die geforderten Statistikdaten zu erfassen (Mittelwertbildung). Hierfür brauchen wird folgende Erweiterungen im
bisherigen Spiel:

* Der Controller und der Zufallsspieler müssen so angepasst werden, dass mehrere Spiele hintereinander ablaufen
  können, und zwar auch ohne UI.
* Es müssen Statistikdaten vom Controller (Gewinner eines Spiels, Anzahl der Züge des Gewinners, Anzahl der Spiele)
  ermittelt und geliefert werden
* Es müssen Statistikdaten vom Spieler berechnet werden (Laufzeit pro Zug, erster Stein)
* Die Statistikdaten müssen gesammelt und für Auswertungen bereitgestellt werden (File-Output?), hierzu bietet sich
  ein eigenes Modul an
* Der AI Spieler aus Phase 3 muss sowohl trainiert werden, als auch mit UI funktionieren. Außerdem muss der in Phase
  2 geforderte und später der in Phase 3 ausgewählte Algorithmus implementiert werden.
* Es sollen für jeden AI Spieler verschiedene Bewertungsfunktionen eingesetzt werden können, die genutzte Funktion und 
 ggf. deren Parameter müssen in den Statistikdaten festgehalten werden

## Klassendiagramme 
## Regeln für die Dokumentation
* Es gibt für jede Phase ein Klassendiagramm `Twixt_class_phase<i>.puml`. Dieses gibt den Rahmen für das Diagramm vor 
und enthält diagrammweite Formatierungen.
* Die Klassen für ein Package sind in einem File `<package>_package.puml`, inklusive der ausschließlich paket-internen Beziehungen
* Die Beziehungen zwischen verschiedenen Packages bzw. Klassen in verschiedenen Paketen sind in `relations.puml` 
* In den Klassen werden ausschließlich Methoden dokumentiert, die eine Schnittstelle darstellen, d.h. 
 von einer anderen benutzt werden. Darunter fallen **keine** Methoden, die durch Vererbung weitergegeben 
 werden und vom Kind intern genutzt werden. Die Methoden werden als public (+) oder package private (~) gekennzeichnet
* Attribute/properties werden nur dokumentiert, wenn sie eine Schnittstelle darstellen. hier gilt das gleiche wie für Methoden. Zusätzlich werden private Attribute dargestellt, die eine has-Beziehung zu einer anderen Klasse etablieren.
* Alle anderen innerhalb einer Klasse benötigten Methoden und Attribute werden **nicht dokumentiert**. Diese sollen im Code mit \_ beginnen.

* Erweiterungen aus Phase 2 und 3 werden *nicht*  in den oben beschrieben Files dokumentiert, sondern die Unterschiede in eine File mit dem gleichen Namen wie oben aber der Endung `_phase<i>.puml` statt `.puml`. Dort kann die Klasse angelegt werden und nur die zusätzlichen Methoden/Atribute und Beziehungen. plantuml mischt dann beides korrekt.

## Werkzeug für Diagramme: Plantuml

### Was ist das und Dokumentation

plantuml ist eine verbreitete Skriptsprache zum Erzeugen von UML-Diagrammen. Eine ausführliche Dokumentation ist
unter https://plantuml.com/de/ zu finden.

## In Pycharm verwenden

* File mit Extension `.puml` öffenen, dann bietet Pycharm das richtige Plugin an: ![img_plugin.png](img_plugin.png)
* So funktionieren allerdings bloß Sequenzdiagramme, es sei denn, man hat java (jre >=8) und GraphViz installiert.
  Da die Installation betriebssystemabhängig ist, s. https://plantuml.com/de/starting.
  Unter Linux: `sudo apt-get install graphviz`.
* Bei mir ist zusätzlich unter `Settings -> Languages & Frameworks -> Markdown  Markdown extensions` aktiviert
  und installiert. Das ist aber wahrscheinlich nicht zwingend nötig.
* Auf Macs gibt es u. U. Probleme mit den Pfaden
  s. https://stackoverflow.com/questions/54413962/cant-render-component-diagram-with-plantuml-in-intellij .
