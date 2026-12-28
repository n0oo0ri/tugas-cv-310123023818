# --- BUKTI EKSEKUSI: wajib di baris paling atas ---
from datetime import datetime
print("NIM :", "310123023818")
print("Waktu:", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
# --------------------------------------------------

import argparse
import csv
from collections import defaultdict
from pathlib import Path

from ultralytics import YOLO

KONF_RESMI = 0.25  # threshold untuk eksperimen resmi

parser = argparse.ArgumentParser()
parser.add_argument("--conf", type=float, default=KONF_RESMI,
                    help="ambang confidence (default 0.25 untuk eksperimen resmi)")
parser.add_argument("--foto", default="foto", help="folder foto uji")
args = parser.parse_args()

CONF = args.conf
# Run diagnosis (conf bukan 0.25) disimpan terpisah supaya data resmi tidak tertimpa
suffix = "" if CONF == KONF_RESMI else f"_conf{CONF}"
FOLDER_HASIL = f"hasil{suffix}"
print("Confidence threshold:", CONF)

model = YOLO("yolo11n.pt")  # model pretrained, tanpa training

# Satu kali eksekusi untuk seluruh foto; gambar beranotasi disimpan ke folder hasil
hasil = model.predict(
    source=args.foto,
    conf=CONF,
    save=True,
    project=".",
    name=FOLDER_HASIL,
    exist_ok=True,
)

kelas_dicari = ["bicycle", "person", "motorcycle"]
baris_rekap = []
baris_detail = []

for r in hasil:
    nama_file = Path(r.path).name
    conf_per_kelas = defaultdict(list)
    for kotak in r.boxes:
        nama_kelas = model.names[int(kotak.cls)]
        conf = float(kotak.conf)
        x1, y1, x2, y2 = [round(float(v)) for v in kotak.xyxy[0]]
        conf_per_kelas[nama_kelas].append(conf)
        baris_detail.append([nama_file, nama_kelas, round(conf, 2), x1, y1, x2, y2])

    baris = [nama_file]
    for k in kelas_dicari:
        daftar = conf_per_kelas.get(k, [])
        rata = round(sum(daftar) / len(daftar), 2) if daftar else 0
        baris += [len(daftar), rata]
    lainnya = {k: len(v) for k, v in conf_per_kelas.items() if k not in kelas_dicari}
    baris.append(str(lainnya) if lainnya else "-")
    baris_rekap.append(baris)

file_rekap = f"rekap_per_foto{suffix}.csv"
file_detail = f"detail_deteksi{suffix}.csv"

with open(file_rekap, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["file",
                "bicycle_jumlah", "bicycle_conf",
                "person_jumlah", "person_conf",
                "motorcycle_jumlah", "motorcycle_conf",
                "kelas_lain"])
    w.writerows(baris_rekap)

with open(file_detail, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["file", "kelas", "confidence", "x1", "y1", "x2", "y2"])
    w.writerows(baris_detail)

print(f"Rekap disimpan: {file_rekap} dan {file_detail}")