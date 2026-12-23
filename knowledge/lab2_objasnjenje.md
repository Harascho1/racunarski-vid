# Lab 2: rešenja i objašnjenje

**Lab 2 je u četvrtak 26.11.2026.** Gradivo je 3. termin računskih vežbi: histogram, binarne slike, prag,
morfološke operacije, morfološka rekonstrukcija i Canny (`docs/refs/vezbe/Рачунарски вид - трећи термин.pdf`).

| Fajl | Šta je |
|---|---|
Svaki zadatak je u svom folderu u `labs/lab2/`: slike iz materijala, rešenje i rezultati (`izlaz/`) su zajedno.

| Fajl | Šta je |
|---|---|
| `Zadatak 1/zadatak1.py` | histogram matching, samo NumPy (+ primer sa slajda i mali primer za papir) |
| `Zadatak 2/zadatak2.py` | bakarni novčić: Otsu + popunjavanje rupa + rekonstrukcija |
| `Zadatak 3/zadatak3.py` | bele zvezde: top-hat + rekonstrukcija |
| `Zadatak 4/zadatak4.py` | Comic filter: osnovna verzija (5 koraka) i bonus verzija (B1–B4) |
| `Zadatak N/izlaz/` | rezultati: `z1_pregled.png`, `z2_bakarni.png`, `z3_bele_zvezde.png`, `z3_oznaceno.png`, `z4_comic_osnovni.png`, `z4_comic_bonus.png`, ... |

Pokretanje (svaki skript je proveren na OpenCV **4.5.5** kao na labu i na 5.0.0 kod kuće, isti ispis).
Putanje su vezane za folder skripte, pa nije bitno odakle pokrećeš:
```bash
cd labs/lab2
../../.venv/bin/python "Zadatak 1/zadatak1.py"      # isto za 2, 3 i 4
```

**Napomene o materijalima.**
- **Zadatak 2:** u arhivi vežbe je greškom slika Lene. Prava slika sa novčićima (`coins.png`) je na stranici
  predmeta, 4. nedelja, „Slika za drugi zadatak”.
- Ulazna slika za Zadatak 1 (`ulazna.png`) je **isti fajl** kao `nebo.png` iz Zadatka 3. Referentna je Saturn u sivoj.
  Algoritmu to ne smeta, radi za bilo koje dve slike.

---

## Zadatak 1: Histogram matching

### Šta se traži
Imaš dve slike. Promeni **ulaznu** tako da njen histogram bude što sličniji histogramu **referentne**.
Algoritam se piše od nule, samo NumPy. OpenCV sme samo za učitavanje, prikaz i pretvaranje u sivu.

### Ideja u jednoj rečenici
Ekvalizuj obe slike, pa ih uporedi preko ekvalizovanih vrednosti: za svaku sivu vrednost `r` ulaza nađi
vrednost `z` reference koja se ekvalizuje u isto (ili najbliže) mesto.

### Pojmovi (slajd „Histogram“ i „Ekvalizacija“)
- **Histogram** `n_k`: koliko piksela ima vrednost `k`.
- **Verovatnoća** `p(k) = n_k / MN` (MN je ukupan broj piksela). Slajd: histogram „matematički predstavlja funkciju gustine verovatnoće“.
- **Kumulativni histogram** `C_k = p(0) + p(1) + ... + p(k)`. Kaže koji deo piksela je **≤ k**. Raste od ~0 do 1.
- **Ekvalizacija**: `s_k = T(r_k) = round((L−1) · C_k)`, gde je `round(z) = ⌊z + ½⌋`.

### Primer sa slajda (ekvalizacija, L = 8), skripta ga ispisuje

```
I = 0 0 1      r_k : 0    1    2    3    4 5 6 7
    1 1 2      n_k : 2    3    2    2    0 0 0 0
    2 3 3      C_k : 2/9  5/9  7/9  9/9  ...
               s_k : 2    4    5    7    7 7 7 7      (7·2/9 = 1.56 → 2,  7·5/9 = 3.89 → 4, ...)

izlaz = 2 2 4
        4 4 5
        5 7 7
```

### Od ekvalizacije do matchinga
Ekvalizacija pravi (približno) **ravan** histogram, bez obzira kakva je slika bila. Zato je ravan histogram
„zajednički jezik“ za dve slike:

1. `T(r) = round((L−1) · C_ulaz(r))`: ulaz → ravno
2. `G(z) = round((L−1) · C_ref(z))`: referentna → ravno
3. Hoćemo ulaz → referentna, tj. ulaz → ravno → **nazad** u referentnu: `z = G⁻¹(T(r))`.
   `G` nema pravi inverz (nije 1-na-1), pa za svako `r` tražimo `z` čije je `G(z)` **najbliže** `T(r)`.
   Ako ih ima više, uzimamo najmanji `z`.
4. Tako dobijemo tabelu (LUT) od 256 brojeva: `lut[r] = z`. Na kraju svaki piksel `r` zameni sa `lut[r]`.

### Mali primer za papir (L = 8), skripta ga ispisuje
Ulaz je slika sa slajda (tamna), referenca je svetla slika `4 5 5 / 6 6 6 / 7 7 7`.

| r | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| T(r) (ulaz) | 2 | 4 | 5 | 7 |

| z | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| G(z) (referenca) | 0 | 0 | 0 | 0 | 1 | 2 | 5 | 7 |

- `r = 0`: `T = 2`. Gde je `G` najbliže 2? `G(5) = 2`, pa je `z = 5`.
- `r = 1`: `T = 4`. Razlike `|G − 4|` su `4 4 4 4 3 2 1 3`, najmanja je kod `z = 6`.
- `r = 2`: `T = 5`. `G(6) = 5`, pa je `z = 6`.
- `r = 3`: `T = 7`. `G(7) = 7`, pa je `z = 7`.

Tabela je `lut = [5 6 6 7 ...]`, a izlaz `5 5 6 / 6 6 6 / 6 7 7`. Tamna slika je postala svetla, kao referenca.
Histogram izlaza (`0 0 0 0 0 2 5 2`) nije identičan referentnom (`0 0 0 0 1 2 3 3`): ulaz ima samo 4 vrednosti,
a jedna vrednost ne može da se „pocepa“ na dve. Zato je matching uvek **približan**.

### Srž koda
```python
def histogram(slika, L=256):
    return np.bincount(slika.ravel(), minlength=L)        # n_k

def kumulativni(hist):
    return np.cumsum(hist / hist.sum())                    # C_k

def ekvalizacija_lut(slika, L=256):
    C = kumulativni(histogram(slika, L))
    return np.floor((L - 1) * C + 0.5).astype(np.int64)   # round sa slajda

def histogram_matching(ulaz, referentna, L=256):
    T = ekvalizacija_lut(ulaz, L)
    G = ekvalizacija_lut(referentna, L)
    razlika = np.abs(G[np.newaxis, :] - T[:, np.newaxis])  # 256 x 256: red r, kolona z
    lut = np.argmin(razlika, axis=1)                       # za svaki red: z sa najmanjom razlikom
    return lut[ulaz].astype(np.uint8), lut                 # primena tabele na sve piksele odjednom
```

Šta radi koja linija:
- `np.bincount(x.ravel(), minlength=256)` broji koliko puta se javlja svaka vrednost. Isto što i petlja
  `for v in x.ravel(): h[v] += 1`, samo brže. `minlength=256` znači da i vrednosti koje se ne javljaju dobiju 0.
- `G[np.newaxis, :] - T[:, np.newaxis]` je **broadcasting**: `(1, 256) − (256, 1)` daje matricu `256 × 256`,
  gde je element `[r, z] = G[z] − T[r]`. To je ceo „za svako r probaj svako z“ bez petlje.
- `np.argmin(..., axis=1)` za svaki red vrati **indeks** najmanjeg elementa, a to je baš `z`. Kad ima više
  jednakih, vrati prvi, dakle najmanji `z` (kao u knjizi).
- `lut[ulaz]` je NumPy indeksiranje nizom: rezultat ima oblik slike, a na mestu svakog piksela `r` je `lut[r]`.

### Rezultat (ispis skripte)
```
max razlika CDF-a sa referentnom:  pre = 0.583  posle = 0.018
lut za r = 0, 10, 20, 50, 100, 200, 255: [  0   0   0 122 208 221 255]
```
- Kumulativni histogram rezultata pada skoro tačno na referentni (zelena i narandžasta kriva u `z1_pregled.png`).
  Najveća razlika je pala sa **0,583** na **0,018**.
- **Zašto su oblaci postali svetli?** Kod reference je ~40% piksela tačno 0 (crna pozadina), a ostalih ~60% je
  rašireno po svetlim vrednostima (Saturn). Kod ulaza je ~40% piksela ispod 30 (najtamnije nebo), pa to ode u 0.
  Sve iznad toga (oblaci, 40–100) mora da „popuni“ svetli deo, pa `r = 50` ide u 122, a `r = 100` u 208.
- **Zašto histogram rezultata izgleda kao češalj (stubići sa rupama)?** Ulaz koristi 247 nivoa, a izlaz samo 55.
  Tabela pomera cele nivoe, ne može jedan nivo da podeli na dva, pa između stubića ostaju rupe.

### Provere (urađene, rezultat u zagradi)
- Ekvalizacija primera sa slajda daje `[2 4 5 7 7 7 7 7]` (tačno kao slajd).
- Ista tabela izračunata običnim petljama, bez `bincount` i `argmin`, je **identična** NumPy verziji.
- Tabela je **neopadajuća** (svetliji piksel ostaje svetliji ili jednak). Tako mora, jer su i `T` i `G` neopadajuće.
- Matching na referencu sa ravnim histogramom daje ekvalizaciju (razlika najviše 1 nivo, zbog zaokruživanja).

### Pitanja koja asistent može da postavi
| Pitanje | Odgovor |
|---|---|
| Zašto kumulativni, a ne običan histogram? | Kumulativni je neopadajući, pa daje tabelu koja čuva redosled svetlina (tamno ostaje tamnije od svetlog). Običan histogram skače gore-dole i ne može da se „obrne“. |
| Šta je `T`, a šta `G`? | Obe su ekvalizacione funkcije: `T` za ulaz, `G` za referencu. Rezultat je `G⁻¹(T(r))`. |
| Zašto „najbliže“, a ne „jednako“? | `G` nije 1-na-1 (više `z` daje isto `G`, a neke vrednosti ne daje nijedno `z`), pa pravi inverz ne postoji. |
| Zašto histogram izlaza nije isti kao referentni? | Vrednosti su celi brojevi, a jedan nivo ulaza ide u tačno jedan nivo izlaza. Može da se spoji, ne može da se podeli. |
| Šta ako je referenca slika sa ravnim histogramom? | Dobije se obična ekvalizacija (provereno). |
| Zašto `np.floor(x + 0.5)`, a ne `np.round`? | `np.round(2.5)` je 2 (zaokružuje na paran broj). Slajd kaže `⌊z + ½⌋`, što daje 3. |
| Da li si koristio OpenCV za algoritam? | Ne. Samo `imread` i `cvtColor` (u sivu). Histogram, CDF i tabela su NumPy. Matplotlib je samo za crtanje. |
| Zašto log skala na histogramu? | Ulaz ima ogroman stub kod tamnih vrednosti, pa se bez loga ostalo ne vidi. |
| Složenost? | Histogram O(MN), tabela O(L²) = 65 536 poređenja (zanemarljivo), primena O(MN). |

### Zamke
- `cv2.equalizeHist` i `cv2.calcHist` **ne smeju** u algoritam (pravilo zadatka).
- `.jfif` je običan JPEG, `cv2.imread` ga čita bez problema. Referentna slika je siva, ali je snimljena sa 3 kanala, pa i nju provuci kroz `cvtColor`.
- Slike su različitih veličina (1254×1254 i 164×219). Zato poredimo **normalizovane** histograme (`p = n / MN`), a ne brojeve piksela.

---

## Zadatak 2: Bakarni novčić (prag + rekonstrukcija)

### Šta se traži
Na slici je 8 novčića, 7 srebrnih i 1 bakarni. Izlaz je maska u kojoj je beo samo bakarni.

### Koraci i brojke (ispis skripte)

| Korak | Šta radi | Rezultat |
|---|---|---|
| 1. Otsu prag, `THRESH_BINARY_INV` | novčići su tamniji od pozadine, pa INV daje novčić = 255 | prag 184, 43 objekta: novčići sa rupama i tačkice šuma |
| 2. zatvaranje 5×5, popunjavanje rupa, otvaranje 9×9 | rupe od odsjaja nestanu, tačkice takođe | **maska**: tačno 8 punih novčića |
| 3. LAB kanal a* > 8 | crvenkasti pikseli | **marker**: 6371 px, svi u bakarnom |
| 4. rekonstrukcija markera po masci | marker se širi do ivice svog novčića | **rezultat**: 1 novčić, 92×98 px, 6976 px |

### Zašto rekonstrukcija, a ne samo prag po boji?
Marker ne pokriva ceo novčić: 6371 od 6976 piksela, jer odsjaj i tamna ivica nisu crvenkasti. Zato boja samo kaže
**koji** je novčić, a oblik daje maska. Dovoljan je i jedan pogođen piksel. Srebrni nemaju marker, pa nestanu.

### Kako rade rupe
`popuni_rupe` je opet rekonstrukcija: marker je okvir slike, a maska je pozadina. Do prave pozadine se stiže sa ivice
slike, a do rupe u novčiću ne, jer je zatvorena. Sve do čega se nije stiglo je novčić. Za razliku od velikog
zatvaranja, ovo popuni rupu bilo koje veličine i ne može da spoji dva bliska novčića. Malo zatvaranje pre toga samo
zakrpi prekide na ivici.

### Zašto LAB, kanal a*
a* je osa zeleno–crveno i odvojena je od svetline. Srednja vrednost u bakarnom je oko 13, a u srebrnim oko 0. Prag nije
osetljiv: za svaku proverenu vrednost od 5 do 20 rezultat je isti piksel u piksel. Za 4 prođe i jedan srebrni, a za 25 marker je prazan.

### Šta je dodato (za bonus poene)
- prag se bira sam (Otsu), a ne ručno;
- rupe se popunjavaju rekonstrukcijom, a ne velikim zatvaranjem;
- marker se nalazi po boji u LAB prostoru, pa radi gde god da je novčić na slici.

### Pitanja koja asistent može da postavi
- **Šta je maska, a šta marker?** Maska su svi puni novčići i granica do koje sme da se širi. Marker su crvenkasti pikseli od kojih širenje kreće.
- **Zašto `THRESH_BINARY_INV`?** Pozadina je bela, a objekat treba da bude 255.
- **Kada bi ovo palo?** Kad bi se bakarni i srebrni novčić dodirivali: u masci bi bili jedan objekat, pa bi rekonstrukcija uzela oba.

---

## Zadatak 3: Bele zvezde (top-hat + rekonstrukcija)

### Šta se traži
Binarna maska: **bele** zvezde belo, sve ostalo (žute zvezde, planete, Mesec, oblaci) crno.

### Pojmovi (slajd „Morfološke operacije“)
- **Erozija** = minimum filter (svetli objekti se smanje), **dilatacija** = maksimum filter (porastu).
- **Otvaranje** = `δ(ε(I))`, prvo erozija pa dilatacija. Briše svetle objekte **manje** od strukturnog elementa, veće ostavlja.
- **Top-hat** = `I − δ(ε(I))` = slika minus otvaranje. Ostane baš ono što je otvaranje obrisalo: **sitno i svetlo**.
- **Morfološka rekonstrukcija**: ulazi su marker i maska. Marker se širi dilatacijom, posle svakog koraka
  AND sa maskom, sve do zasićenja. Izlaz su **oni objekti maske koji sadrže marker**. Više u `knowledge/maska.md`.

### Koraci i brojke (ispis skripte)
| Korak | Šta | Rezultat |
|---|---|---|
| 1 | top-hat, elipsa 15×15 | zvezde ostanu, oblaci i planete nestanu |
| 2 | prag top-hat > 30 | 628 objekata: zvezde **i 176 komadića teksture Meseca** |
| 3 | izbaci Mesec i planete | 452 zvezde |
| 4 | marker = žuti pikseli (LAB b* > 14) unutar maske | par piksela u svakoj žutoj zvezdi |
| 5 | rekonstrukcija(marker, maska) | 111 celih žutih zvezda |
| 6 | maska − žute | **341 bela zvezda** → `Zadatak 3/izlaz/z3_bele_zvezde.png` |

```python
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
otvorena = cv2.morphologyEx(siva, cv2.MORPH_OPEN, k)
tophat = cv2.subtract(siva, otvorena)                               # = MORPH_TOPHAT
_, sve_zvezde = cv2.threshold(tophat, 30, 255, cv2.THRESH_BINARY)

_, velika_tela = cv2.threshold(otvorena, 140, 255, cv2.THRESH_BINARY)   # posle otvaranja ostanu samo velika tela
velika_tela = cv2.dilate(velika_tela, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
maska = cv2.bitwise_and(sve_zvezde, cv2.bitwise_not(velika_tela))

lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
zuto = (lab[:, :, 2] > 128 + 14).astype(np.uint8) * 255
marker = cv2.bitwise_and(zuto, maska)
zute = rekonstrukcija(marker, maska)
bele = cv2.subtract(maska, zute)
```

### Ključna odluka: zašto je marker od ŽUTIH piksela
Prvo što pada na pamet je „marker = beli pikseli“. To ne radi, jer **žute zvezde imaju presvetljen centar**
(R = G = 255, a i B je visok), dakle centar žute zvezde izgleda belo. Oreol (rub) žute zvezde je žut, a to nema
nijedna bela zvezda. Zato je sigurnije tražiti žuto pa ga oduzeti.

Skripta to i meri (funkcija `uporedi_sa_belim_markerom`):
```
direktan 'beli' marker: 231 zvezda, od toga 39 ŽUTIH (greška), a promašio bi 149 belih
```
Sa žutim markerom nema nijedne zamene (proverio sam uvećano na `z3_oznaceno.png`: zeleni krug = bela, crveni = žuta).

**Zašto je rekonstrukcija potrebna, a ne samo prag na boji?** Prag na žutom hvata samo **deo** piksela žute zvezde
(oreol), ne i beo centar. Rekonstrukcija od tih par piksela „razlije“ marker po celoj zvezdi iz maske,
pa se oduzme **cela** žuta zvezda, zajedno sa belim centrom.

### Zašto LAB, kanal b*
LAB razdvaja svetlinu (L) od boje (a*: zeleno ↔ crveno, b*: plavo ↔ žuto). Belo i sivo imaju b* ≈ 0
(u OpenCV-u je to 128, jer se čuva b* + 128). Žuto ima b* > 0. Prag ne zavisi od toga koliko je zvezda svetla.
U HSV-u je zasićenost S nestabilna kod tamnih piksela (malo šuma da S od 0 do 200).

### Kako su izabrani parametri
| Parametar | Vrednost | Zašto |
|---|---|---|
| strukturni element za top-hat | elipsa 15×15 | najveća zvezda ima 37 piksela (prečnik ~7), najmanja planeta ~80 px u prečniku. 15 je između. |
| prag top-hat-a | 30 | 99% piksela pozadine ima top-hat ≤ 6, pa 30 ne hvata šum. Otsu bi dao 76 i izgubio najbleđe zvezde. |
| prag za velika tela | 140 | posle otvaranja ostanu samo Mesec i 3 planete (> 140). Oblaci ne prelaze 106. |
| prag žutog | b* > 14 | zvezde sam poređao po b* i pogledao: do ~13 izgledaju bele, od ~15 krem i žute. U prelazu (12–15) je samo 12 od 421 zvezde, pa pomeranje praga za ±2 menja najviše 7 zvezda. |
| kernel u rekonstrukciji | 3×3 | marker sme da pređe samo na **dodirni** piksel. Sa 7×7 (kao u primeru sa vežbi) mogao bi da preskoči prazninu od 3 piksela i „zarazi“ susednu belu zvezdu. |

### Šta je dodato (za bonus poene, „svaka značajna modifikacija“)
1. **Izbacivanje Meseca i planeta.** Top-hat ostavlja sitne svetle detalje teksture Meseca (kratere). To je 176
   lažnih „zvezda“, i to sivih, dakle bile bi proglašene za bele. Velika tela nađemo iz **otvorene** slike
   (u njoj su ostala samo ona), pa ih proširimo i izbacimo iz maske.
2. **Obrnuta logika markera** (žuto pa oduzmi), sa izmerenim razlogom zašto direktan beli marker greši.
3. **Boja u LAB prostoru** (b* kanal) umesto RGB/HSV.
4. **Brojanje i označena slika** (`z3_oznaceno.png`): 341 bela, 111 žutih.

### Pitanja koja asistent može da postavi
| Pitanje | Odgovor |
|---|---|
| Šta radi top-hat i zašto baš on? | `I − otvaranje(I)`. Ostavi objekte manje od strukturnog elementa i svetlije od okoline. Zvezde su takve, a oblaci i planete nisu. Usput izbriše i neravnomernu pozadinu (oblake), pa jedan prag radi svuda. |
| Šta bi bilo sa običnim pragom na sivoj slici? | Uhvatio bi planete, Mesec i svetle oblake, a promašio bleđe zvezde u tamnim delovima. |
| Kako bira veličinu strukturnog elementa? | Veći od najveće zvezde, manji od najmanjeg tela koje ne želiš. |
| Šta su marker i maska kod tebe? | Maska = sve zvezde (top-hat + prag, bez Meseca i planeta). Marker = žuti pikseli unutar maske. |
| Kada se rekonstrukcija završava? | Kad dilatacija + AND više ništa ne menja (zasićenje), `np.array_equal(prosiren, marker)`. |
| Zašto AND sa maskom posle svake dilatacije? | Da marker ne izađe iz objekta. Bez toga bi samo rastao zauvek. |
| Zašto ne marker od belih piksela? | Žute zvezde imaju beo, presvetljen centar. Izmereno: 39 žutih bi ušlo kao bele. |
| Šta se dešava sa zvezdom tik uz Mesec? | Izgubi se, jer izbacujemo i pojas od ~10 px oko velikih tela. To je cena za uklanjanje teksture Meseca. |

---

## Zadatak 4: Comic filter

### Osnovna verzija (5 poena), tačno po tekstu
```python
zamucena = cv2.GaussianBlur(img, (5, 5), 1.5)                            # 1. Gaus protiv šuma
siva = cv2.cvtColor(zamucena, cv2.COLOR_BGR2GRAY)
ivice = cv2.Canny(siva, 20, 60, L2gradient=True)                         # 2. Canny
glatka = cv2.medianBlur(img, 7)                                          # 3. medijan, ujednačene površine
rez = (glatka // 32) * 32 + 16                                           # 4. kvantizacija, 8 nivoa
rez[cv2.dilate(ivice, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0] = 0   # 5. debele crne ivice
```

- **Kvantizacija** `(v // 32) * 32 + 16`: `v // 32` kaže u kom je intervalu (0..7), `* 32` vrati početak
  intervala, `+ 16` pomeri na sredinu. Tako 0–31 → 16, 32–63 → 48, ..., 224–255 → 240. Radi na uint8 bez
  prelivanja, jer je najveća vrednost 240. Ide na svaki kanal posebno, pa je ukupno 8 × 8 × 8 = 512 boja.
- **Redosled:** ivice se crtaju **poslednje**. Da je kvantizacija posle, crna 0 bi postala 16 (tamnosiva).
- **Gaus pre Canny-ja:** Canny računa gradijent, a gradijent pojačava šum. Bez zamućenja bi tekstura kruške i
  stola dala gomilu sitnih ivica.
- **Medijan, a ne Gaus, za boje:** medijan čuva oštre prelaze između površina, a izbriše sitne detalje
  (fleke na kruški). Zato površine izgledaju „ravno obojene“.

**Pragovi Canny-ja (eksperiment, `Zadatak 4/izlaz/z4_canny_pragovi.png`):**

| Pragovi | Udeo piksela ivica | Šta se vidi |
|---|---|---|
| 20 / 60 | 0,98% | sve konture, i šolja. Malo viška kod senki krušaka. **Izabrano.** |
| 40 / 120 | 0,58% | **šolja nestane** |
| 60 / 180 | 0,40% | ostaju samo jake ivice, konture se kidaju |
| 100 / 250 | 0,22% | samo delovi čajnika |

Zašto šolja nestaje: **žuta šolja i svetloplava pozadina imaju skoro istu sivu vrednost**. U sivoj slici
između njih skoro nema ivice, pa tu ivicu Canny pronađe tek sa niskim pragovima.

### Bonus verzija (`comic_bonus`, svaka stavka je jedna „značajna novina“)
| | Šta | Zašto |
|---|---|---|
| **B1** | Canny na svakom kanalu (B, G, R) posebno, pa OR | rešava problem šolje: u plavom kanalu je razlika žuto/plavo ogromna. Zato po kanalu mogu i viši pragovi (40/120), pa ima manje šuma. |
| **B2** | brisanje sitnih komada ivica (povezane komponente < 40 piksela) | ostanu konture, nestanu „mrvice“ od teksture kruške i stola |
| **B3** | zasićenost × 1,4 (HSV) | stripovi imaju jarke boje |
| **B4** | halftone (Ben-Day tačkice) | tipičan izgled štampanog stripa sa referentne slike: mreža tačaka zarotirana za 45°, tačka je veća gde je slika tamnija, pa se senke „crtaju“ tačkama |

Halftone ukratko: za svaki piksel izračunamo koliko je daleko od centra najbliže tačke mreže (koordinate
zarotirane za 45°, pa `% korak`). Poluprečnik tačke je `0.5 · korak · √tamnoća`. Koren je zato što je površina
tačke ∝ r², pa je tada pokrivena površina ∝ tamnoća. Pikseli unutar tačke se potamne (× 0,6).

### Pitanja koja asistent može da postavi
| Pitanje | Odgovor |
|---|---|
| Koji su koraci Canny-ja? | Gradijent (Sobel), non-maxima suppression (tanke ivice), dva praga, pa rekonstrukcija: niži prag je maska, viši je marker. Slaba ivica ostaje samo ako je povezana sa jakom. |
| Zašto dva praga? | Visok prag daje sigurne, ali isprekidane ivice. Nizak daje cele ivice, ali i šum. Rekonstrukcija uzme cele ivice, ali samo one koje dodiruju sigurnu. |
| Zašto dilatacija ivica? | Canny daje ivice debljine 1 piksel, a strip ima debele linije. Dilatacija = maksimum filter, pa linija postane široka kao kernel. |
| Zašto `L2gradient=True`? | Jačina gradijenta se računa kao `√(Gx² + Gy²)` umesto `|Gx| + |Gy|`. Tačnije je, i tako je u primeru sa vežbi. |
| Kako si izabrao pragove? | Probao sam 4 para i gledao (tabela iznad). Na vežbama je za to bio trackbar (`Canny.py`). |
| Zašto je kvantizacija `// 32`? | 256 / 8 = 32: osam intervala širine 32, svaki ide u svoju sredinu. |

---

## Teorija 3. termina na jednom mestu (za test)

| Pojam | Sa slajda |
|---|---|
| Histogram | broj svake vrednosti piksela; matematički je funkcija gustine verovatnoće |
| Operacije nad histogramom | gama korekcija, ekvalizacija, histogram matching |
| Ekvalizacija | `s_k = round((L−1) · C_k)`, `round(z) = ⌊z + ½⌋` (primer sa 3×3 slikom je gore) |
| Binarna slika | samo dve vrednosti, 0 i 255; rezultat segmentacije |
| Prag (threshold) | ulaz slika, izlaz binarna slika (maska). Ručni ili **Otsu**, koji je samo za **bimodalne** slike |
| Erozija `ε(I)` | minimum filter |
| Dilatacija `δ(I)` | maksimum filter |
| Otvaranje | `δ(ε(I))`: briše male svetle objekte |
| Zatvaranje | `ε(δ(I))`: popunjava male tamne rupe |
| Top-hat | `I − δ(ε(I))`: ostavi male svetle objekte |
| Hit-Miss | traži tačan oblik (i gde mora biti 1 i gde mora biti 0) |
| Rekonstrukcija | ulaz marker i maska, dilatacija (ili erozija) do zasićenja, izlaz su objekti maske koji sadrže marker |
| Canny | gradijent → NMS → niži prag = maska → viši prag = marker → rekonstrukcija |

Detaljnije o maski, markeru i rekonstrukciji (sa pokretanim primerima): `knowledge/maska.md` i `knowledge/maska_primeri.md`.
