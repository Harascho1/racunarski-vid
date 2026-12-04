"""
Lab 1 - Zadatak 2: Gausov filter u FREKVENTNOM domenu (teorema o konvoluciji).

Teorema:   f * h   (konvolucija u prostoru)   ==   F · H   (množenje u frekvenciji)

Koraci:
  1. napravi Gausov kernel h (npr. 31x31, σ=5)
  2. F = FFT(slika),  H = FFT(kernel)  -- OBA moraju biti iste veličine (dopuni nulama)
  3. G = F · H                          -- množenje element po element
  4. g = IFFT(G), uzmi realni deo      -- vrati u prostorni domen
  5. iseci na originalnu veličinu i prikaži

Zamka: FFT konvolucija je KRUŽNA (slika se "obmotava" - desna ivica utiče na levu).
Zato sliku i kernel dopunjavamo nulama do (M+k-1) x (N+k-1) -> dobijamo običnu
(linearnu) konvoluciju, isto što i cv2.filter2D sa nulama na ivicama.

Pokretanje:  python zadatak2.py
"""

from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "primer.png"
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)

K_VELICINA = 31  # veličina kernela (neparna)
SIGMA = 5.0  # veća sigma -> jače zamućenje (uži propusni opseg u frekvenciji)


def gausov_kernel(k, sigma):
    g1d = cv2.getGaussianKernel(k, sigma)  # kolona k x 1, suma = 1
    return g1d @ g1d.T  # spoljašnji proizvod -> k x k, suma = 1


def filtriraj_u_frekvenciji(kanal, kernel):
    M, N = kanal.shape
    k = kernel.shape[0]
    P, Q = M + k - 1, N + k - 1  # dopuna nulama -> nema kružne konvolucije

    F = np.fft.fft2(kanal, s=(P, Q))  # s=(P,Q) automatski dopuni nulama
    H = np.fft.fft2(kernel, s=(P, Q))
    G = F * H  # TEOREMA O KONVOLUCIJI
    g = np.real(np.fft.ifft2(G))  # imaginarni deo je ~1e-12 (greška zaokruživanja)

    r = k // 2  # rezultat je pomeren za pola kernela
    return g[r : r + M, r : r + N]


def main():
    img = cv2.imread(str(ULAZ))
    if img is None:
        raise FileNotFoundError(ULAZ)
    img_f = img.astype(np.float64)
    kernel = gausov_kernel(K_VELICINA, SIGMA)

    # slika je u boji -> filtriramo svaki kanal posebno (B, G, R)
    rez = np.dstack([filtriraj_u_frekvenciji(img_f[:, :, c], kernel) for c in range(3)])
    rez_u8 = np.clip(rez, 0, 255).astype(np.uint8)
    cv2.imwrite(str(IZLAZ / "z2_gauss_frekvencija.png"), rez_u8)

    # PROVERA: isto to u prostornom domenu (konvolucija) mora dati isti rezultat
    prostorno = cv2.filter2D(img_f, -1, kernel, borderType=cv2.BORDER_CONSTANT)
    print(
        f"max |frekvencijski - prostorni| = {np.abs(rez - prostorno).max():.2e}  (≈0 znači da je tačno)"
    )

    # vizuelizacija spektara (fftshift pomera nultu frekvenciju u centar, log zbog opsega)
    siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float64)
    F = np.fft.fftshift(np.fft.fft2(siva))
    H = np.fft.fftshift(np.fft.fft2(kernel, s=siva.shape))
    G = F * H

    fig, ax = plt.subplots(2, 3, figsize=(15, 9))
    ax[0, 0].imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    ax[0, 0].set_title("Original")
    ax[0, 1].imshow(kernel, cmap="gray")
    ax[0, 1].set_title(f"Gausov kernel {K_VELICINA}x{K_VELICINA}, σ={SIGMA}")
    ax[0, 2].imshow(cv2.cvtColor(rez_u8, cv2.COLOR_BGR2RGB))
    ax[0, 2].set_title("Rezultat (F·H -> IFFT)")
    ax[1, 0].imshow(np.log1p(np.abs(F)), cmap="gray")
    ax[1, 0].set_title("log|F| - spektar slike")
    ax[1, 1].imshow(np.abs(H), cmap="gray")
    ax[1, 1].set_title("|H| - spektar kernela (opet Gaus!)")
    ax[1, 2].imshow(np.log1p(np.abs(G)), cmap="gray")
    ax[1, 2].set_title("log|F·H| - visoke frekv. ugašene")
    for a in ax.ravel():
        a.axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / "z2_pregled.png", dpi=110)
    print("Sačuvano u:", IZLAZ)
    plt.show()


if __name__ == "__main__":
    main()
