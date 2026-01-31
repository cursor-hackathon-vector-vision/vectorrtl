# AIS-Empfänger (nur Live-Daten)

Die App zeigt **keine simulierten Schiffsdaten** mehr. Schiffe kommen ausschließlich von einem echten AIS-Empfänger.

## Komplett-Einrichtung (empfohlen)

1. **Einmalig AIS-catcher installieren:**
   ```text
   install_ais.bat
   ```
   Lädt AIS-catcher von GitHub und legt es in den Ordner `ais/` ab.

2. **App starten:**
   ```text
   start_all.bat
   ```
   oder nur Backend: `start_backend.bat`

   Das Backend startet **AIS-catcher automatisch**, sobald `ais/AIS-catcher.exe` vorhanden ist, und verbindet sich mit dem TCP-Server (Port 5010). Sobald der RTL-SDR AIS-Signale empfängt, erscheinen Schiffe auf der Karte.

3. **RTL-SDR:**  
   Ein RTL-SDR-Stick wird für AIS (162 MHz) benötigt.  
   Pro Dongle kann nur ein Programm laufen. Für gleichzeitig ADS-B und AIS brauchst du zwei Sticks – oder du startest nur die App (dann nur AIS; Flugzeuge kommen von OpenSky).

## Frequenzen

- **AIS Kanal A:** 161,975 MHz  
- **AIS Kanal B:** 162,025 MHz  

AIS-catcher nutzt den RTL-SDR für diese Frequenzen.

## Kein AIS-Empfänger?

Wenn AIS-catcher nicht läuft oder nicht erreichbar ist, zeigt die App **0 Schiffe**. Es werden keine Ersatz- oder Testdaten mehr angezeigt.
