"""Instal dependensi tambahan dalam .venv proyek."""
from pathlib import Path
import sys
import subprocess

base = Path(__file__).resolve().parent
if Path(sys.prefix).resolve() != (base / '.venv').resolve():
    raise SystemExit('Gunakan Python dari .venv proyek.')
req = base / 'requirements.txt'
if not req.exists():
    with req.open('x', encoding='utf8') as out:
        out.write('''ultralytics==8.4.246
pillow>=10
streamlit>=1.45,<2
fastapi>=0.115,<1
uvicorn>=0.34,<1
python-multipart>=0.0.20
pytest>=8,<10
httpx>=0.28,<1
''')
subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', str(req)], check=True)
