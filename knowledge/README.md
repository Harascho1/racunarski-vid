# Knowledge: beleške za Računarski vid

Kratki, proveravani odgovori na pojedinačna pitanja iz predmeta. Svaki fajl se oslanja na slajdove iz
`docs/refs/`, a brojevi i kod su pokrenuti pre upisa.

| Tema | Fajl | O čemu |
|---|---|---|
| Kernel | [kernel.md](kernel.md) | šta je kernel, zašto je impulsni odziv, svojstva, šta nema kernel, kernel u CNN |
| Kernel: primeri | [kernel_primeri.md](kernel_primeri.md) | katalog kernela (identitet, box, Gaus, Sobel, sharpen) i pokretan kod |
| Maska | [maska.md](maska.md) | šta je maska, čemu služi, kako se dobija, maska i marker u rekonstrukciji i Canny-ju, maska ≠ kernel |
| Maska: primeri | [maska_primeri.md](maska_primeri.md) | prag, `mask=` u OpenCV, čišćenje, rekonstrukcija, Canny, frekventna maska, zamke (4.5.5 vs 5.0) |
| Šalabahter za kod | [cheatsheet_kod.md](cheatsheet_kod.md) | kostur skripte, 7 pravila, argumenti funkcija, FFT recepti, srž Lab 1 zadataka, poruka greške → popravka (proveravano na 4.5.5) |
| Vrhovi u spektru | [vrhovi.md](vrhovi.md) | šta su „svetle tačke“ iz Lab 1 Z4, zašto idu u parovima, kako ih `zadatak4.py` nalazi, gde su u slajdovima; slika [slike/vrhovi.png](slike/vrhovi.png) |
| Standardna devijacija | [standardna_devijacija.md](standardna_devijacija.md) | σ na brojevima, pravilo 68–95–99,7 i 3σ, σ Gausovog filtra (kernel, σ√2, spektar), σ u OpenCV-u, σ šuma i kako ga zamućenje smanjuje; slika [slike/sigma.png](slike/sigma.png) |
| **Ispitna pitanja** | [ispitna_pitanja.md](ispitna_pitanja.md) | odgovori na svih 50 zvaničnih pitanja, sa stranom u predavanju; PDF `docs/crafted/ispitna_pitanja.pdf` |
| Praćenje | [pracenje.md](pracenje.md) | Kalmanov i čestični filter, razlika, greška u primeru sa vežbi |
| Primeri sa vežbi | [primeri_sa_vezbi.md](primeri_sa_vezbi.md) | šta pokazuje koji folder u `examples/` i uz koje ispitno pitanje ide |
| Lab 1: plan učenja | [lab1_plan_ucenja.md](lab1_plan_ucenja.md) | gradivo termina 1 i 2 i predavanja, zadaci, pitanja za test |
| Lab 1: skripta | [lab1_skripta.md](lab1_skripta.md) | kako se pravi `docs/crafted/lab1_skripta.pdf` |
| Lab 2: objašnjenje | [lab2_objasnjenje.md](lab2_objasnjenje.md) | histogram matching, bakarni novčić, bele zvezde, Comic filter |
| Lab 3: objašnjenje | [lab3_objasnjenje.md](lab3_objasnjenje.md) | panorama: SIFT, RANSAC, homografija |
| Lab 4: objašnjenje | [lab4_objasnjenje.md](lab4_objasnjenje.md) | praćenje automobila: YOLO, ByteTrack, smer PREMA/OD iz centra okvira, pitanja za odbranu; slika [slike/lab4_smer.png](slike/lab4_smer.png), PDF `docs/crafted/lab4_objasnjenje.pdf` |
| Mapa repoa | [gde_je_sta.md](gde_je_sta.md) | gde je kod i kako se pokreće |
| Izvori | [reference.md](reference.md) | oznake izvora: fajl u `docs/refs/` i strana |
| Pravila koda | [pravila/](pravila/README.md) | pravila pisanja koda za ovaj predmet |
| Tok rada | [workflow/](workflow/README.md) | git, PR, tipovi, testovi i beleške; isto u svim predmetima |
| Šablon | [sablon/](sablon/README.md) | šta je zajedničko i kako se usklađuje |
