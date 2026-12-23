# Standardna devijacija (σ)

> Računarski vid, računske vežbe, termin 2 (Gausov filter, šum) i frekventni domen.
> Slika uz belešku: [slike/sigma.png](slike/sigma.png), pravi je [slike/sigma_slika.py](slike/sigma_slika.py).

## Kratak odgovor

**Standardna devijacija σ meri koliko su vrednosti rasute oko proseka.** Mala σ znači da su sve vrednosti blizu
proseka, a velika σ da su razbacane daleko od njega.

Slajdovi ne definišu σ (to je pojam iz statistike), nego je koriste na dva mesta:

1. **σ Gausovog filtra** = njegova „širina“. Što je σ veća, to je zamućenje jače (CV02a, str. 8–9).
2. **σ šuma** = jačina šuma u nivoima sive, npr. `np.random.normal(0, σ, oblik)` (Python slajdovi, str. 39).

![σ: krive, pravilo 68–95–99,7, šum, zamućenje](slike/sigma.png)

## Kako se računa

Za vrednosti `x₁ … x_N`:

```
μ  = (x₁ + … + x_N) / N                       srednja vrednost (prosek)
σ² = ((x₁ − μ)² + … + (x_N − μ)²) / N         varijansa = prosečan kvadrat odstupanja
σ  = √σ²                                      standardna devijacija
```

Odstupanja se kvadriraju da se pozitivna i negativna ne bi poništila. Na kraju se vadi koren, pa je σ u
**istim jedinicama kao podaci** (za piksele: nivoi sive), a varijansa σ² u jedinicama na kvadrat.

### Primer na brojevima

Dve okoline od po 4 piksela sa **istim prosekom 100**:

| | Pikseli | μ | odstupanja | σ² | σ |
|---|---|---|---|---|---|
| A (ravna površina) | 98, 100, 102, 100 | 100 | −2, 0, 2, 0 | (4+0+4+0)/4 = 2 | √2 ≈ **1,41** |
| B (šahovska tabla) | 50, 150, 50, 150 | 100 | −50, 50, −50, 50 | 2500 | **50** |

Prosek ih ne razlikuje, a σ da: A je skoro ravna, B ima veliki kontrast. Zato je `img.std()` cele slike
grubo merilo kontrasta (slika iz Lab 1 Z2, `primer.png`: σ ≈ 87).

⚠️ `np.std(x)` deli sa `N` (kao gore). `np.std(x, ddof=1)` deli sa `N − 1` („uzoračka“ σ) i za A daje 1,63.
Za slike se koristi podrazumevano `ddof=0`.

## Pravilo 68–95–99,7

Kada su vrednosti raspoređene po Gausovoj (normalnoj) raspodeli:

| Opseg | Udeo vrednosti |
|---|---|
| μ ± 1σ | **68 %** |
| μ ± 2σ | **95 %** |
| μ ± 3σ | **99,7 %** |

(Provereno na milion uzoraka iz `np.random.normal(0, 1)`: 68,2 %, 95,4 %, 99,7 %.)

Odatle dolazi pravilo sa slajda **„polu-širina filtra treba da bude oko 3σ“** (CV02a, str. 9): kernel od −3σ do
+3σ obuhvata 99,7 % Gausove krive, pa je ono što se odseče zanemarljivo. Veličina kernela je zato:

```
ksize ≈ 2·3σ + 1 = 6σ + 1       (σ = 1 → 7,  σ = 2 → 13,  σ = 5 → 31)
```

## σ u Gausovom filtru

Formula sa slajda (CV02a, str. 8):

```
G_σ(x, y) = 1 / (2πσ²) · exp(−(x² + y²) / (2σ²))
```

- σ je u **pikselima**. Na rastojanju σ od centra težina je ≈ 61 % težine centra (`e^(−1/2)`), a na 3σ ≈ 1 %.
- **Veća σ** daje širu i nižu krivu: dalji susedi dobijaju veću težinu, pa je **zamućenje jače**.
- Kriva na slajdu „Гаусов филтар“ (termin 2, str. 7) ide od −3 do 3 sa vrhom 0,40. To je baš σ = 1, jer je
  vrh 1D Gausa `1/(√(2π)·σ) = 0,399`.

**Kako σ menja 1D kernel** (`cv2.getGaussianKernel(9, σ)`, zbir je uvek 1):

| σ | kernel (9 težina) | šta se dešava |
|---|---|---|
| 0,5 | `0 0 0 .106 .787 .106 0 0 0` | skoro sva težina na centru: slabo zamućenje |
| 1 | `0 .004 .054 .242 .399 .242 .054 .004 0` | uobičajeno |
| 2 | `.028 .066 .124 .180 .204 .180 .124 .066 .028` | težina razlivena: jako zamućenje (a 9 je već premalo, vidi ispod) |

**Kernel 5×5, σ = 1 sa slajda** (centar 0,159) je formula uzorkovana u celim tačkama. Zbir mu je 0,982 jer je
odsečen. `cv2.getGaussianKernel(5, 1)` daje isti oblik, ali normalizovan na zbir 1 (centar 0,162).

**Koja σ je u kernelima sa slajda termina 2?** Težine kernela su i same raspodela, pa im se može izračunati σ
(po jednoj osi, iz zbirova kolona):

| Kernel | Težine po osi | σ |
|---|---|---|
| `1/16 · [[1,2,1],[2,4,2],[1,2,1]]` | `[1, 2, 1] / 4` | √0,5 ≈ **0,71** |
| `1/273 · [[1,4,7,4,1], …]` | `[17, 66, 107, 66, 17] / 273` | ≈ **0,99**, tj. σ ≈ 1 |

### Dva zamućenja: σ√2

Slajd (CV02a, str. 8): „Dve konvolucije Gausovim filtrom širine σ je isto što i jedna konvolucija sa kernelom
širine σ√2.“ Razlog: kod konvolucije Gausova **se sabiraju varijanse**, a ne σ:

```
σ_ukupno² = σ₁² + σ₂²       →   σ₁ = σ₂ = σ   daje   σ_ukupno = √(2σ²) = σ√2
```

Provereno: `GaussianBlur` sa σ = 2 dva puta i jednom sa σ = 2√2 ≈ 2,83 razlikuju se najviše 0,002 nivoa.
Sa σ = 4 (ko bi naivno sabrao 2 + 2) razlika je do 9 nivoa.

### σ u frekventnom domenu

Furijeova transformacija Gausa je opet Gaus, ali **obrnute širine**: za sliku širine N piksela, Gaus sa σ u
prostoru je u spektru Gaus sa

```
σ_frekv = N / (2π·σ)
```

(Provereno: N = 256, σ = 5 → 8,15 i merenjem i formulom.) Veća σ u prostoru je uža u frekvenciji, pa propušta
manje visokih frekvencija. Zato je Gaus niskopropusni filter, a jače zamućenje = niži prag propuštanja.
To je komentar u `labs/lab1/Zadatak 2/zadatak2.py:31`.

## σ u OpenCV-u

```python
cv2.GaussianBlur(img, (k, k), sigmaX)      # treći argument je σ, ne veličina
cv2.GaussianBlur(img, (0, 0), 2)           # veličinu računa sam iz σ
cv2.GaussianBlur(img, (5, 5), 0)           # σ računa sam iz veličine
g = cv2.getGaussianKernel(k, sigma)        # 1D kernel k×1; 2D je g @ g.T
```

| Zadaješ | OpenCV radi (provereno na 4.5.5) |
|---|---|
| samo σ, `ksize=(0, 0)` | za `uint8`: `k = 6σ + 1` (zaokruženo na neparno), tj. baš pravilo 3σ. Za `float32`: `k = 8σ + 1` (4σ). Primeri za uint8: σ = 1 → 7, σ = 2 → 13 |
| samo veličinu, `sigma=0` | za k ≥ 11: `σ = 0,3·((k − 1)·0,5 − 1) + 0,8` (k = 11 → 2,0; k = 21 → 3,5). Za k = 3, 5, 7, 9 koristi gotove tablice: k = 3 je tačno `[1, 2, 1]/4` (kernel 1/16 sa slajda), k = 5 je `[1, 4, 6, 4, 1]/16` |
| `sigmaY` | ako ga ne zadaš, jednak je `sigmaX` |

### σ i veličina kernela u kodu iz predmeta

„Ivica/centar“ je težina na kraju kernela u odnosu na centar. Po pravilu 3σ treba da bude blizu nule (≈ 0,011).

| Gde | Poziv | polu-širina | ivica/centar | Ocena |
|---|---|---|---|---|
| CV02b, str. 5 | `GaussianBlur(img, (7, 7), 1)` | 3 = 3σ | 0,011 | tačno po pravilu |
| `labs/lab1/Zadatak 2/zadatak2.py:30–31` | `K_VELICINA = 31`, `SIGMA = 5.0` | 15 = 3σ | 0,011 | tačno po pravilu |
| `labs/lab1/Zadatak 1/zadatak1.py:34` | `GaussianBlur(slika1, (9, 9), 2.0)` | 4 = 2σ | 0,135 | radi, ali kernel je odsečen; po pravilu 13×13 ili `(0, 0)` |
| `examples/Filtering.py:67` | `getGaussianKernel(ksize=21, sigma=7)` | 10 ≈ 1,4σ | 0,360 | premali kernel za σ = 7 (trebalo bi 43). Uz to je vektor 21×1, pa zamuti **samo vertikalno** (vidi `lab1_plan_ucenja.md`, Blok 4C) |

## σ šuma

`np.random.normal(μ, σ, oblik)` vraća brojeve sa Gausovom raspodelom oko `μ` i standardnom devijacijom `σ`.
Python slajdovi (str. 39) imaju `np.random.normal(0, 1, (3, 4))` uz komentar „Gausova raspodela oko vrednosti 0“.

Gausov šum jačine σ = 20 znači da se **68 % piksela promeni za manje od 20 nivoa**, 95 % za manje od 40.
Ovako se dodaje:

```python
sum_ = np.random.normal(0, 20, img.shape)                           # σ = 20 nivoa sive
sumna = np.clip(img.astype(np.float64) + sum_, 0, 255).astype(np.uint8)
```

⚠️ Drugi argument je **σ, a ne varijansa σ²**. Za šum varijanse 400 piše se `normal(0, 20)`, ne `normal(0, 400)`.

⚠️ Šum se dodaje u `float`, pa se `clip`-uje. `img + sum_.astype(np.uint8)` preliva preko 255 i vraća se na 0:
izmerena σ greške je tada 98 umesto ≈ 20.

(Slajd CV02b, str. 14 piše „beli šum jačine .000001“ i „.0001“ bez objašnjenja da li je to σ ili σ².)

### Zamućenje smanjuje σ šuma

Usrednjavanje N nezavisnih šumnih piksela deli σ šuma sa √N. Za Gaus je faktor `√(zbir kvadrata težina)`,
što je za 2D Gaus ≈ `1 / (2√π·σ_kernela)`. Izmereno na čistom šumu σ = 20:

| Filter | σ šuma posle | očekivano |
|---|---|---|
| box 3×3 (`cv2.blur`) | 6,67 | 20 / √9 = 6,67 |
| `GaussianBlur`, σ = 1 | 5,64 | 20 / (2√π) = 5,64 |
| `GaussianBlur`, σ = 2 | 2,85 | 20 / (4√π) = 2,82 |

Veća σ kernela jače guši šum, ali jače muti i ivice. To je kompromis u Lab 1 Z1.

## Kod za probu

Pokreće se iz korena repoa (provereno na OpenCV 4.5.5 i 5.0):

```python
import cv2
import numpy as np

x = np.array([98, 100, 102, 100], float)
mu = x.mean()
sigma = np.sqrt(((x - mu) ** 2).mean())
print(mu, sigma, x.std())                          # 100.0 1.414 1.414

for s in (0.5, 1, 2):
    print(s, cv2.getGaussianKernel(9, s).ravel().round(3))

img = cv2.imread("labs/lab1/Zadatak 2/primer.png", cv2.IMREAD_GRAYSCALE)
f = img.astype(np.float32)
dva = cv2.GaussianBlur(cv2.GaussianBlur(f, (0, 0), 2), (0, 0), 2)
jed = cv2.GaussianBlur(f, (0, 0), 2 * np.sqrt(2))
print(np.abs(dva - jed).max())                     # ~0.002: dva puta σ = jednom σ√2

sum_ = np.random.default_rng(0).normal(0, 20, (512, 512)).astype(np.float32)
print(sum_.std(), np.mean(np.abs(sum_) < 20))      # ~20, ~0.68
print(cv2.blur(sum_, (3, 3)).std())                # ~6.67 = 20/3
print(cv2.GaussianBlur(sum_, (0, 0), 1).std())     # ~5.64
```

## Gde je to opisano

Slajdovi `CV02a` i `CV02b` imaju 4 slajda po strani. „Str.“ je broj strane u PDF čitaču.

| Šta | Gde |
|---|---|
| Formula `G_σ`, kernel 5×5 sa σ = 1, 3D kriva | `docs/refs/predavanja/CV02a_Filtiranje.pdf`, str. 8, „Bitni filtri: Gausov filter“ (gore levo) |
| Dva Gausa σ = jedan σ√2, Gaus je low-pass, separabilnost | CV02a, str. 8, „Gausov filter“ (dole desno) |
| Polu-širina filtra ≈ 3σ | CV02a, str. 9, „Praktična pitanja“ (dole desno) |
| Kernel ima Gausovu raspodelu, kriva (σ = 1), kerneli 1/16 i 1/273 | `docs/refs/vezbe/Рачунарски вид - други термин.pdf`, str. 7 |
| `cv.GaussianBlur(img, (7, 7), 1)` pre smanjivanja slike | CV02b, str. 5, „Algoritam za smanjivanje slike dva puta“ (gore desno) |
| Gaus u frekvenciji, „beli šum jačine …“ | CV02b, str. 14 |
| `np.random.normal(0, 1, (3, 4))` | `Python_Numpy_OpenCV_Matplotlib.pptx.pdf`, str. 39 |
| Komentar „Gausov kernel … sa standardnom devijacijom 7“ | `examples/Filtering.py`, red 67 |
| σ u rešenjima Lab 1 | `labs/lab1/Zadatak 1/zadatak1.py:34`, `labs/lab1/Zadatak 2/zadatak2.py:30–31` |

## Provera znanja

1. Šta je σ? → Mera rasipanja vrednosti oko proseka: koren iz prosečnog kvadrata odstupanja.
2. Koja je razlika između σ i σ²? → σ² je varijansa; σ je njen koren i ima iste jedinice kao podaci.
3. Koliko je σ za `[50, 150, 50, 150]`? → 50 (sva odstupanja su ±50).
4. Šta se desi sa zamućenjem kad povećaš σ Gausovog filtra? → Jače je: kriva je šira, dalji susedi imaju veću težinu.
5. Kolika treba da bude veličina kernela za σ = 2? → Polu-širina 3σ = 6, pa 13×13 (ili `ksize=(0, 0)`).
6. Zašto baš 3σ? → U ±3σ je 99,7 % Gausove krive, pa je ostatak zanemarljiv.
7. Dva puta zamutiš sa σ = 3. Koja σ daje isto jednim prolazom? → 3√2 ≈ 4,24 (varijanse se sabiraju: 9 + 9 = 18).
8. Šta znači `np.random.normal(0, 25, img.shape)`? → Gausov šum sa prosekom 0 i σ = 25 nivoa sive; 68 % piksela se pomeri za manje od 25.
9. Šta radi `cv2.GaussianBlur(img, (0, 0), 3)`? → Sam bira veličinu iz σ (za uint8 19×19, tj. 6σ + 1).
10. Kako σ Gausa u prostoru utiče na njegov spektar? → Obrnuto: širi u prostoru je uži u frekvenciji (`σ_frekv = N / (2πσ)`).
