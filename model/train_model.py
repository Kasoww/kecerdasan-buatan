import json
import sys
from pathlib import Path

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
sys.path.insert(0, str(BASE))
from utils.fitur import FITUR, fitur_kmeans  # noqa: E402

DATA_DIR = BASE / "data"
MODEL_DIR = BASE / "model"
DATA_DIR.mkdir(exist_ok=True)
MODEL_DIR.mkdir(exist_ok=True)

SEED = 42
PROFIL = {"Tinggi": 85, "Sedang": 68, "Rendah": 48}  # rata-rata skor tiap profil kemampuan
JUMLAH_PER_PROFIL = 100  # total 300 data

# Pola penguasaan: penyesuaian skor per topik (T1..T5), dipilih acak dan bebas dari profil kemampuan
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
    return pd.DataFrame(baris, columns=FITUR + ["kategori", "pola_asal"])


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

    # Decision Tree: skor mentah 0-100
    dt = DecisionTreeClassifier(max_depth=4, random_state=SEED)
    dt.fit(X_train, y_train)
    pred = dt.predict(X_test)
    print("\n=== DECISION TREE ===")
    print("Akurasi:", round(accuracy_score(y_test, pred), 4))
    print("Confusion matrix (urutan kelas:", list(dt.classes_), ")")
    print(confusion_matrix(y_test, pred, labels=dt.classes_))
    print(classification_report(y_test, pred, digits=3))

    # K-Means: pola relatif (skor dikurangi rata-rata siswa), lalu standardisasi
    F_train = fitur_kmeans(X_train.values)
    scaler = StandardScaler().fit(F_train)
    F_train_s = scaler.transform(F_train)
    print("=== K-MEANS: silhouette tiap K ===")
    for k in range(2, 7):
        km_k = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(F_train_s)
        print("K =", k, "silhouette =", round(silhouette_score(F_train_s, km_k.labels_), 3))

    K = 4
    km = KMeans(n_clusters=K, n_init=10, random_state=SEED).fit(F_train_s)
    pusat = scaler.inverse_transform(km.cluster_centers_)  # selisih terhadap rata-rata siswa
    tabel = pd.DataFrame(pusat, columns=FITUR).round(1)
    tabel["jumlah_anggota"] = np.bincount(km.labels_)
    print("\nCentroid klaster (selisih skor terhadap rata-rata siswa):")
    print(tabel)

    # Tafsir otomatis: topik lemah = selisih <= -8, kuat = selisih >= +8
    info = {}
    for i in range(K):
        sel = pusat[i]
        lemah = [j + 1 for j in range(5) if sel[j] <= -8]
        kuat = [j + 1 for j in range(5) if sel[j] >= 8]
        info[str(i)] = {
            "topik_lemah": lemah,
            "topik_kuat": kuat,
            "topik_prioritas": int(np.argmin(sel)) + 1,
        }
    print("\nTafsir klaster:")
    for k, v in info.items():
        print("Klaster", k, v)

    # Kecocokan klaster dengan pola asal data simulasi (hanya untuk pengecekan)
    cek = pd.crosstab(km.labels_, df.loc[X_train.index, "pola_asal"])
    print("\nKlaster vs pola asal (cek):")
    print(cek)

    joblib.dump(dt, MODEL_DIR / "dt_model.joblib")
    joblib.dump(km, MODEL_DIR / "kmeans_model.joblib")
    joblib.dump(scaler, MODEL_DIR / "scaler.joblib")
    (MODEL_DIR / "klaster_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    (MODEL_DIR / "versi.txt").write_text(
        f"python {sys.version.split()[0]}\nscikit-learn {sklearn.__version__}\n"
    )
    print("\nModel tersimpan di folder model/")


if __name__ == "__main__":
    main()