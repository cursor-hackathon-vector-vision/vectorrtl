# RTL-SDR v4 – Setup, Scan & Report

Anleitung für **RTL-SDR Blog V4** (USB): Treiber, Tools installieren, Frequenz-Scan durchführen und Reports erstellen.

---

## 1. Hardware

- **RTL-SDR Blog V4** (R828D-Tuner) per USB angeschlossen
- Frequenzbereich: ca. **24 MHz – 1766 MHz** (V4-spezifisch)

---

## 2. Windows-Treiber (wichtig)

Ohne passenden USB-Treiber wird das Gerät nicht erkannt.

### Option A: Zadig (empfohlen, einmalig)

1. **Zadig** herunterladen: https://zadig.akeo.ie/
2. Zadig als Administrator starten
3. **Options → List All Devices** aktivieren
4. In der Dropdown-Liste **„Bulk-In, Interface (Interface 0)“** oder **„RTL2838“** / **„RTL-SDR“** wählen
5. Treiber: **WinUSB** auswählen (nicht „libusbK“)
6. Auf **„Replace Driver“** bzw. **„Install Driver“** klicken
7. Nach dem Installieren USB-Stecker kurz ab- und wieder anstecken

### Option B: RTL-SDR-Blog-Treiber (für manche Programme)

Wenn du **SDR#**, **SDR++** oder andere Tools nutzt:

1. **RTL-SDR Blog Windows Release** herunterladen:  
   https://github.com/rtlsdrblog/rtl-sdr-blog/releases  
   → neueste Version (z. B. **V1.3.5**), Datei **Releases.zip**
2. ZIP entpacken
3. Aus dem Ordner **x64** (bei 64-Bit-Windows) die Dateien **rtlsdr.dll**, ggf. **msvcr100.dll**, **pthreadVC2.dll** in den Installationsordner deines SDR-Programms kopieren (bzw. Anleitung der Software beachten)

**Hinweis:** Für die Python-Skripte in diesem Projekt reicht in der Regel **Zadig (Option A)**.

---

## 3. Python-Umgebung (für Scan & Report)

### Voraussetzung

- **Python 3.8+** installiert: https://www.python.org/downloads/  
  Bei der Installation **„Add Python to PATH“** aktivieren.

### Abhängigkeiten installieren

Im Projektordner (dort, wo `requirements.txt` liegt):

```bash
pip install -r requirements.txt
```

Damit werden u. a. installiert: `pyrtlsdr`, `numpy`, `pandas` (für Scan und Report).

---

## 4. Scan durchführen & Report erstellen

Ein Skript führt beides aus: Frequenz-Scan und Report-Erstellung.

```bash
python scan_and_report.py
```

**Optionen (Beispiele):**

```bash
# Nur kurzer Test-Scan (wenige MHz, wenige Sekunden)
python scan_and_report.py --quick

# Eigener Frequenzbereich (Start Ende in MHz) und Dauer in Sekunden
python scan_and_report.py --start 88 --end 108 --duration 30

# Nur Report aus vorhandener CSV-Datei neu erzeugen
python scan_and_report.py --report-only scan_20250131_120000.csv
```

**Ausgaben:**

- **CSV:** z. B. `scan_YYYYMMDD_HHMMSS.csv` – Frequenz, Pegel, Zeit
- **Report:** `report_YYYYMMDD_HHMMSS.html` – Übersicht, Peaks, kleine Zusammenfassung

Die Reports liegen im Ordner **`reports/`** (wird bei Bedarf angelegt).

---

## 5. Optional: Weitere Software

| Software   | Zweck                    | Link / Hinweis |
|-----------|---------------------------|----------------|
| **SDR#**  | Empfang, Wasserfall       | install-rtlsdr.bat nutzen (lädt V4-Treiber) |
| **SDR++** | Moderne SDR-Oberfläche   | Oft schon V4-tauglich |
| **Zadig** | USB-Treiber (WinUSB)     | zadig.akeo.ie |

---

## 6. Fehlerbehebung

- **„No devices found“ / Gerät wird nicht erkannt**  
  → Zadig mit WinUSB verwenden, USB neu anstecken, anderen USB-Port probieren.

- **„Access denied“ / „Permission error“**  
  → Zadig als Administrator ausführen und Treiber erneut installieren.

- **„DLL load failed“ bei Python**  
  → RTL-SDR Blog **Releases.zip** herunterladen und **rtlsdr.dll** (x64) in den gleichen Ordner wie das Skript legen oder in einen Ordner im PATH.

- **V4 wird nicht unterstützt**  
  → Sicherstellen, dass die neueste **RTL-SDR Blog** Release-Version (nicht die alte Osmocom-Version) verwendet wird.

---

## Kurzüberblick

1. **Zadig** → WinUSB-Treiber für RTL-SDR installieren  
2. **`pip install -r requirements.txt`**  
3. **`python scan_and_report.py`** → Scan + Report  
4. Reports in **`reports/`** öffnen (HTML im Browser)
