# Svež `master` pre svake nove celine

Kratko: kad se počinje nešto novo — nova lab vežba, popravka, dokumentacija ili alat — prvo se
`master` dovuče sa GitHuba, pa se od njega pravi grana. Nikad se ne radi od stare kopije
`master`-a.

## Zašto prvo `git pull`

- Grana nastala od starog `master`-a nosi kod koji više nije aktuelan, pa se izmena pravi na
  pogrešnoj osnovi.
- PR se odmah otvara u konfliktu, a rebase i rešavanje konflikta su skuplji od jednog `git pull`
  na početku.
- Tuđe izmene se ne vide, pa se isti posao uradi dvaput ili se nešto slučajno vrati na staro.
- Posle merge-a PR-a lokalni `master` nije svež dok se ne povuče; sledeća celina bi krenula bez
  upravo spojene izmene.

## Postupak

```bash
git switch master
git pull
git switch -c tip/ime-grane
```

`git pull` je `fetch` + merge (ili rebase, kako je podešeno). Pošto na `master`-u nema lokalnih
komitova, nema šta da se spaja — samo se preuzima stanje sa GitHuba.

`/cleanup` posle brisanja mergovanih grana sam povuče `master` (samo fast-forward), pa je posle
merge-a PR-a dovoljno `/cleanup`.

Provera da je `master` svež:

```bash
git status            # "Your branch is up to date with 'origin/master'"
git log --oneline -1  # isti komit kao na origin/master
```

## Ako na `master`-u ima lokalnih izmena

- **Nezavršene izmene koje pripadaju novoj celini:** prvo `git stash`, pa svež `master`, pa nova
  grana i `git stash pop`. Tako grana kreće od svežeg `master`-a, a izmene se ne izgube.
- **Komitovi napravljeni na lokalnom `master`-u:** ne commit-uje se na `master`; komitovi se
  prebacuju na granu i lokalni `master` vraća na stanje sa GitHuba — vidi
  [git.md](git.md), odeljak „Ako su komitovi već napravljeni na lokalnom `master`”.
- **`git pull` prijavljuje konflikt:** znači da lokalni `master` ima svoje komitove. Prvo se oni
  prebace na granu, pa se `master` vrati na `origin/master`, umesto da se konflikt rešava na
  `master`-u.

## Kada se pravilo primenjuje

- Na početku svake nove celine: nova vežba, nova funkcionalnost, popravka, dokumentacija, alat.
- Posle svakog merge-a PR-a, pre nego što se krene na sledeću celinu.
- Ne u sredini celine: dok je grana otvorena, svež `master` se uzima rebase-om samo kad PR traži
  rešavanje konflikta ([pr.md](pr.md)).

## Veza sa ostalim pravilima

- Zašto `master` i kako se radi sa hookom: [git.md](git.md).
- Tip grane (`fix/`, `docs/`, `feat/`): [tipovi.md](tipovi.md).
- Konflikt, rebase i squash merge: [pr.md](pr.md).
