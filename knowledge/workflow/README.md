# Workflow – kako se radi na repou

Ovde su sva uputstva o toku rada: grane, commitovi, push i Pull Request, testovi i beleške, kao
i alati koji se koriste i zašto. Kratak sažetak je u [CLAUDE.md](../../CLAUDE.md), a ovde je detalj.

## Pravila ukratko

1. `master` je zaštićen: direktan push odbija [`.githooks/pre-push`](../../.githooks/pre-push).
2. Pre nove celine prvo svež `master`: `git switch master` i `git pull`.
3. Svaka celina ide na svoju granu sa tipom: `git switch -c docs/ime-grane`.
4. Commit na grani, pa push grane: `git push -u origin docs/ime-grane`.
5. Pull Request istog tipa, uvek ka `master`-u i nikad ka drugoj grani (`docs(oblast): opis`), sa
   opisom `## Promene` / `## Testovi` / `## Pravila`, pregled, pa **squash merge**.
6. Ako GitHub prijavi konflikt: rebase grane na svež `master`, rešavanje konflikta, pa squash merge.
7. Posle merge-a: `git switch master` i `git pull`.
8. Nepovezane izmene idu u novi PR: nova grana od svežeg `master`-a, ne dopuna tekućeg PR-a.
9. Zip fajl se ne komituje i ne pushuje; `pre-push` odbija push komita sa `.zip` fajlom
   ([git.md](git.md#zip-fajlovi)).
10. Pre PR-a koji menja kod pokreće se `tools/test.sh`, a rezultat se piše u `## Testovi`
    ([testovi.md](testovi.md)).
11. Svaki `.md` je u `knowledge/`, sa imenom malim slovima i donjim crtama
    ([beleske.md](beleske.md)).

Tip je `fix`, `docs` ili `feat` i piše se i u imenu grane i u naslovu PR-a. Ime grane i naslov
PR-a su uvek malim slovima. Detalji: [tipovi.md](tipovi.md). Kada je izmena nova celina:
[git.md](git.md).

## Fajlovi

| Fajl | Sadržaj |
|---|---|
| [pocetak.md](pocetak.md) | prvo svež `master`: `git switch master`, `git pull`, pa nova grana |
| [git.md](git.md) | zašto je `master` zaštićen, kako se uključuje hook, grane, push, PR, izuzeci |
| [tipovi.md](tipovi.md) | `fix/`, `docs/` ili `feat/`: kada koji tip i primeri |
| [pr.md](pr.md) | naslov, opis PR-a (`## Promene`, `## Testovi`, `## Pravila`) i kratke commit poruke |
| [alati.md](alati.md) | šta se koristi (Git, GitHub, `gh`, hook, shell) i zašto |
| [testovi.md](testovi.md) | `tools/test.sh`, šta mora da ima test i šta se piše u PR |
| [beleske.md](beleske.md) | gde ide koji fajl, imena beleški i šta svako pravilo mora da ima |

## Uključivanje hooka

Jednom po klonu:

```bash
git config core.hooksPath .githooks
```

Detalji i provera: [git.md](git.md).

## Šablon

Ovaj folder je isti u svakom predmetu: menja se samo u šablonu, a u predmet stiže skriptom. Kako:
[../sablon/README.md](../sablon/README.md).
