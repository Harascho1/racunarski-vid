# Maska: primeri sa kodom

> Uz teoriju iz [maska.md](maska.md). Kod koristi samo `cv2`, `numpy` (kao na vežbama).
> Svi blokovi su pokrenuti redom, u jednom fajlu, i daju **iste ispise na OpenCV 4.5.5 (lab) i 5.0.0 (tvoj venv)**.

Zajednički uvod za sve blokove ispod:

```python
import cv2
import numpy as np

np.set_printoptions(linewidth=150)
```

## 1. Maska iz praga

```python
img = np.array([[10, 200, 30],
                [220, 50, 240],
                [70, 210, 90]], np.uint8)

T, maska = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)   # vraća (prag, maska)!
print(maska)
# [[  0 255   0]
#  [255   0 255]
#  [  0 255   0]]

# isto u čistom NumPy-ju
maska_np = (img > 127).astype(np.uint8) * 255
print(np.array_equal(maska, maska_np))                      # True

# prag je STROGO veći
_, m = cv2.threshold(np.array([[99, 100, 101]], np.uint8), 100, 255, cv2.THRESH_BINARY)
print(m)                                                    # [[  0   0 255]]
```

**Otsu** sam bira prag. Prosledi `0` kao prag, a izabrani prag dobiješ nazad kao `T`.
Slika ispod je bimodalna: leva polovina oko 50, desna oko 200, plus malo šuma.

```python
bimod = np.zeros((100, 100), np.uint8)
bimod[:, :50] = 50
bimod[:, 50:] = 200
bimod = np.clip(bimod + np.random.default_rng(0).normal(0, 10, bimod.shape), 0, 255).astype(np.uint8)
T, m_otsu = cv2.threshold(bimod, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
print(T, cv2.countNonZero(m_otsu))                          # 84.0 5000
```

Tačno 5000 belih piksela, dakle cela desna polovina. Prag 84 deluje nisko, ali između dve grupe histogram je prazan,
pa svaki prag u toj „rupi“ razdvaja isto. OpenCV vrati prvi takav.

## 2. Šta se radi sa maskom

Nastavlja se na `img` i `maska` iz bloka 1.

```python
# a) izdvoji deo slike
print(cv2.bitwise_and(img, img, mask=maska))
# [[  0 200   0]
#  [220   0 240]
#  [  0 210   0]]

# b) izmeri
print(cv2.countNonZero(maska))                              # 4   (površina objekta u pikselima)
print(cv2.mean(img, mask=maska)[0], img.mean())             # 217.5  124.44...

# c) histogram samo dela slike
print(cv2.calcHist([img], [0], None,  [2], [0, 256]).ravel())   # [5. 4.]  cela slika
print(cv2.calcHist([img], [0], maska, [2], [0, 256]).ravel())   # [0. 4.]  samo bela polja maske

# d) NumPy: maska kao bool indeks
print(img[maska > 0])                                       # [200 220 240 210]
izmena = img.copy()
izmena[maska > 0] = 0                                       # obriši sve pod maskom
print(izmena)
# [[10  0 30]
#  [ 0 50  0]
#  [70  0 90]]

# e) spoji dve slike: gde je maska uzmi A, inače B
A = np.full((3, 3), 7, np.uint8)
B = np.full((3, 3), 1, np.uint8)
print(np.where(maska > 0, A, B))
# [[1 7 1]
#  [7 1 7]
#  [1 7 1]]
```

`cv2.mean` sa maskom je prosek samo 4 bela polja: `(200 + 220 + 240 + 210) / 4 = 217.5`.

## 3. Drugi načini da se dobije maska

```python
# opseg boje u HSV (H u OpenCV ide 0–179: crvena 0, zelena 60, plava 120)
hsv = np.array([[[0, 255, 255], [60, 255, 255], [120, 255, 255]]], np.uint8)
print(cv2.inRange(hsv, (50, 100, 100), (70, 255, 255)))     # [[  0 255   0]]  samo zelena
print(cv2.inRange(np.array([[49, 50, 70, 71]], np.uint8), 50, 70))   # [[  0 255 255   0]]  granice UKLJUČENE

# nacrtana maska: popunjen krug (ovako izgleda maska idealnog NP filtra)
krug = np.zeros((64, 64), np.uint8)
cv2.circle(krug, (32, 32), 10, 255, -1)                     # -1 = popunjen
yy, xx = np.mgrid[:64, :64]
krug_jedn = (yy - 32) ** 2 + (xx - 32) ** 2 <= 10 ** 2      # isto preko jednačine kruga
print(np.array_equal(krug > 0, krug_jedn))                  # True
```

Primetiti: `cv2.threshold` je **strogo veće**, a `cv2.inRange` uključuje obe granice.
`cv2.circle` prima centar kao **(x, y)**, a NumPy indeksira kao **[y, x]**.

Maska iz razlike (Lab 1, Zadatak 1, slika 3, `labs/lab1/Zadatak 1/zadatak1_staro.py`): piksel je šum ako mnogo odstupa od jako zamućene
verzije slike, pa samo ti pikseli idu u `inpaint`:

```python
referenca = cv2.medianBlur(siva, 31)
maska = (cv2.absdiff(siva, referenca) > prag).astype(np.uint8) * 255
maska = cv2.dilate(maska, np.ones((3, 3), np.uint8))        # uhvati i meke ivice tačaka
rez = cv2.inpaint(rez, maska, 5, cv2.INPAINT_TELEA)         # popuni SAMO označene piksele
```

## 4. Kombinovanje i čišćenje maske

```python
m1 = np.array([[255, 255, 0, 0]], np.uint8)
m2 = np.array([[255, 0, 255, 0]], np.uint8)
print(cv2.bitwise_and(m1, m2), cv2.bitwise_or(m1, m2), cv2.bitwise_not(m1))
# [[255   0   0   0]] [[255 255 255   0]] [[  0   0 255 255]]
```

AND = presek (oba uslova), OR = unija (bar jedan), NOT = obrnuto. Sa bool maskama isto rade `&`, `|`, `~`.

Čišćenje morfologijom: objekat 20×20, tri usamljene tačkice (šum) i jedna rupa u objektu.

```python
prljava = np.zeros((40, 40), np.uint8)
prljava[10:30, 10:30] = 255                                 # objekat
prljava[2, 2] = prljava[35, 5] = prljava[5, 36] = 255       # usamljene tačkice (šum)
prljava[20, 20] = 0                                         # rupa u objektu
se = np.ones((3, 3), np.uint8)
otv = cv2.morphologyEx(prljava, cv2.MORPH_OPEN, se)         # erozija pa dilatacija
zat = cv2.morphologyEx(otv, cv2.MORPH_CLOSE, se)            # dilatacija pa erozija
print(cv2.connectedComponents(prljava)[0] - 1, cv2.connectedComponents(otv)[0] - 1)   # 4 1
print(prljava[20, 20], otv[20, 20], zat[20, 20])            # 0 0 255
```

Otvaranje je obrisalo 3 tačkice (4 objekta → 1), ali rupu nije popunilo. Zatvaranje je popunilo rupu.
`connectedComponents` broji i pozadinu kao oznaku 0, zato `− 1`.

## 5. Morfološka rekonstrukcija (primer sa slajda)

OpenCV nema gotovu funkciju za ovo, pa se piše petlja. Ovo je tačno postupak sa slajda:
dilatacija, pa AND sa maskom, sve dok ima promene.

```python
def rekonstrukcija(marker, maska):
    se = np.ones((3, 3), np.uint8)                          # 8-susedstvo
    X = cv2.bitwise_and(marker, maska)
    while True:
        Y = cv2.bitwise_and(cv2.dilate(X, se), maska)       # raste, ali ne izlazi iz maske
        if np.array_equal(Y, X):                            # zasićenje: nema promene
            return X
        X = Y


M = np.zeros((240, 400), np.uint8)                          # maska: 4 objekta kao na slajdu
cv2.circle(M, (70, 50), 30, 255, -1)
cv2.ellipse(M, (240, 40), (40, 13), 0, 0, 360, 255, -1)
cv2.ellipse(M, (55, 140), (27, 15), 0, 0, 360, 255, -1)
cv2.ellipse(M, (255, 135), (72, 52), 0, 0, 360, 255, -1)

marker = np.zeros_like(M)                                   # marker: par tačaka u 2 objekta
for x, y in [(60, 45), (65, 50), (72, 48), (230, 38), (240, 42), (250, 40)]:
    marker[y, x] = 255

R = rekonstrukcija(marker, M)
print(cv2.connectedComponents(M)[0] - 1, cv2.connectedComponents(R)[0] - 1)   # 4 2
```

Kao na slajdu: od 4 objekta maske ostaju samo krug i gornja elipsa, jer samo u njima ima tačaka markera.

Provera drugim putem: zadrži one povezane komponente maske u kojima ima bar jedan piksel markera.

```python
n, oznake = cv2.connectedComponents(M)
pogodjeni = np.unique(oznake[marker > 0])
pogodjeni = pogodjeni[pogodjeni > 0]
R2 = np.isin(oznake, pogodjeni).astype(np.uint8) * 255
print(np.array_equal(R, R2))                                # True
```

## 6. Canny = rekonstrukcija (maska = niži prag, marker = viši prag)

`cv2.Canny(slika, p, p)` sa oba praga jednaka vraća sve ivice (posle non-maxima suppression) iznad praga `p`.
Tako dobijemo masku i marker sa slajda, a onda proverimo da rekonstrukcija daje pravi Canny.

```python
slika = cv2.imread("labs/lab1/Zadatak 2/primer.png", cv2.IMREAD_GRAYSCALE)   # pokreni iz korena repoa
nizi, visi = 50, 150
maska_c = cv2.Canny(slika, nizi, nizi)                      # sve ivice iznad NIŽEG praga
marker_c = cv2.Canny(slika, visi, visi)                     # samo ivice iznad VIŠEG praga
canny = cv2.Canny(slika, nizi, visi)                        # pravi Canny sa histerezom
print(cv2.countNonZero(maska_c), cv2.countNonZero(marker_c), cv2.countNonZero(canny))   # 34320 2464 6344
print(np.array_equal(rekonstrukcija(marker_c, maska_c), canny))                         # True
```

Maska ima 34 320 piksela ivica (puno šuma), marker samo 2 464 (sigurne, ali isprekidane ivice).
Rekonstrukcija zadrži 6 344, tačno onoliko i baš one piksele koje vrati `cv2.Canny`.
Isto važi i za pragove 100/200 i 30/90.

## 7. Maska u frekventnom domenu

Nastavlja se na `slika` iz bloka 6. Maska je bool krug radijusa 50 u centru pomerenog spektra, kao u `examples/Filtering.py`.

```python
g = slika.astype(np.float64)
Mf, Nf = g.shape
F = np.fft.fftshift(np.fft.fft2(g))
yy, xx = np.mgrid[:Mf, :Nf]
np_maska = (yy - Mf // 2) ** 2 + (xx - Nf // 2) ** 2 <= 50 ** 2   # beli krug u centru

niske = np.real(np.fft.ifft2(np.fft.ifftshift(F * np_maska)))     # idealni NP: zamućena
visoke = np.real(np.fft.ifft2(np.fft.ifftshift(F * ~np_maska)))   # idealni VP: samo ivice
print(np.allclose(niske + visoke, g))                             # True
```

`F * np_maska` množi spektar sa 1 unutar kruga i sa 0 van njega. `~np_maska` je komplement,
pa dve maske zajedno pokrivaju ceo spektar i zbir NP i VP slike vraća original.
Ovde je bool maska u redu jer je koristi NumPy, a ne OpenCV.

Notch maska iz Lab 1, Zadatak 4 (`labs/lab1/Zadatak 4/zadatak4.py`) je isti princip, samo što su „ugašene“ tačkice
na vrhovima periodičnog šuma, a ne krug: `F_filt[maska] = 0`.

## 8. Zamke, pokazane kodom

```python
mb = img > 127                                   # bool maska

# 1) bool maska u OpenCV funkciji
cv2.bitwise_and(img, img, mask=mb)
#    OpenCV 4.5.5 (lab):  error: Expected Ptr<cv::UMat> for argument 'mask'
#    OpenCV 5.0.0 (kuća): radi  → greška se vidi tek na labu!
cv2.bitwise_and(img, img, mask=mb.astype(np.uint8) * 255)    # ispravno, radi svuda

# 2) uint8 maska kao NumPy indeks
img[maska]                                       # IndexError: index 255 is out of bounds for axis 0 with size 3
img[maska > 0]                                   # ispravno: [200 220 240 210]

# 3) ~ na uint8
print(~np.uint8(255), ~np.uint8(0), ~np.uint8(1))   # 0 255 254  → za 0/1 masku ~ NE radi
cv2.bitwise_not(maska)                           # ispravno za 0/255

# 4) maska sa 3 kanala
boja = np.zeros((3, 3, 3), np.uint8)
cv2.bitwise_and(boja, boja, mask=np.dstack([maska] * 3))   # Assertion failed (mtype == CV_8U ...)
cv2.bitwise_and(boja, boja, mask=maska)          # ispravno: 2D maska važi za sva 3 kanala

# 5) maska 0/1 umesto 0/255 u OpenCV-u radi isto (bitna je samo razlika od nule)
print(np.array_equal(cv2.bitwise_and(img, img, mask=(img > 127).astype(np.uint8)),
                     cv2.bitwise_and(img, img, mask=maska)))   # True
```
