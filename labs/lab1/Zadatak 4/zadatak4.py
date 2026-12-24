from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent
IZLAZ = ULAZ / "izlaz"
IZLAZ.mkdir(exist_ok=True)

PRAG = 2.2  # vrh je bar e^2.2 = 9 puta jači od okoline
R_CENTAR = 6  # oko centra je sama slika, to ne diramo

plt.figure(figsize=(12, 20))
for i in range(5):
    ulaz = ULAZ / f"slika_{i}.png"
    img = cv2.imread(str(ulaz), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(ulaz)
    M, N = img.shape

    F = np.fft.fftshift(np.fft.fft2(img))
    S = np.log1p(np.abs(F)).astype(np.float32)

    D = S - cv2.blur(S, (15, 15))
    y, x = np.mgrid[:M, :N]
    rastojanje = np.hypot(y - M // 2, x - N // 2)
    vrhovi = (D > PRAG) & (rastojanje > R_CENTAR)
    print(ulaz.name, "vrhovi (v, u):", (np.argwhere(vrhovi) - [M // 2, N // 2]).tolist())

    jezgro = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    maska = cv2.dilate(vrhovi.astype(np.uint8), jezgro) > 0
    F[maska] = 0

    rez = np.real(np.fft.ifft2(np.fft.ifftshift(F)))
    rez = np.clip(rez, 0, 255).astype(np.uint8)
    cv2.imwrite(str(IZLAZ / f"z4_slika_{i}_filtrirana.png"), rez)

    for k, (slika, naslov) in enumerate([(img, ulaz.name), (S, "log|F| i vrhovi"), (rez, "bez šuma")]):
        plt.subplot(5, 3, 3 * i + k + 1)
        plt.imshow(slika, cmap="gray")
        plt.title(naslov)
        plt.axis("off")
    plt.subplot(5, 3, 3 * i + 2)
    plt.plot(x[vrhovi], y[vrhovi], "ro", fillstyle="none")

plt.savefig(IZLAZ / "z4_pregled.png")
plt.show()
