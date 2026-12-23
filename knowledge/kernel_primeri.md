# Kernel: katalog i primeri sa kodom

> Uz teoriju iz [kernel.md](kernel.md). Kod koristi samo `cv2`, `numpy`, `matplotlib` (kao na vežbama)
> i funkcije koje postoje i u OpenCV 4.5.5 sa računara u laboratoriji.
> Svi brojevi i ispisi su provereni pokretanjem koda.

Zajednički uvod za sve blokove ispod:

```python
import cv2
import numpy as np

np.set_printoptions(linewidth=150, precision=4, suppress=True)
```

## 1. Kernel = impulsni odziv (provera kodom)

Napravi sliku sa jednim belim pikselom (delta), filtriraj je i pogledaj šta ispadne.
Kernel je **namerno nesimetričan**, da se vidi razlika između korelacije i konvolucije.

```python
delta = np.zeros((7, 7), np.float32)
delta[3, 3] = 1                                   # Dirakov impuls u 2D
K = np.array([[1, 2, 3],
              [4, 5, 6],
              [7, 8, 9]], np.float32)

# filter2D radi KORELACIJU
odziv = cv2.filter2D(delta, -1, K, borderType=cv2.BORDER_CONSTANT)[2:5, 2:5]
print(odziv)                                      # [[9 8 7] [6 5 4] [3 2 1]]
print("okrenut za 180°:", np.array_equal(odziv, K[::-1, ::-1]))   # True

# prava KONVOLUCIJA = filter2D sa okrenutim kernelom
odziv_konv = cv2.filter2D(delta, -1, K[::-1, ::-1], borderType=cv2.BORDER_CONSTANT)[2:5, 2:5]
print("== K:", np.array_equal(odziv_konv, K))                    # True
```

Zaključak: **impulsni odziv konvolucije je kernel, a impulsni odziv korelacije je kernel okrenut za 180°.**
Za simetrične kernele nema razlike.

## 2. Katalog kernela

Svi kernel-i ispod su 3×3. `zbir` je zbir svih elemenata kernela.

| Kernel | Matrica | Zbir | Šta radi |
|---|---|---|---|
| **Identitet** (jedinični impuls) | `[[0,0,0],[0,1,0],[0,0,0]]` | 1 | ništa, vraća istu sliku |
| **Pomeraj** | `[[0,0,0],[0,0,1],[0,0,0]]` | 1 | pomera sliku 1 px **ulevo** (korelacija: `h[m,n] = I[m,n+1]`) |
| **Box (mean)** | `1/9 · [[1,1,1],[1,1,1],[1,1,1]]` | 1 | zamućenje, prosek okoline |
| **Gaus 3×3** | `1/16 · [[1,2,1],[2,4,2],[1,2,1]]` | 1 | zamućenje, bliži pikseli imaju veću težinu |
| **Sobel (x)** | `[[1,0,-1],[2,0,-2],[1,0,-1]]` | **0** | **vertikalne** ivice (transponovan daje horizontalne) |
| **Sharpen** | `2·δ − box` | 1 | izoštravanje: original + (original − zamućen) |
| Medijan | — | — | **nema kernel** (nelinearan) |

Izoštravanje u brojevima: centralni element `2 − 1/9 = 1.8889`, ostalih osam `−1/9 = −0.1111`.

### Identitet i pomeraj

```python
I = np.arange(1, 26, dtype=np.float32).reshape(5, 5)

ident = np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0]], np.float32)
pom   = np.array([[0, 0, 0], [0, 0, 1], [0, 0, 0]], np.float32)

print(np.array_equal(cv2.filter2D(I, -1, ident), I))            # True
r = cv2.filter2D(I, -1, pom, borderType=cv2.BORDER_CONSTANT)
print(I[2], "->", r[2])        # [11 12 13 14 15] -> [12 13 14 15  0]   (ulevo, nula ulazi sa desne ivice)
```

### Box, Gaus i medijan na istoj okolini (slajd „Медијан филтар“)

```python
okolina = np.array([[38, 17, 91],
                    [14, 66, 5],
                    [29, 111, 42]], np.float32)
box  = np.ones((3, 3), np.float32) / 9
gaus = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]], np.float32) / 16

print((okolina * box).sum())      # 45.888... (= 413/9)
print((okolina * gaus).sum())     # 47.375    (= 758/16)
print(np.median(okolina))         # 38.0      (medijan, nema kernel)
print(box.sum(), gaus.sum())      # 1.0 1.0
```

### Izoštravanje (sharpening)

```python
sharp = 2 * ident - box
print(sharp.sum())                                    # ≈ 1.0 (osvetljenost se ne menja)

bl = cv2.filter2D(I, -1, box,   borderType=cv2.BORDER_REPLICATE)
sh = cv2.filter2D(I, -1, sharp, borderType=cv2.BORDER_REPLICATE)
print(np.allclose(sh, 2 * I - bl))                    # True: 2I − blur(I) = I + (I − blur(I))
```

## 3. Gausov kernel u OpenCV-u

⚠️ `cv2.getGaussianKernel(ksize, sigma)` vraća **vektor `ksize × 1`**, a ne matricu.
Ako ga proslediš `filter2D`-u, zamutićeš samo u jednom pravcu. Za pravi 2D kernel pomnoži vektor sa
njegovim transponatom (ova greška je u `examples/Filtering.py`, vidi `lab1_plan_ucenja.md` Blok 4C).

```python
g1 = cv2.getGaussianKernel(5, 1.0)         # oblik (5, 1), zbir 1
print(g1.shape, g1.sum())                  # (5, 1) 1.0 (do na float grešku)
print(g1.ravel())                          # [0.0545 0.2442 0.4026 0.2442 0.0545]

g2 = g1 @ g1.T                             # 2D Gausov kernel 5×5
print(round(float(g2[2, 2]), 3), round(float(g2[0, 0]), 3))   # 0.162 0.003  (centar, ugao)
```

Napomena o brojevima: formula `1/(2πσ²) · e^{−(x²+y²)/(2σ²)}` za σ=1 daje u centru **0.159**
(to je vrednost sa slajda). Kad se diskretni 5×5 kernel **normalizuje na zbir 1**, centar postaje **0.162**.

Ili direktno bez ručnog kernela: `cv2.GaussianBlur(img, (21, 21), 7)`.

**Veličina:** polu-širina ≈ 3σ, pa `ksize ≈ 6σ + 1` (σ=2 → 13×13, σ=5 → 31×31).

## 4. Separabilnost

2D Gaus je isto što i 1D po redovima pa 1D po kolonama.

```python
rng = np.random.default_rng(0)
img = rng.random((40, 40)).astype(np.float32)

r2d  = cv2.filter2D(img, -1, g2, borderType=cv2.BORDER_REFLECT)
rsep = cv2.sepFilter2D(img, -1, g1, g1, borderType=cv2.BORDER_REFLECT)
print(float(np.abs(r2d - rsep).max()))     # ~1.8e-07 (isto do na float grešku)
```

Cena: slika M×N, kernel P×Q → 2D je `M·N·P·Q` operacija, separabilno `M·N·(P+Q)`.
**Ubrzanje `PQ/(P+Q)`**: za 9×9 je 81/18 = **4.5×**.

## 5. Spajanje kernela (asocijativnost)

```python
# 1D: box3 * box3 = [1, 2, 3, 2, 1]
t = np.convolve([1, 1, 1], [1, 1, 1])
print(t)                                   # [1 2 3 2 1]

# 2D: box 3×3 * box 3×3 = 5×5 trouglasti kernel, zbir i dalje 1
k5 = np.outer(t, t) / 81
print(k5 * 81)
# [[1 2 3 2 1]
#  [2 4 6 4 2]
#  [3 6 9 6 3]
#  [2 4 6 4 2]
#  [1 2 3 2 1]]
print(k5.sum())                            # 1.0
```

Gaus * Gaus = Gaus sa **σ√2** (1D provera, σ = 2):

```python
s, n = 2.0, 41
x = np.arange(n) - n // 2
g  = np.exp(-x**2 / (2 * s**2));              g  /= g.sum()
gg = np.exp(-x**2 / (2 * (s * np.sqrt(2))**2)); gg /= gg.sum()
print(float(np.abs(np.convolve(g, g, mode="same") - gg).max()))   # ~1e-14
```

## 6. Kernel i frekventni domen

```python
H = np.fft.fft2(g2, s=(32, 32))            # kernel dopunjen nulama do 32×32
print(float(H[0, 0].real))                 # 1.0: H(0,0) = zbir elemenata kernela
```

Šablon za filtriranje preko FFT-a (Zadatak 2): `F = fft2(slika, s=(P,Q))`, `H = fft2(kernel, s=(P,Q))`,
rezultat `ifft2(F * H)`, pa isecanje sa pomerajem `k // 2` (centar kernela je u `(k//2, k//2)`, a ne u `(0,0)`).
Potpun primer: `labs/lab1/Zadatak 2/zadatak2.py`.

## 7. Medijan nije linearan, pa nema kernel

```python
a = np.array([0, 0, 1.]); b = np.array([1, 0, 0.])
print(np.median(a + b), np.median(a) + np.median(b))   # 1.0 0.0
```

## 8. Šablon: primeni proizvoljan kernel

```python
def primeni(img, kernel, border=cv2.BORDER_REPLICATE):
    """Korelacija slike sa kernelom (kao cv2.filter2D). Za pravu konvoluciju okreni kernel."""
    return cv2.filter2D(img, -1, kernel, borderType=border)

def konvolucija(img, kernel, border=cv2.BORDER_REPLICATE):
    return cv2.filter2D(img, -1, kernel[::-1, ::-1], borderType=border)
```

Za sliku sa 8 bita pazi da izlaz `ddepth=-1` odseca vrednosti na `[0, 255]`. Kod Sobela (zbir 0) koji daje
negativne vrednosti koristi `ddepth=cv2.CV_32F` pa `np.abs(...)`.
