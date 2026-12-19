import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
MODEL_DIR = BASE / "model"
DATA_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)

SEED = 42
FITUR = ["T1", "T2", "T3", "T4", "T5"]  # urutan ini harus sama di aplikasi
PROFIL = {"Tinggi": 85, "Sedang": 68, "Rendah": 48}  # rata-rata skor tiap profil kemampuan
JUMLAH_PER_PROFIL = 100  # total 300 data

# Pola penguasaan topik: penyesuaian skor per topik (T1..T5), dipilih acak dan bebas dari level kemampuan
POLA = {
    "seimbang":        [0, 0, 0, 0, 0],
    "lemah_dasar":     [-22, -22, 0, 0, 0],   # topik 1 dan 2 lemah
    "lemah_exposure":  [0, 0, -25, -12, 0],   # topik 3 (dan sedikit 4) lemah
    "lemah_komposisi": [0, 0, 0, -10, -25],   # topik 5 (dan sedikit 4) lemah
}


def buat_data(rng):
    baris = []
    nama_pola = list(POLA)
    for label, rata in PROFIL.items():
        for _ in range(JUMLAH_PER_PROFIL):
            pola = nama_pola[rng.integers(0, len(nama_pola))]
            skor = rng.normal(rata, 7, size=5) + np.array(POLA[pola])
            skor = np.clip(np.round(skor), 0, 100)
            baris.append([*skor, label, pola])
    return pd.DataFrame(baris, columns=FITUR + ["kategori", "pola"])


def main():
    rng = np.random.default_rng(SEED)
    df = buat_data(rng)
    df.to_csv(DATA_DIR / "data_simulasi.csv", index=False)
    print("Jumlah data:", len(df))
    print(df.groupby("kategori")[FITUR].mean().round(1))

    X = df[FITUR]
    y = df[["kategori", "pola"]]  # dua keluaran: kategori kemampuan dan pola penguasaan
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, stratify=df["kategori"], random_state=SEED
    )

    dt = DecisionTreeClassifier(max_depth=6, random_state=SEED)
    dt.fit(X_train, y_train)
    pred = dt.predict(X_test)
    print("\n=== DECISION TREE (dua keluaran) ===")
    for i, nama in enumerate(["kategori", "pola"]):
        kelas = list(dt.classes_[i])
        print(f"\n--- Keluaran: {nama} ---")
        print("Akurasi:", round(accuracy_score(y_test[nama], pred[:, i]), 4))
        print("Confusion matrix (urutan kelas:", kelas, ")")
        print(confusion_matrix(y_test[nama], pred[:, i], labels=kelas))
        print(classification_report(y_test[nama], pred[:, i], digits=3))

    joblib.dump(dt, MODEL_DIR / "dt_model.joblib")
    (MODEL_DIR / "versi.txt").write_text(
        f"python {sys.version.split()[0]}\nscikit-learn {sklearn.__version__}\n"
    )
    print("Model tersimpan di folder model/")


if __name__ == "__main__":
    main()