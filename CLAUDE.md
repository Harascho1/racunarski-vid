# Računarski vid: pravila za odgovore

## Pojmovna pitanja („šta je X“, „šta znači Y“, „čemu služi Z“)

- Prvo daj **kratak odgovor: jedna, najviše dve rečenice.** Bez tabela, koda i naslova.
- Na kraju kratkog odgovora **uvek ponudi više**, jednom rečenicom, npr.
  „Hoćeš li detaljnije objašnjenje (primer, kako se računa, kod)?“
- Detaljno objašnjenje daj tek kada ga korisnik zatraži.
- Ako u `knowledge/` već postoji beleška o tom pojmu (npr. `kernel.md`, `maska.md`), spomeni je u ponudi.
- Definicije uzimaj iz slajdova predmeta (`docs/Racunske vezbe - prezentacije/`), ne napamet.
- Piši na srpskom, latinicom (ekavski).

Ovo pravilo važi za pitanja o pojmovima. Kad korisnik traži objašnjenje koda, rešenje zadatka
ili skriptu, odgovori u punoj dužini.

## Primer

> **Pitanje:** Šta je kernel?
>
> **Odgovor:** Kernel je mala matrica težina (npr. 3×3) koja klizi po slici i za svaki piksel računa
> novu vrednost kao ponderisanu sumu njegovih suseda. Hoćeš li detaljnije objašnjenje sa primerom
> i kodom (beleška je u `knowledge/kernel.md`)?

## Git i PR

- Naslov PR-a je `tip(oblast): kratak opis`, malim slovima, npr. `feat(lab5): dodaj rešenja`.
- Tip je `fix` (ispravka baga), `docs` (samo dokumentacija) ili `feat` (nova funkcionalnost ili lab vežba).
- Oblast je obavezna: jedna reč ili kebab-case, bez dijakritika (npr. `lab5`, `projekat`, `workflow`).
- Grana je `tip/ime-grane`, sa istim tipom kao u naslovu, npr. `feat/lab5`.
- Merge je uvek squash. Poruka komita na `master`-u je naslov PR-a sa brojem:
  `feat(lab5): dodaj rešenja (#12)`. Broj dodaje GitHub, ne piše se ručno.
- Naslov i granu proverava `.github/workflows/tip-pr.yml`.
