#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RTL-SDR v4 – Frequenz-Scan und Report-Erstellung.
Führt einen Scan über einen konfigurierbaren Frequenzbereich durch,
speichert die Daten als CSV und erstellt einen HTML-Report.
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

# DLL-Pfad hinzufügen (für Windows, damit rtlsdr.dll gefunden wird)
_script_dir = Path(__file__).resolve().parent
if sys.platform == "win32" and hasattr(os, "add_dll_directory"):
    os.add_dll_directory(str(_script_dir))
os.environ["PATH"] = str(_script_dir) + os.pathsep + os.environ.get("PATH", "")

try:
    from rtlsdr import RtlSdr
    from rtlsdr import librtlsdr
except ImportError as e:
    print(f"Fehler: pyrtlsdr nicht geladen. ({e})")
    print("Bitte ausführen: pip install -r requirements.txt")
    print("Falls rtlsdr.dll fehlt: RTL-SDR Blog Release herunterladen und DLLs hierher kopieren.")
    sys.exit(1)

import numpy as np
import pandas as pd


# RTL-SDR v4 (R828D): ca. 24 MHz – 1766 MHz
DEFAULT_START_MHZ = 88
DEFAULT_END_MHZ = 108
SAMPLE_RATE = 2.4e6   # Hz
BANDWIDTH_STEP_MHZ = 2.0
NUM_SAMPLES = 256 * 1024  # pro Frequenzschritt
GAIN = "auto"         # oder z.B. 50
FREQ_CORRECTION_PPM = 0   # bei Bedarf anpassen (z.B. 60)


def get_device_count():
    """Anzahl angeschlossener RTL-SDR Geräte."""
    return librtlsdr.rtlsdr_get_device_count()


def scan_frequency_range(start_mhz: float, end_mhz: float, duration_sec: float = None,
                         quick: bool = False) -> pd.DataFrame:
    """
    Scannt den Frequenzbereich in Schritten und liefert eine Tabelle
    mit Frequenz (MHz) und Pegel (dB, relativ).
    """
    if quick:
        start_mhz = max(88, start_mhz)
        end_mhz = min(92, end_mhz)
        step_mhz = 1.0
        samples_per_step = 64 * 1024
    else:
        step_mhz = BANDWIDTH_STEP_MHZ
        samples_per_step = NUM_SAMPLES

    freqs_mhz = []
    levels_dB = []
    timestamps = []

    sdr = RtlSdr()
    try:
        sdr.sample_rate = SAMPLE_RATE
        sdr.gain = GAIN
        # Frequenzkorrektur setzen (kann bei manchen Geräten fehlschlagen)
        try:
            if FREQ_CORRECTION_PPM != 0:
                sdr.freq_correction = FREQ_CORRECTION_PPM
        except Exception:
            pass  # V4 akzeptiert manchmal keine Korrektur

        f_center = start_mhz + step_mhz / 2
        while f_center <= end_mhz:
            sdr.center_freq = f_center * 1e6
            try:
                data = sdr.read_samples(samples_per_step)
            except Exception as e:
                print(f"  Warnung bei {f_center:.2f} MHz: {e}")
                f_center += step_mhz
                continue

            # Leistung: Mittelwert von |x|^2, dann in dB (10*log10)
            power = np.mean(np.abs(data) ** 2)
            if power <= 0:
                power = 1e-20
            level_dB = 10.0 * np.log10(power)

            freqs_mhz.append(f_center)
            levels_dB.append(level_dB)
            timestamps.append(datetime.now().isoformat())

            print(f"  {f_center:.2f} MHz  ->  {level_dB:.1f} dB (rel.)")
            f_center += step_mhz

    finally:
        sdr.close()

    return pd.DataFrame({
        "freq_mhz": freqs_mhz,
        "level_dB": levels_dB,
        "timestamp": timestamps,
    })


def find_peaks(df: pd.DataFrame, top_n: int = 20, min_dB_above_median: float = 3.0) -> pd.DataFrame:
    """Findet die stärksten Signale (Peaks) im Scan."""
    if df.empty or len(df) < 2:
        return df.head(0)
    median_dB = df["level_dB"].median()
    threshold = median_dB + min_dB_above_median
    above = df[df["level_dB"] >= threshold].copy()
    above = above.sort_values("level_dB", ascending=False).head(top_n)
    return above.reset_index(drop=True)


def save_csv(df: pd.DataFrame, out_dir: Path) -> Path:
    """Speichert die Scan-Daten als CSV; gibt den Dateipfad zurück."""
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = out_dir / f"scan_{stamp}.csv"
    df.to_csv(path, index=False)
    return path


def generate_html_report(df: pd.DataFrame, peaks: pd.DataFrame, csv_path: Path,
                         out_dir: Path, quick: bool) -> Path:
    """Erstellt einen HTML-Report mit Zusammenfassung und Peak-Tabelle."""
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = out_dir / f"report_{stamp}.html"

    freq_min = df["freq_mhz"].min() if not df.empty else 0
    freq_max = df["freq_mhz"].max() if not df.empty else 0
    level_min = df["level_dB"].min() if not df.empty else 0
    level_max = df["level_dB"].max() if not df.empty else 0

    peaks_rows = ""
    for _, row in peaks.iterrows():
        peaks_rows += f"""
        <tr>
          <td>{row['freq_mhz']:.2f}</td>
          <td>{row['level_dB']:.1f}</td>
        </tr>"""

    if not peaks_rows:
        peaks_rows = "<tr><td colspan=\"2\">Keine Peaks oberhalb des Schwellwerts.</td></tr>"

    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <title>RTL-SDR Scan Report – {stamp}</title>
  <style>
    body {{ font-family: Segoe UI, sans-serif; margin: 2rem; background: #1a1a1a; color: #e0e0e0; }}
    h1 {{ color: #7dd3fc; }}
    h2 {{ color: #a5b4fc; margin-top: 1.5rem; }}
    table {{ border-collapse: collapse; margin: 1rem 0; }}
    th, td {{ border: 1px solid #444; padding: 0.5rem 0.75rem; text-align: right; }}
    th {{ background: #333; color: #7dd3fc; }}
    tr:nth-child(even) {{ background: #252525; }}
    .meta {{ color: #94a3b8; font-size: 0.95rem; }}
    .summary {{ background: #252525; padding: 1rem; border-radius: 8px; max-width: 40rem; }}
  </style>
</head>
<body>
  <h1>RTL-SDR v4 – Scan Report</h1>
  <p class="meta">Erstellt: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')} | Modus: {'Schnell-Scan' if quick else 'Voll-Scan'}</p>

  <div class="summary">
    <h2>Zusammenfassung</h2>
    <ul>
      <li>Frequenzbereich: <strong>{freq_min:.2f} – {freq_max:.2f} MHz</strong></li>
      <li>Anzahl Messpunkte: <strong>{len(df)}</strong></li>
      <li>Pegel (rel.): <strong>{level_min:.1f} dB</strong> … <strong>{level_max:.1f} dB</strong></li>
      <li>CSV-Datei: <code>{csv_path.name}</code></li>
    </ul>
  </div>

  <h2>Stärkste Signale (Peaks)</h2>
  <table>
    <thead><tr><th>Frequenz (MHz)</th><th>Pegel (dB, rel.)</th></tr></thead>
    <tbody>{peaks_rows}</tbody>
  </table>

  <h2>Alle Messpunkte (Auszug)</h2>
  <p class="meta">Vollständige Daten in der CSV-Datei.</p>
  <table>
    <thead><tr><th>Frequenz (MHz)</th><th>Pegel (dB)</th></tr></thead>
    <tbody>
      {"".join(f"<tr><td>{r['freq_mhz']:.2f}</td><td>{r['level_dB']:.1f}</td></tr>" for _, r in df.head(50).iterrows())}
    </tbody>
  </table>
</body>
</html>"""

    report_path.write_text(html, encoding="utf-8")
    return report_path


def report_only(csv_path: str, reports_dir: Path) -> None:
    """Erstellt nur den HTML-Report aus einer vorhandenen CSV-Datei."""
    path = Path(csv_path)
    if not path.is_file():
        print(f"Datei nicht gefunden: {path}")
        sys.exit(1)
    df = pd.read_csv(path)
    if "freq_mhz" not in df.columns or "level_dB" not in df.columns:
        print("CSV muss Spalten 'freq_mhz' und 'level_dB' haben.")
        sys.exit(1)
    peaks = find_peaks(df)
    report_path = generate_html_report(df, peaks, path, reports_dir, quick=False)
    print(f"Report erstellt: {report_path}")


def main():
    parser = argparse.ArgumentParser(description="RTL-SDR v4: Frequenz-Scan und Report")
    parser.add_argument("--start", type=float, default=DEFAULT_START_MHZ, help="Startfrequenz (MHz)")
    parser.add_argument("--end", type=float, default=DEFAULT_END_MHZ, help="Endfrequenz (MHz)")
    parser.add_argument("--duration", type=float, default=None, help="Dauer in Sekunden (aktuell nur für Logging)")
    parser.add_argument("--quick", action="store_true", help="Kurzer Test-Scan (kleiner Bereich, weniger Punkte)")
    parser.add_argument("--report-only", type=str, metavar="CSV", help="Nur Report aus vorhandener CSV erstellen")
    parser.add_argument("--reports-dir", type=str, default="reports", help="Ordner für CSV und Reports")
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    reports_dir = base_dir / args.reports_dir

    if args.report_only:
        report_only(args.report_only, reports_dir)
        return

    # Gerät prüfen
    n = get_device_count()
    if n == 0:
        print("Kein RTL-SDR Gerät gefunden.")
        print("Bitte Zadig mit WinUSB installieren und USB neu anstecken (siehe README).")
        sys.exit(1)
    print(f"RTL-SDR Gerät(e) gefunden: {n}")

    # Scan
    print(f"Scan: {args.start} - {args.end} MHz (quick={args.quick})")
    df = scan_frequency_range(args.start, args.end, args.duration, quick=args.quick)
    if df.empty:
        print("Keine Daten erfasst.")
        sys.exit(1)

    # CSV speichern
    csv_path = save_csv(df, reports_dir)
    print(f"CSV gespeichert: {csv_path}")

    # Peaks und Report
    peaks = find_peaks(df)
    report_path = generate_html_report(df, peaks, csv_path, reports_dir, args.quick)
    print(f"Report erstellt: {report_path}")
    print("Fertig.")


if __name__ == "__main__":
    main()
