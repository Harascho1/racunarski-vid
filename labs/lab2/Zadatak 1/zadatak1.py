from pathlib import Path

import cv2
import numpy as np

ULAZ = Path(__file__).resolve().parent
IZLAZ = ULAZ / "izlaz"
IZLAZ.mkdir(exist_ok=True)


def ucitaj_sivu(ime):
    img = cv2.imread(str(ULAZ / ime))
    if img is None:
        raise FileNotFoundError(ULAZ / ime)
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


def ekvalizacija_lut(slika):
    histogram = np.bincount(slika.ravel(), minlength=256)
    kumulativni = np.cumsum(histogram / slika.size)
    return np.floor(255 * kumulativni + 0.5)


def histogram_matching(ulaz, referentna):
    T = ekvalizacija_lut(ulaz)
    G = ekvalizacija_lut(referentna)

    lut = np.zeros(256, np.uint8)
    for r in range(256):
        lut[r] = np.argmin(np.abs(G - T[r]))
    return lut[ulaz]


ulaz = ucitaj_sivu("ulazna.png")
referentna = ucitaj_sivu("referentna.jfif")

izlaz = histogram_matching(ulaz, referentna)
cv2.imwrite(str(IZLAZ / "rezultat.png"), izlaz)
print("srednja vrednost ulaz / referentna / izlaz:",
      ulaz.mean().round(1), referentna.mean().round(1), izlaz.mean().round(1))
