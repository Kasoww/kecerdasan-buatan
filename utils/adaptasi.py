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

# Pola penguasaan keluaran model: nama tampilan dan topik yang menjadi kandidat prioritas
POLA_INFO = {
    "seimbang": {"nama": "Tidak ada pola lemah yang menonjol", "topik": [1, 2, 3, 4, 5]},
    "lemah_dasar": {"nama": "Lemah pada dasar fotografi dan kamera", "topik": [1, 2]},
    "lemah_exposure": {"nama": "Lemah pada exposure dan fokus", "topik": [3, 4]},
    "lemah_komposisi": {"nama": "Lemah pada fokus dan komposisi", "topik": [4, 5]},
}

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


def prediksi(model, skor):
    """Skor 5 topik (urutan T1..T5) -> (kategori, pola) dari satu model Decision Tree dua keluaran."""
    skor = validasi_skor(skor)
    x = pd.DataFrame([skor], columns=FITUR)
    hasil = model.predict(x)[0]
    return str(hasil[0]), str(hasil[1])


def prediksi_kategori(model, skor):
    """Hanya kategori kemampuan dari model."""
    return prediksi(model, skor)[0]


def status_topik(skor):
    """Status tindak lanjut sebuah topik dari skornya."""
    if skor >= AMBANG_PENGAYAAN:
        return "Pengayaan"
    if skor >= AMBANG_LATIHAN:
        return "Latihan tambahan"
    return "Ulang materi"


def susun_rekomendasi(skor, kategori, pola="seimbang"):
    """Menyusun rekomendasi dari 5 skor topik serta kategori dan pola dari model.

    Topik prioritas = topik berskor terendah di antara topik kandidat milik pola
    (bila sama, nomor lebih kecil), dan hanya bila skornya belum masuk Pengayaan.
    Urutan belajar: topik prioritas dulu, lalu sisanya dari skor terendah ke tertinggi.
    """
    skor = validasi_skor(skor)
    kandidat = POLA_INFO[pola]["topik"]
    terlemah = min(kandidat, key=lambda t: (skor[t - 1], t))
    prioritas = terlemah if status_topik(skor[terlemah - 1]) != "Pengayaan" else None
    urut = sorted(range(1, 6), key=lambda t: (skor[t - 1], t))
    if prioritas is not None:
        urut.remove(prioritas)
        urut.insert(0, prioritas)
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
    return {
        "kategori": kategori,
        "pola": pola,
        "nama_pola": POLA_INFO[pola]["nama"],
        "jalur_awal": JALUR_AWAL[kategori],
        "tingkat_materi": TINGKAT_MATERI[kategori],
        "topik_prioritas": prioritas,
        "urutan": urutan,
    }


def rekomendasi_awal(model, skor_diagnostik):
    """Tahap 1: kuis diagnostik -> kategori dan pola (model) -> rekomendasi."""
    kategori, pola = prediksi(model, skor_diagnostik)
    return susun_rekomendasi(skor_diagnostik, kategori, pola)


def perbarui_setelah_kuis_topik(model, skor_saat_ini, topik, skor_kuis):
    """Tahap 2: skor kuis topik menggantikan skor topik itu, model dijalankan ulang.

    Tindak lanjut topik mengikuti skor kuis terbaru; kategori model terbaru
    menentukan tingkat kesulitan materi berikutnya.
    """
    if topik not in NAMA_TOPIK:
        raise ValueError("Nomor topik harus 1 sampai 5.")
    skor_baru = validasi_skor(skor_saat_ini)
    skor_baru[topik - 1] = float(validasi_skor([skor_kuis] * 5)[0])
    kategori, pola = prediksi(model, skor_baru)
    hasil = susun_rekomendasi(skor_baru, kategori, pola)
    hasil["skor"] = skor_baru
    hasil["status_topik_dikerjakan"] = status_topik(skor_kuis)
    return hasil