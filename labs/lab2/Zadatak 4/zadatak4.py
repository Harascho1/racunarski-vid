from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "ulazna slika.png"
IZLAZ = ULAZ.parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

MIN_IVICA = 40  # kraći komadi ivica se brišu
ZASICENOST = 1.4
KORAK = 7  # razmak halftone tačaka


def kvantizacija(img):
    return img // 32 * 32 + 16


def nacrtaj_ivice(img, ivice):
    debele = cv2.dilate(ivice, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    img[debele > 0] = 0


def ocisti_ivice(ivice):
    n, oznake, statistika, _ = cv2.connectedComponentsWithStats(ivice)
    for i in range(1, n):
        if statistika[i, cv2.CC_STAT_AREA] < MIN_IVICA:
            ivice[oznake == i] = 0


def pojacaj_zasicenost(img):
    h, s, v = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2HSV))
    s = np.clip(s * ZASICENOST, 0, 255).astype(np.uint8)
    return cv2.cvtColor(cv2.merge([h, s, v]), cv2.COLOR_HSV2BGR)


def halftone(img, siva):
    y, x = np.mgrid[:siva.shape[0], :siva.shape[1]]
    # mreža tačaka zarotirana za 45°; du i dv: udaljenost od centra najbliže tačke
    du = (x + y) / np.sqrt(2) % KORAK - KORAK / 2
    dv = (x - y) / np.sqrt(2) % KORAK - KORAK / 2

    tamnoca = 1 - siva / 255
    poluprecnik = KORAK / 2 * np.sqrt(tamnoca)  # koren: površina tačke raste sa tamnoćom
    tacka = (np.hypot(du, dv) < poluprecnik) & (tamnoca > 0.25)
    img[tacka] = (img[tacka] * 0.6).astype(np.uint8)


img = cv2.imread(str(ULAZ))
if img is None:
    raise FileNotFoundError(ULAZ)

zamucena = cv2.GaussianBlur(img, (5, 5), 1.5)
siva = cv2.cvtColor(zamucena, cv2.COLOR_BGR2GRAY)
glatka = cv2.medianBlur(img, 7)

# osnovna verzija; ivice idu poslednje, inače bi kvantizacija crnu 0 pretvorila u 16
ivice = cv2.Canny(siva, 20, 60, L2gradient=True)
osnovni = kvantizacija(glatka)
nacrtaj_ivice(osnovni, ivice)

# bonus: ivice iz svakog kanala boje, bez sitnih komada, jače boje i halftone
for kanal in cv2.split(zamucena):
    ivice |= cv2.Canny(kanal, 40, 120, L2gradient=True)
ocisti_ivice(ivice)
bonus = kvantizacija(pojacaj_zasicenost(glatka))
halftone(bonus, cv2.medianBlur(siva, 7))
nacrtaj_ivice(bonus, ivice)

cv2.imwrite(str(IZLAZ / "z4_comic_osnovni.png"), osnovni)
cv2.imwrite(str(IZLAZ / "z4_comic_bonus.png"), bonus)

plt.figure(figsize=(18, 5))
for i, (slika, naslov) in enumerate([(img, "ulaz"), (osnovni, "osnovni"), (bonus, "bonus")]):
    plt.subplot(1, 3, i + 1)
    plt.imshow(cv2.cvtColor(slika, cv2.COLOR_BGR2RGB))
    plt.title(naslov)
    plt.axis("off")
plt.show()
