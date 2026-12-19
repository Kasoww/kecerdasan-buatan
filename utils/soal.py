"""Memuat bank soal dan menghitung skor per topik."""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SOAL_PATH = BASE / "data" / "bank_soal_fotografi.csv"
KOLOM = ["id", "jenis", "topik", "pertanyaan", "opsi_a", "opsi_b", "opsi_c", "opsi_d", "kunci", "penjelasan"]
# Nama kolom pada berkas soal dari tim materi -> nama kolom yang dipakai aplikasi
PEMETAAN = {"topik_no": "topik", "soal": "pertanyaan", "pembahasan": "penjelasan"}


def _samakan_kolom(df):
    if "topik_no" in df.columns:  # kolom 'topik' berisi nama topik, nomornya ada di 'topik_no'
        df = df.rename(columns={"topik": "nama_topik"})
    return df.rename(columns=PEMETAAN)


def muat_bank(path=SOAL_PATH):
    df = pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")
    df = _samakan_kolom(df)
    for k in KOLOM:
        if k not in df.columns:
            raise ValueError(f"Kolom '{k}' tidak ada di bank soal.")
    df["topik"] = df["topik"].astype(int)
    df["kunci"] = df["kunci"].str.strip().str.upper()
    return df


def ambil_soal(df, jenis, topik=None):
    """Mengambil soal. Bila belum ada soal khusus 'topik', memakai soal diagnostik topik tersebut."""
    hasil = df[df["jenis"] == jenis]
    if jenis == "topik" and hasil.empty:
        hasil = df[df["jenis"] == "diagnostik"]
    if topik is not None:
        hasil = hasil[hasil["topik"] == topik]
    return hasil.sort_values("id").reset_index(drop=True)


def skor_persen(soal, jawaban):
    """Persentase benar (0-100) dari kumpulan soal. jawaban: dict {id: 'A'..'D'}."""
    if soal.empty:
        raise ValueError("Tidak ada soal untuk dinilai.")
    benar = sum(1 for _, s in soal.iterrows() if jawaban.get(s["id"], "").upper() == s["kunci"])
    return 100.0 * benar / len(soal)


def skor_semua_topik(soal_diagnostik, jawaban):
    """Daftar 5 skor [T1..T5] dari kuis diagnostik."""
    return [skor_persen(soal_diagnostik[soal_diagnostik["topik"] == t], jawaban) for t in range(1, 6)]