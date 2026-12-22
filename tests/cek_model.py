"""Pengujian mesin aturan dan model (U5, U6, U7, U8, U10, U11). Jalankan: python tests/cek_model.py"""
import logging

logging.disable(logging.WARNING)

import streamlit as st
# Import modul aplikasi lainnya di bawah sini

import sys
from pathlib import Path

import joblib
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from utils import adaptasi  # noqa: E402

model = adaptasi.muat_model()
hasil_uji = []


def cek(nama, kondisi, info=""):
    hasil_uji.append(kondisi)
    print(("LULUS " if kondisi else "GAGAL ") + nama + (f"  [{info}]" if info else ""))


# U5 dan U6
r = adaptasi.rekomendasi_awal(model, [90, 90, 90, 90, 90])
cek("U5 skor tinggi semua topik -> Tinggi + jalur lanjutan",
    r["kategori"] == "Tinggi" and "tantangan lanjutan" in r["jalur_awal"], r["kategori"])
r = adaptasi.rekomendasi_awal(model, [40, 40, 40, 40, 40])
cek("U6 skor rendah semua topik -> Rendah + jalur dasar",
    r["kategori"] == "Rendah" and "penjelasan dasar" in r["jalur_awal"], r["kategori"])

# U7: keluaran aplikasi identik dengan keluaran model di luar aplikasi
df = pd.read_csv(BASE / "data" / "data_simulasi.csv")
model_luar = joblib.load(BASE / "model" / "dt_model.joblib")
sama = 0
contoh = df.sample(30, random_state=1)
for _, baris in contoh.iterrows():
    skor = [baris[f"T{i}"] for i in range(1, 6)]
    luar = model_luar.predict(pd.DataFrame([skor], columns=adaptasi.FITUR))[0]
    if adaptasi.prediksi(model, skor) == (str(luar[0]), str(luar[1])):
        sama += 1
cek("U7 keluaran aplikasi sama dengan skrip pembanding (30 sampel)", sama == 30, f"{sama}/30")

# U8: topik skor terendah tampil paling awal
skor = [85, 78, 52, 64, 90]
r = adaptasi.rekomendasi_awal(model, skor)
urut = [u["topik"] for u in r["urutan"]]
cek("U8 topik skor terendah (T3) pertama dan jadi prioritas",
    urut == [3, 4, 2, 1, 5] and r["topik_prioritas"] == 3, f"urutan {urut}, kategori {r['kategori']}")
cek("Status per topik sesuai ambang 75 dan 60",
    [u["status"] for u in r["urutan"]] == ["Ulang materi", "Latihan tambahan", "Pengayaan", "Pengayaan", "Pengayaan"])
# Pola penguasaan dari model menentukan topik prioritas
r = adaptasi.rekomendasi_awal(model, [88, 88, 40, 70, 88])
cek("Pola lemah exposure -> prioritas topik 3",
    r["pola"] == "lemah_exposure" and r["topik_prioritas"] == 3, f"pola {r['pola']}")
r = adaptasi.rekomendasi_awal(model, [88, 88, 88, 70, 35])
cek("Pola lemah komposisi -> prioritas topik 5",
    r["pola"] == "lemah_komposisi" and r["topik_prioritas"] == 5, f"pola {r['pola']}")
r = adaptasi.rekomendasi_awal(model, [40, 45, 88, 88, 88])
cek("Pola lemah dasar -> prioritas topik 1",
    r["pola"] == "lemah_dasar" and r["topik_prioritas"] == 1, f"pola {r['pola']}")

# Prioritas dipilih dari kandidat milik pola, lalu diletakkan paling awal
r = adaptasi.susun_rekomendasi([50, 80, 60, 70, 90], "Sedang", "lemah_exposure")
cek("Prioritas = terendah di antara topik kandidat pola, tampil paling awal",
    r["topik_prioritas"] == 3 and [u["topik"] for u in r["urutan"]] == [3, 1, 4, 2, 5],
    f"urutan {[u['topik'] for u in r['urutan']]}")

# Skor sama: topik bernomor kecil lebih dulu
r = adaptasi.susun_rekomendasi([70, 60, 60, 80, 90], "Sedang")
cek("Skor sama terendah -> nomor topik lebih kecil dulu", [u["topik"] for u in r["urutan"]][:2] == [2, 3])

# Semua topik pengayaan -> tidak ada topik prioritas
r = adaptasi.susun_rekomendasi([90, 85, 80, 95, 78], "Tinggi")
cek("Semua topik Pengayaan -> tanpa topik prioritas", r["topik_prioritas"] is None)

# U10 dan U11: kuis topik memperbarui rekomendasi
awal = [85, 78, 52, 64, 90]
r = adaptasi.perbarui_setelah_kuis_topik(model, awal, 3, 80)
cek("U10 kuis topik 3 naik ke 80 -> status Pengayaan, urutan berubah",
    r["status_topik_dikerjakan"] == "Pengayaan" and r["urutan"][0]["topik"] == 4,
    f"urutan {[u['topik'] for u in r['urutan']]}, kategori {r['kategori']}")
r = adaptasi.perbarui_setelah_kuis_topik(model, awal, 3, 40)
cek("U11 kuis topik 3 tetap rendah (40) -> Ulang materi, tetap prioritas",
    r["status_topik_dikerjakan"] == "Ulang materi" and r["topik_prioritas"] == 3)

# Validasi masukan
for buruk in ([50, 50, 50], [50, 50, 50, 50, 150], [50, 50, 50, 50, -1]):
    try:
        adaptasi.prediksi_kategori(model, buruk)
        cek("Masukan tidak valid ditolak " + str(buruk), False)
    except ValueError:
        cek("Masukan tidak valid ditolak " + str(buruk), True)

print(f"\nRingkasan: {sum(hasil_uji)} lulus dari {len(hasil_uji)}")
sys.exit(0 if all(hasil_uji) else 1)