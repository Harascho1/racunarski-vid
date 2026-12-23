# Maska

> Računarski vid, računske vežbe, termin 3 (binarne slike, prag, morfologija, Canny). To je gradivo za **Lab 2 (26.11.)**.
> Primeri sa kodom: [maska_primeri.md](maska_primeri.md).

## Kratak odgovor

**Maska je binarna slika iste veličine kao originalna slika, koja za svaki piksel kaže „da“ ili „ne“.**
Bela (255) znači „ovaj piksel me zanima“, a crna (0) znači „ignoriši ga“.

Maska sama ne menja sliku. Ona **bira piksele**, a neka druga operacija onda radi samo sa izabranim pikselima
(izdvoji ih, izmeri, obriši, popuni, oboji…).

Definicija sa slajda „Праговање (Thresholding)“, termin 3:

> **Улаз: слика, Излаз: бинарна слика (маска).**

A sa slajda „Бинарне слике“: slike sa samo dve vrednosti piksela, **0 i 255**, koje **predstavljaju rezultat segmentacije**.
Drugim rečima, maska je odgovor na pitanje „gde je objekat?“.

Intuicija: maskirna traka kod krečenja. Ono što je prelepljeno ne dobije boju, a ostalo dobije.
Maska je ta traka, a krečenje je operacija koju primeniš kroz nju.

```
slika            maska (prag 127)      slika AND maska
 10 200  30        0 255   0             0 200   0
220  50 240      255   0 255           220   0 240
 70 210  90        0 255   0             0 210   0
```

## Čemu služi

Maska razdvaja posao na dva koraka: **prvo odluči GDE, pa onda radi ŠTA.**

| Upotreba | Kako | Primer |
|---|---|---|
| **Segmentacija** (izdvajanje objekta) | `cv2.bitwise_and(img, img, mask=maska)` | ostane samo objekat, pozadina je crna |
| **Merenje** | `cv2.countNonZero(maska)`, `cv2.mean(img, mask=maska)` | površina objekta u pikselima, prosečna boja objekta |
| **Histogram dela slike** | `cv2.calcHist([img], [0], maska, ...)` | histogram samo lica, a ne cele slike |
| **Izmena samo nekih piksela** | `img[maska > 0] = 0` | obriši ili oboji označene piksele |
| **Spajanje dve slike** | `np.where(maska > 0, A, B)` | gde je maska uzmi A, inače B (zamena pozadine) |
| **Popravka oštećenih piksela** | `cv2.inpaint(img, maska, ...)` | maska kaže **koje** piksele treba popuniti iz okoline |
| **Ulaz u morfološku rekonstrukciju** | maska + marker | zadrži samo objekte koje marker „dodiruje“ |
| **Filtriranje u frekventnom domenu** | `F * maska` | maska bira koje frekvencije ostaju (idealni NP/VP, notch) |

Mnoge OpenCV funkcije imaju argument `mask=`: `bitwise_and/or`, `add`, `mean`, `calcHist`, `minMaxLoc`…
Uvek znači isto: **računaj samo tamo gde maska nije 0.**

## Kako se dobija maska

| Način | Funkcija | Kada |
|---|---|---|
| **Prag** (thresholding) | `cv2.threshold(siva, T, 255, cv2.THRESH_BINARY)` | objekat je svetliji ili tamniji od pozadine |
| **Otsu** (prag sam bira) | `cv2.threshold(siva, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)` | **samo za bimodalne slike** (slajd): histogram ima dva brega |
| **Opseg boje** | `cv2.inRange(hsv, donja, gornja)` | „sve što je zeleno“ |
| **Razlika** | `cv2.absdiff(a, b) > prag` | šta se promenilo ili šta odstupa (Lab 1, Zadatak 1, slika 3) |
| **Crtanje** | `np.zeros` + `cv2.circle(maska, c, r, 255, -1)` | geometrijski oblik koji znaš unapred (idealni NP filter) |
| **Detektor ivica** | `cv2.Canny(...)` | izlaz Canny-ja je takođe binarna slika |

Posle praga maska je obično „prljava“ (tačkice, rupe), pa se **čisti morfologijom** (slajd „Морфолошке операције“):

| Operacija | Definicija sa slajda | Šta radi masci |
|---|---|---|
| **Erozija** `ε(I)` | minimum filter | beli objekti se tanje, sitne tačkice nestaju |
| **Dilatacija** `δ(I)` | maksimum filter | beli objekti se šire, male rupe se zatvaraju |
| **Otvaranje** `δ(ε(I))` | prvo erozija, pa dilatacija | **briše sitne tačkice**, objekat zadrži veličinu |
| **Zatvaranje** `ε(δ(I))` | prvo dilatacija, pa erozija | **popunjava rupe** u objektu |

## Maska u morfološkoj rekonstrukciji

Ovde maska ima uži, tačno određen smisao. Slajd „Морфолошка реконструкција“:

> Улаз су две бинарне слике: **маркер и маска**.
> Врши се операција дилатације или ерозије све док не дође до засићења.
> Излаз је маска која садржи **само елементе који садрже маркер**.

Uloge:

- **Marker** je seme: nekoliko tačaka za koje znaš da su sigurno deo objekta koji hoćeš.
- **Maska** je granica: marker sme da raste **samo unutar maske**.

Postupak (rekonstrukcija dilatacijom):

```
X₀ = marker AND maska
X_{k+1} = dilatacija(X_k) AND maska      ← raste, ali ga maska „seče“
ponavljaj dok X_{k+1} == X_k              ← zasićenje
```

Marker se „razlije“ po objektu u kome se nalazi i popuni ga do kraja, ali ne može da preskoči u drugi objekat
jer između njih maska ima nule. Primer sa slajda: maska ima **4** objekta, marker ima tačkice u **2** od njih,
izlaz ima tačno ta **2** objekta, i to cela (provereno kodom, 31 iteracija).

Isti rezultat daje i „zadrži povezane komponente maske koje sadrže bar jedan piksel markera“ (`cv2.connectedComponents`).
To je dobar način da proveriš rezultat.

## Maska u Canny detektoru ivica

Slajd „Canny детектор ивица“:

1. Gradijent slike
2. Non-maxima suppression (istanjivanje ivica na 1 piksel)
3. **Pragovanje gradijenta nižim pragom → maska**
4. **Pragovanje gradijenta višim pragom → marker**
5. **Morfološka rekonstrukcija**

Ideja: viši prag daje samo **sigurne** ivice, ali isprekidane. Niži prag daje **sve** moguće ivice, ali i šum.
Rekonstrukcija zadrži slabu ivicu samo ako je **povezana sa jakom**. Usamljeni šum nema marker, pa nestaje.
To se zove **histerezno pragovanje**, a `cv2.Canny(img, nizi, visi)` ga radi unutra.

Provereno kodom: `rekonstrukcija(marker=Canny(visi, visi), maska=Canny(nizi, nizi))` je **piksel po piksel jednaka**
`cv2.Canny(img, nizi, visi)` (0 piksela razlike za pragove 50/150, 100/200 i 30/90).

## Maska u frekventnom domenu (veza sa Lab 1)

Isti princip „bira šta ostaje“, samo što maska sad stoji na **spektru**, a ne na slici:

| Filter | Maska na pomerenom spektru (`fftshift`) | Gde je u projektu |
|---|---|---|
| Idealni **NP** (niskopropusni) | beli krug u centru (niske frekvencije) | `examples/Filtering.py`, `low_pass_filter`, radijus 50 |
| Idealni **VP** (visokopropusni) | obrnuto: crn krug u centru, `1 − maska` | `examples/Filtering.py`, `high_pass_filter` |
| **Notch** | crne tačkice samo na vrhovima periodičnog šuma | Lab 1, Zadatak 4: `F[maska] = 0` |

NP maska i VP maska zajedno pokrivaju ceo spektar, pa je **NP slika + VP slika = originalna slika** (provereno kodom).

### Lab 1, Zadatak 4: maska je srce rešenja

Zadatak kaže: nađi svetle tačke u amplitudi spektra i postavi ih na 0. Taj spisak tačaka **je maska**,
i to napravljena tačno alatima iz 3. termina (`labs/lab1/Zadatak 4/zadatak4.py`, redovi 46–57):

```python
D = S - cv2.blur(S, (15, 15))                       # koliko je tačka svetlija od okoline
vrhovi = (D > PRAG) & (rastojanje > R_CENTAR)       # 1) pragovanje  2) AND dve maske
maska = cv2.dilate(vrhovi.astype(np.uint8), jezgro) > 0   # 3) dilatacija proširi masku
F_filt[maska] = 0                                   # 4) maska bira frekvencije koje se brišu
```

| Korak | Maska | Zašto | Provereno na svih 5 slika |
|---|---|---|---|
| Pragovanje `D > 2.2` | tačke bar ~9× jače od okoline | to su vrhovi šuma | prag uhvati **5** tačaka |
| `rastojanje > 6` | sve osim malog kruga u centru | centar je sama slika; jedna od 5 tačaka je `F(0,0)` | ostanu **4** (2 para) |
| AND te dve | vrhovi šuma, bez centra | | da se ugasi i centar, prosečna osvetljenost padne sa **124 na 0** |
| Dilatacija (elipsa 5×5) | svaka tačka postane mrlja od 17 px | energija sinusoide se razlije i na susedne frekvencije | **68 px**, samo 0,026% spektra; bez dilatacije rezultat odstupa i do **18 nivoa sive** (slika_1) |
| `F_filt[maska] = 0` | | ovo je **notch filter** | |

Dve stvari koje vredi znati ako te pitaju:

- **Ovde maska kaže šta se BRIŠE** (True = postavi na 0), a kod NP filtra iz `Filtering.py` šta se ZADRŽAVA (`F * maska`).
  Isto je: `F[maska] = 0` je isto što i `F * ~maska`, pa je spektar notch filtra `H = 1 − maska`.
- `vrhovi.astype(np.uint8)` pre `cv2.dilate` **nije ukras**: `cv2.dilate` ne prima bool niz ni na 4.5.5
  (`Expected Ptr<cv::UMat> for argument 'src'`) ni na 5.0.0 (`not implemented`). Posle `> 0` maska je opet bool,
  što je u redu jer je koristi NumPy (`F_filt[maska]`), a ne OpenCV.

## Za razlikovanje: maska ≠ kernel

U nekim knjigama (npr. Gonzalez & Woods) i u starijoj domaćoj literaturi „maska“ znači **kernel** filtra
(„maska filtra“, „Sobelova maska“). **U ovom predmetu nije tako:** na slajdovima je **кернел** mala matrica težina
(termin 2), a **маска** je binarna slika (termin 3). Ako te pitaju „šta je maska“, misle na binarnu sliku.

| | Maska | Kernel |
|---|---|---|
| Veličina | **ista kao slika** | mala (3×3, 5×5…) |
| Vrednosti | samo 0 i 255 | proizvoljni brojevi (težine) |
| Šta određuje | **KOJI** pikseli se obrađuju | **KAKO** se računa novi piksel |
| Kako se primenjuje | piksel po piksel (AND, indeksiranje) | klizi po slici (konvolucija) |
| U OpenCV | argument `mask=` | argument `kernel` u `filter2D` |

Treći pojam koji liči na oba: **strukturni element** u morfologiji (`np.ones((3,3))`, `cv2.getStructuringElement`).
Mali je i binaran kao mala maska, ali ima ulogu kernela (klizi po slici), pa se u OpenCV-u argument i zove `kernel`.

## Zamke u kodu

| Zamka | Šta se desi | Rešenje |
|---|---|---|
| `T, maska = cv2.threshold(...)` | funkcija vraća **par** (prag, slika); `maska = cv2.threshold(...)` je tuple | uvek raspakuj u dve promenljive |
| Prag je **strogo veći** | `THRESH_BINARY` sa T=100: piksel 100 → 0, 101 → 255 | |
| **Bool** maska u OpenCV funkciji | na labu (OpenCV **4.5.5**) `mask=img > 127` baca grešku `Expected Ptr<cv::UMat> for argument 'mask'`. U tvom venv-u (5.0.0) prolazi, pa grešku nećeš videti kod kuće! | `(img > 127).astype(np.uint8) * 255` |
| **uint8** maska u NumPy indeksiranju | `img[maska]` sa 0/255 ne bira piksele, nego **indeksira redove** brojevima 0 i 255 → `IndexError` | `img[maska > 0]` |
| `~maska` na uint8 | radi za 0/255 (`~255 = 0`), ali `~1 = 254`, ne 0 | `cv2.bitwise_not(maska)` ili `255 - maska`, ili radi sa bool |
| Maska u boji | maska mora biti **jedan kanal** (2D); 3-kanalna maska → `Assertion failed` | i za sliku u boji maska je 2D, važi za sva 3 kanala |
| Veličina | maska mora biti **iste veličine** kao slika | |

Za OpenCV `mask=` važi: **svaka vrednost različita od 0 je „uključena“**, pa i maska 0/1 radi isto kao 0/255.
Ali za prikaz (`plt.imshow`, `cv2.imshow`) i za `bitwise_not` drži se dogovora **0/255**.

## Provera znanja

1. Šta je maska? → binarna slika iste veličine kao slika; 255 = piksel koji se obrađuje, 0 = ignoriše se.
2. Šta je izlaz praga (thresholding)? → maska (slajd: „Улаз: слика, Излаз: бинарна слика (маска)“).
3. Kada sme da se koristi Otsu? → samo za bimodalne slike (histogram sa dva brega).
4. Kako izdvojiti samo objekat sa slike? → `cv2.bitwise_and(img, img, mask=maska)`.
5. Kako izračunati površinu objekta? → `cv2.countNonZero(maska)`.
6. Šta su ulazi morfološke rekonstrukcije i šta je izlaz? → marker i maska; izlaz su objekti maske koji sadrže marker.
7. Zašto rekonstrukcija ne „pobegne“ iz objekta? → posle svake dilatacije radi se AND sa maskom.
8. Šta je maska, a šta marker u Canny-ju? → maska = gradijent iznad nižeg praga, marker = gradijent iznad višeg praga.
9. Kako otvaranje i zatvaranje čiste masku? → otvaranje briše sitne tačkice, zatvaranje popunjava rupe.
10. Po čemu se maska razlikuje od kernela? → maska bira KOJE piksele (veličine slike, 0/255), kernel određuje KAKO (mali, težine).

## Gde je to u projektu

- Slajdovi: `docs/refs/vezbe/Рачунарски вид - трећи термин.pdf`
  (str. 11 binarne slike, 12 pragovanje, 13 morfologija, 14–15 rekonstrukcija sa slikama maske i markera, 17 Canny).
- Lab 1, maska u praksi: `labs/lab1/Zadatak 1/zadatak1_staro.py` (maska šuma + `cv2.inpaint`), `labs/lab1/Zadatak 4/zadatak4.py` (notch maska na spektru).
- Kod sa vežbi: `examples/Filtering.py` (`low_pass_filter` i `high_pass_filter` prave kružnu masku petljom).
