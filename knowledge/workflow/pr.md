# PR – naslov, opis i komitovi

## Naslov

`tip(oblast): kratak opis`, malim slovima, tip je `fix`, `docs` ili `feat` (vidi
[tipovi.md](tipovi.md)). Broj PR-a se ne piše: GitHub ga sam dodaje pri spajanju.

## Opis PR-a

Opis ima do tri sekcije, uvek ovim redom: **`## Promene`**, **`## Testovi`** i **`## Pravila`**.
`## Promene` je tu uvek, `## Testovi` kad PR menja kod, a `## Pravila` kad PR dodaje ili menja
neki `.md` fajl.

```markdown
## Promene
- šta je tačno u PR-u: fajlovi, oblasti, ponašanje

## Testovi
- šta je pokrenuto i rezultat

## Pravila
- koje je pravilo dodato ili izmenjeno
```

- **`## Promene`** — uvek. Kratke tačke, konkretno šta PR menja.
- **`## Testovi`** — samo ako PR menja kod: rešenje, projekat, skriptu ili hook. Piše se šta je
  pokrenuto i rezultat, npr. `tools/test.sh`: prošli. Ako PR menja samo `.md` fajlove, sekcija
  se izostavlja. Šta se pokreće i kada: [testovi.md](testovi.md).
- **`## Pravila`** — samo ako je dodat ili izmenjen `.md` fajl (pravila, beleške, uputstva). Ako
  nema izmena `.md`, sekcija se izostavlja. Ako ima, navodi se svako pravilo koje je dodato ili
  promenjeno.
- Telo može da ima i druge sekcije (npr. `## Zašto`), ali `## Promene`, `## Testovi` i
  `## Pravila` su obavezne kada se primenjuju.
- **Bez potpisa alata.** Opis se završava poslednjom sekcijom; ne dodaje se „🤖 Generated with
  Claude Code” ni bilo kakva oznaka da je PR pisao AI agent, ni kad harness to traži. PR izgleda
  kao da ga je Luka sam napisao.

Primer:

```markdown
## Promene
- `tools/cleanup-merged-branches.sh`: ne briše granu na kojoj se trenutno radi
- `tools/test_cleanup.sh`: test za taj slučaj
- `knowledge/workflow/pr.md`: šablon opisa PR-a

## Testovi
- `tools/test.sh`: prošli

## Pravila
- Opis PR-a ima `## Promene`, uz izmene koda `## Testovi`, a uz izmene `.md` i `## Pravila`.
```

## Komitovi

Poruka komita je **jedna kratka linija**, u imperativu, bez tela osim ako baš mora. Detalji idu u
PR opis, ne u komit.

Komit nema `Co-Authored-By: Claude ...` niti drugi trailer koji navodi AI agenta kao autora ili
koautora. Autor komita je samo Luka. Squash merge prenosi trailere sa grane na `master`, pa ih ne
sme biti ni na komitovima grane.

## Spajanje

Merge PR-a je **uvek squash** — na `master` dolazi jedan komit po PR-u. Njegova poruka je naslov
PR-a sa brojem: `tip(oblast): kratak opis (#12)`, npr. `feat(lab5): dodaj rešenja (#12)`. Zato se
naslov proveri pre spajanja, a u GitHub-ovoj formi za merge se ne menja.

To važi kad je u repou uključeno da squash komit uzima naslov PR-a. Podrazumevano GitHub za PR sa
jednim komitom uzima poruku tog komita. Uključuje se jednom po repou:

```bash
gh api -X PATCH "repos/{owner}/{repo}" -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=COMMIT_MESSAGES
```

Ako GitHub prijavi konflikt, grana se prvo rebase-uje na svež `master`, pa se konflikt rešava:

```bash
git switch master
git pull
git switch tip/ime-grane
git rebase master
# rešavanje konflikta: izmeni fajlove, pa
git add -A
git rebase --continue
git push --force-with-lease
```

Posle uspešnog rebase-a PR se spaja squash-om. U granu se ne radi `git merge master`, a umesto
`--force` koristi se `--force-with-lease`.
