# Izvor za `../Lab1_skripta.pdf`

Ponovno pravljenje PDF-a (iz ovog foldera):

```bash
npm install                                   # katex + puppeteer-core (koristi /usr/bin/google-chrome)
../../.venv/bin/python figures.py             # slike u out/img (traje oko minut zbog NL-means)
../../.venv/bin/python prep.py && node build.js   # -> out/skripta.pdf
```

- `content.html` je tekst skripte. `<m>…</m>` i `<M>…</M>` su formule (KaTeX), `{{code:…}}` ubacuje fajl iz `kod/`, a `{{grid:…}}` matrice iz `prep.py`.
- `kod/` sadrži kratka rešenja iz skripte, pokrenuta i proverena na `opencv-contrib-python==4.5.5.62` (kao na labu). Putanje su relativne u odnosu na `lab1/`.
- `build.js` prijavljuje svaki element koji izlazi van širine strane. Ako se to desi, Chrome smanji ceo dokument, pa se promeni i prelom strana.
