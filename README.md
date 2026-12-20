# Spiele

Jedes Spiel ist eine eigene Web-App mit eigenem Link, eigenem Icon und Offline-Modus (GitHub Pages).

- Snake: https://umut32a.github.io/Games/snake/
- Wortgalaxie: https://umut32a.github.io/Games/galaxie/

Neues Spiel: Ordner `<spiel>/` mit `index.html`, `manifest.webmanifest`, `sw.js` und `icon-180/192/512.png` anlegen (Vorlage: `snake/`).

## Wortgalaxie

Drei geheime Wörter, jeder Tipp bekommt drei Platzierungen nach Bedeutungsnähe und erscheint als Stern auf einer Karte.
Wortvektoren: spaCy `de_core_news_lg` 3.8.0 (fastText, CC0), 40.000 Grundwörter, 6 Bit komprimiert (`galaxie/data/vec.bin`).
Zielwortliste: `tools/galaxie_targets.txt`, Datenerzeugung: `tools/build_galaxie_data.py`.
