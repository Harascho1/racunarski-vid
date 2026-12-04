import cv2
import numpy as np
import matplotlib.pyplot as plt

img = cv2.imread("Zadatak 2/primer.png").astype(np.float64)
M, N = img.shape[:2]

k, sigma = 31, 5
g1 = cv2.getGaussianKernel(k, sigma)     # 1D Gaus: vektor k x 1
kernel = g1 @ g1.T                       # 2D Gaus k x k, zbir = 1

P, Q = M + k - 1, N + k - 1              # dopuna nulama: nema "obmotavanja"
H = np.fft.fft2(kernel, s=(P, Q))        # kernel -> frekventni domen

rez = np.zeros_like(img)
for c in range(3):                       # svaki kanal (B, G, R) posebno
    F = np.fft.fft2(img[:, :, c], s=(P, Q))
    G = F * H                            # TEOREMA O KONVOLUCIJI: f*h <-> F·H
    g = np.real(np.fft.ifft2(G))         # nazad u prostorni domen
    r = k // 2                           # rezultat je pomeren za pola kernela
    rez[:, :, c] = g[r:r + M, r:r + N]   # iseci originalnu veličinu

# provera: isto to konvolucijom u prostoru (razlika treba da bude ~1e-12)
prostor = cv2.filter2D(img, -1, kernel, borderType=cv2.BORDER_CONSTANT)
print("max razlika:", np.abs(rez - prostor).max())

rez = np.clip(rez, 0, 255).astype(np.uint8)
plt.subplot(1, 2, 1)
plt.imshow(cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2RGB))
plt.title("original")
plt.subplot(1, 2, 2)
plt.imshow(cv2.cvtColor(rez, cv2.COLOR_BGR2RGB))
plt.title("Gaus preko FFT")
plt.show()
