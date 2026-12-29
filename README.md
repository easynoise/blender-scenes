# Blender-Szenen

Blender-Szenen von Andrej Golenko, per Python-Skript aufgebaut.

## Abstrakte Landschaft

![Abstrakte Landschaft](abstrakte_landschaft_render.png)

3D-Nachbau eines eigenen Bildes, das ich vor Jahren mit KI über Discord generiert habe: schwebende Steinblöcke, rote Planeten und gotische Türme über einer dunklen Berglandschaft.

| Datei | Inhalt |
|---|---|
| `abstrakte_landschaft.blend` | Fertige Szene |
| `szene_bauen.py` | Skript, das die Szene komplett erzeugt |
| `abstrakte_landschaft_3440x1440.png` | Hintergrundbild für 21:9-Monitore |
| `abstrakte_landschaft_4K.png` | Render in 3840 × 1920 |
| `abstrakte_landschaft_render.png` | Vorschau in 1536 × 768 |

### Verwendung
Erstellt mit Blender 5.3.1, gerendert mit Cycles.

- **Szene öffnen:** `abstrakte_landschaft.blend` in Blender 5.3 öffnen und mit `F12` rendern.
- **Neu erzeugen:** `szene_bauen.py` im Text-Editor von Blender öffnen und ausführen.

Die Datei enthält zwei Szenen mit denselben Objekten: „Abstrakte Landschaft“ (2:1) und „Ultrawide 3440x1440“ (21:9). Alles ist für die Kameraansicht gebaut. Berge, Türme und Wolken sind in der Tiefe gestaffelte Ebenen.

## Art-déco-Relief

![Art-déco-Relief](art-deco-relief/art_deco_relief_render.png)

3D-Nachbau eines weiteren eigenen KI-Bildes: ein Wandrelief aus mattem Schwarz, gebürstetem Gold und rotem Lack. Alle Formen sind echte Geometrie mit Fasen, Schatten entstehen aus der Beleuchtung.

| Datei | Inhalt |
|---|---|
| `art-deco-relief/art_deco_relief.blend` | Fertige Szene |
| `art-deco-relief/relief_bauen.py` | Skript, das die Szene komplett erzeugt |
| `art-deco-relief/art_deco_relief_3440x1440.png` | Hintergrundbild für 21:9-Monitore |
| `art-deco-relief/art_deco_relief_4K.png` | Render in 3840 × 1920 |
| `art-deco-relief/art_deco_relief_render.png` | Vorschau in 1536 × 768 |

Die Datei enthält die Szenen „Art-Deco-Relief“ (2:1) und „Relief Ultrawide 3440x1440“ (21:9).

## Würfelfeld

![Würfelfeld](wuerfelfeld/wuerfelfeld_render.png)

3D-Nachbau eines eigenen KI-Bildes: dunkle Metallwürfel über glühenden Gruben, hinten rechts im Dunst. Kamera und Hauptwürfel sind aus den Fluchtlinien und Eckpunkten der Vorlage zurückgerechnet, den Boden füllt das Skript automatisch.

| Datei | Inhalt |
|---|---|
| `wuerfelfeld/wuerfelfeld.blend` | Fertige Szene |
| `wuerfelfeld/wuerfelfeld_bauen.py` | Skript, das die Szene komplett erzeugt |
| `wuerfelfeld/wuerfelfeld_3440x1440.png` | Hintergrundbild für 21:9-Monitore |
| `wuerfelfeld/wuerfelfeld_4K.png` | Render in 3840 × 1920 |
| `wuerfelfeld/wuerfelfeld_render.png` | Vorschau in 1536 × 768 |

Die Datei enthält die Szenen „Wuerfelfeld“ (2:1) und „Wuerfelfeld Ultrawide 3440x1440“ (21:9).

## Lizenz
MIT (siehe LICENSE).
