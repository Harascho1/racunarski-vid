# Računarski vid: plan učenja za Lab 1

**Lab 1 je u četvrtak 19.11.2026.** Nosi 10 poena: zadatak (5) + test (5).
- **Test pokriva termine 1 i 2** računskih vežbi i predavanja. Termin 3 (histogram, morfologija, Canny) dolazi tek na Lab 2 (26.11.).
- Uslov za izlazak na ispit je 25/50 poena sa svih 5 lab vežbi.
- Predavanja su `docs/refs/predavanja/CV02a_Filtiranje.pdf` i `CV02b_Frekventni_domen.pdf` (prof. Milosavljević). Sve što one dodaju u odnosu na računske je u **Bloku 4**.

Šta se gde nalazi (`primeri/` i `Zadatak K/` su u `labs/lab1/`):

| Fajl | Šta je |
|---|---|
| `primeri/primeri_racunske.py` | svi ručni primeri sa slajdova računskih, izračunati korak po korak i provereni |
| `primeri/primeri_predavanja.py` | svi primeri sa „?“ iz predavanja (box/medijan, 4 filtra, Gaus, aliasing, dekonvolucija, JPEG), provereni |
| `primeri/izlaz/` | slike iz primera (`p_aliasing.png`, `p_dekonvolucija.png`) |
| `Zadatak 1/zadatak1.py` … `Zadatak 4/zadatak4.py` | rešenja lab zadataka, svako u folderu svog zadatka pored ulaznih slika |
| `Zadatak K/izlaz/` | rezultati zadatka K (npr. `z4_pregled.png`), prave se pokretanjem |
| `examples/Filtering.py` | primer koda sa vežbi (FFT, LP/HP filter, dodavanje periodičnog šuma). Ima zamke, vidi Blok 4C |

Pokretanje:
```bash
cd labs/lab1
../../.venv/bin/python primeri/primeri_racunske.py
../../.venv/bin/python primeri/primeri_predavanja.py
../../.venv/bin/python "Zadatak 1/zadatak1.py"     # isto za 2, 3, 4
```

---

## Raspored (2 dana)

| Kada | Šta | Vreme |
|---|---|---|
| **Utorak uveče** | Blok 1 (signali i sistemi) + Blok 2 (konvolucija, filtri) + **Blok 4A** (filtriranje sa predavanja) + pokreni `primeri_racunske.py` i `primeri_predavanja.py` i sve sam izračunaj na papiru | ~3 h |
| **Sreda** | Blok 3 (Furije) + **Blok 4B** (frekventni domen sa predavanja) + Zadaci 1–4: pročitaj kod, pokreni ga, menjaj parametre, pa **napiši bar Zadatak 2 i 4 sam od nule** | ~5 h |
| **Četvrtak ujutru** | Samoproveru na kraju fajla prođi bez gledanja odgovora | ~45 min |

---

## Blok 1: Signali i sistemi (termin 1)

### Osnovni pojmovi
- **Signal = funkcija.** Siva slika je funkcija `f(x, y)` → intenzitet.
- **Sistem = ?** (pitanje sa slajda). Odgovor: sistem je **funkcija koja preslikava signal u signal** (operator), `y = S x`. Ulaz mu je cela funkcija i izlaz mu je cela funkcija. Filter je sistem.
- Tabela „Image processing / CV / grafika“ (moguće pitanje):

| ulaz → izlaz | Slika | Model |
|---|---|---|
| **Slika** | Obrada slike (Image Processing) | **Računarski vid** (Computer Vision) |
| **Model** | Računarska grafika | Komputaciona geometrija |

### Podela signala (slajd sa „????“)
Redovi opisuju **ulaz** funkcije (vreme/prostor), a kolone **izlaz** (amplitudu/vrednost):

| vreme \ amplituda | diskretna | kontinualna |
|---|---|---|
| **diskretno** | **digitalan** | **diskretan** (odabran) |
| **kontinualno** | **????** = **kvantovan (kvantizovan) signal** | **kontinualan** (analogni) |

Digitalna slika je diskretna i po prostoru (pikseli) i po amplitudi (0–255).

### Osobine sistema: definicije i **kako ih proveravaš**

| Osobina | Definicija | Brz test |
|---|---|---|
| **Linearnost** | aditivnost `S(x+y)=Sx+Sy` **i** homogenost `S(ax)=aSx` | Pre svega: `S(0)` mora biti 0. Ako ima `x²`, `|x|`, `+konstanta`, `median`, `max` → **nije** linearan |
| **Vremenska (prostorna) invarijantnost** | pomeraj ulaza daje isti pomeraj izlaza: `S(x(t+T)) = (Sx)(t+T)` | Ako se `n` (ili `t`) pojavljuje **van** argumenta `x(·)` (npr. `n·x[n]`), ili je argument `x[-n]`, `x[2n]` → **nije** TI |
| **Kauzalnost** | izlaz u `t` zavisi samo od ulaza u `t` i ranije | Ima li `x[n+1]`, `x[n+k]` za `k>0`? Onda **nije** kauzalan |
| **Bez memorije** | izlaz u `t` zavisi **samo** od ulaza u `t` | Bilo koje `x[n-1]`, `x[n+1]` ili suma → **ima** memoriju |
| **Stabilnost (BIBO)** | ograničen ulaz → ograničen izlaz | Probaj `x[n]=1` za sve `n`. Ako izlaz raste u beskonačnost (`n·x[n]`, akumulator `Σ`) → **nestabilan** |
| **Invertibilnost** | postoji `S'` tako da `x = S'(Sx)` | Gubi li se informacija? `x²` (znak), `|x|`, `0·x`, medijan → **nije** invertibilan |

Bez memorije ⇒ kauzalan, ali obrnuto ne važi.

**Tabela za vežbanje.** Pokrij desni deo i pokušaj sam:

| Sistem | Lin. | TI | Kauz. | Bez mem. | Stab. | Inv. |
|---|---|---|---|---|---|---|
| `y[n] = 2x[n]` | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| `y[n] = x[n] + 3` | ❌ (S(0)=3) | ✅ | ✅ | ✅ | ✅ | ✅ |
| `y[n] = x[n]²` | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ (znak) |
| `y[n] = x[n-1]` | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ |
| `y[n] = x[n+1]` | ✅ | ✅ | ❌ | ❌ | ✅ | ✅ |
| `y[n] = n·x[n]` | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ (n=0) |
| `y[n] = Σ_{k≤n} x[k]` (akumulator) | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ (`x[n]=y[n]-y[n-1]`) |
| `y[n] = x[-n]` | ✅ | ❌ | ❌ | ❌ | ✅ | ✅ |
| Box / Gausov filter | ✅ | ✅ | ❌ (koristi susede sa obe strane) | ❌ | ✅ | ❌ (praktično) |
| Medijan filter | ❌ | ✅ | ❌ | ❌ | ✅ | ❌ |

**Kako se dokazuje da nešto NIJE TI** (primer `y[n] = n·x[n]`):
1. Pomeri ulaz: `x₁[n] = x[n-n₀]` → `S x₁ = n·x[n-n₀]`
2. Pomeri izlaz: `y[n-n₀] = (n-n₀)·x[n-n₀]`
3. Pošto je `n ≠ n-n₀`, sistem **nije** TI.

### Predstavljanje sistema
- Kontinualni sistem se opisuje **diferencijalnom** jednačinom: `Σ aᵢ dⁱy/dtⁱ = Σ bᵢ dⁱx/dtⁱ`
- Diskretni sistem se opisuje **diferencnom** jednačinom: `Σ aᵢ y[n-i] = Σ bᵢ x[n-i]`
  - primer: `y[n] - 0.5·y[n-1] = x[n]` znači `a₀=1, a₁=-0.5, b₀=1`

---

## Blok 2: LTI sistemi, konvolucija, filtri (termin 2)

### Najvažnija ideja celog termina
1. **LTI** = Linearan + Vremenski Invarijantan.
2. **Dirakov impuls** `δ`: `δ(t)=0` za `t≠0`, a integral mu je 1. Diskretno: `δ[n]=1` za `n=0`, inače 0. U 2D je to slika sa jednim belim pikselom u sredini.
3. **Impulsni odziv** je `h = S δ`, tj. ono što sistem vrati kad mu daš impuls.
4. **Teorema o LTI sistemima:** `y = x * h`. **Ceo LTI sistem je potpuno opisan svojim impulsnim odzivom.**
5. **Kernel = impulsni odziv filtra.** Zato filtriranje slike = konvolucija slike sa kernelom.

### Konvolucija
- Kontinualno: `(f*g)(t) = ∫ f(τ) g(t-τ) dτ`
- Diskretno: `(f*g)[n] = Σ f[k] g[n-k]`
- **Recept:** okreni kernel (u 2D za 180°), postavi ga na poziciju, pomnoži element po element, saberi, pomeri i ponovi.
- **Veličina izlaza** za sliku N i kernel K:
  - `full` = N+K-1, npr. `[1,2,3]*[1,1] = [1,3,5,3]`
  - `valid` = N-K+1 (kernel ceo staje u sliku). Primer sa slajda: 7×7 * 3×3 → 5×5
  - `same` = N (ivice se dopunjavaju, ovo radi OpenCV)
- ⚠️ **Konvolucija ≠ korelacija.** Korelacija ne obrće kernel. `cv2.filter2D` zapravo radi **korelaciju**. Za simetrične kernele (box, Gaus, kernel sa slajda) svejedno je.

**Uradi sam na papiru** primer sa slajda „Кернел“ (I 7×7, K = `[[1,0,1],[0,1,0],[1,0,1]]`). Rezultat:
```
1 4 3 4 1
1 2 4 3 3
1 2 3 4 1
1 3 3 1 1
3 3 1 1 0
```

### Filtri
Na okolini `[[38,17,91],[14,66,5],[29,111,42]]` (slajd za medijan):

| Filter | Kernel | Rezultat | Linearan? | Dobar za |
|---|---|---|---|---|
| **Box (mean)** | `1/9 · [[1,1,1],[1,1,1],[1,1,1]]` | 413/9 = **45.89** | ✅ | Gausov šum (ali razmazuje ivice) |
| **Gausov** | `1/16 · [[1,2,1],[2,4,2],[1,2,1]]` (ili 5×5 sa `1/273`) | 758/16 = **47.38** | ✅ | **Gausov šum**; bolji od box-a jer bliži pikseli imaju veću težinu |
| **Medijan** | nema kernela! Sortiraj i uzmi sredinu | `5 14 17 29 [38] 42 66 91 111` → **38** | ❌ | **So i biber (impulsni) šum**; čuva ivice |

- **Zbir elemenata kernela je 1**, da se ne promeni osvetljenost slike. Zato `1/9`, `1/16`, `1/273`.
- Veće σ kod Gausa daje jače zamućenje. Veličina kernela se obično bira oko `6σ`.
- **Zašto medijan radi za so i biber, a prosek ne:** ekstremni pikseli (0 ili 255) posle sortiranja završe na krajevima niza i ne utiču na sredinu. Kod proseka se taj jedan piksel razmaže na celu okolinu.
- Medijan **nije LTI**, pa **nema** kernel i **ne može** da se uradi preko Furijea.

---

## Blok 3: Furijeova transformacija (termin 2)

### Šta je i šta treba da znaš
- Prevodi signal iz **prostornog** u **frekventni** domen: `X(jω) = ∫ x(t) e^{-jωt} dt`
- 2D DFT: `F(u,v) = Σₓ Σᵧ f(x,y) · e^{-j2π(ux/M + vy/N)}`
- **Ojler:** `e^{-jθ} = cos θ - j sin θ`. Napamet: `e⁰ = 1`, `e^{-jπ} = -1`, `e^{-j2π} = 1`, `e^{-jπ/2} = -j`, `e^{-j3π/2} = j`
- F je **kompleksan**:
  - **amplituda** `|F| = √(Re² + Im²)` kaže **koliko** ima neke frekvencije
  - **faza** `φ = atan2(Im, Re)` kaže **gde** je ta frekvencija, tj. nosi strukturu slike (ivice, oblike)
- **`F(0,0)` = zbir svih piksela** (DC komponenta, srednja osvetljenost × M·N)
- Prikaz spektra: `fftshift` pomera DC u **centar**, a `log(1+|F|)` je potreban jer je opseg vrednosti ogroman.
- **Centar spektra = niske frekvencije** (glatke površine). **Ivice spektra = visoke frekvencije** (ivice, detalji, šum).
- **Jedna sinusoida (pruge) na slici = par svetlih tačaka** simetričnih oko centra. Na tome se zasniva Zadatak 4.

### Ručni račun 2×2 DFT (sigurno pitanje na testu!)
Za M = N = 2 eksponent postaje `e^{-jπ(ux+vy)} = (-1)^{ux+vy}`, pa je sve samo **sabiranje i oduzimanje**:

```
f = | a  b |      F(0,0) = a + b + c + d        (sve +)
    | c  d |      F(0,1) = a - b + c - d        (menja se znak po koloni)
                  F(1,0) = a + b - c - d        (menja se znak po redu)
                  F(1,1) = a - b - c + d        (šahovska tabla)
```
Sa slajda: `f = [[1,2],[3,4]]` daje `F = [[10,-2],[-4,0]]`.
⚠️ Na poslednjem slajdu piše `F(1,0)`, a računa se **`F(1,1)`**. To je greška u slajdu.

**Vežbaj** (odgovori su ispod):
1. `f = [[5,5],[5,5]]`
2. `f = [[2,0],[0,2]]`
3. `f = [[1,0],[0,0]]`

<details><summary>Odgovori</summary>

1. `[[20,0],[0,0]]`: konstantna slika ima **samo DC**.
2. `[[4,0],[0,4]]`
3. `[[1,1],[1,1]]`: **impuls ima ravan spektar** (sadrži sve frekvencije podjednako).
</details>

### Teorema o konvoluciji
- **Konvolucija u prostoru = množenje u frekvenciji:** `F(f * g) = F(f) · F(g)`
- **Množenje u prostoru = konvolucija u frekvenciji:** `F(f · g) = F(f) * F(g)`
- Zašto je bitna: konvolucija velikim kernelom je spora (`O(N²K²)`), a FFT + množenje je brzo (`O(N² log N)`).
- Furijeova transformacija Gausa je **opet Gaus**. Širok u prostoru znači uzak u frekvenciji, pa jače zamućenje ostavlja manje frekvencija. Gausov filter je **niskopropusni** (low-pass).

---

## Blok 4: Šta dodaju predavanja (CV02a, CV02b) i Python slajdovi

> Test pokriva i predavanja. Ovde je samo ono što **nije** bilo na računskim. Svi brojevi su provereni u `primeri/primeri_predavanja.py`.

### 4A. Filtriranje (CV02a)

**Formule sa slajda** (obrati pažnju na znak!):
- **Korelacija:** `h[m,n] = Σ f[k,l] · I[m+k, n+l]` (ovo je formula na svim slajdovima i ovo radi `filter2D`)
- **Konvolucija:** `h[m,n] = Σ f[k,l] · I[m−k, n−l]` (kernel je okrenut)
- Iste su kad je kernel simetričan.

**„?“ sa slajdova** (slika 10×10 sa 0 i 90, prozor `[[90,0,90],[90,90,90],[0,0,0]]`):
- **Box filter `?` = 50** (zbir 450, pa 450/9)
- **Median `?` = 90** (sortirano `0 0 0 0 [90] 90 90 90 90`). Medijan je „popunio“ rupu i obrisao usamljeni beli piksel, a box ih je samo razmazao.
- Celu izlaznu sliku box filtra možeš da proveriš u skripti. Vežbaj nekoliko polja ručno.

**„Šta radi ovaj filter?“** (4 slajda sa „?“):

| Kernel | Šta radi |
|---|---|
| `[[0,0,0],[0,1,0],[0,0,0]]` | **ništa** (jedinični impuls = identitet) |
| `[[0,0,0],[0,0,1],[0,0,0]]` | **pomera sliku 1 px ulevo**, jer `h[m,n] = I[m,n+1]` (svaki piksel uzima vrednost sa desna). Prava konvolucija bi pomerila udesno |
| Sobel `[[1,0,-1],[2,0,-2],[1,0,-1]]` | **vertikalne ivice** (transponovan daje horizontalne). Uzima se apsolutna vrednost, jer prelaz tamno→svetlo daje negativan broj |
| `2·δ − (1/9)·box` | **izoštravanje** (sharpening): `2I − blur(I) = I + (I − blur(I))` = original + detalji. Zbir je 1, pa se osvetljenost ne menja |

**Svojstva konvolucije** (nabroj ih): komutativnost `a*b = b*a`, **asocijativnost** `a*(b*c) = (a*b)*c`, distributivnost `a*(b+c) = a*b + a*c`, množenje konstantom `ka*b = k(a*b)`, identitet `a*e = a` (e = `[0,0,1,0,0]`), linearnost, invarijantnost na pomeranje.
- ⚠️ **Korelacija NIJE asocijativna** (piše na slajdu).
- Asocijativnost u praksi: umesto `((a*b1)*b2)*b3` prvo spojiš kernele `b1*b2*b3` i primeniš **jedan** filter. Mnogo je brže.
- **Svaki linearan i na pomeranje invarijantan operator može da se predstavi kao konvolucija.** (To je ista teorema kao `y = x*h` iz Bloka 2.)

**Gausov filter:**
- Bliži pikseli imaju veću težinu. 5×5, σ=1: centar **0.159**, ugao **0.003** (formula `1/(2πσ²) · e^{−(x²+y²)/(2σ²)}`)
- **Niskopropusni (low-pass):** uklanja visoke frekvencije, slika se zamuti
- **Gaus * Gaus = Gaus.** Dva puta σ = jednom **σ√2**
- **Separabilan:** 2D Gaus = 1D Gaus po x, pa 1D po y.
  - Slika M×N, filter P×Q: 2D je `M·N·P·Q` operacija, separabilno `M·N·(P+Q)`
  - **Ubrzanje = PQ/(P+Q)**. Za 9×9: 81/18 = **4.5×**
- **Veličina:** polu-širina ≈ **3σ** (vrednosti na krajevima treba da budu ≈ 0)

**Ivični pikseli** (filter izlazi van slike), 4 načina: van slike je **0** (crno), **uvijanje u krug** (wrap), **kopiranje ivice** (replicate), **reflektovanje** oko ivice.

**Nelinearni filtri** (zasnovani na rangiranju): median, min, max, range. Median **nije** konvolucioni, jer se zasniva na sortiranju. Prednost nad box filtrom: uklanja so i biber i čuva ivice.

**CNN:** konvolucija je osnovna operacija konvolucionih neuronskih mreža. Mreža **uči** kernele, tj. sama otkriva koje karakteristike su korisne.

### 4B. Frekventni domen (CV02b)

**Hibridne slike** (Dali: Gala/Linkoln): slika = niske frekvencije jedne slike + visoke frekvencije druge. **Izbliza** vidiš visoke frekvencije (detalje). **Izdaleka** oko ne razlikuje sitne detalje, pa vidiš samo niske, tj. drugu sliku.

**Aliasing:**
- Smanjivanje slike = odbaci svaki drugi red i kolonu. Ako slika ima previsoke frekvencije, pojave se **lažni uzorci**.
- **Nikvist–Šenon:** frekvencija semplovanja mora biti **≥ 2·f_max**.
- Primeri: točkovi se na videu vrte unazad, teksture se „raspadaju“ u daljini, prugaste košulje čudno izgledaju na TV-u.
- **Sprečavanje:** semplovati gušće, **ili** pre smanjivanja odbaciti frekvencije veće od pola frekvencije semplovanja, tj. **zamutiti** (low-pass). Gubi se informacija, ali je to bolje od aliasinga.
- **Algoritam za smanjivanje 2×** (sa slajda):
  ```python
  img_blur = cv.GaussianBlur(img, (7, 7), 1)
  mala = img_blur[::2, ::2]          # svaki drugi piksel
  ```
- Pogledaj `izlaz/p_aliasing.png`: bez Gausa nastanu lažni krugovi.

**Furijeova serija:** svaka funkcija je težinska suma sinusa i kosinusa različitih frekvencija (gradivni blok `A·sin(ωt + φ)`). Pravougaoni signal = `sin(t) + sin(3t)/3 + sin(5t)/5 + …` (samo neparni harmonici).

**Amplituda i faza:**
- `A = √(Re² + Im²)` je **jačina** neke frekvencije
- `φ = tan⁻¹(Im/Re)` **čuva prostornu informaciju** (indirektno)
- **Zebra/gepard („Gebra“):** faza zebre + amplituda geparda izgleda kao **zebra**. Slika liči na onu čiju **fazu** koristi.
- Amplitudni spektri prirodnih slika su međusobno **slični** (jaki na niskim frekvencijama, opadaju ka visokim). Zato je informacija u fazi. Kod **muzike je obrnuto**: bitne su amplitude.

**Šta znači piksel u slici spektra?** Položaj `(u,v)` je frekvencija i pravac talasa: dalje od centra znači brže promene, a pravac od centra je pravac promene. Intenzitet je amplituda, tj. koliko te frekvencije ima u slici.

**„Poveži slike“:** **1-D, 2-B, 3-A, 4-E, 5-C.**
- D (bela mrlja) → 1: Gaus daje Gaus
- B (cveće, detalji na sve strane) → 2: širok, okrugao spektar
- A (samo vertikalne ivice) → 3: energija levo i desno
- E (horizont, horizontalne linije) → 4: spektar izdužen vertikalno
- C (rešetka, obe vrste ivica) → 5: „krst“
- **Pravilo:** linija u slici daje liniju u spektru **normalnu** (pod 90°) na nju.

**Svojstva Furijeove transformacije:** linearnost, teorema konvolucije (`g*h = F⁻¹[F[g]·F[h]]`), FT realnog signala je **simetrična oko centra** (zato šum dolazi u parovima tačaka), energija signala = energija njegove FT (Parseval).

**Dekonvolucija** („ako je konvolucija množenje, je li dekonvolucija deljenje?“):
- Radi za jedinični filter.
- Ne radi za filter koji ima **nule** (deljenje nulom).
- **Gaus:** nema tačnih nula, ali na visokim frekvencijama je skoro 0. Bez šuma dekonvolucija radi savršeno. Sa šumom: `šum / (skoro 0)` = ogroman šum. U skripti: šum 10⁻⁶ ne smeta, 10⁻⁴ se vidi, 10⁻³ uništi sliku (`izlaz/p_dekonvolucija.png`).

**JPEG kompresija:**
1. Slika se prebaci u **YCrCb**
2. Kanali boje se smanje 2× (ljudi slabo vide detalje u boji)
3. Podela na blokove **8×8**, oduzme se 128
4. Za svaki blok:
   - **DCT** (diskretna kosinusna transformacija)
   - **kvantizacija**: deljenje „magičnim brojem“ iz tabele, pa zaokruživanje. Za visoke frekvencije deli se većim brojem, pa većina postane 0
   - cik-cak linearizacija, pa **run-length i Hafmanovo kodiranje**
- **B(0,0) = DC komponenta** (srednji intenzitet bloka). Gore-levo su niske frekvencije, dole-desno visoke.
- U skripti: od 64 koeficijenta 52 postanu nule, a greška je samo ~3 nivoa sive.

### 4C. Python slajdovi i `examples/Filtering.py`

Python prezentacija je uglavnom osnovni Python i NumPy. Za lab je bitno:
- Na labu je **PyCharm** i `pip install opencv-contrib-python==4.5.5.62`. Na slajdovima piše `import cv2 as cv`, što je isto kao `cv2` sa kraćim imenom.
- OpenCV čuva sliku kao **BGR**: `img[:,:,0]` je plava, `1` zelena, `2` crvena. Primer sa slajda `img_r[:, :, 0:2] *= 0` briše plavu i zelenu, pa ostaje **crvena**.
- `img[200:-120, 220:-150]` je isecanje: prvo **redovi (y)**, pa **kolone (x)**.
- `a * b` je množenje element po element, a `a @ b` matrično. `a.sum(axis=0)` sabira po kolonama.
- Na slajdu „OpenCV Hello World“ piše `COLOR_RGB2GRAY` za kameru. Tačno je `BGR2GRAY`, jer kamera vraća BGR.
- Zamka (nije na slajdu): `uint8` se prelije. `np.uint8(200) + np.uint8(100)` = 44, a `cv2.add` daje 255.

**`examples/Filtering.py`** (kod sa vežbi) radi Gaus i pomeraj u prostoru, dodaje periodični šum (dve simetrične tačke na ±50 u spektru, kao u Zadatku 4) i idealni LP/HP filter (krug radijusa 50). Ima zamke koje treba da znaš ako te pitaju:
1. `cv2.getGaussianKernel(21, 7)` vraća **vektor 21×1**, a ne 21×21, pa `filter2D` zamuti **samo vertikalno** (provereno). Za pravi 2D Gaus: `k @ k.T` ili `cv2.GaussianBlur(img, (21,21), 7)`.
2. Komentar kaže da je u kernelu 1, a kod upisuje **2**. Slika je zato pomerena ulevo i **duplo svetlija** (preko 255 se odseca).
3. Komentar kaže da `ifftshift` nije potreban. Ovde radi samo zato što se uzima `np.abs` i slika je parne veličine (512). Bez `abs` dobio bi znakove kao šahovnicu, `(−1)^(x+y)`. Pravilno je `np.fft.ifft2(np.fft.ifftshift(F))`.
4. „Idealni“ filter postavlja **log**-amplitudu na 0, a to znači amplitudu `e⁰ = 1`, ne 0. Razlika je mala jer su ostale amplitude hiljade puta veće, ali pravilno je `F[maska] = 0`.
5. Putanja `../Lenna_(test_image).png` ne postoji kod tebe. Promeni je na neku svoju sliku.

---

## Lab zadaci: kako se rade

> Na labu verovatno moraš da **objasniš kod** i da promeniš parametar. Za svaki zadatak znaj **zašto** radi, a ne samo da radi.

### Zadatak 1: koji filter za koji šum → `Zadatak 1/zadatak1.py`
Prvo **pogledaj** sliku i prepoznaj šum (uvećaj je!):

| Slika | Šum | Filter | Zašto |
|---|---|---|---|
| slika 1 | sitno zrnce po celoj slici: **Gausov** | `cv2.GaussianBlur(img, (9,9), 2)` | usrednjavanje poništava slučajna odstupanja |
| slika 2 | retke crne i bele tačkice: **so i biber** | `cv2.medianBlur(img, 5)` | ekstremi ne utiču na medijan |
| slika 3 | gust so i biber + **mrlje do ~20 px** | `medianBlur` 5, pa krpljenje mrlja (vidi ispod) | mali medijan ne može da ukloni mrlju veću od pola prozora |

- **Bonus poen** (filter koji nije rađen na vežbama): za sliku 1 **Non-Local Means**, `cv2.fastNlMeansDenoisingColored`. Daleko je bolji jer usrednjava piksele sa *sličnom okolinom*, a ne samo bliske piksele, pa čuva ivice. Kod je u `Zadatak 1/zadatak1_staro.py`. Alternativa je bilateralni filter (`cv2.bilateralFilter`).
- **Slika 3, mrlje (`zadatak1.py`):** medijan 5×5 skine so i biber, ali mrlje ostanu. Zato se napravi i jako zamućena slika
  (medijan 51×51), na kojoj mrlja nema. Gde se te dve slike razlikuju za više od 50 nivoa sive, tu je mrlja. Ta maska se
  malo proširi (dilatacija 7×7), pa se samo ti pikseli zamene pikselima zamućene slike. Ostatak slike ostaje oštar.
- **Slika 3, adaptivno rešenje (`zadatak1_staro.py`):** napravi masku piksela koji jako odstupaju od velikog medijana (to je šum), pa samo te piksele popuni iz okoline (`cv2.inpaint`). Ostali pikseli ostaju netaknuti. Slika ispadne mnogo čistija nego sa običnim medijanom.
- Zamke:
  - `medianBlur` traži **neparnu** veličinu i `uint8` sliku.
  - Box filter na so-i-biber šumu tačke samo razmaže.

### Zadatak 2: Gaus u frekventnom domenu → `Zadatak 2/zadatak2.py`
```python
k = cv2.getGaussianKernel(31, 5);  kernel = k @ k.T     # 2D Gausov kernel
P, Q = M + 31 - 1, N + 31 - 1                           # dopuna nulama!
F = np.fft.fft2(slika, s=(P, Q));  H = np.fft.fft2(kernel, s=(P, Q))
g = np.real(np.fft.ifft2(F * H))                        # TEOREMA O KONVOLUCIJI
g = g[15:15+M, 15:15+N]                                 # isecanje (pomeraj = k//2)
```
- **F i H moraju biti iste veličine**, pa se kernel dopunjava nulama.
- **Zašto dopuna do M+K-1:** FFT konvolucija je **kružna** (slika se „obmotava“). Bez dopune leva ivica utiče na desnu.
- **Zašto `np.real`:** imaginarni deo je samo greška zaokruživanja (~1e-12).
- **Zašto isecanje sa pomerajem `k//2`:** centar kernela je na (15,15), a ne na (0,0).
- **Provera** je u skripti: rezultat se poklapa sa `cv2.filter2D` do greške **4·10⁻¹³**. To je dokaz da teorema radi.
- Slika je u boji, pa se svaki kanal (B, G, R) filtrira posebno.

### Zadatak 3: zamena amplitude i faze → `Zadatak 3/zadatak3.py`
```python
F = np.fft.fft2(slika)
A, faza = np.abs(F), np.angle(F)
F_novo = faza * np.exp(1j * A)          # faza → amplituda, amplituda → faza
rez = np.abs(np.fft.ifft2(F_novo))      # pa normalizuj na 0..255
```
- **Normalizacija** je `rez -= rez.min()`, pa `255 * rez / rez.max()`: najmanja vrednost postane 0, a najveća 255.
- Rezultat je i tada skoro crn, jer je samo par piksela jako svetlo. Zato se za prikaz uradi `cv2.equalizeHist`.
- **Rezultat liči na šum, i to je ispravno!** Pokazuje da je struktura slike u **fazi**. Kad faza postane amplituda, a „amplituda“ (ogromni brojevi) postane faza, struktura nestaje.
- To se vidi i kad se slika vrati iz samo jednog dela spektra (`skripta_izvor/kod/zadatak3_dodatno.py`): iz **samo faze** (A=1) nazire se obris Jupitera, a iz **samo amplitude** (φ=0) se ne vidi ništa prepoznatljivo. Ovo je dobar odgovor ako te pitaju „šta zaključuješ“.
- Zašto `np.abs`, a ne `np.real`: posle zamene spektar više nije Hermitski simetričan, pa IFFT daje kompleksnu sliku.

### Zadatak 4: periodični šum (notch filter) → `Zadatak 4/zadatak4.py`
Algoritam je **automatski** i radi za **svih 5 slika** (za to se dobija više poena):
1. `F = fftshift(fft2(img))`, pa `S = log(1+|F|)`
2. `pozadina = cv2.blur(S, (15,15))`, pa `D = S - pozadina`. D kaže koliko je tačka svetlija od svoje okoline.
3. Vrh je tačka gde je `D > 2.2` (tj. bar ~9× jača od okoline) i koja je **dalje od 6 px od centra**. Centar je sama slika i njega ne diramo!
4. Malo proširi vrhove (dilatacija), stavi `F = 0` tamo, pa uradi `ifftshift`, `ifft2` i `real`.

Pronađeni vrhovi su tačno **2 para po slici** (2 sinusoide), npr. `slika_0`: (±100, ±20).
- Zašto prag 2.2: šumni vrhovi imaju D između 2.8 i 6.3, a najjača „prava“ tačka slike ima 1.6. Prag je između, sa sigurnom marginom.
- Zašto ne fiksne koordinate: svaka slika ima šum na drugim frekvencijama. Ručno upisivanje bi radilo samo za jednu sliku.
- Zašto parovi: realna slika ima simetričan spektar, `|F(u,v)| = |F(-u,-v)|`. Jedna sinusoida daje 2 tačke.

---

## Samoproveru radi bez gledanja odgovora

1. Šta je sistem? Šta je „????“ u podeli signala?
2. Da li je `y[n] = 3x[n-2] + 1` linearan? TI? Kauzalan? Ima memoriju?
3. Šta je impulsni odziv i zašto je bitan za LTI sisteme?
4. Koja je veza između kernela i impulsnog odziva?
5. Izračunaj DFT od `[[4,2],[2,0]]`.
6. Šta je `F(0,0)`?
7. Koji filter za Gausov šum, a koji za so i biber, i zašto?
8. Da li je medijan filter LTI? Može li da se primeni preko Furijea?
9. Iskaži teoremu o konvoluciji u oba smera.
10. Zašto se spektar prikazuje sa `log` i `fftshift`?
11. Kako u spektru izgleda periodični šum?
12. Šta nosi više informacije o strukturi slike, amplituda ili faza?
13. Šta radi kernel `[[0,0,0],[0,0,1],[0,0,0]]` u `filter2D`?
14. Box i median 3×3 na prozoru `[[90,0,90],[90,90,90],[0,0,0]]`?
15. Koje svojstvo ima konvolucija, a korelacija nema?
16. Koliko je ubrzanje separabilnog filtra 7×7?
17. Gaus σ=3 primenjen dva puta zaredom je isto što i jedan Gaus sa σ = ?
18. Signal ima f_max = 50 Hz. Kolika je najmanja frekvencija semplovanja?
19. Kako pravilno smanjiti sliku 2×?
20. Zašto dekonvolucija Gausom ne radi u praksi?
21. Zašto hibridnu sliku vidimo drugačije izbliza i izdaleka?
22. Koraci JPEG kompresije? Šta je B(0,0)?
23. Faza zebre + amplituda geparda izgleda kao šta?

<details><summary>Odgovori</summary>

1. Funkcija koja preslikava signal u signal. ???? = kvantovan signal (kontinualno vreme, diskretna amplituda).
2. Nije linearan (`+1`, S(0)≠0). Jeste TI. Jeste kauzalan (koristi samo prošlost). Ima memoriju (`n-2`).
3. `h = Sδ`, izlaz za Dirakov impuls. Za LTI važi `y = x*h`, pa h potpuno opisuje sistem.
4. Kernel filtra **jeste** njegov impulsni odziv.
5. `F(0,0)=8, F(0,1)=4-2+2-0=4, F(1,0)=4+2-2-0=4, F(1,1)=4-2-2+0=0`, pa je `F = [[8,4],[4,0]]`.
6. Zbir svih piksela (DC komponenta).
7. Gausov šum → Gausov (ili box) filter. So i biber → medijan, jer ekstremi ne utiču na medijan.
8. Nije, jer nije linearan. Ne može, jer nema kernel.
9. `F(f*g) = F(f)·F(g)` i `F(f·g) = F(f)*F(g)`.
10. `log` jer je opseg ogroman (DC je za više redova veličine jači od ostalih frekvencija, pa bi se bez log-a video samo jedan beli piksel). `fftshift` da DC bude u centru.
11. Kao par svetlih tačaka simetričnih oko centra.
12. Faza.
13. Pomera sliku za 1 piksel ulevo (`h[m,n] = I[m,n+1]`, jer filter2D radi korelaciju).
14. Box = 450/9 = 50. Median = 90.
15. Asocijativnost.
16. 49/14 = 3.5×.
17. 3√2 ≈ 4.24.
18. 100 Hz (≥ 2·f_max).
19. Prvo Gausovo zamućenje (low-pass), pa svaki drugi piksel: `blur[::2, ::2]`.
20. FT Gausa je na visokim frekvencijama skoro 0, pa deljenje pojača i najmanji šum ogromno.
21. Izbliza vidimo visoke frekvencije (detalje), izdaleka samo niske.
22. YCrCb → boja smanjena 2× → blokovi 8×8 minus 128 → DCT → kvantizacija → cik-cak + run-length + Hafman. B(0,0) je DC, tj. srednji intenzitet bloka.
23. Kao zebra (faza nosi strukturu).
</details>
