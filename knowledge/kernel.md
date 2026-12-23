# Kernel (jezgro filtra)

> Računarski vid, računske vežbe, termin 2 (LTI sistemi, konvolucija, filtri).
> Primeri sa kodom i katalog kernela: [kernel_primeri.md](kernel_primeri.md).

## Kratak odgovor

**Kernel je mala matrica brojeva (npr. 3×3) koja opisuje filter.** Pomeraš je po slici, a svaki izlazni
piksel je zbir proizvoda piksela iz okoline i odgovarajućih brojeva iz kernela (težinska suma okoline).

Definicija sa predavanja (slajd „Кернел“, termin 2):

> **Кернел = импулсни одзив система (филтра)**

Drugim rečima, kernel je ono što filter „vrati“ kad mu na ulaz daš jedan jedini beli piksel.
Zato je **filtriranje slike = konvolucija slike sa kernelom**.

## Zašto je kernel baš impulsni odziv

Lanac ideja iz predavanja:

1. **LTI sistem** = linearan + vremenski (u slici: prostorno) invarijantan.
2. **Dirakov impuls** `δ`: diskretno `δ[n] = 1` za `n = 0`, inače 0.
   U 2D je to crna slika sa **jednim belim pikselom** u sredini.
3. **Impulsni odziv** `h = S δ`: izlaz sistema `S` kad mu daš impuls.
4. **Teorema o LTI sistemima:** `y = x * h`.
   Izlaz je konvolucija ulaza sa impulsnim odzivom, pa **ceo LTI sistem je potpuno opisan svojim impulsnim odzivom**.
5. Kad je sistem filter za slike, taj impulsni odziv je upravo **kernel**.

Intuicija: svaka slika je zbir piksela, a svaki piksel je „impuls“ određene jačine na određenom mestu.
Filter je linearan i ne zavisi od mesta, pa na svaki takav impuls odgovori istom „mrljom“ (kernelom),
samo skaliranom i pomerenom. Zbir svih tih mrlja je izlazna slika.

```
Ulaz: jedan beli piksel          Izlaz filtra: kernel (u konvoluciji)
 0 0 0 0 0                        0 0 0 0 0
 0 0 0 0 0                        0 1 2 3 0
 0 0 1 0 0     --- filter -->     0 4 5 6 0     (za kernel [[1,2,3],[4,5,6],[7,8,9]])
 0 0 0 0 0                        0 7 8 9 0
 0 0 0 0 0                        0 0 0 0 0
```

⚠️ **Tačna nijansa:** ovo važi doslovno za **pravu konvoluciju**. `cv2.filter2D` radi **korelaciju**,
pa na delta slici vrati kernel **okrenut za 180°** (provereno kodom). Za simetrične kernele (box, Gaus)
nema razlike. Vidi [kernel_primeri.md](kernel_primeri.md#1-kernel--impulsni-odziv-provera-kodom).

## Kako se kernel primenjuje

**Korelacija** (formula na slajdovima i ono što radi `cv2.filter2D`):

```
h[m, n] = Σ_{k,l} f[k, l] · I[m + k, n + l]
```

**Konvolucija** (kernel okrenut):

```
h[m, n] = Σ_{k,l} f[k, l] · I[m − k, n − l]
```

`f` je kernel, `I` je ulazna slika, `h` je izlaz.

**Recept za konvoluciju:** okreni kernel za 180°, postavi ga na poziciju, pomnoži element po element,
saberi u jedan broj (to je izlazni piksel), pomeri za jedan piksel i ponovi.

**Primer sa slajda** (`I` 7×7, `K = [[1,0,1],[0,1,0],[1,0,1]]`, „valid“ → izlaz 5×5).
Polje (0,3), zeleni prozor na slajdu:

```
prozor I[0:3, 3:6]      K              proizvodi
 1 0 0                 1 0 1           1  .  .
 1 1 0         ⊙       0 1 0    =      .  1  .      zbir = 1+1+1+1 = 4
 1 1 1                 1 0 1           1  .  1
```

Izlazna matrica je `[[1,4,3,4,1],[1,2,4,3,3],[1,2,3,4,1],[1,3,3,1,1],[3,3,1,1,0]]`.

**Veličina izlaza** za sliku veličine N i kernel veličine K:

| Režim | Veličina | Napomena |
|---|---|---|
| `full` | N + K − 1 | kernel makar dodiruje sliku |
| `valid` | N − K + 1 | kernel ceo staje u sliku (primer sa slajda: 7×7 * 3×3 → 5×5) |
| `same` | N | ivice se dopunjavaju; ovo radi OpenCV |

**Ivični pikseli** (kernel izlazi van slike) rešavaju se ekstrapolacijom, 4 načina sa predavanja:
van slike **0** (`BORDER_CONSTANT`), uvijanje u krug (wrap), kopiranje ivice (`BORDER_REPLICATE`),
reflektovanje oko ivice (`BORDER_REFLECT`). Podrazumevano `cv2.filter2D` koristi `BORDER_DEFAULT`
(= `BORDER_REFLECT_101`), što je blizu reflektovanja.

⚠️ `cv2.filter2D` **ne podržava** `BORDER_WRAP` (u venv-u sa OpenCV 5.0.0 baca grešku `-215 Assertion failed`).
Ostala tri načina rade. Uvijanje u krug postoji kao koncept sa predavanja, a u kodu ga dobijaš
tek preko FFT-a, jer je ona sama po sebi periodična.

## Svojstva kernela koja treba znati

| Svojstvo | Šta znači |
|---|---|
| **Zbir = 1** | osvetljenost slike se ne menja (box `1/9`, Gaus `1/16`, `1/273`). Zbir je ujedno vrednost kernelovog spektra u nuli, `H(0,0)`. |
| **Zbir = 0** | detektori ivica (Sobel). Ravna površina daje 0, a izlaz ima i negativne vrednosti, pa se uzima apsolutna vrednost. |
| **Neparna veličina** | 3×3, 5×5… ima jasan centar. `filter2D` ga podrazumevano koristi kao sidro (`anchor=(-1,-1)`). |
| **Veličina** | veći kernel = jači efekat, ali sporije (`O(N²K²)`). Za Gaus polu-širina ≈ **3σ**, tj. `ksize ≈ 6σ + 1`. |
| **Simetričan** | korelacija i konvolucija daju isto. |
| **Separabilan** | 2D kernel se razloži na 1D × 1D. Gaus: `K2D = k · kᵀ`. Ubrzanje `PQ/(P+Q)`, za 9×9 je to 81/18 = **4.5×**. |
| **Asocijativnost** | `(I * a) * b = I * (a * b)`. Dva kernela možeš da spojiš u jedan veći pa filtriraš jednom. |
| **Gaus * Gaus = Gaus** | dva puta σ = jednom **σ√2**. |

Primer spajanja: box 3×3 * box 3×3 daje kernel 5×5 sa težinama `[1,2,3,2,1]ᵀ · [1,2,3,2,1] / 81`
(trouglasti oblik, zbir i dalje 1).

## Kernel u frekventnom domenu

- **Konvolucija u prostoru = množenje u frekvenciji:** `F(f * g) = F(f) · F(g)`.
  Zato se konvolucija velikim kernelom radi preko FFT: `O(N² log N)` umesto `O(N²K²)`.
- `H = FFT(kernel)` je **spektar filtra**. Kernel mora da se **dopuni nulama** na veličinu slike da bi `F` i `H` bili
  iste veličine (Zadatak 2 u Lab 1).
- **Gausov kernel je niskopropusni (low-pass) filter**: Furijeova transformacija Gausa je opet Gaus.
  Širok u prostoru znači uzak u frekvenciji, pa jače zamućenje propušta manje frekvencija.

## Šta NEMA kernel

**Pravilo: kernel imaju samo linearni filteri koji ne zavise od položaja (LTI).** Medijan nije jedini izuzetak,
nego samo najpoznatiji primer nelinearnih filtara.

| Vrsta | Primeri | Kernel? |
|---|---|---|
| Linearni (LTI) | box, Gaus, Sobel, sharpen, identitet, pomeraj | da, kernel potpuno određuje filter |
| Nelinearni (rangiranje) | medijan, min, max, range | ne |

Razlog je teorema o LTI sistemima: samo za linearne filtere važi `y = x * h`, pa samo oni imaju impulsni odziv `h`.

(Usputna napomena: i LTI filter sa povratnom spregom, npr. `y[n] − 0.5·y[n−1] = x[n]`, ima beskonačan impulsni odziv
`h[n] = 0.5ⁿ`, pa se ne može zapisati kao konačna matrica. Svi filteri iz Lab 1 imaju konačan kernel.)

**Medijan** (a takođe min, max, range) je **nelinearan** filter zasnovan na sortiranju, pa nije LTI.
Zato nema impulsni odziv, tj. **nema kernel**, i ne može da se radi preko Furijea.

Dokaz nelinearnosti: `a = [0,0,1]`, `b = [1,0,0]` daje `median(a+b) = 1`, a `median(a) + median(b) = 0`.

Na istoj okolini `[[38,17,91],[14,66,5],[29,111,42]]`:

| Filter | Ima kernel? | Rezultat |
|---|---|---|
| Box | da, `1/9 · jedinice` | 413/9 = **45.89** |
| Gaus | da, `1/16 · [[1,2,1],[2,4,2],[1,2,1]]` | 758/16 = **47.38** |
| Medijan | **ne** | sortirano `5 14 17 29 [38] 42 66 91 111` → **38** |

## Kernel u CNN

Konvolucija je osnovna operacija konvolucionih neuronskih mreža. Razlika u odnosu na klasične filtre:
kernel se ovde **ne zadaje ručno nego se uči**, pa mreža sama otkriva koje karakteristike (features)
daju korisne informacije u slici. (Slajd: „Učenje konvolucionih kernela omogućava nam da otkrijemo
koje karakteristike obezbeđuju korisne informacije u slici.“)

## Za razlikovanje

Reč „kernel“ ima i druga značenja (jezgro operativnog sistema, kernel u SVM-u). U ovom predmetu je to
**uvek kernel filtra**, tj. impulsni odziv filtra, u OpenCV-u argument `kernel` funkcije `cv2.filter2D`.

## Provera znanja

1. Šta je kernel? → impulsni odziv filtra; matrica težina za težinsku sumu okoline.
2. Kako se kernel dobija eksperimentalno? → filtriraj sliku sa jednim belim pikselom (delta); izlaz je kernel
   (kod korelacije okrenut za 180°).
3. Zašto je zbir elemenata kernela 1 kod zamućenja? → da se osvetljenost ne promeni.
4. Šta radi kernel `[[0,0,0],[0,1,0],[0,0,0]]`? → ništa, jedinični impuls je identitet.
5. Šta radi kernel `[[0,0,0],[0,0,1],[0,0,0]]` u `filter2D`? → pomera sliku 1 piksel ulevo
   (`h[m,n] = I[m,n+1]`); prava konvolucija bi pomerila udesno.
6. Zašto medijan nema kernel? → nije linearan, pa nije LTI, pa nema impulsni odziv.
7. Zašto se kernel dopunjava nulama pre FFT-a? → `F` i `H` moraju biti iste veličine da bi se množili element po element.
8. Čemu služi separabilnost? → 2D filter radi se kao dva 1D prolaza, `M·N·(P+Q)` umesto `M·N·P·Q` operacija.

## Gde je to u projektu

- Slajdovi: `docs/refs/vezbe/Рачунарски вид - други термин.pdf`, `docs/refs/predavanja/CV02a_Filtiranje.pdf`.
- Plan učenja: `lab1_plan_ucenja.md` (Blok 2 i Blok 4A).
- Proverene skripte: `labs/lab1/primeri/primeri_predavanja.py`, `labs/lab1/primeri/primeri_racunske.py`, `labs/lab1/Zadatak 2/zadatak2.py`.
