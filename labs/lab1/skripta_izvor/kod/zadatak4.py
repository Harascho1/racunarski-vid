import cv2
import numpy as np
import matplotlib.pyplot as plt


def ukloni_periodicni_sum(img, prag=2.2, r_centar=6):
    M, N = img.shape
    F = np.fft.fftshift(np.fft.fft2(img.astype(np.float64)))  # DC u centar
    S = np.log1p(np.abs(F)).astype(np.float32)                # log|F|

    D = S - cv2.blur(S, (15, 15))         # koliko je tačka jača od okoline
    y, x = np.mgrid[:M, :N]
    van_centra = np.hypot(y - M // 2, x - N // 2) > r_centar
    vrhovi = (D > prag) & van_centra      # svetle tačke = periodični šum

    maska = cv2.dilate(vrhovi.astype(np.uint8), np.ones((5, 5), np.uint8))
    F[maska > 0] = 0                      # NOTCH: ugasi te frekvencije
    rez = np.real(np.fft.ifft2(np.fft.ifftshift(F)))
    return np.clip(rez, 0, 255).astype(np.uint8), S


for i in range(5):
    img = cv2.imread(f"Zadatak 4/slika_{i}.png", cv2.IMREAD_GRAYSCALE)
    rez, S = ukloni_periodicni_sum(img)
    plt.figure(figsize=(12, 4))
    plt.subplot(1, 3, 1)
    plt.imshow(img, cmap="gray", vmin=0, vmax=255)
    plt.title(f"slika_{i}")
    plt.subplot(1, 3, 2)
    plt.imshow(S, cmap="gray")
    plt.title("log|F| (spektar)")
    plt.subplot(1, 3, 3)
    plt.imshow(rez, cmap="gray", vmin=0, vmax=255)
    plt.title("bez šuma")
    plt.show()
