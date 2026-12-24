from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent
IZLAZ = ULAZ / "izlaz"
IZLAZ.mkdir(exist_ok=True)


def ucitaj(ime):
    img = cv2.imread(str(ULAZ / ime))
    if img is None:
        raise FileNotFoundError(ULAZ / ime)
    return img


def siva(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)


slika1 = ucitaj("slika 1.png")
rez1 = cv2.GaussianBlur(slika1, (9, 9), 2)

slika2 = ucitaj("slika 2.png")
rez2 = cv2.medianBlur(slika2, 5)

slika3 = ucitaj("slika 3.png")
rez3 = cv2.medianBlur(slika3, 5)
mutna = cv2.medianBlur(rez3, 51)
mrlje = (cv2.absdiff(siva(rez3), siva(mutna)) > 50).astype(np.uint8)
mrlje = cv2.dilate(mrlje, np.ones((7, 7), np.uint8))
rez3[mrlje > 0] = mutna[mrlje > 0]

cv2.imwrite(str(IZLAZ / "z1_slika1_gauss.png"), rez1)
cv2.imwrite(str(IZLAZ / "z1_slika2_median.png"), rez2)
cv2.imwrite(str(IZLAZ / "z1_slika3_median.png"), rez3)

paneli = [
    (slika1, "slika 1: Gausov šum"), (rez1, "Gausov filter 9x9, σ=2"),
    (slika2, "slika 2: so i biber"), (rez2, "medijan 5x5"),
    (slika3, "slika 3: gust so i biber + mrlje"), (rez3, "medijan 5x5 + zakrpljene mrlje"),
]
plt.figure(figsize=(12, 15))
for i, (img, naslov) in enumerate(paneli):
    plt.subplot(3, 2, i + 1)
    plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    plt.title(naslov)
    plt.axis("off")
plt.show()
