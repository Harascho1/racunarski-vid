# Šalabahter: pisanje koda na labu

> Za lab računare: PyCharm, `opencv-contrib-python==4.5.5.62`, samo `cv2`, `numpy`, `matplotlib`.
> Svaki kod i svaka poruka greške ovde su pokrenuti na **OpenCV 4.5.5** (kao na labu) i na 5.0.0.
> Putanje su relativne u odnosu na `labs/lab1/`.

## 1. Kostur svake skripte

```python
import cv2
import numpy as np
import matplotlib.pyplot as plt

img = cv2.imread("Zadatak 1/slika 1.png")              # BGR, uint8, (visina, širina, 3)
if img is None:                                       # imread NE baca grešku, vrati None
    raise FileNotFoundError("proveri putanju")
siva = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)          # (visina, širina)
print(img.shape, img.dtype, img.min(), img.max())     # UVEK prvo pogledaj šta imaš

rez = cv2.GaussianBlur(img, (9, 9), 2)

plt.figure(figsize=(10, 5))
plt.subplot(1, 2, 1)
plt.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))      # boja: BGR -> RGB
plt.title("ulaz")
plt.subplot(1, 2, 2)
plt.imshow(cv2.cvtColor(rez, cv2.COLOR_BGR2RGB))
plt.title("rezultat")
plt.show()
```

## 2. Sedam pravila

1. **Prvo pogledaj šta imaš:** `print(x.shape, x.dtype, x.min(), x.max())`. Polovina grešaka se vidi odmah.
2. **Računaj u float, vrati u uint8 preko `clip`.**
   ```
   np.uint8(200) + np.uint8(100)                   → 44          (prelije se)
   cv2.add(a, b) na uint8 slikama                  → 255         (zasiti se)
   np.array([-1., 255.7, 300.]).astype(np.uint8)   → [255 255 44] (smeće)
   np.clip(x, 0, 255).astype(np.uint8)             → [0 255 255]  (ispravno)
   ```
3. **NumPy je [y, x], OpenCV je (x, y).**
   - `img.shape` = `(visina, širina)` ili `(visina, širina, 3)`, a `img[red, kolona]`.
   - `cv2.resize(img, (širina, visina))`: `cv2.resize(siva, (60, 10)).shape` je `(10, 60)`.
   - `cv2.circle(img, (x, y), r, 255, -1)`: centar `(15, 2)` je red 2, kolona 15.
4. **BGR, ne RGB.** `imread` daje BGR, a `plt.imshow` očekuje RGB, pa ide `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`.
   Za sivu sliku dodaj `cmap="gray"`.
5. **`plt.imshow` sam razvlači kontrast sive slike.** Slika sa vrednostima 100–150 prikaže se kao crno–bela.
   Za poštena poređenja: `plt.imshow(siva, cmap="gray", vmin=0, vmax=255)`. Za spektar **ne** stavljaj `vmin`/`vmax`.
6. **OpenCV na 4.5.5 ne prima bool ni kompleksne nizove.**
   - Maska: `(x > T).astype(np.uint8) * 255`.
   - Rezultat FFT-a: prvo `np.real(...)` ili `np.abs(...)`.
   - Za NumPy indeksiranje maska je bool: `img[maska > 0] = 0`.
7. **`cv2.filter2D(img, -1, k)` na uint8 odseca sve van 0..255.** Kod kernela sa negativnim brojevima (Sobel, oštrenje)
   negativne vrednosti postanu 0. Koristi `cv2.filter2D(img, cv2.CV_64F, k)`.
   Usput, `filter2D` radi **korelaciju**: na impulsu vrati kernel okrenut za 180°.
   Za pravu konvoluciju okreni kernel sam: `cv2.flip(k, -1)`.

## 3. Funkcije: argumenti i zamke

| Poziv | Zapamti |
|---|---|
| `cv2.imread(p)`, `cv2.imread(p, cv2.IMREAD_GRAYSCALE)` | BGR, uint8. Ako ne nađe fajl, vrati `None` bez greške |
| `cv2.imwrite(p, img)` | daj mu uint8 |
| `cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)` | na slici koja je već siva baca grešku (`'scn' is 1`) |
| `cv2.GaussianBlur(img, (k, k), sigma)` | `k` neparan. `(0, 0)` znači da veličinu izračuna iz `sigma` |
| `cv2.blur(img, (k, k))` | box (mean) filter |
| `cv2.medianBlur(img, k)` | `k` je **int**, ne tuple, i neparan. Za `k > 5` slika mora biti uint8 |
| `cv2.filter2D(img, -1, kernel)` | korelacija. `-1` = isti tip kao ulaz (vidi pravilo 7) |
| `cv2.getGaussianKernel(k, sigma)` | vraća **vektor k×1**. 2D kernel je `g @ g.T` |
| `cv2.bilateralFilter(img, 9, 75, 75)` | zamućuje, a čuva ivice |
| `cv2.fastNlMeansDenoisingColored(img, h=10, hColor=10, templateWindowSize=7, searchWindowSize=21)` | samo slika u boji. Za sivu: `cv2.fastNlMeansDenoising(siva, h=10)` |
| `T, m = cv2.threshold(siva, 127, 255, cv2.THRESH_BINARY)` | vraća **par**. Prag je strogo `>` |
| `cv2.inpaint(img, maska, 3, cv2.INPAINT_TELEA)` | maska uint8, jedan kanal |
| `cv2.dilate(m, np.ones((3, 3), np.uint8))`, `cv2.erode(...)` | `m` uint8 |
| `cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))` | „krug“ 5×5 za `dilate` |
| `cv2.add`, `cv2.subtract`, `cv2.absdiff` | zasićuju: `subtract(10, 20)` = 0, `absdiff(10, 20)` = 10 |
| `cv2.normalize(x, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)` | razvuče vrednosti na 0–255. **Ne** `np.zeros_like(x)` umesto `None`: na OpenCV 4.5.5 (lab) pada kad je `x` rezultat `ifft2` („Layout of the output array dst is incompatible“) |
| `cv2.equalizeHist(siva_uint8)` | razvuče histogram, samo za prikaz |

## 4. FFT recepti (Lab 1, Zadaci 2–4)

Nastavlja se na `siva` iz kostura.

```python
f = siva.astype(np.float64)
F = np.fft.fftshift(np.fft.fft2(f))               # centar (DC) u sredinu
S = np.log1p(np.abs(F))                           # SAMO za prikaz: plt.imshow(S, cmap="gray")
A, faza = np.abs(F), np.angle(F)                  # amplituda, faza (−π..π)
F2 = A * np.exp(1j * faza)                        # spoji nazad (F2 je isto što i F)
g = np.real(np.fft.ifft2(np.fft.ifftshift(F2)))   # ifftshift PRE ifft2
print(np.abs(g - f).max())                        # ~1e-13: dobio si istu sliku nazad

M, N = f.shape
yy, xx = np.mgrid[:M, :N]                         # koordinate svakog piksela
krug = (yy - M // 2) ** 2 + (xx - N // 2) ** 2 <= 50 ** 2   # bool krug, r = 50
niske = np.real(np.fft.ifft2(np.fft.ifftshift(F * krug)))   # idealni NP: zamućena
visoke = np.real(np.fft.ifft2(np.fft.ifftshift(F * ~krug))) # idealni VP: ivice
```

- **`fftshift` na početku, `ifftshift` pre `ifft2`.** Uvek u paru.
- **Menjaš `F`, ne `S`.** Log je samo za gledanje. Brisanje frekvencija je `F[maska] = 0` ili `F * maska`.
- **`np.real` ili `np.abs`?** Ako je spektar ostao simetričan (Z2, Z4, NP/VP), uzmi `np.real`. Ako nije (Z3), uzmi `np.abs`.
- **Centar ne diraj:** `F(0,0)` je prosečna svetlina. Bez njega slika postane tamna.
- **Teorema o konvoluciji (Z2):**
  - `F` i `H` moraju biti iste veličine: `np.fft.fft2(x, s=(M + k - 1, N + k - 1))`.
  - Posle `ifft2` iseci `[k//2 : k//2 + M, k//2 : k//2 + N]`.
- **Slika u boji:** svaki kanal ide posebno, `for c in range(3): ... img[:, :, c]`.

## 5. Lab 1: srž svakog zadatka

| Zadatak | Srž | Kratko rešenje / puno rešenje |
|---|---|---|
| Z1 šum | slika 1 (Gausov šum): `GaussianBlur(9×9, σ=2)`. Slika 2 (so i biber): `medianBlur(5)`. Slika 3: kratko rešenje medijan 5 → 9 → 15, puno rešenje medijan 5 pa krpljenje mrlja medijanom 51. Bonus: NL-means (samo u kratkom i u `zadatak1_staro.py`) | `skripta_izvor/kod/zadatak1.py` / `Zadatak 1/zadatak1.py` |
| Z2 Gaus u frekv. | `kernel = g @ g.T`, `real(ifft2(fft2(img, s) * fft2(kernel, s)))`, pa isecanje | `skripta_izvor/kod/zadatak2.py` / `Zadatak 2/zadatak2.py` |
| Z3 zamena A i faze | `F_novo = faza * np.exp(1j * A)`, `rez = np.abs(np.fft.ifft2(F_novo))`, pa normalizuj | `skripta_izvor/kod/zadatak3.py` / `Zadatak 3/zadatak3.py` |
| Z4 periodični šum | `D = S − blur(S, 15)`, `vrhovi = (D > 2.2) & (r > 6)`, dilate, `F[maska] = 0`, `real(ifft2(ifftshift))` | `skripta_izvor/kod/zadatak4.py` / `Zadatak 4/zadatak4.py`, objašnjenje u [vrhovi.md](vrhovi.md) |

## 6. Vidiš grešku, šta je uzrok

Poruke su prepisane sa OpenCV 4.5.5.

| Vidiš | Uzrok | Popravka |
|---|---|---|
| `'NoneType' object has no attribute 'shape'` | `imread` nije našao fajl | proveri putanju. `import os; print(os.getcwd())` kaže odakle se pokreće |
| `Expected Ptr<cv::UMat> for argument 'mask'` (ili `'src'`, `'inpaintMask'`) | OpenCV je dobio bool ili kompleksan niz | maska: `.astype(np.uint8) * 255`. Spektar: `np.real` ili `np.abs` |
| `ksize.width > 0 && ksize.width % 2 == 1` | paran kernel u `GaussianBlur` | neparan `k` |
| `(ksize % 2 == 1)` u `medianBlur` | paran `k` | neparan `k` |
| `Argument 'ksize' is required to be an integer` | `medianBlur(img, (5, 5))` | `medianBlur(img, 5)` |
| `src.depth() == CV_8U` u `medianBlur` | float slika i `k > 5` | `.astype(np.uint8)` |
| `Invalid number of channels in input image ... 'scn' is 1` | `BGR2GRAY` na slici koja je već siva | proveri `img.shape` |
| `Type of input image should be CV_8UC3 or CV_8UC4!` | `fastNlMeansDenoisingColored` na sivoj slici | `cv2.fastNlMeansDenoising` |
| `'tuple' object has no attribute 'shape'` | `m = cv2.threshold(...)` | `T, m = cv2.threshold(...)` |
| `IndexError: index 255 is out of bounds` | uint8 maska kao NumPy indeks | `img[m > 0]` |
| `ComplexWarning: Casting complex values to real discards the imaginary part` | `.astype` na kompleksnom nizu | prvo `np.real` ili `np.abs` |
| plave ili čudne boje | BGR slika u `plt.imshow` | `cv2.COLOR_BGR2RGB` |
| šare kao šahovska tabla posle IFFT-a | zaboravljen `ifftshift` | `np.fft.ifft2(np.fft.ifftshift(F))` |
| spektar crn, samo tačka u centru | prikazuješ `abs(F)` bez loga | `np.log1p(np.abs(F))` |
| slika tamna posle filtra u frekvenciji | obrisan centar `F(0,0)` | ne diraj centar |
| svetle tačke po tamnom ili obrnuto, posle računa | uint8 se prelio | float + `np.clip` |
