# Ispitna pitanja: kratki odgovori

Odgovori na svih 50 pitanja iz zvaničnog spiska `docs/refs/ispiti/CV_Ispitna_pitanja.pdf`. Oznaka u zagradi je izvor:
predavanje i strana u PDF-u, npr. [P03b, 7] ([reference.md](reference.md)). Gde pitanje traži crtež, piše **šta nacrtati**.
Rečenice označene sa (dopuna) nisu na slajdovima.

## Filtriranje, ivice, morfologija, Furije

**1. Kako detektovati ivice na slici sa šumom, sa bar dva operatora?**
Šum pravi mnogo lažnih skokova u izvodu, pa se prvo zamuti. (a) Gaus, pa Sobel: gx i gy, jačina √(gx² + gy²), pa prag.
(b) Canny: izvodi Gausa, potiskivanje ne-maksimuma, histerezis. (c) Laplasijan Gausa (LoG): ivica je tamo gde drugi izvod
seče nulu. Zamućenje i izvod mogu da se spoje: izvod od (h∗f) = (izvod od h)∗f. [P03b, 5–9]

**2. Gausov šum i „so i biber”: razlika i filtri?**
Gausov šum svakom pikselu doda malu slučajnu vrednost, a „so i biber” neke piksele potpuno zameni belom ili crnom (dopuna).
Gausov se smanjuje Gausovim filtrom (ponderisani prosek), a „so i biber” medijanom: ekstremna vrednost posle sortiranja
ostane na kraju i ne utiče na rezultat, dok bi je prosek razmazao. [P02a, 8 i 10–13]

**3. Filter za pooštravanje; da li je bitno konvolucija ili korelacija?**
Dvostruki jedinični impuls minus box 3×3: u sredini 2 − 1/9, svuda okolo −1/9, zbir je 1. Ističe razliku piksela od
lokalnog proseka. Nije bitno: filter je simetričan, pa ga okretanje (jedina razlika između te dve operacije) ne menja. [P02a, 6–7]

**4. Otvaranje i zatvaranje preko dilatacije i erozije?**
Otvaranje = erozija, pa dilatacija: briše sitne objekte i tanke veze. Zatvaranje = dilatacija, pa erozija: popunjava rupe i
spaja bliske delove. U oba koraka isti strukturni element. **Crtež:** dva kvadrata spojena tankom linijom (otvaranje je prekine) i
kvadrat sa rupicom (zatvaranje je popuni). [P03a, 5–8]

**5. Efekat većeg strukturnog elementa kod zatvaranja?**
Popunjavaju se veće rupe i spajaju udaljeniji objekti. Rupa nestaje ako element ne može ceo da stane u nju. Cena je gubitak
detalja: mogu da se spoje i objekti koji treba da ostanu odvojeni. **Crtež:** dva objekta sa razmakom 5; element prečnika 3 ih ne spaja, a 9 spaja. [P03a, 7–8]

**6. Furijeova transformacija slike sa horizontalnom sinusoidom?**
Tri tačke na **horizontalnoj** osi spektra: centar (DC, srednji intenzitet) i dve simetrične, levo i desno. Rastojanje od centra
je frekvencija, a sjaj je amplituda. Simetrične su jer je spektar realnog signala simetričan. **Crtež:** uspravne pruge i pored njih tri tačke vodoravno. [P02b, 8–9 i 12]

**7. Zašto Gaus smanjuje visoke frekvencije?**
Konvolucija u prostoru je množenje u frekvenciji. Furije Gausa je opet Gaus: oko centra je blizu 1, a ka visokim frekvencijama
pada na 0, pa njih množi malim brojem. Veće σ u prostoru daje uži Gaus u spektru, tj. jače zamućenje. [P02b, 12–14; P02a, 8]

**8. Kako se vidi aliasing, šta ga uzrokuje i kako se izbegava?**
Vidi se kao lažne šare, npr. točkovi koji se okreću unazad ili prugasta košulja na TV-u. Uzrok je premalo uzoraka: frekvencija
uzorkovanja mora biti ≥ 2·f_max (Nikvist–Šenon). Izbegava se gušćim uzorkovanjem ili zamućenjem **pre** smanjivanja.
**Crtež:** brza sinusoida sa retkim tačkama kroz koje prolazi i spora sinusoida. [P02b, 2–5]

**9. Canny detektor?**
1) Filtriranje izvodima Gausa. 2) Jačina i smer gradijenta. 3) Potiskivanje ne-maksimuma: ostaje samo piksel koji je najjači
duž pravca gradijenta, pa je ivica debela jedan piksel. 4) Histerezis: viši prag započinje ivicu, a niži je nastavlja. Veće σ daje
samo jake ivice, a manje i sitne detalje. [P03b, 7–9]

**10. Koji filter izdvaja ivice?**
Izvod: Sobel po x i y (ivica je maksimum prvog izvoda), izvod Gausa ili Laplasijan Gausa (ivica je prolaz kroz nulu). [P03b, 4–9]

## Hough, fičeri, RANSAC

**11. Zašto Hough koristi glasanje i zašto radi?**
Ne mogu se proveriti svi modeli sa svim podskupovima tačaka. Zato svaka tačka ivice glasa za sve parametre sa kojima se slaže, a
bira se ćelija sa najviše glasova. Tačke iste linije glasaju za istu ćeliju, a šum glasa nasumično i rasprši se. Radi i kad deo
linije fali. Prava se piše kao x·cosθ + y·sinθ = d, jer je kod y = mx + b nagib uspravne linije beskonačan. [P04a, 2–4]

**12. Lopte na bilijarskom stolu: Hough ili RANSAC?**
Hough za krugove. Ima više lopti, a Hough u jednom prolazu nađe više instanci. Lopte su iste veličine, pa je poluprečnik približno
poznat i ostaju samo dva parametra (a, b). RANSAC nalazi jedan po jedan model i dobar je kad model ima mnogo parametara, npr. homografija. [P04a, 5–7; P05b, 10]

**13. Šta je invarijantnost deskriptora i zašto treba?**
Deskriptor iste tačke ostaje (skoro) isti kad se slika pomeri, zarotira, skalira ili joj se promeni osvetljenje. Bez toga ista
tačka na dve slike ne bi mogla da se upari. „Prepoznatljiv” znači da se razlikuje od deskriptora drugih tačaka. Ta dva zahteva su suprotstavljena. [P04b, 2–4; P05a, 2; P05b, 1]

**14. Harris: šta govore λ1 i λ2?**
M je matrica momenata: težinska suma [Ix², IxIy; IxIy, Iy²] u prozoru. Obe male: ravna oblast. Jedna mnogo veća: ivica. **Obe
velike i približne: ugao**, dobar za praćenje. Umesto λ računa se C = det(M) − α·trace(M)², α = 0,04–0,06: C > 0 ugao, C < 0 ivica, |C| malo ravno.
**Crtež:** ose λ1 i λ2; kod početka „ravno”, uz ose „ivica”, po dijagonali „ugao”. [P04b, 7–9]

**15. Kako detektor/deskriptor učiniti otpornim na osvetljenje?**
Koriste se gradijenti, pa dodavanje konstante (I + b) nema uticaja. SIFT vektor se normalizuje na dužinu 1, pa ni množenje (a·I)
ne utiče. Vrednosti veće od 0,2 se odseku i vektor se ponovo normalizuje, što ublaži nelinearne promene. [P05a, 6; P04b, 11]

**16. Da li su Harisovi uglovi invarijantni na rotaciju? A SIFT?**
Da: rotacijom se elipsa matrice M okrene, ali λ1 i λ2 ostanu isti, pa se nađe isti ugao na zarotiranom mestu (tačnije:
odziv je invarijantan, a lokacija kovarijantna). Harris **nije** otporan na skaliranje. SIFT jeste na oba: svakoj tački dodeli razmeru i
dominantnu orijentaciju i deskriptor računa u odnosu na njih. [P04b, 12; P05a, 2–5]

**17. Kako nastaje SIFT deskriptor?**
Prozor oko tačke se okrene na njenu orijentaciju i skalira na njenu razmeru. Podeli se na 4×4 polja, a u svakom se pravi histogram
gradijenata sa 8 smerova, sa Gausovom težinom ka centru. 4·4·8 = **128** brojeva. Na kraju normalizacija, odsecanje na 0,2 i ponovna normalizacija. [P05a, 5–6]

**18. RANSAC za panoramu?**
SIFT na obe slike, pa uparivanje najbližih deskriptora. Zatim petlja: 4 nasumična para → homografija → prebroj parove koji se slažu
(greška ispod praga) → zapamti najbolju. Na kraju se H izračuna iz svih saglasnih parova i slika se preslika i spoji. Broj ponavljanja:
N = log(1−p) / log(1−(1−e)^s), gde je e udeo lažnih parova, a s = 4. Primer u kodu: [lab3_objasnjenje.md](lab3_objasnjenje.md). [P05b, 1–2 i 8–10]

## Prepoznavanje

**19. Zašto se kod PCA oduzima srednja vrednost?**
PCA traži pravce najveće **varijanse**, a varijansa se meri oko srednje vrednosti. Bez oduzimanja bi prvi pravac uglavnom
pokazivao od koordinatnog početka ka sredini podataka, a ne pravac u kom se podaci razlikuju. [P06b, 1–3; drugi deo dopuna]

**20. PCA za detekciju lica?**
Iz slika lica se nađu srednje lice i k glavnih komponenti („eigenfaces”). Nov isečak se projektuje na njih i ponovo sastavi. Ako je
greška rekonstrukcije mala, isečak je lice, jer eigenfaces dobro opisuju samo lica. Za prepoznavanje **čije** je lice traži se najbliži trening uzorak po koeficijentima. [P06b, 4–5]

**21. Generativni i diskriminativni metodi?**
Generativni uči raspodelu svake klase P(x|klasa) i Bajesovim pravilom bira klasu; može da koristi prior i manje podataka.
Diskriminativni uči samo **granicu** između klasa (SVM, boosting, najbliži sused); bolji je kad ima mnogo podataka i kad nas zanima samo odluka. [P06a, 9–12; P07a, 1]

**22. Detekcija klizajućim prozorom?**
Istrenira se klasifikator objekat / nije objekat. Prozor se pomera preko cele slike, u više razmera. Za svaki položaj se izvuku fičeri i
klasifikator da ocenu. Mana: ogroman broj prozora, pa mora biti brz i sa vrlo malo lažnih pozitiva. [P07a, 4 i 21]

**23. Kaskadni klasifikator i njegova prednost?**
Niz klasifikatora, od prostih i brzih ka složenim. Prozor koji bilo koji od njih odbije odmah ispada, a lice mora da prođe sve. Skoro
svi prozori nisu lice, pa otpadnu u prvim koracima. Glavna prednost je **brzina** (rad u realnom vremenu). [P07a, 9–11]

**24. Integralna slika?**
U tački (x, y) čuva zbir svih piksela iznad i levo. Zbir u bilo kom pravougaoniku je tada A − B − C + D, samo 3 operacije bez obzira na
veličinu. Viola-Jones fičeri su razlike zbirova susednih pravougaonika, pa se računaju u konstantnom vremenu. [P07a, 8]

**25. SVM kad podaci nisu linearno separabilni?**
Podaci se preslikaju u prostor više dimenzija u kom jesu razdvojivi. Kernel trik: φ(x) se ne računa, već samo K(xi, xj) = φ(xi)·φ(xj),
npr. Gausov RBF. Ako smeta samo malo šuma, dozvoli se poneka greška uz kaznu, „meka margina” (dopuna). [P07a, 16–17]

**26. HOG + linearni SVM za detekciju osoba?**
Prozor se podeli na ćelije i u svakoj se napravi histogram orijentacija gradijenata. Histogrami se normalizuju po kontrastu i spoje u
jedan vektor. Linearni SVM je treniran na prozorima sa osobom i bez nje. Na novoj slici se ocenjuje svaki prozor klizanjem kroz više razmera. [P07a, 3 i 15–16]

**27. Vreća vizuelnih reči za pretragu slika?**
Iz mnogo slika se izvuku deskriptori (SIFT) i grupišu; centri grupa su „vizuelne reči”. Svaka slika postaje histogram reči. Slike se
rangiraju po normalizovanom skalarnom proizvodu histograma sa upitom, pa se najbolje provere prostorno (RANSAC). [P07b, 2–9]

**28. Inverzni indeks?**
Kao indeks na kraju knjige: za svaku vizuelnu reč čuva spisak slika u kojima se pojavljuje. Upit gleda samo spiskove svojih reči, pa se ne prolazi kroz celu bazu. [P07b, 2 i 5–6]

## Neuronske mreže

**29. Veštački neuron, ReLU i zašto je čest?**
Neuron sabere ulaze pomnožene težinama i doda pomeraj, pa primeni aktivacionu funkciju: y = a(Σ w·x + b). ReLU(v) = max(0, v): nula
za negativne, prava y = v za pozitivne. Brzo se računa, a za v > 0 izvod je 1, pa gradijent ne nestaje kroz mnogo slojeva kao kod sigmoida. [P08a, 1–2; obrazloženje je dopuna]

**30. Šta je overfitting i kako se izbegava?**
Mreža nauči trening podatke napamet, sa šumom, pa greši na novim. Protiv toga: više podataka i augmentacija, manje neurona,
regularizacija (kazna za velike težine), dropout (nasumično isključivanje neurona pri obuci), glasanje više mreža. [P08a, 5–6; P08b, 9]

**31. Zašto su duboke konvolucione mreže uspešne?**
Same nauče fičere umesto da ih čovek smišlja, i to u hijerarhiji: ivice, pa delovi, pa objekti. Isti filter važi za celu sliku, pa ima
mnogo manje težina. Pomogli su i veliki skupovi (ImageNet, 1,2 miliona slika) i GPU. [P08b, 1–2 i 5; deo o težinama je dopuna]

**32. Struktura tipične konvolucione mreže?**
Slika → [konvolucija → ReLU → pooling] više puta → potpuno povezani slojevi → softmax. Prvi deo izvlači fičere, a drugi
klasifikuje. Kroz mrežu se širina i visina smanjuju, a broj kanala raste. [P08b, 2–3 i 5–8]

**33. Uloga i izlaz konvolucionog sloja?**
Izdvaja fičere. Svaki filter klizi preko ulaza, množi i sabira, i daje jednu mapu; broj mapa = broj filtara.
Veličina: **(ulaz + 2·padding − kernel) / stride + 1**. Primer: ulaz 6×6, kernel 3×3, stride 1, padding 0 → 4×4. AlexNet: (227 − 11)/4 + 1 = 55. [P08b, 2–3 i 6]

**34. Uloga i izlaz pooling sloja?**
Smanjuje rezoluciju i daje otpornost na mala pomeranja. MaxPooling 2×2 sa korakom 2 iz svakog bloka 2×2 uzme najveći broj:
[1 3; 2 9] → 9, pa 4×4 postaje 2×2. Nema težine koje se uče. [P08b, 2 i 4]

## Kamera i stereo

**35. Gde se 3D tačka (x, y, z) preslikava?**
Iz sličnih trouglova: **u = f·x/z, v = f·y/z**. Ako je centar slike u (u0, v0), dodaju se u0 i v0. **Crtež:** centar kamere,
ravan slike na rastojanju f i zrak do tačke na dubini z. [P09a, 3 i 7–8]

**36. Pinhole model; unutrašnja i spoljašnja matrica?**
Svetlo prolazi kroz jednu tačku (centar kamere) i pada na ravan slike na rastojanju f. x = K·[R t]·X. **Unutrašnja K (3×3):** fokalna
dužina, optički centar (u0, v0), odnos stranica piksela, iskošenje. **Spoljašnja [R t]:** rotacija i translacija kamere u svetu. [P09a, 3 i 5–9]

**37. Zašto se paralelne linije seku u tački nestajanja?**
Zbog deljenja sa z. Tačka na liniji je P + t·D; kad t → ∞, projekcija teži (f·Dx/Dz, f·Dy/Dz), što zavisi samo od pravca D. Paralelne linije imaju isti D,
pa idu u istu tačku. Izuzetak su linije paralelne sa ravni slike (Dz = 0). [P09a, 5 i 7; izvođenje je dopuna]

**38. Koliko tačaka za kalibraciju i šta ako ih je više?**
Matrica M (3×4) ima 11 stepeni slobode, a par 3D–2D daje 2 jednačine: treba 5,5, tj. **6 parova**. Sa više parova sistem je
preodređen, pa se metodom najmanjih kvadrata traži M sa najmanjom greškom na slici. Više tačaka smanjuje uticaj greške merenja. [P09b, 5–6]

**39. Afina transformacija?**
Kombinacija translacije, rotacije, skaliranja i smicanja. Paralelne linije ostaju paralelne. 6 parametara, 2 jednačine po paru: **3 para**.
**Crtež:** kvadrat → paralelogram. [P09b, 3; P05b, 9]

**40. Homografija?**
Projektivna transformacija ravni, matrica 3×3. Prave ostaju prave, ali paralelne ne moraju ostati paralelne. 8 parametara: **4 para**.
**Crtež:** kvadrat → proizvoljan četvorougao. [P09b, 3; P05b, 7 i 9–10]

**41. Položaj epipolarnih linija?**
Centri kamera O, O' i tačka X određuju epipolarnu ravan. Epipolarne linije su preseci te ravni sa ravnima slika. x' leži na liniji l', a x na l.
**Crtež:** trougao O–O'–X; prava O–O' seče ravni slika u e i e'; linije su e–x i e'–x'. [P09c, 3]

**42. Epipol i gde se nalazi?**
Presek osnove (prave kroz centre kamera) sa ravni slike, odnosno projekcija centra druge kamere. Kretanje **duž ose**: epipol je u slici, na
istom mestu na obe, a tačke se zrakasto udaljavaju od njega. Kretanje **upravno na osu**: epipoli su u beskonačnosti, a linije paralelne. [P09c, 3–4]

**43. Esencijalna i fundamentalna matrica?**
Obe izražavaju epipolarno ograničenje. **E** važi za kalibrisane kamere (normalizovane koordinate) i sadrži samo R i t. **F** važi za
nekalibrisane, direktno u pikselima, pa sadrži i K i K'. Veza: E = Kᵀ·F·K'. F je 3×3 ranga 2 i nalazi se iz 8 parova tačaka. [P09c, 5–7]

**44. Disparitet i daljina?**
**Z = f·T / d**, gde je T rastojanje kamera, a d = x − x'. Obrnuto su srazmerni: bliža tačka se više pomeri između slika.
**Crtež:** dve paralelne kamere i dva slična trougla sa vrhom u X. [P09c, 1]

**45. Koje ograničenje pomaže u uparivanju na stereo slikama?**
Epipolarno: parnjak piksela je na odgovarajućoj epipolarnoj liniji, pa se traži u 1D umesto u 2D. Posle rektifikacije linije su vodoravne, pa se traži u istom redu. [P09c, 2–4 i 8]

## Kretanje, Kinect

**46. Pretpostavke Lukas-Kanade metode i šta kad ne važe?**
1) Konstantan osvetljaj, 2) mali pomeraj (ispod 1 piksela), 3) susedni pikseli se kreću isto. Jedan piksel daje jednu jednačinu sa dve nepoznate,
Ix·u + Iy·v + It = 0, pa se uzima prozor 5×5 = 25 jednačina i najmanji kvadrati. Veliki pomeraj: iterativno i **grubo-ka-finom** po Gausovoj piramidi. Promena osvetljaja:
normalizovana korelacija ili praćenje fičera (SIFT). Različito kretanje suseda: segmentacija pokreta. [P10a, 4–10]

**47. Problem aperture?**
Kroz mali prozor na ivici vidi se samo pomeraj **upravan na ivicu**; pomeraj duž ivice ne menja sliku. Primer: berberska rotirajuća
šipka deluje kao da ide naviše, a okreće se u stranu. **Crtež:** kosa linija u kružnom prozoru i više mogućih strelica. Rešava se prozorom u kom ima gradijenata u više smerova (ugao). [P10a, 5–9]

**48. Veza Lukas-Kanade i Harisa?**
Ista matrica 2×2 od Ix², IxIy, Iy² u prozoru. LK mora da je invertuje, pa obe sopstvene vrednosti moraju biti dovoljno velike i slične. To
je baš Harisov uslov za ugao: **uglovi su dobre tačke za praćenje**. [P10a, 7–8]

**49. Dubinska kamera kod Kinecta (v1)?**
Aktivni stereo: projektor baca poznat infracrveni šablon, a IR kamera ga snima sa malog rastojanja. Pomeraj šablona u odnosu na očekivani položaj je
disparitet, pa se dubina dobija triangulacijom. Projektor zamenjuje drugu kameru i rešava uparivanje i na površinama bez teksture. [P10b, 1–2]

**50. Mean Shift i njegova uloga kod Kinecta?**
Postavi prozor na tačku, izračunaj centar mase tačaka u njemu, pomeri prozor tu i ponavljaj dok se ne umiri. Tačke koje stignu u isti centar čine isti
klaster. Kod Kinecta šuma odluke prvo **svakom pikselu** dodeli verovatnoće za 31 deo tela, a Mean Shift sa Gausovim kernelom iz njih nađe centar svakog dela, tj. **položaj zgloba**.
Segmentaciju na delove radi šuma odluke, a Mean Shift iz nje izvodi zglobove. [P10b, 4–8]
