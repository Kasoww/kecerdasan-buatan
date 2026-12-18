"""Mesin aturan adaptasi: mengubah skor dan keluaran Decision Tree menjadi rekomendasi."""
from pathlib import Path

import joblib
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE / "model" / "dt_model.joblib"

FITUR = ["T1", "T2", "T3", "T4", "T5"]  # urutan sama dengan saat pelatihan
NAMA_TOPIK = {
    1: "Pengenalan Fotografi",
    2: "Kamera DSLR dan Mirrorless",
    3: "Segitiga Exposure",
    4: "Fokus dan Pencahayaan",
    5: "Komposisi Fotografi",
}

# Ambang awal (dapat disesuaikan dengan KKM sekolah)
AMBANG_PENGAYAAN = 75
AMBANG_LATIHAN = 60

JALUR_AWAL = {
    "Tinggi": "Materi inti ringkas, lalu tantangan lanjutan",
    "Sedang": "Materi inti disertai latihan tambahan",
    "Rendah": "Dimulai dari penjelasan dasar dan contoh visual secara bertahap",
}
# Kategori model menentukan tingkat kesulitan materi berikutnya
TINGKAT_MATERI = {"Tinggi": "lanjutan", "Sedang": "standar", "Rendah": "dasar"}

TINDAK_LANJUT = {
    "Pengayaan": "Lanjut ke topik berikutnya dengan soal pengayaan.",
    "Latihan tambahan": "Latihan tambahan pada topik yang sama.",
    "Ulang materi": "Ulang materi dengan penjelasan dasar, lalu kuis ulang.",
}


def muat_model(path=MODEL_PATH):
    """Memuat model Decision Tree hasil pelatihan."""
    return joblib.load(path)


def validasi_skor(skor):
    if len(skor) != 5:
        raise ValueError("Skor harus berjumlah 5 (satu per topik).")
    for s in skor:
        if not 0 <= s <= 100:
            raise ValueError("Skor harus di antara 0 dan 100.")
    return [float(s) for s in skor]


def prediksi_kategori(model, skor):
    """Skor 5 topik (urutan T1..T5) -> kategori Tinggi/Sedang/Rendah dari model."""
    skor = validasi_skor(skor)
    x = pd.DataFrame([skor], columns=FITUR)
    return str(model.predict(x)[0])


def status_topik(skor):
    """Status tindak lanjut sebuah topik dari skornya."""
    if skor >= AMBANG_PENGAYAAN:
        return "Pengayaan"
    if skor >= AMBANG_LATIHAN:
        return "Latihan tambahan"
    return "Ulang materi"


def susun_rekomendasi(skor, kategori):
    """Menyusun rekomendasi dari 5 skor topik dan kategori model.

    Urutan belajar: skor terendah dulu, bila sama maka topik bernomor lebih kecil.
    Topik prioritas = topik pertama, hanya bila skornya belum masuk Pengayaan.
    """
    skor = validasi_skor(skor)
    urut = sorted(range(1, 6), key=lambda t: (skor[t - 1], t))
    urutan = []
    for t in urut:
        st = status_topik(skor[t - 1])
        urutan.append({
            "topik": t,
            "nama": NAMA_TOPIK[t],
            "skor": skor[t - 1],
            "status": st,
            "tindak_lanjut": TINDAK_LANJUT[st],
        })
    prioritas = urutan[0]["topik"] if urutan[0]["status"] != "Pengayaan" else None
    return {
        "kategori": kategori,
        "jalur_awal": JALUR_AWAL[kategori],
        "tingkat_materi": TINGKAT_MATERI[kategori],
        "topik_prioritas": prioritas,
        "urutan": urutan,
    }


def rekomendasi_awal(model, skor_diagnostik):
    """Tahap 1: kuis diagnostik -> kategori (model) -> rekomendasi."""
    kategori = prediksi_kategori(model, skor_diagnostik)
    return susun_rekomendasi(skor_diagnostik, kategori)


def perbarui_setelah_kuis_topik(model, skor_saat_ini, topik, skor_kuis):
    """Tahap 2: skor kuis topik menggantikan skor topik itu, model dijalankan ulang.

    Tindak lanjut topik mengikuti skor kuis terbaru; kategori model terbaru
    menentukan tingkat kesulitan materi berikutnya.
    """
    if topik not in NAMA_TOPIK:
        raise ValueError("Nomor topik harus 1 sampai 5.")
    skor_baru = validasi_skor(skor_saat_ini)
    skor_baru[topik - 1] = float(validasi_skor([skor_kuis] * 5)[0])
    kategori = prediksi_kategori(model, skor_baru)
    hasil = susun_rekomendasi(skor_baru, kategori)
    hasil["skor"] = skor_baru
    hasil["status_topik_dikerjakan"] = status_topik(skor_kuis)
    return hasil