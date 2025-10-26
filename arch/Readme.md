# Architekturdokumentation
Arbeitsstand zur Abstimmmung im Team
## Designkriterien
* Es wurde ein MVC ähnlicher Entwurf für ein Spiel gewählt. Views sind UI und Spieler, 
Model ist das Spielbrett, Controller das Spiel. 
* Spieler und UI sind Beobachter des Bretts. 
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
* Ein Diagramm der wichtigsten Klassen, die sich hieraus ableiten, findet man hier: [Twixt_class.puml](Twixt_class.puml). 
Da Phyton keine Interfaces kennt, wurden stattdessen abstrakte Klassen verwendet. 
* Um eine Arbeit im Team zu erlauben, müssen vor allem die Schnittstellen noch weiter detailliert werden. Zum Beispiel 
müssen wir festlegen wie wir den Zug und seine Elemente modellieren, die Spielertypen 
(=Mensch, Art des automatischen Spielers), kommunizieren, Ausdrücken welcher Spieler an der Reihe ist (Farbe?).    
  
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