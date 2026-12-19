"""Memeriksa bank soal. Jalankan: python tests/cek_soal.py"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from utils import soal  # noqa: E402

df = soal.muat_bank()
masalah = []

if df["id"].duplicated().any():
    masalah.append("Ada id soal yang kembar: " + ", ".join(df[df["id"].duplicated()]["id"]))
for kol in ["pertanyaan", "opsi_a", "opsi_b", "opsi_c", "opsi_d", "kunci"]:
    kosong = df[df[kol].str.strip() == ""]["id"].tolist()
    if kosong:
        masalah.append(f"Kolom {kol} kosong pada soal: {kosong}")
salah_kunci = df[~df["kunci"].isin(list("ABCD"))]["id"].tolist()
if salah_kunci:
    masalah.append(f"Kunci bukan A/B/C/D pada soal: {salah_kunci}")
salah_jenis = df[~df["jenis"].isin(["diagnostik", "topik"])]["id"].tolist()
if salah_jenis:
    masalah.append(f"Jenis harus 'diagnostik' atau 'topik' pada soal: {salah_jenis}")
for jenis in df["jenis"].unique():
    for t in range(1, 6):
        n = len(df[(df["jenis"] == jenis) & (df["topik"] == t)])
        if n != 5:
            masalah.append(f"Jenis {jenis}, topik {t}: {n} soal (seharusnya 5)")
if "diagnostik" not in set(df["jenis"]):
    masalah.append("Tidak ada soal diagnostik.")

print("Jumlah soal:", len(df))
print(df.groupby(["jenis", "topik"]).size().unstack(fill_value=0))
if masalah:
    print("\nMASALAH:")
    for m in masalah:
        print("-", m)
    sys.exit(1)
print("\nBank soal valid.")