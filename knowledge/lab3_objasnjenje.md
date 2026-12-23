# Lab 3: panorama (SIFT + RANSAC + warpPerspective)

Gradivo: `docs/refs/predavanja/CV05b_RANSAC.pdf` (spajanje slika pomoću fičera, RANSAC, homografija).
Putanje u tabeli su iz `labs/lab3/`.

| Fajl | Šta je |
|---|---|
| `Zadatak 1/zadatak1.py` | rešenje: 3 slike → panorama |
| `Zadatak 1/slika1.png` … `slika3.png` | ulaz, s leva na desno |
| `Zadatak 1/izlaz/panorama.png` | **rezultat zadatka** (osnovno spajanje) |
| `Zadatak 1/izlaz/panorama_glatko.png` | isto, ali bez vidljivih šavova (feathering) |
| `Zadatak 1/izlaz/parovi_1_2.png`, `parovi_3_2.png` | parovi fičera: zeleno = RANSAC ih zadržao, crveno = lažni |

Pokretanje (proveren na OpenCV 4.5.5 i 5.0.0):
```bash
cd labs/lab3
../../.venv/bin/python "Zadatak 1/zadatak1.py"
```

**Napomena o ulaznim slikama.** `slika1–3.png` su isečene iz screenshota stranice zadatka (376×281 px), jer
originali nisu bili skinuti. Kad skineš prave slike, sačuvaj ih pod istim imenima preko ovih.

Svi brojevi ispod su sa ovih slika, za par slika1 → slika2.

---

## Ideja

Slike su snimljene **iz iste tačke**, a kamera se samo okreće. Tada su svake dve slike povezane
**homografijom**: matricom H (3×3) koja tačku (x, y) jedne slike prebaci na mesto iste tačke u drugoj:

```
[x', y', w'] = H · [x, y, 1]        nova tačka = (x'/w', y'/w')
```

H ima 8 nepoznatih (h33 = 1), a svaki par tačaka daje 2 jednačine, pa su dovoljna **4 para**.
Program zato radi tri stvari: nađe parove istih tačaka na dve slike, iz njih izračuna H i preslika sliku sa H.
To uradi dva puta: leva → srednja i desna → srednja.

---

## Korak 1: SIFT fičeri (`sift_ficeri`)

```python
sift = cv2.SIFT_create()
kp, des = sift.detectAndCompute(siva, None)
```

- Radi na **sivoj** slici.
- `kp` su ključne tačke. Svaka ima položaj `pt = (x, y)`, veličinu `size` i ugao `angle`.
- `des` su deskriptori: matrica N×128 (float32). 128 = mreža 4×4 ćelije oko tačke × 8 pravaca gradijenta.
  Deskriptor ostaje skoro isti i kad je ista tačka na drugoj slici malo veća, zarotirana ili svetlija,
  pa se tačke mogu porediti između slika.
- `None` je maska: traži tačke po celoj slici.
- Ovde: 1167, 948 i 826 tačaka.

Parametri `SIFT_create` su ostali podrazumevani, jer tačaka ima i više nego dovoljno:

| Parametar | Podrazumevano | Čemu služi |
|---|---|---|
| `nfeatures` | 0 | koliko najboljih tačaka da zadrži; 0 = sve |
| `nOctaveLayers` | 3 | broj slojeva po oktavi (koliko finih veličina se proverava) |
| `contrastThreshold` | 0.04 | odbacuje tačke slabog kontrasta; veći prag = manje tačaka |
| `edgeThreshold` | 10 | odbacuje tačke na pravim ivicama, jer klize duž ivice i nestabilne su |
| `sigma` | 1.6 | Gausov blur na prvoj oktavi |

---

## Korak 2: uparivanje (`upari`)

```python
bf = cv2.BFMatcher(cv2.NORM_L2)
parovi = bf.knnMatch(des_a, des_b, k=2)
dobri = [m for m, n in parovi if m.distance < LOWE_ODNOS * n.distance]
```

- **`BFMatcher`** (brute force) poredi svaki deskriptor leve slike sa svim deskriptorima srednje.
  To je „potpuna pretraga“ sa slajda.
- **`NORM_L2`**: daljina je euklidska, jer su SIFT deskriptori realni brojevi. Za binarne deskriptore (ORB) bi išlo `NORM_HAMMING`.
- **`knnMatch(k=2)`**: za svaki deskriptor vrati **2 najbliža**. Svaki rezultat (`DMatch`) ima
  `queryIdx` (indeks tačke u levoj), `trainIdx` (indeks u srednjoj) i `distance`.
- **`LOWE_ODNOS = 0.75`** (Loweov test): par se prihvata samo ako je najbliži deskriptor jasno bliži od drugog
  (`d1 < 0.75 · d2`). Ako je drugi skoro jednako blizu, tačka je dvosmislena (npr. jedan od mnogo istih prozora
  na zgradi) i par je verovatno pogrešan.

Šta se dešava kad se menja `LOWE_ODNOS`:

| `LOWE_ODNOS` | parova | RANSAC zadržao | udeo pravih |
|---|---|---|---|
| 0.5 | 202 | 200 | 99% |
| 0.6 | 239 | 226 | 95% |
| 0.7 | 262 | 239 | 91% |
| **0.75** | **282** | **247** | **88%** |
| 0.8 | 313 | 251 | 80% |
| 0.9 | 505 | 266 | 53% |
| bez testa | 1167 | 276 | 24% |

Manji odnos daje manje parova, ali tačnijih. Bez testa je 76% parova lažno: RANSAC i tada nađe dobru H,
ali mu treba mnogo više pokušaja. 0.75 je uobičajen izbor (Lowe u svom radu predlaže 0.8).

---

## Korak 3: homografija RANSAC-om (`homografija`)

```python
src = koordinate parova u levoj slici     # kp_a[m.queryIdx].pt
dst = koordinate istih parova u srednjoj  # kp_b[m.trainIdx].pt
H, maska = cv2.findHomography(src, dst, cv2.RANSAC, RANSAC_PRAG)
```

`reshape(-1, 1, 2)` je tu samo zato što OpenCV očekuje tačke u obliku N×1×2.

Šta `findHomography` radi unutra (algoritam sa slajda):
1. nasumično izabere **4 para**;
2. izračuna H iz njih;
3. za svaki par preslika tačku iz leve slike sa H i izmeri koliko promaši njen par u srednjoj
   (**greška reprojekcije**, u pikselima). Ako je greška manja od `RANSAC_PRAG`, par je **saglasan (inlier)**;
4. ponavlja korake 1–3 i pamti H sa najviše saglasnih parova;
5. na kraju ponovo izračuna H iz **svih** saglasnih parova, ne samo iz 4, pa je H tačnija.

Vraća H i masku: 1 = pravi par, 0 = lažni.

**Broj ponavljanja** OpenCV računa sam, kao na slajdu „Adaptivno određivanje broja koraka“:
`N = log(1 − p) / log(1 − (1 − e)^s)`, gde je s = 4 (4 para), p = 0.995 (podrazumevani `confidence`),
a e je udeo lažnih parova. Ovde je e = 0.12, pa je N = **6**. Da je e = 0.5, bilo bi N = 83.
Gornja granica je `maxIters = 2000`.

**`RANSAC_PRAG = 5.0`** (px): koliko par sme da promaši da bi se računao kao pravi.
- Pravi parovi ovde promašuju za 0.17 px (medijana), najviše 2.2 px. Lažni promašuju za oko 140 px.
- Zato je svaki prag između 2 i 10 praktično isti (245–248 pravih parova).
- Prevelik prag (20, 50) počne da prima i loše parove, pa se H pokvari (sa 50 px uglovi slike odu i do 48 px).
- Premali prag (0.5) odbaci i dobre parove, jer tačke nikad nisu savršeno precizne.
- OpenCV dokumentacija preporučuje 1–10 px.

**`MIN_PAROVA = 10`**: moja zaštita. Matematički minimum je 4, ali sa tako malo parova RANSAC nema šta da proveri.
Ako je parova malo, slike se verovatno ne preklapaju, pa program staje sa jasnom porukom.

Dobijena H za slika1 → slika2:
```
[[ 1.067   -0.011  -230.36 ]
 [ 0.038    1.063   -32.47 ]
 [ 0.0002   0.        1.   ]]
```
- `-230.36`, `-32.47`: leva slika pada oko 230 px levo i 32 px iznad srednje (pomeraj).
- `1.067`, `1.063` na dijagonali: malo uvećanje.
- `0.0002` u donjem redu je **perspektiva**: w' raste sa x, pa se desni deo slike smanjuje. Zato je leva ivica
  preslikane slike visoka 297 px, a desna 277 px (slika postane trapez). Bez donjeg reda bi to bila afina transformacija.

---

## Korak 4: platno i `warpPerspective` (`platno`, `preslikaj`)

Srednja slika ima H = I (jedinična matrica), tj. ostaje gde jeste. Leva bi posle H imala x od −230, a to je van slike. Zato:

1. `platno`: 4 ugla svake slike se preslikaju sa njenom H (`cv2.perspectiveTransform`), pa se nađu
   najmanji i najveći x i y svih uglova.
2. **T** je pomeraj `[[1, 0, −x_min], [0, 1, −y_min], [0, 0, 1]]`: pomeri sve tako da najgornji levi ugao dođe na (0, 0).
3. Veličina platna je `(x_max − x_min, y_max − y_min)` = 864×341.

```python
cv2.warpPerspective(img, T @ H, velicina)
```
- `T @ H`: prvo se primeni H, pa pomeraj T (matrice deluju zdesna nalevo).
- `velicina` je **(širina, visina)**, obrnuto od `img.shape`, koji je (visina, širina).
- Za svaki piksel izlaza nađe odakle dolazi u ulaznoj slici (inverzna H) i interpolira (podrazumevano bilinearno,
  `INTER_LINEAR`). Gde nema slike, ostaje crno.

**Maska** kaže gde na platnu postoji koja slika: ista transformacija bele slike, ali sa `INTER_NEAREST`,
da maska ostane čisto 0/255. Posle toga `erode` sa 5×5 skupi masku za 2 px sa svake strane. Razlozi:
- na samoj ivici interpolacija meša sliku sa crnom pozadinom, pa nastane tamna linija;
- ulazne slike imaju svetao okvir od 1 px (kolona 0 ima srednju vrednost 179, a kolone 1–3 oko 135).
  U primeru rezultata sa sajta se to vidi kao bele linije na šavovima.

---

## Korak 5: spajanje

**Osnovno** (`spoji_osnovno`, redosled `[0, 2, 1]`): pikseli svake slike se kopiraju na platno po njenoj maski,
pa slika koja dolazi kasnije prepiše prethodnu. Srednja ide poslednja, jer nije izobličena. Šav se vidi,
jer slike nemaju istu ekspoziciju (nebo nije svuda iste plave).

**Glatko** (`spoji_glatko`, feathering):
```python
w = cv2.distanceTransform(maska, cv2.DIST_L2, 3)     # težina
panorama = Σ w_i · slika_i / Σ w_i
```
- `distanceTransform` za svaki piksel unutar slike da udaljenost do njene najbliže ivice.
  `DIST_L2` je euklidska daljina, a `3` je maska 3×3 (približan, brži račun).
- Na preklopu je svaki piksel ponderisana sredina dve slike. Što je piksel bliži ivici leve slike, to je težina
  leve manja (na samoj ivici 0), pa prelaz ide postepeno i šav nestane.
- `1e-9` sprečava deljenje nulom tamo gde nema nijedne slike, a `+ 0.5` zaokružuje pre pretvaranja u uint8.

---

## Ostalo u kodu

- **`REF = 1`**: srednja slika je referentna. Sa levom kao referentnom desna bi išla kroz dve homografije
  (3 → 2 → 1) i jako bi se razvukla, kao u primeru sa sajta.
- **`crtaj_parove`**: `drawMatches` se pozove dva puta. Prvo nacrta lažne parove crveno, pa preko njih
  (`DRAW_OVER_OUTIMG`) prave zeleno. `NOT_DRAW_SINGLE_POINTS` znači da ne crta tačke bez para.
- Rezultat se malo razlikuje od pokretanja do pokretanja (npr. 247 ili 248 pravih parova), jer RANSAC bira parove nasumično.

## Svi parametri na jednom mestu

| Parametar | Vrednost | Čemu služi | Ako se poveća | Ako se smanji |
|---|---|---|---|---|
| `LOWE_ODNOS` | 0.75 | izbacuje dvosmislene parove | više parova, više lažnih | manje parova, tačniji |
| `RANSAC_PRAG` | 5.0 px | dozvoljena greška para za inlier | primi i loše parove, H se pokvari | odbaci i dobre parove |
| `MIN_PAROVA` | 10 | zaštita: premalo parova = slike se ne preklapaju | odbija slike sa malim preklopom | prihvati i nepouzdanu H |
| `REF` | 1 | koja slika ostaje neizobličena | 2 = desna referentna | 0 = leva referentna (kao na sajtu) |
| erode 5×5 | 2 px | skida ivicu slike (crni/svetli rub) | gubi se više slike | ostaju linije na šavovima |
| `NORM_L2` | | daljina za SIFT deskriptore | | |
| `k=2` | | 2 najbliža, potrebna za Loweov test | | |
