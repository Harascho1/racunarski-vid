"""
Lab 1 - Zadatak 3: zamena amplitude i faze u frekventnom domenu.

Svaki kompleksan broj F(u,v) možemo zapisati polarno:
    F = A · e^(jφ)       A = |F| (amplituda),  φ = arg F (faza)
U numpy-ju:  A = np.abs(F),   φ = np.angle(F)   (φ je u opsegu [-π, π])

Zamena:   F_novo = φ · e^(jA)     (faza postaje amplituda, amplituda postaje faza)
Zatim IFFT i prikaz.

Šta očekivati: rezultat NE liči na original. To je i poenta - pokazuje da
struktura slike (ivice, oblici) "živi" u FAZI, a ne u amplitudi.
Zato skripta dodatno prikazuje i rekonstrukciju samo iz faze i samo iz amplitude.

Napomena: posle zamene spektar više nije Hermitski simetričan
(F(-u,-v) != F*(u,v)), pa IFFT daje kompleksnu sliku -> prikazujemo |.| (moduo).

Pokretanje:  python zadatak3.py
"""
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np

ULAZ = Path(__file__).resolve().parent / "primer.png"
IZLAZ = Path(__file__).resolve().parent / "izlaz"
IZLAZ.mkdir(exist_ok=True)


def u_sliku(x):
    """Normalizuj proizvoljan realan niz na 0..255 da bi mogao da se prikaže."""
    # dst = np.zeros_like(x) umesto None: radi isto, ali pyright (Neovim) ne prijavljuje grešku
    return cv2.normalize(x, np.zeros_like(x), 0, 255, cv2.NORM_MINMAX).astype(np.uint8)


def main():
    img = cv2.imread(str(ULAZ), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(ULAZ)
    f = img.astype(np.float64)

    # 1) u frekventni domen
    F = np.fft.fft2(f)
    A = np.abs(F)       # amplituda
    faza = np.angle(F)  # faza

    # 2) ZAMENA amplitude i faze
    F_zamena = faza * np.exp(1j * A)

    # 3) nazad u prostorni domen
    zamenjena = np.abs(np.fft.ifft2(F_zamena))
    rez = u_sliku(zamenjena)
    # rezultat ima par jako svetlih piksela; log/ekvalizacija da se išta vidi
    rez_vidljivo = cv2.equalizeHist(rez)
    cv2.imwrite(str(IZLAZ / "z3_zamena_amp_faza.png"), rez)
    cv2.imwrite(str(IZLAZ / "z3_zamena_amp_faza_ekvalizovano.png"), rez_vidljivo)

    # DODATNO (za razumevanje): samo faza (A=1) i samo amplituda (φ=0)
    samo_faza = np.real(np.fft.ifft2(np.exp(1j * faza)))
    samo_amplituda = np.real(np.fft.fftshift(np.fft.ifft2(A)))  # shift jer je sve "u uglu"

    # provera: bez zamene, A·e^(jφ) mora vratiti original
    vraceno = np.real(np.fft.ifft2(A * np.exp(1j * faza)))
    print(f"provera F = A·e^(jφ): max greška = {np.abs(vraceno - f).max():.2e}")

    fig, ax = plt.subplots(2, 3, figsize=(15, 9))
    ax[0, 0].imshow(img, cmap="gray"); ax[0, 0].set_title("Original (sivo)")
    ax[0, 1].imshow(np.log1p(np.fft.fftshift(A)), cmap="gray"); ax[0, 1].set_title("Amplituda log|F| (shift)")
    ax[0, 2].imshow(np.fft.fftshift(faza), cmap="gray"); ax[0, 2].set_title("Faza arg F (shift)")
    ax[1, 0].imshow(rez_vidljivo, cmap="gray"); ax[1, 0].set_title("REZULTAT: zamenjene amp. i faza")
    ax[1, 1].imshow(u_sliku(samo_faza), cmap="gray"); ax[1, 1].set_title("Dodatno: samo faza (A=1)")
    ax[1, 2].imshow(u_sliku(np.log1p(np.abs(samo_amplituda))), cmap="gray")
    ax[1, 2].set_title("Dodatno: samo amplituda (φ=0)")
    for a in ax.ravel():
        a.axis("off")
    fig.tight_layout()
    fig.savefig(IZLAZ / "z3_pregled.png", dpi=110)
    print("Sačuvano u:", IZLAZ)
    plt.show()


if __name__ == "__main__":
    main()
