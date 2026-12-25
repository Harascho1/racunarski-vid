# Lab 4: praćenje automobila i smer kretanja (YOLO + ByteTrack)

**Zadatak.** Na snimku ulice treba pratiti automobile i na okviru (bounding box) svakog ispisati da li ide ka
kameri (`PREMA`) ili od nje (`OD`). Za praćenje se koristi YOLO sa računskih vežbi, a smer određuje naš algoritam.

![Rezultat: zeleno PREMA, crveno OD, sivo STOJI](slike/lab4_rezultat.jpg)

## Ukratko

1. **YOLO** na svakom frejmu nađe automobile i vrati okvire.
2. **ByteTrack** poveže okvire kroz frejmove, pa isti auto ima isti broj (ID).
3. Za svaki ID pamtimo **y centra okvira** u poslednjoj sekundi.
4. Ako y raste, auto ide naniže po slici: **PREMA**. Ako y opada, ide naviše: **OD**. Ako se skoro ne menja: **STOJI**.

> Najvažnije: YOLO ne zna ništa o kretanju. On vidi jednu sliku i kaže „ovde je auto”. Smer može da se dobije
> tek kad se položaj **istog** automobila uporedi kroz više frejmova, a za to je potreban ID.

## Pokretanje

| Fajl (u `labs/lab4/Zadatak 1/`) | Šta je |
|---|---|
| `zadatak1.py` | rešenje |
| `cars.mp4` | ulaz: 1280×720, 24 fps, 192 frejma (8 s) |
| `yolo26s.pt` | model sa vežbi (nije u gitu, ultralytics ga sam skine ako ga nema) |
| `izlaz/cars_smer.mp4` | ceo snimak sa oznakama |
| `izlaz/frejm_048.jpg`, `izlaz/frejm_144.jpg` | dva frejma iz rezultata |

`izlaz/` nije u gitu, napravi se pokretanjem.

```bash
python zadatak1.py                 # prozor + snimak, q prekida
python zadatak1.py --bez-prozora   # samo snimak
```

Potrebni paketi su `ultralytics` i `lap`. Provereno na OpenCV 4.5.5 i 5.0.0. Na procesoru traje 30–60 sekundi.

## Korak 1: YOLO nalazi automobile

**YOLO** (You Only Look Once) je konvoluciona mreža koja jednim prolazom kroz sliku vrati sve objekte. Za svaki daje:

- okvir `xyxy` = (x1, y1, x2, y2): gornji levi i donji desni ugao, u pikselima;
- klasu, npr. automobil;
- pouzdanost od 0 do 1.

```python
model = YOLO("yolo26s.pt")
rez = model.track(frejm, persist=True, classes=[2, 5, 7], imgsz=1280, conf=0.25,
                  iou=0.5, tracker="bytetrack.yaml", verbose=False)[0].boxes
```

| Argument | Šta radi |
|---|---|
| `classes=[2, 5, 7]` | zadrži samo automobil (2), autobus (5) i kamion (7). To su brojevi klasa iz skupa COCO na kom je model učen. Primer sa vežbi ima `[0]`, jer prati ljude |
| `imgsz=1280` | na koju veličinu se slika svede pre mreže |
| `conf=0.25` | odbaci detekcije sa manjom pouzdanošću |
| `iou=0.5` | prag preklapanja iznad kog se dva okvira smatraju istim objektom (kod modela koji koriste NMS) |
| `persist=True` | tracker pamti prethodne frejmove. Bez toga bi svaki poziv krenuo od nule |

**IoU** (intersection over union) meri koliko se dva okvira poklapaju: površina preseka podeljena površinom unije.
1 znači da su isti, a 0 da se ne dodiruju.

Zašto `imgsz=1280`? Daleki automobili su široki dvadesetak piksela. Kad se slika smanji, nestanu:

| `imgsz` | automobila po frejmu | različitih ID-eva |
|---|---|---|
| 640 | 26,6 | 47 |
| **1280** | **46,7** | **69** |
| 1920 | 52,4 | 72 |

1920 donosi još samo malo, a sporije je. 1280 je i prirodna širina snimka.

## Korak 2: ByteTrack daje ID

Detekcija ne kaže koji je auto iz ovog frejma isti kao neki iz prethodnog. To radi **tracker**:

1. za svaki praćeni auto **predvidi** gde će biti u sledećem frejmu (Kalmanov filter);
2. **uporedi** predviđene okvire sa novim detekcijama preko IoU i spoji najbolje parove;
3. detekcija bez para dobija **nov ID**, a auto bez detekcije se neko vreme čuva kao izgubljen.

Ime dolazi od glavne ideje: ByteTrack prvo spaja sigurne detekcije, pa onda pokuša i sa onima **niske
pouzdanosti**. Tako auto koji je na kratko zaklonjen ne izgubi ID.

`rez.id` je `None` kad u frejmu nema praćenih objekata, pa se to proverava pre čitanja.

## Korak 3: smer (naš algoritam)

Kamera gleda niz ulicu odozgo. Zato je ono što je dalje više na slici, a ono što je bliže niže. U OpenCV-u y raste
**naniže**, pa auto koji prilazi ima sve veće y.

![Levo: y centra za tri automobila. Desno: zašto visina okvira vara](slike/lab4_smer.png)

```python
def odredi_smer(istorija):                       # (frejm, y centra, visina okvira)
    if len(istorija) < MIN_TACAKA:               # 6: premalo podataka
        return None
    t, y, visina = np.array(istorija).T
    nagib = np.polyfit(t, y, 1)[0]               # pikseli po frejmu
    pomeraj = nagib * PROZOR / visina.mean()     # PROZOR = 24 frejma = 1 s
    if pomeraj > PRAG:                           # PRAG = 0.16
        return "PREMA"
    if pomeraj < -PRAG:
        return "OD"
    return "STOJI"
```

**Zašto prava, a ne razlika dva frejma?** Okvir malo podrhtava i kad auto stoji. `np.polyfit(t, y, 1)` provuče pravu
kroz sve tačke u prozoru, pa jedan loš okvir ne promeni odluku. `[0]` je nagib te prave.

**Zašto deljenje visinom okvira?** Dalek auto se pomeri samo nekoliko piksela, a bliski desetine. Podeljeno visinom,
pitanje postaje „za koji deo svoje visine se pomerio”, pa isti prag važi za oba. Primer: nagib 0,5 px po frejmu i
visina 40 px daju 0,5 · 24 / 40 = 0,3. To je više od 0,16, pa je `PREMA`.

**Zašto `STOJI`?** Zadatak traži samo dve oznake, ali na snimku ima i parkiranih automobila. Oni nemaju smer, pa bi
`PREMA` ili `OD` na njima bilo netačno. Ako asistent traži samo dve oznake, dovoljno je da se za `STOJI` ne crta ništa.

### Zašto centar, a ne veličina okvira?

Prva ideja je obično: „okvir raste, znači auto prilazi”. To je tačno dok je ceo auto u slici. Kad auto **ulazi odozdo**
i udaljava se, prvo mu se vidi samo krov. Okvir raste zato što ulazi u kadar, a ne zato što prilazi (desni grafik).

Mereno na celom snimku, istim algoritmom:

| Šta pratimo | tačnih oznaka | oznaka sa suprotnim smerom |
|---|---|---|
| **y centra** | **96,4%** | **0** |
| gornja ivica y1 | 94,4% | 7 |
| donja ivica y2 | 94,0% | 18 |
| visina okvira | 44,5% | 386 |

Donja ivica greši na dnu slike: tamo ostaje zalepljena za y = 719 iako se auto kreće. Centar se i tada pomera, jer se
pomera gornja ivica.

**Kako je mereno:** ukupno 8620 oznaka. Tačan smer je uzet po strani dvostruke linije (levo svi idu ka kameri, desno
od nje), a parkirani su oni čiji se centar kroz ceo snimak skoro nije pomerio. Prozor i prag su birani na istom ovom
snimku, pa na drugom rezultat može biti slabiji. Brojeve daje `knowledge/slike/lab4_smer_slika.py`.

## Šta se menja kojim parametrom

| Parametar | Manji | Veći |
|---|---|---|
| `PROZOR` (24) | brže reaguje, više greši zbog podrhtavanja | mirnije, ali kasni kad auto promeni kretanje |
| `PRAG` (0,16) | parkirani počnu da dobijaju smer | spori i daleki postanu `STOJI` |
| `MIN_TACAKA` (6) | oznaka se pojavi ranije, ali je nesigurna | auto duže nema oznaku |
| `POUZDANOST` (0,25) | više malih automobila, ali i lažnih | ostaju samo sigurni |

## Ograničenja

- Radi za kameru koja **miruje**. Kad bi se kamera kretala, prvo bi moralo da se oduzme njeno kretanje.
- Pretpostavlja da ulica ide **u dubinu** slike. Za auto koji prelazi sleva nadesno y se ne menja, pa bi pisalo `STOJI`.
- Najdalji automobili, pri vrhu slike, nisu označeni: premali su i zaklanjaju jedan drugog.
- Dok se auto tek pojavljuje na ivici, okvir ume da bude širi od njega (ID 151 na slici gore).
- Kad se ID prekine, istorija počinje ispočetka, pa auto 5 frejmova nema oznaku.

## Pitanja za odbranu

**Čime se razlikuju detekcija i praćenje?** Detekcija nalazi objekte na jednoj slici. Praćenje ih povezuje kroz
frejmove i svakom daje stalan ID.

**Zašto ne može samo YOLO?** Na jednoj slici nema kretanja. Bez ID-a ne znamo koji okvir da poredimo sa kojim.

**Čemu služi `persist=True`?** Šaljemo frejm po frejm. Taj argument kaže trackeru da nastavi od prethodnog, umesto da
krene od početka.

**Zašto y raste kad auto prilazi?** Koordinatni početak je gore levo, a y osa ide naniže. Bliži delovi puta su niže na slici.

**Šta ako se auto zaustavi?** Kad cela sekunda prođe bez pomeraja, nagib padne ispod praga i oznaka postane `STOJI`.

**Zašto se iz istorije izbacuju tačke starije od 24 frejma?** Da smer zavisi samo od poslednje sekunde. Kad auto stane
ili krene, stare tačke bi još dugo vukle nagib na staru stranu.
