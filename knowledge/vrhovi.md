# Vrhovi u spektru

> Računarski vid, termin 2 i predavanje CV02b (frekventni domen). Gradivo za **Lab 1 (19.11.)**, Zadatak 4.
> Kod: `labs/lab1/Zadatak 4/zadatak4.py`. Slika uz ovu belešku: [slike/vrhovi.png](slike/vrhovi.png)
> (pravi je `slike/vrhovi_slika.py`).

## Kratak odgovor

**Vrh je usamljena svetla tačka u amplitudi spektra (`log|F|`) koja mnogo štrči iznad svoje okoline.**
U tekstu zadatka se zovu „светле тачке које генеришу шум“ (Lab 1, str. 2, 4. задатак). U kodu se zovu `vrhovi`.

Jedan **par** vrhova, simetričan oko centra, je **jedan set pruga** (jedna sinusoida) preko cele slike.
Postaviš par na 0 i te pruge nestanu, a ostatak slike ostane.

## 1. Šta je jedna tačka u spektru

Posle `fftshift` svaka pozicija u spektru predstavlja jedan talas pruga određene gustine i smera
(„Furijeova osnova“). Slajd „Furijeove osnove“ (CV02b, str. 9) pokazuje da što si dalje od centra,
osnove „idu ka sve bržim promenama u slici“.

**Svetlina tačke** je amplituda, tj. koliko tog talasa ima u slici.
Slajd „Furijeova transformacija“ (CV02b, str. 10): „Amplituda označava jačinu signala za određenu frekvenciju“.

**Položaj tačke** (v, u) u odnosu na centar (v = red, u = kolona, kao što ispisuje `zadatak4.py`) kaže kakve su pruge:

| Položaj tačke | Kakve su pruge | Primer (provereno kodom, blok u odeljku 5) |
|---|---|---|
| centar (0, 0) | nema pruga, to je prosečna svetlina | `F(0,0)` = zbir svih piksela |
| na vodoravnoj osi (0, ±u) | uspravne pruge, `u` perioda po širini slike | 30 uspravnih pruga → tačke (0, −30) i (0, 30) |
| koso (v, u) | kose pruge, normalne na pravac centar → tačka | talas (100, 20) → tačke (−100, −20) i (100, 20) |
| daleko od centra | guste pruge (mali period) | period = 512 / √(u² + v²) px: (100, 20) → **5,02 px**, (0, 30) → **17,07 px** |

### Zašto uvek dve tačke

Slajd „Svojstva Furijeove transformacije“ (CV02b, str. 12, gore levo):
„Furijeova transformacija realnog signala je **simetrična oko centra**“, tj. `|F(v, u)| = |F(−v, −u)|`.
Zato jedna sinusoida daje tačku i njen odraz preko centra.

Zato se brišu **oba** člana para. Kad sam obrisao samo jednu tačku iz para, slika posle inverzne FFT
više nije realna (imaginarni deo do **6,9**), a kad se brišu oba, imaginarni deo je manji od 10⁻¹³, tj. praktično nula.

Slajd „Furijeova analiza slika“ (CV02b, str. 8, dole desno) pokazuje upravo ovo: tri slike sa prugama i ispod
svake spektar sa tačkama (centar + par). Slajd „Signali se mogu kombinovati“ (str. 9, gore levo) pokazuje da
zbir dve slike pruga ima spektar sa tačkama obe.

## 2. Zašto se vrh vidi: obična slika nema vrhove

Spektar obične slike je „oblak“: najsvetliji u centru i postepeno sve tamniji ka ivicama.
To se vidi na slajdu sa Lenom (termin 2, str. 8) i piše na slajdu „Šta sa fazom?“ (CV02b, str. 11):
amplitude prirodnih slika su „visoke u niskim frekvencijama, opadaju ka većim“.
Energija slike je razlivena po hiljadama frekvencija i nijedna ne štrči sama.

**Periodični šum** je jedna sinusoida dodata preko **cele** slike. Sva njena energija pada u **jednu** tačku
(plus odraz), pa ta tačka štrči iz oblaka kao zvezda na nebu. **To je vrh.**

Na [slike/vrhovi.png](slike/vrhovi.png):

| Red | Slika | Spektar |
|---|---|---|
| A | 30 uspravnih pruga | centar + par (0, ±30) na vodoravnoj osi |
| B | kose pruge (100, 20) | centar + kosi par |
| C | šum koji je `zadatak4.py` izbacio iz `slika_0`: dva seta kosih pruga, (100, 20) i (100, −20), period ≈ 5 px, jačine ±28 nivoa sive. Zajedno izgledaju kao „cigle“ | 2 para = 4 vrha, bez centra (šum ima prosek 0) |
| D | `slika_0` = Lena + šum C | oblak Lene + 4 vrha (zaokruženi crveno) |

Vrhovi na svih 5 slika (ono što ispisuje `python zadatak4.py`) i koliko štrče (`D`, objašnjeno u odeljku 3):

| Slika | Par 1 (D) | Par 2 (D) | Najveći D bilo gde drugde |
|---|---|---|---|
| slika_0 | ±(100, 20) (6,06) | ±(100, −20) (5,96) | 1,58 |
| slika_1 | ±(10, 10) (2,77) | ±(10, −50) (4,31) | 1,57 |
| slika_2 | ±(25, 5) (4,07) | ±(10, −5) (2,96) | 1,58 |
| slika_3 | ±(100, −100) (6,26) | ±(25, 25) (3,89) | 1,57 |
| slika_4 | ±(50, 50) (4,85) | ±(50, −50) (5,15) | 1,61 |

„Bilo gde drugde“ znači van vrhova i van kruga od 6 px oko centra.

## 3. Kako kod pronalazi vrhove (`zadatak4.py`, redovi 22–28)

**Problem:** ne može samo „uzmi najsvetlije tačke“, jer je i okolina centra isto toliko svetla.
U `slika_0` vrh ima S = 14,4, a oko centra S ide od 13 do 17. Uslov `S > 14` daje **21** piksel, a samo 4 su vrhovi.
Zato se ne pita „da li je tačka svetla“, nego **„da li štrči iz svoje okoline“**.

| Red | Kod | Šta radi |
|---|---|---|
| 22 | `F = np.fft.fftshift(np.fft.fft2(img))` | spektar, sa centrom (0, 0) u sredini |
| 23 | `S = np.log1p(np.abs(F))` | amplituda u logaritmu (u kodu još `.astype(np.float32)`). Bez loga je centar (32 miliona) toliko jači da je sve ostalo crno |
| 25 | `D = S - cv2.blur(S, (15, 15))` | `blur` je prosek 15×15 okoline (**pozadina**): koliko je „oblak“ svetao na tom mestu. `D` je koliko tačka štrči iznad njega |
| 27 | `rastojanje = np.hypot(...)` | koliko je tačka daleko od centra |
| 28 | `vrhovi = (D > PRAG) & (rastojanje > R_CENTAR)` | štrči dovoljno **i** nije centar |

Pravi brojevi iz `slika_0`, okolina 5×5:

```
S oko vrha (100, 20)              D = S − pozadina
 8.6  8.9  7.5  8.4  7.1           0.2  0.5 -0.9  0.0 -1.3
 8.4  8.2  9.5  9.1  8.2           0.1 -0.2  1.1  0.7 -0.2
 8.6  8.0 14.4  9.0  8.6           0.3 -0.3  6.1  0.7  0.3    ← vrh štrči za 6,1
 9.1  6.9  7.9  8.6  8.6           0.8 -1.5 -0.4  0.3  0.3
 9.1  8.8  8.4  8.4  7.7           0.8  0.5  0.1  0.1 -0.6

S oko centra                      D oko centra
13.6 12.6 13.1 13.6 13.5           0.8 -0.2  0.3  0.8  0.8
13.9 14.6 14.0 13.8 13.3           1.1  1.8  1.2  1.0  0.5
14.5 14.7 17.3 14.7 14.5           1.7  1.9  4.5  1.9  1.7    ← i centar štrči (4,5)
13.3 13.8 14.0 14.6 13.9           0.5  1.0  1.2  1.8  1.1
13.5 13.6 13.1 12.6 13.6           0.8  0.8  0.3 -0.2  0.8
```

Kako se čita:

- Oko vrha je sve oko 8, a vrh je 14,4. Štrči za **6,1**.
- Oko centra je sve svetlo (13–15), ali **zajedno**, pa D ostaje mali (najviše 1,9). Izuzetak je sam centar
  (4,5), jer je `F(0,0)` mnogo iznad svega.
- Zato `D > 2.2` daje **5** piksela: 4 vrha + centar. Uslov `rastojanje > 6` izbaci centar i ostanu tačno **4**.

**Zašto prag 2,2:** S je logaritam, pa je razlika logaritama količnik. D = 2,2 znači e^2,2 ≈ **9 puta** jače
od okoline. Vrhovi na svih 5 slika imaju D od 2,77 do 6,26 (16× do 520×), a sve ostalo najviše 1,61 (5×).
Prag je između, sa razmakom na obe strane.

**Zašto se centar ne dira:** `F(0,0)` je zbir piksela, tj. prosečna svetlina. Bez njega prosek slike padne na 0.

Šta se posle radi sa pronađenim vrhovima (proširivanje dilatacijom i `F[maska] = 0`) je brisanje, a ne traženje.
To je opisano u [maska.md](maska.md), odeljak „Lab 1, Zadatak 4: maska je srce rešenja“.

## 4. Isto, samo obrnuto: kod sa vežbi DODAJE vrhove

`examples/Filtering.py`, funkcija `fft_noise_addition` (redovi 18–29), dodaje periodični šum tako što upali par tačaka:

```python
img_fft_log[center[0] - 50, center[1] - 50] = 16    # tačka (−50, −50)
img_fft_log[center[0] + 50, center[1] + 50] = 16    # njen par (50, 50), simetričan oko centra
```

Log = 16 znači |F| ≈ 8,9 miliona, pa par štrči iznad svega i u slici se pojave kose pruge.
Provereno: kad se ova funkcija pusti na očišćenu sliku, dva najjača vrha u dodatom šumu su baš (−50, −50) i (50, 50).

**Zadatak 4 radi obrnuto:** nađe takve tačke i postavi ih na 0. `slika_4` ima vrhove baš na tim mestima, plus još jedan par (50, −50).

## 5. Kod za proveru

Pokreni iz korena repoa. Ispisi su isti na OpenCV 4.5.5 (lab) i 5.0.0 (tvoj venv).

```python
import cv2
import numpy as np

np.set_printoptions(precision=1, suppress=True, linewidth=150)
M = N = 512
yy, xx = np.mgrid[:M, :N]

# 1) jedan set pruga daje par tačaka
pruge = 128 + 60 * np.cos(2 * np.pi * 30 * xx / N)        # 30 uspravnih pruga po širini
A = np.abs(np.fft.fftshift(np.fft.fft2(pruge)))
print(A[M // 2, N // 2])                                  # 33554432.0 = 128 * 512 * 512 (zbir piksela)
A[M // 2, N // 2] = 0                                     # skloni centar
print(np.argwhere(A > A.max() / 2) - [M // 2, N // 2])    # [[0 -30] [0 30]]

kose = 128 + 60 * np.cos(2 * np.pi * (20 * xx / N + 100 * yy / M))
A = np.abs(np.fft.fftshift(np.fft.fft2(kose)))
A[M // 2, N // 2] = 0
print(np.argwhere(A > A.max() / 2) - [M // 2, N // 2])    # [[-100 -20] [100 20]]

# 2) vrhovi u slika_0, isto kao labs/lab1/Zadatak 4/zadatak4.py
img = cv2.imread("labs/lab1/Zadatak 4/slika_0.png", cv2.IMREAD_GRAYSCALE)
F = np.fft.fftshift(np.fft.fft2(img.astype(np.float64)))
S = np.log1p(np.abs(F)).astype(np.float32)
D = S - cv2.blur(S, (15, 15))
rastojanje = np.hypot(yy - M // 2, xx - N // 2)
print((S > 14).sum(), (D > 2.2).sum())                    # 21 5   (najsvetlije vs. one koje štrče)
vrhovi = (D > 2.2) & (rastojanje > 6)
print(np.argwhere(vrhovi) - [M // 2, N // 2])             # [[-100 -20] [-100 20] [100 -20] [100 20]]
y0, x0 = 100 + M // 2, 20 + N // 2                        # vrh (v, u) = (100, 20)
print(S[y0 - 2:y0 + 3, x0 - 2:x0 + 3])                    # tabela „S oko vrha“ iz odeljka 3
print(D[y0 - 2:y0 + 3, x0 - 2:x0 + 3])                    # tabela „D = S − pozadina“
print(round(512 / np.hypot(100, 20), 2), 512 / 30)        # 5.02 17.066...  (period pruga u px)
```

## Gde je to opisano

`CV02b_Frekventni_domen.pdf` ima 4 slajda po strani. „Str.“ je broj strane u PDF čitaču.

| Šta | Gde |
|---|---|
| Zadatak: „са амплитуде пронаћи светле тачке које генеришу шум… поставити на 0“ | `docs/refs/lab/Лабораторијска вежба 1.pdf`, str. 2, 4. задатак |
| Pruge ↔ tačke u spektru | `docs/refs/predavanja/CV02b_Frekventni_domen.pdf`, str. 8, „Furijeova analiza slika“ (dole desno) |
| Zbir pruga → zbir tačaka | CV02b, str. 9, „Signali se mogu kombinovati“ (gore levo) |
| Šta znači položaj tačke | CV02b, str. 9, „Furijeove osnove“ (dole desno) i pitanje „Šta znači biti na mestu piksela x,y?“ (gore desno) |
| Amplituda = jačina frekvencije | CV02b, str. 10, „Furijeova transformacija“ |
| Prirodne slike: jake niske, slabe visoke frekvencije | CV02b, str. 11, „Šta sa fazom?“ |
| Simetrija → vrhovi idu u parovima | CV02b, str. 12, „Svojstva Furijeove transformacije“ (gore levo) |
| Uklanjanje pruga brisanjem frekvencija (primer sa Šiljom) | CV02b, str. 13, „Uklanjanje pojedinih frekvencija“ (dole levo) |
| Spektar obične slike (Lena: slika, amplituda, faza) | `docs/refs/vezbe/Рачунарски вид - други термин.pdf`, str. 8 |
| Kod sa vežbi koji **dodaje** par vrhova | `examples/Filtering.py`, `fft_noise_addition`, redovi 18–29 (tačke u redovima 25–26) |
| Kod koji vrhove **nalazi** | `labs/lab1/Zadatak 4/zadatak4.py`, redovi 22–28 |
| Kod koji ih **briše** | `labs/lab1/Zadatak 4/zadatak4.py`, redovi 31–33 |
| Rezultat za svih 5 slika, vrhovi zaokruženi | `labs/lab1/Zadatak 4/izlaz/z4_pregled.png` |

## Provera znanja

1. Šta je vrh? → Usamljena svetla tačka u `log|F|` koja štrči iznad okoline. U zadatku: „svetla tačka koja generiše šum“.
2. Šta predstavlja par vrhova? → Jedan set pruga (sinusoidu) preko cele slike.
3. Zašto vrhovi idu u parovima? → Spektar realne slike je simetričan oko centra (CV02b, str. 12).
4. Šta znači da je vrh daleko od centra? → Guste pruge. Period je 512 / √(u² + v²) piksela.
5. Vrh je na vodoravnoj osi kroz centar. Kakve su pruge? → Uspravne.
6. Zašto obična slika nema vrhove? → Njena energija je razlivena, a amplitude glatko opadaju od centra.
7. Zašto se ne traže samo najsvetlije tačke? → Okolina centra je isto svetla. Gleda se `D = S − lokalni prosek`.
8. Zašto uslov `rastojanje > 6`? → I centar štrči (D = 4,5), a on je prosečna svetlina slike i ne sme se brisati.
9. Kako `Filtering.py` dodaje šum, a kako ga Zadatak 4 uklanja? → Prvi upali par tačaka (log = 16), drugi takve tačke nađe i postavi na 0.
