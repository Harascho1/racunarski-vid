# Šablon

Ovaj repo prati šablon `template-faks`. Šablon daje svakom predmetu isti raspored i ista
pravila: gde su beleške, gde je kod, kako se radi sa gitom i PR-om i kako se testira.

## Šta je zajedničko, a šta predmetovo

Svaki fajl je ili zajednički ili predmetov.

- **Zajednički fajl** se menja samo u šablonu, a u predmet stiže skriptom
  `tools/uskladi-sa-sablonom.sh`. Izmena napravljena u predmetu bila bi pregažena pri sledećem
  usklađivanju.
- **Predmetov fajl** skripta nikad ne dira.

Zajednički su fajlovi sa spiska [zajednicko.txt](zajednicko.txt) i deo `CLAUDE.md` između
markera `sablon:pocetak` i `sablon:kraj`. Ukratko: [workflow/](../workflow/README.md), ovaj fajl,
hook `.githooks/pre-push`, provere u `.github/workflows/`, komande i agent u `.claude/` i
`.opencode/`, pluginovi, i skripte u `tools/` sa svojim testovima.

Predmetovo je sve ostalo. Posebno: naslov i deo „Predmet” u `CLAUDE.md`, `README.md` u korenu,
`knowledge/README.md`, `knowledge/gde_je_sta.md`, `knowledge/reference.md`,
`knowledge/pravila/`, `knowledge/sablon/izuzeci.txt`, sve beleške, `tools/test.sh`,
`.gitignore`, `.gitattributes`, `.claude/settings.json` i sav kod.

- Na spisku su pojedinačni fajlovi, a ne folderi. Zato predmet može da doda svoju komandu,
  agenta ili workflow pored zajedničkih.
- `.claude/settings.json`, `.gitignore` i `.gitattributes` dolaze iz šablona samo kad se predmet
  pravi. Posle su predmetovi, jer predmet u njih dodaje svoje stavke.
- Skripta odbija spisak na kom je predmetov fajl (npr. `CLAUDE.md`, `tools/test.sh` ili bilo šta
  u `labs/`), pa greška u spisku ne može da pregazi rad na predmetu.

## Novi predmet

1. Napravi repo od šablona:

   ```bash
   gh repo create Harascho1/<predmet> --private --template Harascho1/template-faks --clone
   ```

2. Uključi hook, jednom po klonu:

   ```bash
   git config core.hooksPath .githooks
   ```

3. Uključi da squash komit uzima naslov PR-a, jednom po repou (podešavanja se ne prenose iz
   šablona; [workflow/pr.md](../workflow/pr.md#spajanje)):

   ```bash
   gh api -X PATCH "repos/{owner}/{repo}" -f squash_merge_commit_title=PR_TITLE -f squash_merge_commit_message=COMMIT_MESSAGES
   ```

4. Popuni predmetov deo: naslov i „Predmet” u `CLAUDE.md`, `README.md` u korenu,
   `knowledge/README.md`, `knowledge/gde_je_sta.md`, `.gitignore` za jezik predmeta i
   `tools/test.sh`.
5. Obriši ono što predmet nema (`projekat/`, `knowledge/projekat/`, `ispiti/`).

Koraci 4 i 5 idu kao i svaka druga izmena: na granu, pa kroz PR
([workflow/git.md](../workflow/git.md)).

## Usklađivanje

Kad se zajedničko pravilo promeni u šablonu, predmet ga preuzima ovako, iz svog repoa:

```bash
tools/uskladi-sa-sablonom.sh             # nova grana, komit, testovi, push i PR
tools/uskladi-sa-sablonom.sh --lokalno   # isto, ali bez push-a i PR-a
tools/uskladi-sa-sablonom.sh <sablon>    # šablon sa druge putanje ili URL-a
```

Bez argumenta skripta uzima šablon iz foldera `../template-faks` pored repoa predmeta, a ako ga
nema, sa GitHuba. Uvek čita komitovano stanje grane `master`, nikad nekomitovane izmene.

**Šta skripta radi:**

1. Proveri da je radni prostor čist i da je spisak u šablonu ispravan, pa povuče svež `master`
   predmeta.
2. Na `master`-u proveri da `CLAUDE.md` ima oba markera i da na mestu zajedničkog fajla nije
   link, folder ili fajl koji nije u gitu. Ako nešto ne važi, ispiše razlog, vrati se na granu
   sa koje je pokrenuta i ne menja ništa.
3. Na novoj grani kopira svaki fajl sa spiska i zameni deo `CLAUDE.md` između markera. Grana je
   `docs/uskladi-sablon-<komit>` ako su izmenjeni samo `.md` fajlovi, inače
   `feat/uskladi-sablon-<komit>`.
4. Ako razlike nema, ispiše da je predmet već usklađen, vrati se na granu sa koje je pokrenuta i
   ne ostavi novu granu.
5. Ako razlike ima: upiše komit šablona u `knowledge/sablon/verzija.txt`, napravi jedan komit i
   pokrene `tools/test.sh`.
6. Ako testovi prođu: pushuje granu i otvori PR ka `master`-u, sa `## Promene`, `## Testovi` i,
   ako ima `.md` izmena, `## Pravila`. Ako komande `gh` nema, ispiše komandu za PR.

Ako je predmet na mestu novog zajedničkog fajla već imao svoj, skripta ga zameni i to napiše u
izlazu i u opisu PR-a. Predmetova verzija ostaje na `master`-u dok se PR ne spoji.

**Šta skripta nikad ne radi:**

- ne menja nijedan fajl van spiska, ni tekst `CLAUDE.md` van markera;
- ne briše ništa: fajl koji je u šablonu izbačen sa spiska ostaje u predmetu, a skripta ga samo
  navede;
- ne radi ako radni prostor nije čist;
- ne spaja PR: to je Lukina odluka, kao i za svaki drugi PR.

**Kad testovi padnu:** skripta ispiše izlaz testova i stane. Grana sa komitom ostaje lokalno,
ništa se ne pushuje i PR se ne otvara. Uzrok se ispravi na toj grani (ili u šablonu), pa se
grana pushuje ručno.

**Kad skripta kaže da grana već postoji:** ostala je od ranijeg pokretanja. Spoji je ili obriši,
pa pokreni ponovo.

Skripte i hook su provereni samo na Linux-u. Rad pod Git Bash-om na Windows-u nije proveren.

## Kako se menja zajedničko pravilo

1. Izmena se pravi u repou `template-faks`, na grani i kroz PR, kao svaka druga.
2. Ako je fajl nov, dodaje se na [zajednicko.txt](zajednicko.txt).
3. Posle merge-a, u svakom predmetu se pokrene `tools/uskladi-sa-sablonom.sh`.

## Zašto ovako

- **Šablon i skripta za usklađivanje (izabrano).** Pravilo se menja na jednom mestu, a predmeti
  ga preuzimaju jednom komandom. Cena je to što zajednički deo `CLAUDE.md` mora da bude odvojen
  markerima i što skripta mora da ima test.
- **Samo GitHub šablon, bez skripte.** Predmet bi se kopirao jednom, a kasnije izmene pravila
  prenosile ručno, pa bi se predmeti opet razišli.
- **Zajednički deo kao git submodule.** Hook i GitHub workflow-i moraju da budu na fiksnim
  putanjama u samom repou, a submodule otežava svako kloniranje.
