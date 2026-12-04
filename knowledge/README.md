# Knowledge: beleške za Računarski vid

Kratki, proveravani odgovori na pojedinačna pitanja iz predmeta. Svaki fajl se oslanja na slajdove iz
`docs/Racunske vezbe - prezentacije/`, a brojevi i kod su pokrenuti pre upisa.

| Tema | Fajl | O čemu |
|---|---|---|
| Kernel | [kernel.md](kernel.md) | šta je kernel, zašto je impulsni odziv, svojstva, šta nema kernel, kernel u CNN |
| Kernel: primeri | [kernel-primeri.md](kernel-primeri.md) | katalog kernela (identitet, box, Gaus, Sobel, sharpen) i pokretan kod |
| Maska | [maska.md](maska.md) | šta je maska, čemu služi, kako se dobija, maska i marker u rekonstrukciji i Canny-ju, maska ≠ kernel |
| Maska: primeri | [maska-primeri.md](maska-primeri.md) | prag, `mask=` u OpenCV, čišćenje, rekonstrukcija, Canny, frekventna maska, zamke (4.5.5 vs 5.0) |
| Šalabahter za kod | [cheatsheet-kod.md](cheatsheet-kod.md) | kostur skripte, 7 pravila, argumenti funkcija, FFT recepti, srž Lab 1 zadataka, poruka greške → popravka (proveravano na 4.5.5) |
| Vrhovi u spektru | [vrhovi.md](vrhovi.md) | šta su „svetle tačke“ iz Lab 1 Z4, zašto idu u parovima, kako ih `zadatak4.py` nalazi, gde su u slajdovima; slika [slike/vrhovi.png](slike/vrhovi.png) |
| Standardna devijacija | [standardna-devijacija.md](standardna-devijacija.md) | σ na brojevima, pravilo 68–95–99,7 i 3σ, σ Gausovog filtra (kernel, σ√2, spektar), σ u OpenCV-u, σ šuma i kako ga zamućenje smanjuje; slika [slike/sigma.png](slike/sigma.png) |

Šire: plan učenja za Lab 1 je u `../lab1/PLAN_UCENJA.md`. Maska je gradivo 3. termina, tj. Lab 2: rešenja i objašnjenje su u `../lab2/OBJASNJENJE.md`.
