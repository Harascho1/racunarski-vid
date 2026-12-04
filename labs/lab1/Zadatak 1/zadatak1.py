from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent  # folder "Zadatak 1", tu su i slike
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)


def ucitaj(ime):
    img = cv2.imread(str(ULAZ / ime))
    if img is None:
        raise FileNotFoundError(ULAZ / ime)
    return img


def prikazi(red, original, rezultat, naslov_rezultata):
    plt.subplot(3, 2, 2 * red + 1)
    plt.imshow(cv2.cvtColor(original, cv2.COLOR_BGR2RGB))
    plt.axis("off")

    plt.subplot(3, 2, 2 * red + 2)
    plt.imshow(cv2.cvtColor(rezultat, cv2.COLOR_BGR2RGB))
    plt.title(naslov_rezultata)
    plt.axis("off")


def main():
    plt.figure(figsize=(12, 15))

    slika1 = ucitaj("slika 1.png")
    rez1 = cv2.GaussianBlur(slika1, (9, 9), 2.0)
    cv2.imwrite(str(IZLAZ / "z1_slika1_gauss.png"), rez1)
    prikazi(0, slika1, rez1, "Gausov filter 9x9, σ=2")

    slika2 = ucitaj("slika 2.png")
    rez2 = cv2.medianBlur(slika2, 5)
    cv2.imwrite(str(IZLAZ / "z1_slika2_median.png"), rez2)
    prikazi(1, slika2, rez2, "medijan 5x5")

    slika3 = ucitaj("slika 3.png")
    rez3 = cv2.medianBlur(slika3, 5)

    mutna = cv2.medianBlur(rez3, 51)
    razlika = cv2.absdiff(
        cv2.cvtColor(rez3, cv2.COLOR_BGR2GRAY), cv2.cvtColor(mutna, cv2.COLOR_BGR2GRAY)
    )
    maska = (razlika > 50).astype(np.uint8)
    maska = cv2.dilate(maska, np.ones((7, 7), np.uint8))
    rez3[maska > 0] = mutna[maska > 0]
    cv2.imwrite(str(IZLAZ / "z1_slika3_median.png"), rez3)
    prikazi(2, slika3, rez3, "medijan 5 + zakrpa mrlja")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
