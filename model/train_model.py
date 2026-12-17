from pathlib import Path
import sys

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data"
MODEL_DIR = BASE / "model"
DATA_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)

SEED = 42
FITUR = ["T1", "T2", "T3", "T4", "T5"]  # urutan ini harus sama di aplikasi
PROFIL = {"Tinggi": 85, "Sedang": 68, "Rendah": 48}  # rata-rata skor tiap profil
JUMLAH_PER_PROFIL = 100  # total 300 data


def buat_data(rng):
    baris = []
    for label, rata in PROFIL.items():
        for _ in range(JUMLAH_PER_PROFIL):
            skor = rng.normal(rata, 10, size=5)
            # 40% siswa punya satu topik yang lebih lemah dari topik lain
            if rng.random() < 0.4:
                t = rng.integers(0, 5)
                skor[t] -= rng.uniform(15, 30)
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

    # Decision Tree: skor mentah 0-100, tanpa standardisasi
    dt = DecisionTreeClassifier(max_depth=4, random_state=SEED)
    dt.fit(X_train, y_train)
    pred = dt.predict(X_test)
    print("\n=== DECISION TREE ===")
    print("Akurasi:", round(accuracy_score(y_test, pred), 4))
    print("Confusion matrix (urutan kelas:", list(dt.classes_), ")")
    print(confusion_matrix(y_test, pred, labels=dt.classes_))
    print(classification_report(y_test, pred, digits=3))

    # K-Means: fitur distandardisasi
    scaler = StandardScaler().fit(X_train)
    X_train_s = scaler.transform(X_train)
    print("=== K-MEANS: silhouette tiap K ===")
    for k in range(2, 7):
        km_k = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(X_train_s)
        print("K =", k, "silhouette =", round(silhouette_score(X_train_s, km_k.labels_), 3))

    km = KMeans(n_clusters=3, n_init=10, random_state=SEED).fit(X_train_s)
    centroid = pd.DataFrame(scaler.inverse_transform(km.cluster_centers_), columns=FITUR).round(1)
    centroid["jumlah_anggota"] = np.bincount(km.labels_)
    print("\nCentroid klaster (skala asli 0-100):")
    print(centroid)

    # Simpan artefak
    joblib.dump(dt, MODEL_DIR / "dt_model.joblib")
    joblib.dump(km, MODEL_DIR / "kmeans_model.joblib")
    joblib.dump(scaler, MODEL_DIR / "scaler.joblib")
    (MODEL_DIR / "versi.txt").write_text(
        f"python {sys.version.split()[0]}\nscikit-learn {sklearn.__version__}\n"
    )
    print("\nModel tersimpan di folder model/")


if __name__ == "__main__":
    main()