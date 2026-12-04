import cv2
import numpy as np
import matplotlib.pyplot as plt

img = cv2.imread("Zadatak 3/primer.png", cv2.IMREAD_GRAYSCALE)

F = np.fft.fft2(img.astype(np.float64))
A = np.abs(F)                          # amplituda |F|
faza = np.angle(F)                     # faza arg F, u opsegu [-pi, pi]

F_novo = faza * np.exp(1j * A)         # ZAMENA: faza -> amplituda, A -> faza
rez = np.abs(np.fft.ifft2(F_novo))     # rezultat je kompleksan -> moduo

rez = cv2.normalize(rez, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
rez = cv2.equalizeHist(rez)            # samo da bi se nešto videlo

plt.subplot(1, 2, 1)
plt.imshow(img, cmap="gray")
plt.title("original")
plt.subplot(1, 2, 2)
plt.imshow(rez, cmap="gray")
plt.title("zamenjene amplituda i faza")
plt.show()
