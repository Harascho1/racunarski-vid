"""
Lab 1 - Zadatak 1: uklanjanje šuma odgovarajućim filterom.

Ideja: prvo POGLEDAJ sliku i prepoznaj tip šuma, pa izaberi filter.
  slika 1 -> sitno "zrnasto" po celoj slici  = Gausov (aditivni) šum -> Gausov filter
  slika 2 -> retke crne i bele tačkice       = So-i-biber (impulsni) šum -> Medijan filter
  slika 3 -> gusto + veće mrlje               = jak impulsni šum -> veći medijan / adaptivno

Pokretanje:  python zadatak1.py
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent  # folder "Zadatak 1", tu su i slike
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)


def ucitaj(ime):
    img = cv2.imread(str(ULAZ / ime))  # BGR, uint8
    if img is None:
        raise FileNotFoundError(ULAZ / ime)
    return img


# ---------------------------------------------------------------- slika 1
# Gausov šum: svaki piksel je malo pomeren gore/dole (normalna raspodela).
# Usrednjavanje okoline ga smanjuje. Gausov filter je bolji od box filtera jer
# bliži pikseli imaju veću težinu, pa manje razmazuje ivice.
def filtriraj_slika1(img):
    return cv2.GaussianBlur(img, ksize=(9, 9), sigmaX=2.0)
    # return cv2.medianBlur(img, 5)


# BONUS (filter koji nije rađen na vežbama): Non-Local Means.
# Usrednjava piksele koji imaju SLIČNU OKOLINU (ne samo bliske), pa čuva ivice.
def filtriraj_slika1_bonus(img):
    return cv2.fastNlMeansDenoisingColored(
        img, None, h=10, hColor=10, templateWindowSize=7, searchWindowSize=21
    )


# ---------------------------------------------------------------- slika 2
# So-i-biber šum: pojedinačni pikseli su ekstremno svetli/tamni (outlieri).
# Prosek bi ih samo "razmazao", a medijan ih potpuno izbaci jer ekstremne
# vrednosti nakon sortiranja završe na krajevima niza, a ne u sredini.
def filtriraj_slika2(img):
    return cv2.medianBlur(img, 5)  # tačkice su 2-3 px, pa je 5x5 dovoljno


# ---------------------------------------------------------------- slika 3
# Isti tip šuma, ali mnogo gušći i sa mrljama do ~20 px.
# (a) Osnovno rešenje (filter sa vežbi): veći medijan. Uklanja skoro sve,
#     ali najveće mrlje ostaju i slika postaje "akvarelna".
def filtriraj_slika3_median(img):
    return cv2.medianBlur(cv2.medianBlur(img, 5), 9)


# (b) Bolje rešenje (adaptivno): menjamo SAMO piksele koji su šum.
#     1) referenca = veliki medijan (šum skoro nestane, ali je mutno)
#     2) piksel je šum ako mnogo odstupa od reference -> maska
#     3) maskirane piksele popunimo iz okoline (inpainting), ostali ostaju netaknuti
#     Ponovimo 2 puta jer prvi prolaz ne pokupi sve.
def filtriraj_slika3_adaptivno(img):
    rez = img.copy()
    for prag in (40, 30):
        siva = cv2.cvtColor(rez, cv2.COLOR_BGR2GRAY)
        referenca = cv2.medianBlur(siva, 31)
        maska = (cv2.absdiff(siva, referenca) > prag).astype(np.uint8) * 255
        maska = cv2.dilate(
            maska, np.ones((3, 3), np.uint8)
        )  # uhvati i meke ivice tačaka
        rez = cv2.inpaint(rez, maska, 5, cv2.INPAINT_TELEA)
    return cv2.medianBlur(rez, 3)


def prikazi(redovi, ime_fajla):
    fig, ose = plt.subplots(
        len(redovi), len(redovi[0]), figsize=(5 * len(redovi[0]), 5 * len(redovi))
    )
    ose = np.atleast_2d(ose)
    for i, red in enumerate(redovi):
        for j, (naslov, img) in enumerate(red):
            ose[i, j].imshow(
                cv2.cvtColor(img, cv2.COLOR_BGR2RGB), interpolation="nearest"
            )
            ose[i, j].set_title(naslov)
            ose[i, j].axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / ime_fajla, dpi=110)


def main():
    s1, s2, s3 = ucitaj("slika 1.png"), ucitaj("slika 2.png"), ucitaj("slika 3.png")

    r1 = filtriraj_slika1(s1)
    r1b = filtriraj_slika1_bonus(s1)
    r2 = filtriraj_slika2(s2)
    r3a = filtriraj_slika3_median(s3)
    r3b = filtriraj_slika3_adaptivno(s3)

    for ime, img in [
        # početne (zašumljene) slike u punoj rezoluciji, za poređenje sa rezultatima
        ("z1_slika1_original.png", s1),
        ("z1_slika2_original.png", s2),
        ("z1_slika3_original.png", s3),
        ("z1_slika1_gauss.png", r1),
        ("z1_slika1_nlm_bonus.png", r1b),
        ("z1_slika2_median.png", r2),
        ("z1_slika3_median.png", r3a),
        ("z1_slika3_adaptivno.png", r3b),
    ]:
        cv2.imwrite(str(IZLAZ / ime), img)

    prikazi(
        [
            [
                ("slika 1 - Gausov šum", s1),
                ("Gausov filter 9x9, σ=2", r1),
                ("BONUS: Non-Local Means", r1b),
            ],
            [
                ("slika 2 - so i biber", s2),
                ("Medijan 5x5", r2),
                ("Box 5x5 - LOŠE: tačke se razmažu", cv2.blur(s2, (5, 5))),
            ],
            [
                ("slika 3 - jak impulsni šum", s3),
                ("Medijan 5 pa 9", r3a),
                ("Adaptivno: maska + inpaint", r3b),
            ],
        ],
        "z1_pregled.png",
    )
    print("Sačuvano u:", IZLAZ)
    plt.show()


if __name__ == "__main__":
    main()
