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

# Variasi topik lemah agar data lebih mirip kondisi nyata (siswa jarang lemah di semua topik sama rata)
VARIASI = [
    [0, 0, 0, 0, 0],
    [-22, -22, 0, 0, 0],
    [0, 0, -25, -12, 0],
    [0, 0, 0, -10, -25],
]


def buat_data(rng):
    baris = []
    for label, rata in PROFIL.items():
        for _ in range(JUMLAH_PER_PROFIL):
            v = np.array(VARIASI[rng.integers(0, len(VARIASI))])
            skor = rng.normal(rata, 7, size=5) + v
            skor = np.clip(np.round(skor), 0, 100)
            baris.append([*skor, label])
    return pd.DataFrame(baris, columns=FITUR + ["kategori"])


def main():
    rng = np.random.default_rng(SEED)
    df = buat_data(rng)
    df.to_csv(DATA_DIR / "data_simulasi.csv", index=False)
    print("Jumlah data:", len(df))
    print(df.groupby("kategori")[FITUR].mean().round(1))

    X = df[FITUR]
    y = df["kategori"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, stratify=y, random_state=SEED
    )

    dt = DecisionTreeClassifier(max_depth=4, random_state=SEED)
    dt.fit(X_train, y_train)
    pred = dt.predict(X_test)
    print("\n=== DECISION TREE ===")
    print("Akurasi:", round(accuracy_score(y_test, pred), 4))
    print("Confusion matrix (urutan kelas:", list(dt.classes_), ")")
    print(confusion_matrix(y_test, pred, labels=dt.classes_))
    print(classification_report(y_test, pred, digits=3))
    print("Aturan pohon:")
    print(export_text(dt, feature_names=FITUR))

    joblib.dump(dt, MODEL_DIR / "dt_model.joblib")
    (MODEL_DIR / "versi.txt").write_text(
        f"python {sys.version.split()[0]}\nscikit-learn {sklearn.__version__}\n"
    )
    print("Model tersimpan di folder model/")


if __name__ == "__main__":
    main()