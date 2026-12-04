from pathlib import Path

import cv2
import numpy as np

ULAZ = Path(__file__).resolve().parent  # folder "Zadatak 1", tu su i slike
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)


def histogram(slika, L=256):
    return np.bincount(slika.ravel(), minlength=L)


def kumulativni(hist):
    p = hist / hist.sum()
    return np.cumsum(p)


def ekvalizacija_lut(slika, L=256):
    c = kumulativni(histogram(slika, L))
    return np.floor((L - 1) * c + 0.5).astype(np.int64)


def histogram_matching(ulaz, referentna, L=256):
    t = ekvalizacija_lut(ulaz, L)
    g = ekvalizacija_lut(referentna, L)

    razlika = np.abs(g[np.newaxis, :] - t[:, np.newaxis])
    lut = np.argmin(razlika, axis=1)

    izlaz = lut[ulaz]
    return izlaz.astype(np.uint8)

def ucitaj_sivu(ime):
    img = cv2.imread(str(ULAZ / ime))
    if img is None:
        raise FileNotFoundError(ULAZ / ime)
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def razlika_cdf(a, b):
    return np.abs(kumulativni(histogram(a)) - kumulativni(histogram(b))).max()


def main():

    ulaz = ucitaj_sivu("ulazna.png")
    ref = ucitaj_sivu("referentna.jfif")

    izlaz = histogram_matching(ulaz, ref)
    cv2.imwrite(str(IZLAZ / "rezultat.png"), izlaz)

    print("srednja vrednost  ulaz / ref / izlaz:", ulaz.mean().round(1), ref.mean().round(1), izlaz.mean().round(1))


if __name__ == "__main__":
    main()
