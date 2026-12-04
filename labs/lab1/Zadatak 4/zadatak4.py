"""
Lab 1 - Zadatak 4: uklanjanje periodičnog šuma (notch filtriranje u frekvenciji).

Periodični šum = sinusne pruge preko slike. Jedna sinusoida u frekventnom domenu
je PAR svetlih tačaka simetričnih oko centra: (u,v) i (-u,-v).
Ako te tačke postavimo na 0, sinusoida nestaje, a ostatak slike ostaje.

Algoritam (radi AUTOMATSKI za svih 5 slika, bez ručnog upisivanja koordinata):
  1. F = fftshift(FFT(slika))           -- nulta frekvencija u centru
  2. S = log(1 + |F|)                   -- log jer je opseg ogroman
  3. pozadina = lokalni prosek od S (box filter 15x15)
  4. D = S - pozadina                   -- koliko je tačka svetlija od okoline
  5. vrh = D > PRAG  i  dalje od centra od R_CENTAR
     (centar = niske frekvencije = sama slika, NE diramo ga!)
  6. vrhove proširimo malo (dilatacija) i postavimo F na 0 tamo
  7. ifftshift, IFFT, realni deo -> slika bez šuma

Zašto PRAG = 2.2:  D je u log-domenu, pa D > 2.2 znači |F| > e^2.2 ≈ 9x jače
od okoline. Na ovim slikama šumni vrhovi imaju D ≈ 2.8-6.3 (16x-540x), a
najjača "prava" tačka slike ima D ≈ 1.6 (5x) -> prag je sigurno između.

Pokretanje:  python zadatak4.py          (sve slike)
             python zadatak4.py 3        (samo slika_3)
"""

import sys
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent  # folder "Zadatak 4", tu su i slike
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

PRAG = 2.2  # koliko (u log-domenu) vrh mora biti iznad lokalnog proseka
R_CENTAR = 6  # radijus oko centra koji ne diramo (niske frekvencije = sadržaj slike)
R_NOTCH = 2  # koliko širimo svaki pronađeni vrh


def ukloni_periodicni_sum(img):
    M, N = img.shape
    F = np.fft.fftshift(np.fft.fft2(img.astype(np.float64)))
    S = np.log1p(np.abs(F)).astype(np.float32)

    pozadina = cv2.blur(S, (15, 15))
    D = S - pozadina

    yy, xx = np.mgrid[:M, :N]
    rastojanje = np.hypot(yy - M // 2, xx - N // 2)
    vrhovi = (D > PRAG) & (rastojanje > R_CENTAR)

    jezgro = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, (2 * R_NOTCH + 1, 2 * R_NOTCH + 1)
    )
    maska = cv2.dilate(vrhovi.astype(np.uint8), jezgro) > 0

    F_filt = F.copy()
    F_filt[maska] = 0
    rez = np.real(np.fft.ifft2(np.fft.ifftshift(F_filt)))

    koord = [(int(y - M // 2), int(x - N // 2)) for y, x in zip(*np.nonzero(vrhovi))]
    return np.clip(rez, 0, 255).astype(np.uint8), S, maska, koord


def obradi(i):
    img = cv2.imread(str(ULAZ / f"slika_{i}.png"), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(ULAZ / f"slika_{i}.png")
    rez, S, maska, koord = ukloni_periodicni_sum(img)
    print(f"slika_{i}: pronađeni vrhovi (v, u) u odnosu na centar: {koord}")
    cv2.imwrite(str(IZLAZ / f"z4_slika_{i}_filtrirana.png"), rez)

    S_rez = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(rez.astype(np.float64)))))
    # dst = np.zeros_like(S) umesto None: radi isto, ali pyright (Neovim) ne prijavljuje grešku
    spektar_sa_maskom = cv2.cvtColor(
        cv2.normalize(S, np.zeros_like(S), 0, 255, cv2.NORM_MINMAX).astype(np.uint8),
        cv2.COLOR_GRAY2RGB,
    )
    # zaokruži pronađene vrhove crvenom da se vide (tačke su samo 1 piksel)
    for v, u in koord:
        cv2.circle(
            spektar_sa_maskom,
            (u + img.shape[1] // 2, v + img.shape[0] // 2),
            8,
            (255, 0, 0),
            2,
        )
    return img, spektar_sa_maskom, S_rez, rez


def main():
    indeksi = [int(a) for a in sys.argv[1:]] or list(range(5))
    fig, ax = plt.subplots(
        len(indeksi), 4, figsize=(16, 4 * len(indeksi)), squeeze=False
    )
    for red, i in enumerate(indeksi):
        img, spektar, S_rez, rez = obradi(i)
        ax[red, 0].imshow(img, cmap="gray")
        ax[red, 0].set_title(f"slika_{i} (ulaz)")
        ax[red, 1].imshow(spektar)
        ax[red, 1].set_title("log|F| + pronađeni vrhovi")
        ax[red, 2].imshow(S_rez, cmap="gray")
        ax[red, 2].set_title("log|F| posle notch-a")
        ax[red, 3].imshow(rez, cmap="gray")
        ax[red, 3].set_title("rezultat")
        for a in ax[red]:
            a.axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / "z4_pregled.png", dpi=90)
    print("Sačuvano u:", IZLAZ)
    plt.show()


if __name__ == "__main__":
    main()
