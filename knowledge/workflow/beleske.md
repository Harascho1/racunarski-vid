# Beleške i raspored fajlova

Kratko: svaki fajl ima jedno mesto, isto u svakom predmetu. Svaki `.md` je u `knowledge/`, a
ime mu je malim slovima sa donjim crtama.

## Gde ide šta

| Šta | Gde |
|---|---|
| materijal predmeta u bilo kom formatu (`pdf`, `ppt`, `pptx`, `doc`, `docx`, slike): predavanja, vežbe, tekstovi lab vežbi, tekst projekta, rokovi | `docs/refs/` |
| fajl koji mi napravimo za čitanje ili štampu (`pdf`, `azw3`, `html`) | `docs/crafted/` |
| svaki `.md` | `knowledge/` |
| rešenje laboratorijske vežbe N | `labs/labN/` |
| kod sa računskih vežbi: zadaci i njihova rešenja, i primeri koje predmet podeli (projekti, fajlovi sa kodom) | `examples/` |
| rešenje ispitnog ili kolokvijumskog zadatka | `ispiti/<rok>/` |
| kod i izveštaji projekta | `projekat/` |
| skripte i alati | `tools/` |

- Jedini `.md` van `knowledge/` su `CLAUDE.md`, `README.md` u korenu, fajlovi komandi i agenata
  u `.claude/` i `.opencode/`, i materijal predmeta koji je sam `.md` (on ide u `docs/refs/`).
  `README.md` u korenu je kratak: šta je repo i link na [gde_je_sta.md](../gde_je_sta.md).
- `docs/refs/` može da ima podfoldere kad fajlova ima mnogo. Tada se zovu `predavanja/`,
  `vezbe/`, `lab/`, `projekat/` i `ispiti/`, i nikako drugačije.
- Tekst ispitnog zadatka je materijal predmeta, pa ide u `docs/refs/`, a u `ispiti/<rok>/` samo
  rešenje. `<rok>` je godina ili datum roka (`2024`, `2024-06-14`).
- Predmet koji kod drži drugačije (npr. preko Visual Studio solution-a) upisuje svoj raspored u
  [gde_je_sta.md](../gde_je_sta.md). Sve ostalo iz tabele važi i za takav predmet.

## Pravila

1. **Mesto i ime.** Svaki `.md` je u `knowledge/`. Ime je malim slovima, sa donjim crtama, bez
   dijakritika (`first_follow.md`, `gde_je_sta.md`). Jedini izuzetak je `README.md`. Isto važi
   za imena foldera u `knowledge/`.
2. **Spisak.** Svaka nova beleška dobija red u tabeli u [knowledge/README.md](../README.md):
   fajl i šta je u njemu.
3. **Pravilo pisanja koda.** Pravilo u `knowledge/pravila/` ima četiri dela: šta se piše, šta se
   ne piše, primer i izvor. Izvor je oznaka iz [reference.md](../reference.md) (npr. `[F2]`) ili
   reč „odluka” sa razlogom.
4. **Slike.** Slike koje beleške koriste su u `knowledge/slike/`.
5. **Napravljeni fajl.** Fajl napravljen od beleške ide u `docs/crafted/` pod istim imenom
   (`knowledge/skripta_lab3.md` i `docs/crafted/skripta_lab3.pdf`). Izvor ostaje u `knowledge/`.
6. **Premeštanje.** Kad se fajl premesti ili preimenuje, isprave se svi linkovi ka njemu.

Primer jednog pravila pisanja koda, sa sva četiri dela:

```markdown
## Imena promenljivih

- **Piše se:** ime koje kaže šta promenljiva čuva: `broj_cvorova`, `najkraci_put`.
- **Ne piše se:** jedno slovo ili skraćenica: `n`, `np`, `tmp2`. Izuzetak je brojač petlje `i`.
- **Primer:** `broj_cvorova = len(graf)`, a ne `n = len(graf)`.
- **Izvor:** `[V1]`, strana 4. Ako pravilo nije iz materijala: „odluka: kod čita i neko ko nije
  bio na vežbama”.
```

## Kako se proverava

`tools/test_sablon.sh`, koji se pokreće iz `tools/test.sh`, pada ako:

- neki `.md` nije na dozvoljenom mestu;
- ime beleške ili foldera u `knowledge/` ima veliko slovo, crticu, razmak ili dijakritik;
- relativni link u belešci, `CLAUDE.md` ili `README.md` u korenu pokazuje na fajl koji ne
  postoji.

Ostala pravila test ne proverava; njih gleda onaj ko pregleda PR.

**Izuzetak.** Kad predmet mora da odstupi (npr. primer podeljen na vežbama ima svoj `README.md`),
putanja i razlog se upisuju u [izuzeci.txt](../sablon/izuzeci.txt). Taj fajl je predmetov, pa se
zajednička provera ne menja. Izuzetak važi tek kad ga Luka prihvati.

## Zašto ovako

- Isto mesto i isto ime u svakom predmetu znače da se fajl nalazi bez traženja, i da ga agent
  nalazi bez pogađanja.
- Beleške na jednom mestu mogu da se pretraže odjednom, a `knowledge/README.md` kaže šta gde
  piše.
- Pravilo bez izvora ne može da se proveri, pa se posle ne zna da li je sa predavanja ili
  izmišljeno.
