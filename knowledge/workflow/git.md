# Git hookovi – zaštita `master` grane i zabrana zip fajlova

Kratko: [`.githooks/pre-push`](../../.githooks/pre-push) odbija svaki `git push` koji bi pisao u
`master`. Izmene idu na zasebnu granu, pa kroz Pull Request. Isti hook odbija i push komita koji
dodaje ili menja `.zip` fajl ([Zip fajlovi](#zip-fajlovi)).

## Zašto je hook dodat

- `master` mora uvek da bude grana koja radi. Direktan push zaobilazi pregled i može da unese
  grešku u kod koji svi koriste.
- Pull Request daje mesto za pregled izmena i komentar pre spajanja.
- Hook hvata i običnu grešku: kad se zaboravi `git switch -c`, push se zaustavlja pre nego što
  izmena ode na `master`.
- Istorija ostaje čitljiva: svaka celina dolazi kao jedna grana i jedan PR.

Hook ne zamenjuje dogovor, samo ga sprovodi. Nije sigurnosna zaštita, jer se može zaobići
(vidi „Kada se sme preskočiti”).

## Šta hook radi

`pre-push` dobija redove oblika `<lokalna grana> <sha> <udaljena grana> <sha>`. Ako je udaljena
grana `refs/heads/master`, ispisuje uputstvo i vraća `1`, pa Git odustaje od pusha.

- Push na bilo koju drugu granu prolazi.
- `fetch`/`pull` i merge PR-a na GitHubu nisu push, pa ih hook ne dira.
- Blokirano je i brisanje `master` grane preko pusha.
- Za svaku drugu granu hook gleda komitove koji odlaze na `origin`. Ako neki od njih dodaje ili
  menja `.zip` fajl (bilo gde, i `.ZIP`), push se odbija. Vidi [Zip fajlovi](#zip-fajlovi).

## Zip fajlovi

**Zip se ne komituje i ne pushuje.** Sadržaj ide u repo kao obični fajlovi.

- Zip je binaran, pa PR ne prikazuje šta je u njemu i izmena ne može da se pregleda.
- Svaka verzija zip-a ostaje u istoriji repoa i kad se fajl kasnije obriše.
- Zip obično ponavlja fajlove koji su već u repou.

Kako se sprovodi:

- `.gitignore` ima `*.zip`, pa `git add -A` ne dodaje zip.
- `.githooks/pre-push` odbija push ako bilo koji komit koji odlazi dodaje ili menja `.zip`, i
  ispisuje koji. Komit koji briše zip prolazi.

Ako hook odbije push:

```bash
# zip je u poslednjem komitu
git rm --cached putanja/fajl.zip
git commit --amend --no-edit
```

Ako je zip u ranijem komitu, izbacuje se iz tog komita (`git rebase -i`, oznaka `edit` za taj
komit, pa `git rm --cached` i `git commit --amend --no-edit`, pa `git rebase --continue`).

## Kako se uključuje (jednom po klonu)

Podešavanje je lokalno za klon i **ne prenosi se** kloniranjem, pa ga svako pokrene sam:

```bash
git config core.hooksPath .githooks
```

Provera:

```bash
git config --get core.hooksPath   # ispisuje .githooks
```

Ako ova komanda nije pokrenuta, fajl postoji u repou ali Git ga ne izvršava.

## Kako se radi sa uključenim hookom

`tip` u imenu grane je `fix`, `docs` ili `feat`, a ime grane i naslov PR-a su uvek malim slovima —
vidi [tipovi.md](tipovi.md).

```bash
git switch master
git pull
git switch -c tip/ime-grane
# izmene i commit
git push -u origin tip/ime-grane
# zatim Pull Request ka master na GitHubu; posle merge-a:
git switch master
git pull
```

Merge je uvek squash. Ako PR prijavi konflikt, grana se rebase-uje na `master` i konflikt se
rešava pre spajanja — vidi [pr.md](pr.md).

Ako su komitovi već napravljeni na lokalnom `master`:

```bash
git branch tip/ime-grane        # komitovi prelaze na novu granu
git reset --hard origin/master  # lokalni master se vraća na stanje sa GitHuba
git switch tip/ime-grane
git push -u origin tip/ime-grane
```

## Claude i commitovi

Isto pravilo važi i za Claude: **nijedan commit ne ide direktno na `master`**. Kad se traži
„komituj”, podrazumeva se grana i PR, osim ako korisnik izričito kaže drugačije. Postupak:

```bash
git switch master
git pull
git switch -c tip/ime-grane
# izmene
git add -A
git commit -m "kratak opis"
git push -u origin tip/ime-grane
gh pr create --base master --head tip/ime-grane --title "tip/ kratak opis" --body "šta i zašto"
```

PR ostaje otvoren za pregled; spajanje na `master` je odluka vlasnika repoa. Ako se posle
otvaranja PR-a traži još izmena, komituju se na istu granu i PR se automatski dopuni.

**PR se otvara samo ka `master`-u.** U `gh pr create` je uvek `--base master`. PR ka drugoj grani
(grani drugog PR-a, `dev`-u ili bilo kojoj drugoj) se ne otvara:

- PR spojen u drugu granu ne stiže u `master`, pa izmena ostaje van glavne grane.
- Posle squash merge-a osnovnog PR-a, PR otvoren nad njegovom granom ponovo nosi njegove komitove i
  dobija konflikte.

Izmena koja zavisi od PR-a koji još nije spojen ide na granu tog PR-a, ako je ista celina. Ako
nije, čeka da taj PR uđe u `master`, pa ide na novu granu od svežeg `master`-a.

## Kada se otvara novi PR

Jedan PR nosi jednu celinu. Nova izmena koja ne zavisi od tekućeg PR-a i ne menja istu stvar je
nova celina: nova grana od svežeg `master`-a i novi PR. Claude to predlaže sam kada prepozna da je
zahtev nepovezan.

- **Isti PR:** nastavak iste izmene, ispravka u istom zadatku ili vežbi, dokumentacija uz tu
  izmenu.
- **Novi PR:** druga lab vežba, drugi alat ili hook, nepovezana popravka ili nova funkcionalnost.

Primer: „urađi lab vežbu 5 i napravi PR” → `feat/lab5`; kasnije „napravi novi githook” → nova
grana `feat/novi-githook` i novi PR, ne dopuna PR-a za lab 5.

## Kada se sme preskočiti

**Rutinski rad se ne preskače** – ni sitna izmena, ni popravka dokumentacije. Push na `master`
preko `--no-verify` je izuzetak, ne prečica.

Sme se samo ako:

1. hook sam ne radi (npr. Git ga ne pokreće, a posao hitno ne može da čeka), ili
2. je potrebna hitna popravka `master` grane koja blokira sve ostale, a PR se ne može sačekati.

Tada se koristi `git push --no-verify` i **obavezno napiše zašto** (u commit poruci ili issue-u),
da se zna da izuzetak nije slučajan. Ako je uzrok hook, prvo se popravi hook.

## Prava zaštita na GitHubu

Repo je privatan i nalog je na GitHub Free planu, pa GitHub odbija branch protection i rulesets
(„Upgrade to GitHub Pro or make this repository public”). Kada se pređe na Pro ili repo postane
javan, uključiti pravilo „Require a pull request before merging” i zabranu zaobilaska. Do tada je
ovaj hook dogovor tima, a ne garancija. Besplatna alternativa je da saradnici nemaju write
pristup i rade preko forka.

## Review za tuđe PR-ove

Kad PR ka repou otvori neko drugi (saradnik ili fork), [`.github/workflows/review.yml`](../../.github/workflows/review.yml)
automatski dodaje Luku (`Harascho1`, vlasnik repoa) za reviewer-a. Pokreće se kad se PR otvori,
ponovo otvori ili draft postane spreman za pregled. Draft PR i Lukini PR-ovi se preskaču, jer
autor ne može sam sebi da traži review.

- Zašto ne `CODEOWNERS`: na privatnom repou sa Free planom GitHub ne traži review od code owner-a
  automatski. Kad se pređe na Pro ili repo postane javan, `CODEOWNERS` sa `* @Harascho1` može da
  zameni workflow.
- Zašto `pull_request_target`: PR iz forka sa običnim `pull_request` dobija token samo za čitanje
  i ne može da doda reviewer-a. Workflow ne pokreće kod iz PR-a, pa je `pull_request_target` ovde
  bezbedan. Ne dodavati `actions/checkout` PR grane u ovaj workflow.
- Workflow važi tek kad je na `master`-u, jer `pull_request_target` uzima verziju sa ciljne grane.
