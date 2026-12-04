"""
Ručni primeri sa računskih vežbi (ono što može doći na TEST) -- korak po korak,
i provera numpy/OpenCV-om da je ručni račun tačan.

Pokretanje:  python primeri_racunske.py
"""
import cv2
import numpy as np

np.set_printoptions(suppress=True, precision=3)


def naslov(t):
    print("\n" + "=" * 70 + f"\n{t}\n" + "=" * 70)


# ----------------------------------------------------------------------------
naslov("1) 2D DFT 2x2 (termin 2, slajdovi 9-14)")
# F(u,v) = sum_x sum_y f(x,y) * e^{-j2π(ux/M + vy/N)},  M=N=2
# Za M=N=2 eksponent je e^{-jπ(ux+vy)}, a e^{-jπk} je +1 za parno k, -1 za neparno.
# => F(u,v) = sum f(x,y) * (-1)^(ux+vy)   -- samo sabiranje i oduzimanje!
f = np.array([[1, 2],
              [3, 4]])
M, N = f.shape
F = np.zeros((M, N), dtype=complex)
for u in range(M):
    for v in range(N):
        clanovi = []
        for x in range(M):
            for y in range(N):
                e = np.exp(-2j * np.pi * (u * x / M + v * y / N))
                F[u, v] += f[x, y] * e
                clanovi.append(f"{f[x, y]}·({e.real:+.0f})")
        print(f"F({u},{v}) = " + " + ".join(clanovi) + f" = {F[u, v].real:.0f}")
print("Ručno:\n", F.real)
print("np.fft.fft2:\n", np.fft.fft2(f).real)
print("NAPOMENA: na poslednjem slajdu piše F(1,0), a zapravo se računa F(1,1) (greška u slajdu).")
print("Zapamti: F(0,0) = ZBIR svih piksela (= M·N · srednja vrednost) -> 'DC komponenta'.")


# ----------------------------------------------------------------------------
naslov("2) 1D diskretna konvolucija  (f*g)[n] = sum_k f[k] g[n-k]")
f1 = np.array([1, 2, 3])
g1 = np.array([1, 1])
# ručno: obrni g, klizi preko f, množi i saberi
# n=0: 1·1           = 1
# n=1: 1·1 + 2·1     = 3
# n=2: 2·1 + 3·1     = 5
# n=3: 3·1           = 3
print("f =", f1, " g =", g1, " -> f*g =", np.convolve(f1, g1), "(dužina = 3+2-1 = 4)")


# ----------------------------------------------------------------------------
naslov("3) 2D konvolucija sa slajda 'Кернел' (I * K)")
I = np.array([[0, 1, 1, 1, 0, 0, 0],
              [0, 0, 1, 1, 1, 0, 0],
              [0, 0, 0, 1, 1, 1, 0],
              [0, 0, 0, 1, 1, 0, 0],
              [0, 0, 1, 1, 0, 0, 0],
              [0, 1, 1, 0, 0, 0, 0],
              [1, 1, 0, 0, 0, 0, 0]])
K = np.array([[1, 0, 1],
              [0, 1, 0],
              [1, 0, 1]])
# "valid" konvolucija: kernel staje ceo u sliku -> izlaz (7-3+1) x (7-3+1) = 5x5
izlaz = np.zeros((5, 5), dtype=int)
for i in range(5):
    for j in range(5):
        izlaz[i, j] = np.sum(I[i:i + 3, j:j + 3] * K[::-1, ::-1])  # konvolucija = obrnut kernel
print("I * K =\n", izlaz)
print("Primer polja (0,3) (zeleno na slajdu): prozor\n", I[0:3, 3:6], "\n·K, sabrano =", izlaz[0, 3])
print("K je simetričan pa je obrtanje nebitno; inače konvolucija ≠ korelacija (cv2.filter2D radi KORELACIJU!)")


# ----------------------------------------------------------------------------
naslov("4) Box, Gausov i Medijan filter na istoj 3x3 okolini (slajd 'Медијан филтар')")
okolina = np.array([[38, 17, 91],
                    [14, 66, 5],
                    [29, 111, 42]])
box = np.ones((3, 3)) / 9
gaus = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]]) / 16
print("okolina:\n", okolina)
print(f"Box   (prosek)       = {okolina.sum()}/9 = {np.sum(okolina * box):.3f}")
print(f"Gaus  (1/16 kernel)  = {np.sum(okolina * gaus * 16):.0f}/16 = {np.sum(okolina * gaus):.3f}")
print(f"Medijan              = sortirano {sorted(okolina.ravel().tolist())} -> sredina = {np.median(okolina):.0f}")
print("Ključno: medijan je NELINEARAN (median(a+b) ≠ median(a)+median(b)), box i Gaus su LINEARNI.")
a = np.array([0, 0, 1]); b = np.array([1, 0, 0])
print(f"   dokaz: median({a}+{b}) = {np.median(a + b):.0f},  median(a)+median(b) = {np.median(a) + np.median(b):.0f}")


# ----------------------------------------------------------------------------
naslov("5) Teorema o konvoluciji na malom primeru")
f2 = np.array([[1, 2], [3, 4]], dtype=float)
h2 = np.array([[0.5, 0.5], [0, 0]])  # usrednjavanje dva susedna piksela u redu
# kružna (ciklična) konvolucija 2x2 direktno:
kruzna = np.zeros((2, 2))
for x in range(2):
    for y in range(2):
        for k in range(2):
            for l in range(2):
                kruzna[x, y] += f2[k, l] * h2[(x - k) % 2, (y - l) % 2]
preko_fft = np.real(np.fft.ifft2(np.fft.fft2(f2) * np.fft.fft2(h2)))
print("direktna kružna konvolucija:\n", kruzna)
print("IFFT( FFT(f)·FFT(h) ):\n", preko_fft)


# ----------------------------------------------------------------------------
naslov("6) Ekvalizacija histograma (termin 3 -> to je za LAB 2, ali je dobar primer)")
Ih = np.array([[0, 0, 1],
               [1, 1, 2],
               [2, 3, 3]])
L = 8
n_k = np.bincount(Ih.ravel(), minlength=L)
p = n_k / Ih.size
C = np.cumsum(p)
s = np.floor((L - 1) * C + 0.5).astype(int)  # round(z) = floor(z + 1/2)
print("r_k :", np.arange(L))
print("n_k :", n_k)
print("C_k :", [f"{round(c * 9)}/9" for c in C])
print("s_k :", s)
print("nova slika:\n", s[Ih])
