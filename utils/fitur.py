import numpy as np

FITUR = ["T1", "T2", "T3", "T4", "T5"]


def fitur_kmeans(skor):
    """Skor 5 topik -> skor dikurangi rata-rata siswa itu sendiri (pola relatif)."""
    x = np.asarray(skor, dtype=float)
    if x.ndim == 1:
        x = x.reshape(1, -1)
    return x - x.mean(axis=1, keepdims=True)