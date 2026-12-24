from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "primer.png"
IZLAZ = ULAZ.parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

K = 31
SIGMA = 5

img = cv2.imread(str(ULAZ))
if img is None:
    raise FileNotFoundError(ULAZ)

g = cv2.getGaussianKernel(K, SIGMA)
kernel = g @ g.T

# dopuna nulama: bez nje se slika "obmotava", pa desna ivica utiče na levu
M, N = img.shape[:2]
P, Q = M + K - 1, N + K - 1
H = np.fft.fft2(kernel, s=(P, Q))

filtrirana = np.zeros(img.shape)
for c in range(3):
    F = np.fft.fft2(img[:, :, c], s=(P, Q))
    puna = np.real(np.fft.ifft2(F * H))  # teorema o konvoluciji
    filtrirana[:, :, c] = puna[K // 2:K // 2 + M, K // 2:K // 2 + N]

# provera: obična konvolucija mora da da isto
konvolucija = cv2.filter2D(img.astype(np.float64), -1, kernel, borderType=cv2.BORDER_CONSTANT)
print("najveća razlika od konvolucije:", np.abs(filtrirana - konvolucija).max())

rez = np.clip(filtrirana, 0, 255).astype(np.uint8)
cv2.imwrite(str(IZLAZ / "z2_gauss_frekvencija.png"), rez)

plt.figure(figsize=(12, 6))
for i, (slika, naslov) in enumerate([(img, "original"), (rez, "Gaus u frekventnom domenu")]):
    plt.subplot(1, 2, i + 1)
    plt.imshow(cv2.cvtColor(slika, cv2.COLOR_BGR2RGB))
    plt.title(naslov)
    plt.axis("off")
plt.show()
