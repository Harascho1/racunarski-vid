"""Pravi knowledge/slike/vrhovi.png (slika uz knowledge/vrhovi.md).

Pokretanje iz korena repoa:  python knowledge/slike/vrhovi_slika.py
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

KOREN = Path(__file__).resolve().parents[2]  # koren repoa
M = N = 512
yy, xx = np.mgrid[:M, :N]


def log_spektar(g):
    return np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(g.astype(np.float64)))))


def podebljaj(s):
    # tačke u spektru su od 1 piksela; samo za prikaz ih proširimo da se vide
    return cv2.dilate(s.astype(np.float32), np.ones((7, 7), np.uint8))


uspravne = 128 + 60 * np.cos(2 * np.pi * 30 * xx / N)                    # (v, u) = (0, 30)
kose = 128 + 60 * np.cos(2 * np.pi * (20 * xx / N + 100 * yy / M))      # (v, u) = (100, 20)

img = cv2.imread(str(KOREN / "labs/lab1/Zadatak 4/slika_0.png"), cv2.IMREAD_GRAYSCALE)
F = np.fft.fftshift(np.fft.fft2(img.astype(np.float64)))
S = np.log1p(np.abs(F)).astype(np.float32)
D = S - cv2.blur(S, (15, 15))
vrhovi = (D > 2.2) & (np.hypot(yy - M // 2, xx - N // 2) > 6)
maska = cv2.dilate(vrhovi.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
F_bez = F.copy()
F_bez[maska] = 0
sum_ = img - np.real(np.fft.ifft2(np.fft.ifftshift(F_bez)))             # ono što je zadatak4 izbacio

redovi = [
    ("A) uspravne pruge, 30 po širini", uspravne, podebljaj(log_spektar(uspravne)),
     "spektar A: centar + par (0, ±30)"),
    ("B) kose pruge (isečak 128×128)", kose[:128, :128], podebljaj(log_spektar(kose)),
     "spektar B: centar + par ±(100, 20)"),
    ("C) šum izbačen iz slika_0 (isečak 128×128)", sum_[:128, :128], podebljaj(log_spektar(sum_)),
     "spektar C: 2 para = 4 vrha"),
    ("D) slika_0 = slika + šum C", img, S, "spektar D: oblak slike + 4 vrha (crveno)"),
]
fig, ax = plt.subplots(4, 2, figsize=(9, 17))
for r, (t1, levo, desno, t2) in enumerate(redovi):
    ax[r, 0].imshow(levo, cmap="gray")
    ax[r, 0].set_title(t1)
    ax[r, 1].imshow(desno, cmap="gray")
    ax[r, 1].set_title(t2)
for v, u in np.argwhere(vrhovi) - [M // 2, N // 2]:
    ax[3, 1].add_patch(plt.Circle((u + N // 2, v + M // 2), 12, color="red", fill=False, lw=1.5))
for a in ax.ravel():
    a.axis("off")
fig.text(0.5, 0.005, "Tačke u spektrima A–C su podebljane (7×7) samo da bi se videle; stvarno su po 1 piksel.",
         ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.01, 1, 1))
fig.savefig(Path(__file__).with_name("vrhovi.png"), dpi=80)
print("sačuvano:", Path(__file__).with_name("vrhovi.png"))
