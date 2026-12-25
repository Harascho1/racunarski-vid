from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "primer.png"
IZLAZ = ULAZ.parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

img = cv2.imread(str(ULAZ), cv2.IMREAD_GRAYSCALE)
if img is None:
    raise FileNotFoundError(ULAZ)

F = np.fft.fft2(img)
amplituda = np.abs(F)
faza = np.angle(F)

F_zamena = faza * np.exp(1j * amplituda)
zamenjena = np.abs(np.fft.ifft2(F_zamena))

zamenjena -= zamenjena.min()
rez = (255 * zamenjena / zamenjena.max()).astype(np.uint8)
vidljivo = cv2.equalizeHist(rez)  # rez je skoro crn: samo par piksela je jako svetlo
cv2.imwrite(str(IZLAZ / "z3_zamena_amp_faza.png"), rez)
cv2.imwrite(str(IZLAZ / "z3_zamena_amp_faza_ekvalizovano.png"), vidljivo)

plt.figure(figsize=(12, 6))
for i, (slika, naslov) in enumerate([(img, "original"), (vidljivo, "zamenjene amplituda i faza")]):
    plt.subplot(1, 2, i + 1)
    plt.imshow(slika, cmap="gray")
    plt.title(naslov)
    plt.axis("off")
plt.show()
