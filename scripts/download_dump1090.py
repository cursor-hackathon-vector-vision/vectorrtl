#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lädt dump1090 für Windows herunter und entpackt nach adsb/.
dump1090 dekodiert ADS-B Signale von RTL-SDR auf 1090 MHz.
"""
import sys
import zipfile
import shutil
from pathlib import Path

try:
    import httpx
except ImportError:
    print("Bitte zuerst ausfuehren: pip install httpx")
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parent.parent
ADSB_DIR = BASE_DIR / "adsb"
ADSB_DIR.mkdir(parents=True, exist_ok=True)

# dump1090 Windows Builds
DOWNLOAD_URLS = [
    # dump1090-win (aktiv gepflegt)
    "https://github.com/MalcolmRobb/dump1090/releases/download/v1.10.3010.14/dump1090-win.1.10.3010.14.zip",
    # Alternatives: antirez original fork builds
    "https://github.com/antirez/dump1090/releases/download/v1.0/dump1090-win32.zip",
]

# Alternativ: rtl_adsb (einfacher, Teil von librtlsdr)
RTL_ADSB_URL = "https://github.com/osmocom/rtl-sdr/releases/download/v2.0.2/rtl-sdr-win64-v2.0.2.zip"


def download_file(url: str, dest: Path) -> bool:
    """Lädt eine Datei herunter."""
    print(f"Lade herunter: {url}")
    try:
        with httpx.stream("GET", url, follow_redirects=True, timeout=120.0) as r:
            if r.status_code != 200:
                print(f"  HTTP {r.status_code}")
                return False
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_bytes(chunk_size=8192):
                    f.write(chunk)
        print(f"  OK ({dest.stat().st_size / 1024 / 1024:.1f} MB)")
        return True
    except Exception as e:
        print(f"  Fehler: {e}")
        return False


def extract_and_setup(zip_path: Path, target_exe: str) -> bool:
    """Entpackt ZIP und findet die EXE."""
    print("Entpacke...")
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(ADSB_DIR)
    except Exception as e:
        print(f"  Entpacken fehlgeschlagen: {e}")
        return False
    
    # Suche nach der EXE
    target = ADSB_DIR / target_exe
    if target.exists():
        print(f"  {target_exe} gefunden!")
        return True
    
    # Suche in Unterordnern
    for exe in ADSB_DIR.rglob("*.exe"):
        if target_exe.lower() in exe.name.lower() or exe.name.lower() == target_exe.lower():
            # Verschiebe in Hauptordner
            if exe.parent != ADSB_DIR:
                # Kopiere auch DLLs
                for dll in exe.parent.glob("*.dll"):
                    dest = ADSB_DIR / dll.name
                    if not dest.exists():
                        shutil.copy2(dll, dest)
                shutil.move(str(exe), str(target))
            print(f"  {target_exe} installiert!")
            return True
    
    print(f"  {target_exe} nicht gefunden")
    return False


def download_dump1090():
    """Versucht dump1090 herunterzuladen."""
    if (ADSB_DIR / "dump1090.exe").exists():
        print("dump1090.exe ist bereits vorhanden.")
        return True
    
    zip_path = ADSB_DIR / "dump1090_download.zip"
    
    for url in DOWNLOAD_URLS:
        if download_file(url, zip_path):
            if extract_and_setup(zip_path, "dump1090.exe"):
                zip_path.unlink(missing_ok=True)
                return True
    
    # Aufräumen
    zip_path.unlink(missing_ok=True)
    return False


def download_rtl_adsb():
    """Lädt rtl_adsb als Alternative herunter."""
    if (ADSB_DIR / "rtl_adsb.exe").exists():
        print("rtl_adsb.exe ist bereits vorhanden.")
        return True
    
    zip_path = ADSB_DIR / "rtl_adsb_download.zip"
    
    if download_file(RTL_ADSB_URL, zip_path):
        if extract_and_setup(zip_path, "rtl_adsb.exe"):
            zip_path.unlink(missing_ok=True)
            return True
    
    zip_path.unlink(missing_ok=True)
    return False


def main():
    print("=" * 50)
    print("  ADS-B Decoder Installation")
    print("=" * 50)
    print()
    
    # Versuche dump1090
    print("[1/2] Versuche dump1090...")
    if download_dump1090():
        print()
        print("dump1090 wurde erfolgreich installiert!")
        print("Starte mit: dump1090.exe --net --interactive")
        return True
    
    # Fallback: rtl_adsb
    print()
    print("[2/2] Versuche rtl_adsb als Alternative...")
    if download_rtl_adsb():
        print()
        print("rtl_adsb wurde installiert (einfacher Decoder).")
        return True
    
    print()
    print("=" * 50)
    print("FEHLER: Konnte keinen ADS-B Decoder herunterladen.")
    print()
    print("Bitte manuell installieren:")
    print("  1. dump1090: https://github.com/MalcolmRobb/dump1090/releases")
    print("  2. Entpacke dump1090.exe nach: adsb/")
    print("=" * 50)
    return False


if __name__ == "__main__":
    ok = main()
    sys.exit(0 if ok else 1)
