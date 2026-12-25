from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "coins.png"
IZLAZ = ULAZ.parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

PRAG_CRVENO = 8  # a* bakra je oko 13, a srebra oko 0


def elipsa(k):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))


def rekonstrukcija(marker, maska):
    marker = cv2.bitwise_and(marker, maska)
    while True:
        prosiren = cv2.bitwise_and(cv2.dilate(marker, np.ones((3, 3), np.uint8)), maska)
        if np.array_equal(prosiren, marker):
            return marker
        marker = prosiren


def popuni_rupe(binarna):
    # do prave pozadine se stiže sa ivice slike, a do rupe u novčiću ne
    ivica = np.full_like(binarna, 255)
    ivica[1:-1, 1:-1] = 0
    return 255 - rekonstrukcija(ivica, 255 - binarna)


img = cv2.imread(str(ULAZ))
if img is None:
    raise FileNotFoundError(ULAZ)

# maska: svi novčići, puni
siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
_, sa_rupama = cv2.threshold(siva, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
maska = cv2.morphologyEx(sa_rupama, cv2.MORPH_CLOSE, elipsa(5))
maska = popuni_rupe(maska)
maska = cv2.morphologyEx(maska, cv2.MORPH_OPEN, elipsa(9))

# marker: crvenkasti pikseli (OpenCV čuva a* + 128)
a = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[:, :, 1]
marker = (a > 128 + PRAG_CRVENO).astype(np.uint8) * 255

bakarni = rekonstrukcija(marker, maska)
cv2.imwrite(str(IZLAZ / "z2_bakarni.png"), bakarni)

paneli = [(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), "ulaz"), (sa_rupama, "Otsu prag"), (maska, "maska: puni novčići"),
          (marker, "marker: crvenkasti pikseli"), (bakarni, "rezultat: bakarni")]
plt.figure(figsize=(14, 8))
for i, (slika, naslov) in enumerate(paneli):
    plt.subplot(2, 3, i + 1)
    plt.imshow(slika, cmap="gray")
    plt.title(naslov)
    plt.axis("off")
plt.show()
