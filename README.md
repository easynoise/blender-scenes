# Blender-Szenen

Blender-Szenen von Andrej Golenko, per Python-Skript aufgebaut. Vorlagen sind eigene Bilder, die ich vor Jahren mit Midjourney generiert habe.

| [Abstrakte Landschaft](#abstrakte-landschaft) | [Art-déco-Relief](#art-déco-relief) |
|:---:|:---:|
| [![Abstrakte Landschaft](abstrakte-landschaft/abstrakte_landschaft_render.png)](abstrakte-landschaft) | [![Art-déco-Relief](art-deco-relief/art_deco_relief_render.png)](art-deco-relief) |
| **[Würfelfeld](#würfelfeld)** | **[Glasblöcke](#glasblöcke)** |
| [![Würfelfeld](wuerfelfeld/wuerfelfeld_render.png)](wuerfelfeld) | [![Glasblöcke](glasbloecke/glasbloecke_render.png)](glasbloecke) |
| **[Dünenlandschaft](#dünenlandschaft)** | **[Kristallflächen](#kristallflächen)** |
| [![Dünenlandschaft](duenenlandschaft/duenenlandschaft_render.png)](duenenlandschaft) | [![Kristallflächen](kristallflaechen/kristallflaechen_render.png)](kristallflaechen) |
| **[Bauhaus-Komposition](#bauhaus-komposition)** | **[Glutstadt](#glutstadt)** |
| [![Bauhaus-Komposition](bauhaus-komposition/bauhaus_komposition_render.png)](bauhaus-komposition) | [![Glutstadt](glutstadt/glutstadt_render.png)](glutstadt) |
| **[Pyramidenberge](#pyramidenberge)** | **[Seidenfalten](#seidenfalten)** |
| [![Pyramidenberge](pyramidenberge/pyramidenberge_render.png)](pyramidenberge) | [![Seidenfalten](seidenfalten/seidenfalten_render.png)](seidenfalten) |

## Aufbau

Jede Szene liegt in einem eigenen Ordner mit denselben fünf Dateien:

| Datei | Inhalt |
|---|---|
| `*.blend` | Fertige Szene |
| `*_bauen.py` | Skript, das die Szene komplett erzeugt |
| `*_3440x1440.png` | Hintergrundbild für 21:9-Monitore |
| `*_4K.png` | Render in 3840 × 1920 |
| `*_render.png` | Vorschau in 1536 × 768 |

Jede `.blend`-Datei enthält zwei Szenen mit denselben Objekten: eine im Format 2:1 und eine „Ultrawide“-Szene in 21:9.

## Verwendung

Erstellt mit Blender 5.3.1, gerendert mit Cycles.

- **Szene öffnen:** `.blend`-Datei in Blender 5.3 öffnen und mit `F12` rendern.
- **Neu erzeugen:** `*_bauen.py` im Text-Editor von Blender öffnen und ausführen.

## Szenen

### Abstrakte Landschaft

![Abstrakte Landschaft](abstrakte-landschaft/abstrakte_landschaft_render.png)

Schwebende Steinblöcke, rote Planeten und gotische Türme über einer dunklen Berglandschaft. Alles ist für die Kameraansicht gebaut: Berge, Türme und Wolken sind in der Tiefe gestaffelte Ebenen.

Dateien: [`abstrakte-landschaft/`](abstrakte-landschaft)

### Art-déco-Relief

![Art-déco-Relief](art-deco-relief/art_deco_relief_render.png)

Wandrelief aus mattem Schwarz, gebürstetem Gold und rotem Lack. Alle Formen sind echte Geometrie mit Fasen, Schatten entstehen aus der Beleuchtung.

Dateien: [`art-deco-relief/`](art-deco-relief)

### Würfelfeld

![Würfelfeld](wuerfelfeld/wuerfelfeld_render.png)

Dunkle Metallwürfel über glühenden Gruben, hinten rechts im Dunst. Kamera und Hauptwürfel sind aus den Fluchtlinien und Eckpunkten der Vorlage zurückgerechnet, den Boden füllt das Skript automatisch.

Dateien: [`wuerfelfeld/`](wuerfelfeld)

### Glasblöcke

![Glasblöcke](glasbloecke/glasbloecke_render.png)

Orange Glaskörper in schwarzen Rahmen, umgeben von Schieferblöcken, Rauten, Linien und Farbspritzern. Eine versetzte Kamera mit Objektivverschiebung hält die Fronten rechtwinklig und zeigt trotzdem die Seitenflächen.

Dateien: [`glasbloecke/`](glasbloecke)

### Dünenlandschaft

![Dünenlandschaft](duenenlandschaft/duenenlandschaft_render.png)

Nächtliche Dünen unter einem leuchtenden Mond, durchzogen von einer roten Welle. Die Dünen sind glatte, in der Tiefe gestaffelte Flächen mit Lichtkanten und Verläufen, die Kugeln sind echte Körper. Alles ist für die Kameraansicht gebaut.

Dateien: [`duenenlandschaft/`](duenenlandschaft)

### Kristallflächen

![Kristallflächen](kristallflaechen/kristallflaechen_render.png)

Mosaik aus 190 Kristallfacetten in Petrol, Gold und Rot. Die Facetten sind von Hand nachgezeichnet, ihre Farben an den Ecken aus der Vorlage gemessen. Die Kristallspitzen haben echte Höhe, Lichtkanten und Spiegelungen liegen als eigene Ebenen darüber.

Dateien: [`kristallflaechen/`](kristallflaechen)

### Bauhaus-Komposition

![Bauhaus-Komposition](bauhaus-komposition/bauhaus_komposition_render.png)

Kugeln, Scheiben, Stäbe und ein rotes Band schweben vor einer petrolfarbenen Wand. Licht und Schatten kommen von einer echten Lichtquelle, die Glanzlichter auf den Kugeln von einer Softbox, die nur in den Spiegelungen sichtbar ist. Alle Körper teilen sich drei Materialien; ihre Farben stehen als Custom Properties `oben` und `unten` am Objekt.

Dateien: [`bauhaus-komposition/`](bauhaus-komposition)

### Glutstadt

![Glutstadt](glutstadt/glutstadt_render.png)

Schwarze Skyline mit Glut zwischen den Türmen. Jedes Gebäude ist eine eigene Platte in echter Tiefe; die Umrisse sind von Hand nachgezeichnet, die Grautöne aus der Vorlage gemessen. Die Glut besteht aus Leuchtstreifen hinter den Oberkanten der vorderen Bauten und einem weichen Farbverlauf darüber. Der Boden spiegelt wirklich.

Dazu gibt es eine Kamerafahrt als Endlosschleife (16 Sekunden, 3440 × 1440): [`glutstadt_kamerafahrt.mp4`](glutstadt/glutstadt_kamerafahrt.mp4). Sie liegt in der `.blend` als eigene Szene und wird mit `glut_kamerafahrt.py` angelegt und gerendert.

[![Kamerafahrt durch die Glutstadt](glutstadt/glutstadt_kamerafahrt_vorschau.gif)](glutstadt/glutstadt_kamerafahrt.mp4)

Dateien: [`glutstadt/`](glutstadt)

### Pyramidenberge

![Pyramidenberge](pyramidenberge/pyramidenberge_render.png)

Facettierte Berge mit leuchtendem Liniennetz vor einem großen Mond, dazu Nebelketten, Bäume und Felsen. Alle Flächen sind von Hand nachgezeichnet und in der Tiefe gestaffelt; ihr Farbverlauf ist jeweils an die sichtbaren Pixel der Vorlage angepasst. Die Bäume entstehen per Zufall, aber immer gleich. Die Szene leuchtet selbst und braucht keine Lampe.

Dateien: [`pyramidenberge/`](pyramidenberge)

### Seidenfalten

![Seidenfalten](seidenfalten/seidenfalten_render.png)

Glänzende Stoffbahnen in Orange und Petrol. Jede der 36 Bahnen spannt sich gewölbt zwischen zwei von Hand nachgezeichneten Kurven. Die Farben liegen auf einem Netz, das der Falte folgt und an die Vorlage angepasst ist; Glanz und Schatten sind also Teil der Farbe, die Szene braucht keine Lampe.

Dateien: [`seidenfalten/`](seidenfalten)

## Lizenz

MIT (siehe [LICENSE](LICENSE)).
