# Lab 1 skripta: kako se pravi PDF

Izvor je u `labs/lab1/skripta_izvor/`, a gotov PDF je `docs/crafted/lab1_skripta.pdf`.

Ponovno pravljenje PDF-a (iz `labs/lab1/skripta_izvor/`):

```bash
npm install                                   # katex + puppeteer-core (koristi /usr/bin/google-chrome)
../../../.venv/bin/python figures.py             # slike u out/img (traje oko minut zbog NL-means)
../../../.venv/bin/python prep.py && node build.js   # -> out/skripta.pdf
```

- `content.html` je tekst skripte. `<m>…</m>` i `<M>…</M>` su formule (KaTeX), `{{code:…}}` ubacuje fajl iz `kod/`, a `{{grid:…}}` matrice iz `prep.py`.
- `kod/` sadrži kratka rešenja iz skripte, pokrenuta i proverena na `opencv-contrib-python==4.5.5.62` (kao na labu). Putanje su relativne u odnosu na `labs/lab1/`.
- `build.js` prijavljuje svaki element koji izlazi van širine strane. Ako se to desi, Chrome smanji ceo dokument, pa se promeni i prelom strana.
