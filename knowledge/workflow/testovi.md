# Testovi

Kratko: `tools/test.sh` je jedna komanda koja pokreće sve testove repoa. Pre PR-a koji menja kod
mora da prođe, a rezultat se piše u opis PR-a.

## Pravila

1. **Jedna komanda.** `tools/test.sh` pokreće sve testove repoa i vraća 0 samo ako su svi prošli.
   Ista je u svakom predmetu, bez obzira na jezik.

   ```
   $ tools/test.sh
   == tools/test_pre_push.sh
   ok   master_odbijen: push na master je odbijen
   ok   grana_prolazi: push grane sa običnim komitom prolazi
   ...
   test_pre_push.sh: prošlo 10, palo 0
   Testovi predmeta: nema (dodaj ih u tools/test.sh)
   Svi testovi su prošli.
   ```

   Kad neki test padne, red počinje sa `PAO`, ispod njega je izlaz komande koja je pala,
   poslednji red je `Neki testovi su pali.` i komanda vraća 1.

2. **Šta mora da ima test.** Kod u `projekat/`, i skripte u `tools/` i hookovi koji brišu ili
   menjaju fajlove ili git stanje.

3. **Šta nema test fajl.** Rešenja u `labs/`, `examples/` i `ispiti/`. Svako rešenje može da se
   pokrene na primeru iz teksta zadatka, a kako se pokreće piše u
   [gde_je_sta.md](../gde_je_sta.md).

4. **Gde stoji test.** Pored koda koji proverava, a ime mu počinje sa `test_`
   (`tools/cleanup-merged-branches.sh` i `tools/test_cleanup.sh`). Test za hook stoji u `tools/`.
   Ako jezik ili alat predmeta ima svoje mesto i ime za testove (npr. test projekat u
   solution-u), predmet to upisuje u [gde_je_sta.md](../gde_je_sta.md) i tada važi to.
   `tools/test.sh` i dalje pokreće sve.

5. **Pre PR-a.** Pre PR-a koji menja kod pokreće se `tools/test.sh`, a šta je pokrenuto i
   rezultat pišu se u sekciju `## Testovi` ([pr.md](pr.md)). PR čiji testovi padaju se ne spaja.

6. **Ispravka greške.** `fix/` PR u kodu iz tačke 2 donosi test koji pre ispravke pada, a posle
   prolazi. Za ispravku rešenja u `labs/`, `examples/` i `ispiti/` dovoljno je pokrenuti primer
   iz zadatka i upisati rezultat u `## Testovi`.

7. **Bez lažnog uspeha.** Ako predmet još nema svoje testove, `tools/test.sh` to jasno ispiše
   (`Testovi predmeta: nema`). Ne sme da ćuti i vrati 0 kao da je nešto provereno.

8. **Kod koji ne može da se testira.** Ako kod projekta ne može da se testira (npr. prozor koji
   crta), to je odstupanje. Upisuje se u [gde_je_sta.md](../gde_je_sta.md), u odeljak „Testovi:
   mesto i odstupanja”, sa razlogom, i važi tek kad ga Luka prihvati.

## Kako predmet dodaje svoje testove

`tools/test.sh` je fajl predmeta. Prvo pokreće zajedničke testove (`tools/test_*.sh`, dolaze iz
šablona), pa testove predmeta. Testovi predmeta se dodaju u označeni deo fajla, svaki u obliku:

```bash
echo "== opis"; komanda || palo=1
```

Kad predmet dobije prvi test, red koji ispisuje `Testovi predmeta: nema` se briše.

## Kako se piše test za skriptu

Zajednički testovi su bash skripte koje koriste `tools/testlib.sh`:

- `provera "opis" komanda...` prolazi ako komanda vrati 0, a `provera_ne` ako vrati nešto drugo;
- `novi_repo <folder>` pravi prazan git repo za probu;
- `zavrsi` na kraju ispiše koliko je provera prošlo i palo.

Test radi samo u privremenom folderu (`$TMP`), koji se sam briše. Nikad ne menja pravi repo, ne
čita Lukina git podešavanja i ne ide na mrežu.

## Zašto ovako

- Jedna komanda znači da ni Luka ni agent ne moraju da pamte kako se testira koji predmet.
- Skripta koja briše grane ili menja fajlove može da napravi štetu koja se ne vidi odmah, pa
  mora da ima test. Rešenje lab vežbe se proverava primerom iz zadatka, i test fajl tu ne bi
  doneo ništa novo.
- Test koji pre ispravke pada dokazuje da je greška stvarno postojala i da je sada nema.
