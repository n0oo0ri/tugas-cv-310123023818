"""Jalankan aplikasi lokal atau API menggunakan lingkungan Python proyek."""
import argparse
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description='Deteksi sepeda')
    parser.add_argument('mode', choices=['web', 'api', 'test'], default='web', nargs='?')
    mode = parser.parse_args().mode
    commands = {
        'web': ['streamlit', 'run', 'app_gui.py', '--server.address=127.0.0.1',
                '--server.headless=true', '--browser.gatherUsageStats=false'],
        'api': ['uvicorn', 'api.main:app', '--host', '127.0.0.1', '--port', '8000'],
        'test': ['pytest', '-q', '-s'],
    }
    return subprocess.call([sys.executable, '-m', *commands[mode]], cwd=Path(__file__).resolve().parent)


if __name__ == '__main__':
    raise SystemExit(main())
