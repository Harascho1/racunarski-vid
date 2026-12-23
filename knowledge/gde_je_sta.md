# Gde je šta

Mapa repoa. Raspored je isti u svakom predmetu, a pravilo gde ide koji fajl je u
[workflow/beleske.md](workflow/beleske.md). Ono što je u ovom predmetu drugačije piše u
odeljcima na dnu.

```
<predmet>/
  CLAUDE.md              sažetak pravila: zajednički blok i deo predmeta
  README.md              šta je repo i gde je šta, ukratko
  docs/
    refs/                materijali predmeta
    crafted/             fajlovi koje mi napravimo
  examples/              kod sa računskih vežbi
  labs/labN/             rešenja laboratorijskih vežbi
  knowledge/
    README.md            spisak beleški: fajl i šta je u njemu
    gde_je_sta.md        ova mapa
    reference.md         oznake izvora: fajl u docs/refs/ i strana
    pravila/             pravila pisanja koda
    workflow/            git, PR, tipovi, testovi, beleške
    sablon/              o šablonu: šta je zajedničko, novi predmet, usklađivanje
    slike/               slike koje beleške koriste
  tools/                 skripte
  .githooks/             hook pre-push
  .github/workflows/     provere na GitHubu
  .claude/, .opencode/   komande i agent
```

## Gde je kod

- `labs/labN/Zadatak K/zadatakK.py`: rešenje zadatka, u istom folderu sa ulaznim slikama.
  Rezultati su u `labs/labN/Zadatak K/izlaz/`. Nijedan `izlaz/` u `labs/` nije u gitu
  (`.gitignore`): napravi se pokretanjem skripte. Slika koja treba belešci kopira se u
  `knowledge/slike/`.
- `labs/lab1/primeri/`: naši primeri sa predavanja i računskih, za pripremu Lab 1.
- `labs/lab1/skripta_izvor/`: izvor za `docs/crafted/lab1_skripta.pdf`
  ([lab1_skripta.md](lab1_skripta.md)).
- `examples/`: kod podeljen na vežbama (`Filtering.py`, `HistMorf/`, `Morfoloske/`, `YOLO/`). Uz
  `YOLO/crowd_tracking.py` idu snimci i model iz `crowd_tracking.zip` sa stranice predmeta; nisu u
  gitu jer su veliki (52 MB).
- `sim/`: kviz za Lab 4 u pregledaču. `pitanja.js` pravi pitanja i računa odgovore, `app.js` je
  interfejs, `slike/ulica.jpg` je fotografija za pitanje o klasama. Oblici pitanja su sa ranijih
  kvizova, a brojevi su svaki put drugi.
- `knowledge/slike/*.py`: skripte koje prave slike za beleške.
- `tools/md_u_pdf.py`: pravi PDF od beleške, `knowledge/ime.md` → `docs/crafted/ime.pdf`.

Folderi `ispiti/` i `projekat/` se prave kad zatrebaju.

## Kako se pokreće

Python okruženje je `.venv/` u korenu (nije u gitu). Na labu je OpenCV 4.5.5. Iz korena repoa:

```bash
.venv/bin/python "labs/lab1/Zadatak 1/zadatak1.py"   # isto za ostale vežbe i zadatke
```

Kviz se otvara duplim klikom na `sim/index.html` ili iz terminala. Server i internet nisu potrebni:

```bash
xdg-open sim/index.html
```

Lab 4 traži još `ultralytics` i `lap` u `.venv/`. PDF od beleške (treba `uv` i Chrome):

```bash
uv run tools/md_u_pdf.py knowledge/lab4_objasnjenje.md
```

Rešenja nalaze svoje slike sama, bez obzira na to odakle se pokreću. Kod iz `examples/HistMorf/` i
`examples/Morfoloske/` čita slike iz trenutnog foldera, pa se pokreće iz njega.

## Testovi: mesto i odstupanja

`sim/test_pitanja.js` proverava pitanja iz kviza i traži `node`. Pokreće ga `tools/test.sh`.
Odstupanja nema.

## Review za tuđe PR-ove

Repo je javan, pa GitHub podrazumevano blokira `pull_request_target`, na kom radi zajednički
`.github/workflows/review.yml`, i provera pada sa `startup_failure`. Zato je ovde:

- `.github/CODEOWNERS` (`* @Harascho1`) dodaje Luku za review kad PR otvori neko drugi;
- workflow „review za tudje pr” isključen na GitHubu (`gh workflow disable review.yml`), a fajl ostaje
  jer dolazi iz šablona.

Ako repo opet postane privatan, `CODEOWNERS` na Free planu ne radi: `gh workflow enable review.yml`.
