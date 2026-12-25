from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "nebo.png"
IZLAZ = ULAZ.parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

TOPHAT_K = 15  # veće od zvezde (~7 px), manje od planete (~80 px)
PRAG_ZVEZDA = 30
PRAG_VELIKA_TELA = 140  # posle otvaranja su Mesec i planete iznad, a oblaci ispod
PRAG_ZUTO = 14


def elipsa(k):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))


def rekonstrukcija(marker, maska):
    marker = cv2.bitwise_and(marker, maska)
    while True:
        prosiren = cv2.bitwise_and(cv2.dilate(marker, np.ones((3, 3), np.uint8)), maska)
        if np.array_equal(prosiren, marker):
            return marker
        marker = prosiren


def broj_objekata(binarna):
    return cv2.connectedComponents(binarna)[0] - 1  # bez pozadine


img = cv2.imread(str(ULAZ))
if img is None:
    raise FileNotFoundError(ULAZ)
siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# top-hat = siva - otvaranje: ostane samo sitno i svetlo
otvorena = cv2.morphologyEx(siva, cv2.MORPH_OPEN, elipsa(TOPHAT_K))
tophat = cv2.subtract(siva, otvorena)
_, maska = cv2.threshold(tophat, PRAG_ZVEZDA, 255, cv2.THRESH_BINARY)

# krateri na Mesecu liče na zvezde, pa brišemo Mesec i planete
_, velika_tela = cv2.threshold(otvorena, PRAG_VELIKA_TELA, 255, cv2.THRESH_BINARY)
maska[cv2.dilate(velika_tela, elipsa(21)) > 0] = 0

# marker je žut, a ne beo: i žute zvezde imaju beo centar (OpenCV čuva b* + 128)
b = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[:, :, 2]
marker = (b > 128 + PRAG_ZUTO).astype(np.uint8) * 255
zute = rekonstrukcija(marker, maska)
bele = cv2.subtract(maska, zute)

# bele zvezde zaokružene zeleno, žute crveno
oznaceno = img.copy()
for zvezde, boja in [(bele, (0, 255, 0)), (zute, (0, 0, 255))]:
    centri = cv2.connectedComponentsWithStats(zvezde)[3]
    for x, y in centri[1:]:  # centri[0] je pozadina
        cv2.circle(oznaceno, (int(x), int(y)), 7, boja, 1)

cv2.imwrite(str(IZLAZ / "z3_bele_zvezde.png"), bele)
cv2.imwrite(str(IZLAZ / "z3_oznaceno.png"), oznaceno)
print("zvezda:", broj_objekata(maska), " žutih:", broj_objekata(zute), " belih:", broj_objekata(bele))

paneli = [(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), "ulaz"), (tophat, "top-hat"),
          (maska, "maska: sve zvezde"), (bele, "rezultat: bele zvezde")]
plt.figure(figsize=(14, 14))
for i, (slika, naslov) in enumerate(paneli):
    plt.subplot(2, 2, i + 1)
    plt.imshow(slika, cmap="gray")
    plt.title(naslov)
    plt.axis("off")
plt.show()
