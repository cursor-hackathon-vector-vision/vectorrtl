# Dekodierbare Signale mit RTL-SDR v4

## 1. ADS-B – Flugzeugverfolgung (1090 MHz)
**Was:** Flugzeuge senden Position, Höhe, Geschwindigkeit, Flugnummer
**Software:** dump1090, tar1090, ADSBexchange
**Reichweite:** 200-400 km (mit guter Antenne)
```bash
# Installation
pip install pyModeS
# oder dump1090 für Windows herunterladen
```

## 2. AIS – Schiffsverfolgung (161.975 / 162.025 MHz)
**Was:** Schiffe senden Position, Name, Kurs, Geschwindigkeit
**Software:** AIS-catcher, rtl_ais, OpenCPN
**Reichweite:** 20-50 km (je nach Antenne/Standort)

## 3. NOAA Wetter-Satelliten (137.1, 137.62, 137.9125 MHz)
**Was:** Wetterbilder direkt vom Satelliten
**Software:** WXtoImg, SatDump, noaa-apt
**Hinweis:** Satelliten fliegen mehrmals täglich über – Überflugzeiten beachten

## 4. Meteor-M2 Wetter-Satellit (137.1 MHz)
**Was:** Hochauflösende Wetterbilder (LRPT)
**Software:** SatDump, MeteorGIS

## 5. rtl_433 – IoT/Funk-Sensoren (433.92 MHz, 868 MHz)
**Was:** Wetterstationen, Temperatursensoren, Türklingeln, Rauchmelder, Autoschlüssel
**Software:** rtl_433
**Dekodiert:** 200+ verschiedene Gerätetypen automatisch
```bash
# Beispiel
rtl_433 -f 433.92M
```

## 6. UKW-Radio (88–108 MHz)
**Was:** Normales FM-Radio
**Software:** SDR#, SDR++, GQRX
**Dekodierung:** RDS (Sendername, Titel)

## 7. DAB+ Digitalradio (174–230 MHz)
**Was:** Digitales Radio in CD-Qualität
**Software:** welle.io, SDR#, dab-cmdline

## 8. PMR446 Walkie-Talkie (446 MHz)
**Was:** Sprache (unverschlüsselt)
**Software:** SDR# + Analog FM
**Hinweis:** Nur Empfang, mithören ist legal (in DE)

## 9. Amateurfunk
- **2m-Band:** 144–146 MHz (FM, SSB)
- **70cm-Band:** 430–440 MHz (FM, SSB, Digital)
**Software:** SDR#, WSJT-X (für FT8/FT4)

## 10. Pager/POCSAG (verschiedene Frequenzen)
**Was:** Textnachrichten an Pager
**Software:** PDW, multimon-ng
**Hinweis:** Oft unverschlüsselt (Krankenhäuser, Feuerwehr)

## 11. Trunked Radio (TETRA, DMR)
**Was:** Behördenfunk, Betriebsfunk
**Software:** SDR#, DSD+, OP25
**Hinweis:** Oft verschlüsselt (BOS in DE ist verschlüsselt)

## 12. ISS (Internationale Raumstation)
- **APRS:** 145.825 MHz
- **Voice:** 145.80 MHz
**Software:** APRS-Decoder, SDR#

## 13. Zeit-Signale
- **DCF77:** 77.5 kHz (Atomuhr-Signal)
**Hinweis:** Unter 24 MHz, RTL-SDR V4 kann mit Direct Sampling bis ~24 MHz

---

## Empfohlene Reihenfolge zum Ausprobieren

1. **rtl_433** – Sofort Ergebnisse von Nachbar-Sensoren
2. **ADS-B** – Flugzeuge tracken ist beeindruckend
3. **UKW-Radio** – Einfacher Einstieg
4. **AIS** – Falls Gewässer in der Nähe
5. **NOAA-Satelliten** – Wetterbilder selbst empfangen

---

## Wichtig: Antennen

Die mitgelieferte Antenne ist ein Kompromiss. Für beste Ergebnisse:
- **ADS-B (1090 MHz):** Spezielle ADS-B-Antenne oder Groundplane
- **UKW/DAB:** Teleskopantenne oder Dipol
- **Satelliten:** Gerichtete Antenne (Yagi, QFH)
- **433 MHz:** Einfache Groundplane oder Dipolantenne
