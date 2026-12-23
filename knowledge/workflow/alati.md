# Alati u workflow-u i zašto baš oni

| Alat | Za šta se koristi | Zašto |
|---|---|---|
| Git | verzionisanje, grane, commitovi, istorija | jedini alat koji repo već koristi; grane su jeftine i svaka celina može zasebno da se pregleda |
| GitHub | čuvanje repoa, Pull Request, merge | PR daje pregled i komentare pre spajanja; repo je već tamo |
| `gh` CLI | pravljenje i pregled PR-a iz terminala | iste komande svaki put, bez klikanja po sajtu; prijavljen je preko SSH (`gh auth status`) |
| `.githooks/pre-push` | odbija push na `master` i push komita sa `.zip` fajlom | sprečava grešku pre nego što izmena ode na glavnu granu ili zip uđe u istoriju |
| `git config core.hooksPath` | uključuje hook u klonu | Git ne deli hookove automatski, pa se svaki klon uključuje jednom |
| POSIX `sh` | jezik hooka | radi na Linuxu, macOS-u i u Git for Windows, bez dodatnih zavisnosti |
| GitHub Actions (`.github/workflows/review.yml`) | Luka se dodaje za review kad PR otvori neko drugi | `CODEOWNERS` na privatnom repou sa Free planom ne traži review; vidi [git.md](git.md) |
| GitHub Actions (`.github/workflows/tip-pr.yml`) | proverava da je naslov PR-a `tip(oblast): opis` i da ime grane počinje istim tipom | pogrešan tip se vidi na PR-u pre merge-a; vidi [tipovi.md](tipovi.md) |
| `tools/test.sh` | pokreće sve testove repoa | jedna komanda u svakom predmetu, bez obzira na jezik; vidi [testovi.md](testovi.md) |
| `tools/uskladi-sa-sablonom.sh` | prenosi zajedničke fajlove iz šablona u repo predmeta | pravila se menjaju na jednom mestu, a predmeti ih preuzimaju; vidi [../sablon/README.md](../sablon/README.md) |
| `tools/cleanup-merged-branches.sh` | briše tvoje grane koje su već spojene, lokalno i na GitHubu, i povlači `master`; pokreće je komanda `/cleanup` | spojene grane se inače gomilaju, a `master` ostaje star |

## Konvencije

- **Tip PR-a:** `fix`, `docs` ili `feat` — i u imenu grane (`docs/ime-grane`) i u naslovu PR-a
  (`docs(oblast): opis`). Detalji i primeri: [tipovi.md](tipovi.md).
- **Mala slova:** i ime grane i naslov PR-a su uvek malim slovima.
- **Grane:** posle tipa kratko, kebab-case, bez dijakritika, opisuje izmenu
  (`docs/pravilo-grana-i-pr`).
- **Commit:** jedna kratka linija u imperativu; bez tela osim ako baš mora.
- **PR:** naslov sa tipom, malim slovima; opis `## Promene`, uz izmene koda `## Testovi`, a uz
  izmene `.md` i `## Pravila` ([pr.md](pr.md)); jedan PR nosi jednu celinu. Nepovezana izmena =
  nova grana od `master`-a i novi PR.
- **Merge:** uvek squash. Ako ima konflikta, rebase na svež `master`, rešavanje konflikta, pa
  squash merge ([pr.md](pr.md)).
- **Beleške:** imena fajlova su malim slovima sa donjim crtama, bez dijakritika, i svaki `.md`
  je u `knowledge/` ([beleske.md](beleske.md)).
- **Jezik:** srpski, kao i ostatak repoa.

## Komande koje se koriste

```bash
git switch master              # svež master pre nove celine
git pull
git switch -c docs/ime-grane
git add -A
git commit -m "kratak opis"
git push -u origin docs/ime-grane
gh pr create --base master --head docs/ime-grane --title "docs(oblast): kratak opis" --body "šta i zašto"
gh pr view --web               # pregled PR-a
```

Merge PR-a se radi na GitHubu posle pregleda; posle njega `git switch master` i `git pull`.

## Zašto ne direktno na `master`

Direktan push bi zaobišao pregled i mogao da unese grešku u granu koju svi koriste. Hook je prva
linija odbrane, a PR je mesto gde se izmena vidi pre spajanja. Detalji:
[git.md](git.md).
