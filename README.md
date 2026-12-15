# Pflanzenlampe

Sechs Entwürfe für eine höhenverstellbare Beleuchtung für Zimmerpflanzen. Gebaut aus einfachen Stangen, Schnur oder Kette und 3D-gedruckten Verbindern.

**Orange = 3D-gedruckt.** Alles andere sind gekaufte Teile.

![Übersicht aller sechs Entwürfe](renders/Uebersicht.png)

## Die Entwürfe

| | Ort | Platz für | Grösse | Höhe verstellen | Blender-Datei |
|---|---|---|---|---|---|
| **A Mast** | Tisch | 1 Pflanze | 34 × 22 cm, 69 cm hoch | Klemme am Mast | [A_Mast.blend](blender/A_Mast.blend) |
| **B Portal** | Tisch, Fensterbank | 4 bis 5 Töpfe | 84 × 28 cm, 60 cm hoch | zwei Schiebeklemmen | [B_Portal.blend](blender/B_Portal.blend) |
| **C Stativ** | Boden | 1 grosse Pflanze | Ø 92 cm, 162 cm hoch | Rohr gleitet durch die Nabe | [C_Stativ.blend](blender/C_Stativ.blend) |
| **D Regalturm** | Boden | 6 bis 10 Töpfe | 54 × 38 cm, 130 cm hoch | jede Etage einzeln | [D_Regalturm.blend](blender/D_Regalturm.blend) |
| **E Hängend** | Decke | 1 Pflanze | Ø 35 cm, ca. 105 cm lang | Kette und Schnurklemme | [E_Haengend.blend](blender/E_Haengend.blend) |
| **F Tablar** | Wand | ca. 3 bis 4 Töpfe pro Tablar | LED-Leiste 72 cm | Schieber an zwei Stangen | [F_Tablar.blend](blender/F_Tablar.blend) |

Alle Entwürfe zusammen: [alle_entwuerfe.blend](blender/alle_entwuerfe.blend)

### A Mast
![A Mast](renders/A_Mast.png)

### B Portal
![B Portal](renders/B_Portal.png)

### C Stativ
![C Stativ](renders/C_Stativ.png)

### D Regalturm
![D Regalturm](renders/D_Regalturm.png)

### E Hängend
Kette, Schnüre, Lampe, Sensorbox und Pflanze hängen an einem einzigen Deckenhaken.

![E Hängend](renders/E_Haengend.png)

### F Tablar
Wird ohne Bohren unter ein vorhandenes Tablar geklemmt. Hängen mehrere Tablare übereinander, beleuchtet jedes das nächste darunter.

![F Tablar](renders/F_Tablar.png)

## Geplante Elektronik

Noch nicht gebaut. Die Sensorbox ist in allen Entwürfen gleich:

- Mikrocontroller mit WLAN, der eine Webseite mit dem aktuellen Status anzeigt
- Kamera
- Sensoren für Temperatur, Luftfeuchtigkeit und Licht
- Sonde im Topf für die Erdfeuchte

## Stand

Das sind **Designmodelle, noch keine druckfertigen Teile**. Offen sind:

- [ ] Entwurf auswählen
- [ ] Verbinder mit Toleranzen und Schrauben auskonstruieren, STL-Dateien exportieren
- [ ] Kamera schwenkbar machen, damit sie auf die Pflanze zeigt
- [ ] Traglast prüfen, vor allem bei E (Decke) und D (Regal)
- [ ] Lampe, Netzteil und Elektronik festlegen

## Selber rendern

Die Blender-Dateien öffnen sich mit Blender 5.3. Die Modelle entstehen aus `build.py`. Das Skript überschreibt die Dateien in `blender/`, eigene Änderungen also vorher unter anderem Namen speichern.

```bash
mkdir -p renders/roh blender
blender --background --factory-startup --python build.py -- 96 100   # Samples, Auflösung in %
python beschriften.py                                                # braucht Pillow
```

Mit `NUR=EF` vor dem `blender`-Befehl werden nur diese Entwürfe gerendert. `beschriften.py` braucht die Rohbilder aller sechs, beim ersten Mal also alle rendern.
