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

## Lizenz
MIT (siehe LICENSE).
