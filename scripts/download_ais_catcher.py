#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lädt AIS-catcher für Windows herunter und entpackt nach ais/.
"""
import sys
import zipfile
import re
from pathlib import Path

try:
    import httpx
except ImportError:
    print("Bitte zuerst ausfuehren: pip install httpx")
    sys.exit(1)

BASE_DIR = Path(__file__).resolve().parent.parent
AIS_DIR = BASE_DIR / "ais"
AIS_DIR.mkdir(parents=True, exist_ok=True)

# Bekannte Release-URLs (Fallback wenn API nicht erreichbar)
FALLBACK_URLS = [
    "https://github.com/jvde-github/AIS-catcher/releases/download/v0.63/AIS-catcher.x64.zip",
    "https://github.com/jvde-github/AIS-catcher/releases/download/v0.62/AIS-catcher.x64.zip",
    "https://github.com/jvde-github/AIS-catcher/releases/download/v0.61/AIS-catcher.x64.zip",
]


def get_latest_release_url():
    """Holt die Download-URL der neuesten Windows-64-Release von GitHub."""
    try:
        r = httpx.get(
            "https://api.github.com/repos/jvde-github/AIS-catcher/releases/latest",
            timeout=10.0,
            headers={"Accept": "application/vnd.github.v3+json"},
        )
        if r.status_code != 200:
            return None
        data = r.json()
        for asset in data.get("assets", []):
            name = asset.get("name", "")
            if "win" in name.lower() and "64" in name and name.endswith(".zip"):
                return asset.get("browser_download_url")
    except Exception:
        pass
    return None


def download_and_extract():
    """Lädt AIS-catcher herunter und entpackt nach ais/."""
    if (AIS_DIR / "AIS-catcher.exe").exists():
        print("AIS-catcher.exe ist bereits vorhanden.")
        return True

    url = get_latest_release_url()
    if not url:
        # GitHub-Redirects folgen, längere Timeout
        for u in FALLBACK_URLS:
            try:
                r = httpx.head(u, follow_redirects=True, timeout=15.0)
                if r.status_code == 200:
                    url = u
                    print(f"Verwende Fallback-URL: {u}")
                    break
            except Exception as e:
                continue
    if not url:
        print("Fehler: Konnte keine AIS-catcher Download-URL ermitteln.")
        print("Bitte manuell herunterladen von:")
        print("  https://github.com/jvde-github/AIS-catcher/releases")
        print("  Datei: AIS-catcher_win64.zip nach den Ordner 'ais' entpacken.")
        return False

    zip_path = AIS_DIR / "AIS-catcher_download.zip"
    print(f"Lade AIS-catcher herunter: {url}")
    try:
        with httpx.stream("GET", url, follow_redirects=True, timeout=120.0) as r:
            r.raise_for_status()
            with open(zip_path, "wb") as f:
                for chunk in r.iter_bytes(chunk_size=8192):
                    f.write(chunk)
        print(f"Download abgeschlossen: {zip_path.stat().st_size / 1024 / 1024:.1f} MB")
    except Exception as e:
        print(f"Download fehlgeschlagen: {e}")
        return False

    print("Entpacke nach ais/ ...")
    try:
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(AIS_DIR)
    except Exception as e:
        print(f"Entpacken fehlgeschlagen: {e}")
        if zip_path.exists():
            zip_path.unlink()
        return False
    if zip_path.exists():
        zip_path.unlink()

    # AIS-catcher.exe finden (kann in Unterordner z.B. AIS-catcher_win64/ liegen)
    target_exe = AIS_DIR / "AIS-catcher.exe"
    found = None
    for exe in AIS_DIR.rglob("*.exe"):
        if "AIS-catcher" in exe.name or exe.name == "AIS-catcher.exe":
            found = exe
            break
    if not found:
        for exe in AIS_DIR.rglob("*.exe"):
            found = exe
            break
    if found and found != target_exe:
        # DLLs aus dem gleichen Ordner wie die exe in ais/ kopieren (vor Umbenennen)
        if found.parent != AIS_DIR:
            import shutil
            for dll in found.parent.glob("*.dll"):
                dest = AIS_DIR / dll.name
                if not dest.exists():
                    shutil.copy2(dll, dest)
        found.rename(target_exe)

    if (AIS_DIR / "AIS-catcher.exe").exists():
        print("AIS-catcher wurde erfolgreich installiert.")
        return True
    print("Hinweis: Bitte AIS-catcher.exe aus dem Zip manuell in den Ordner 'ais' kopieren.")
    return False


if __name__ == "__main__":
    ok = download_and_extract()
    sys.exit(0 if ok else 1)
