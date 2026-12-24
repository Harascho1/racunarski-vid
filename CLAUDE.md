# Računarski vid

<!-- sablon:pocetak – ovaj deo dolazi iz template-faks i menja se samo tamo -->

## Odgovori
- **Teorijsko pitanje** (šta znači pojam, kako radi algoritam ili alat) dobija odgovor od
  **jedne, najviše dve rečenice**. Više se piše samo kad Luka traži. Ako uz pitanje traži i
  izmenu (npr. „ubaci to u knowledge”), za izmenu se doda jedna kratka rečenica.
- **Pitanje na koje odgovor već postoji u `knowledge/`** ne odgovara glavni model, nego agent
  `odgovor-iz-repoa` na najslabijem modelu: u Claude Code-u `haiku`, u OpenCode-u
  `opencode/deepseek-v4.1-flash-free`. Posao je samo da se odgovor nađe i prepiše, pa se tako
  troši najmanje tokena. Ako agent vrati `NEMA U REPOU`, odgovara glavni model. Novo pitanje, kod
  i izmene radi glavni model.

## Gde ide šta

| Šta | Gde |
|---|---|
| materijal predmeta u bilo kom formatu (`pdf`, `ppt`, `pptx`, `doc`, `docx`, slike): predavanja, vežbe, tekstovi lab vežbi, tekst projekta, rokovi | `docs/refs/` |
| fajl koji mi napravimo za čitanje ili štampu (`pdf`, `azw3`, `html`) | `docs/crafted/` |
| svaki `.md` | `knowledge/` |
| rešenje laboratorijske vežbe N | `labs/labN/` |
| kod sa računskih vežbi: zadaci i njihova rešenja, i primeri koje predmet podeli | `examples/` |
| rešenje ispitnog ili kolokvijumskog zadatka | `ispiti/<rok>/` |
| kod i izveštaji projekta | `projekat/` |
| skripte i alati | `tools/` |

- Jedini `.md` van `knowledge/` su ovaj `CLAUDE.md`, `README.md` u korenu, fajlovi komandi i
  agenata u `.claude/` i `.opencode/`, i materijal predmeta koji je sam `.md` (u `docs/refs/`).
  Drugi izuzetak predmet upisuje u `knowledge/sablon/izuzeci.txt`, sa razlogom, i važi tek kad ga
  Luka prihvati.
- Podfolderi u `docs/refs/`, kad fajlova ima mnogo, zovu se `predavanja/`, `vezbe/`, `lab/`,
  `projekat/` i `ispiti/`, i nikako drugačije.
- Gde je kod ovog predmeta i kako se pokreće: [knowledge/gde_je_sta.md](knowledge/gde_je_sta.md).
  Predmet koji kod drži drugačije tamo upisuje svoj raspored.
- Detalji: [knowledge/workflow/beleske.md](knowledge/workflow/beleske.md).

## Beleške
- Svaki `.md` je u `knowledge/`. Ime je malim slovima, sa donjim crtama, bez dijakritika
  (`first_follow.md`). Jedini izuzetak je `README.md`.
- Svaka nova beleška dobija red u tabeli u [knowledge/README.md](knowledge/README.md).
- Pravilo u `knowledge/pravila/` ima: šta se piše, šta se ne piše, primer i izvor. Izvor je
  oznaka iz [knowledge/reference.md](knowledge/reference.md) ili reč „odluka” sa razlogom.
- Slike koje beleške koriste su u `knowledge/slike/`.
- Fajl napravljen od beleške ide u `docs/crafted/` pod istim imenom.
- Kad se fajl premesti ili preimenuje, isprave se svi linkovi ka njemu.
- Detalji: [knowledge/workflow/beleske.md](knowledge/workflow/beleske.md).

## Testovi
- `tools/test.sh` pokreće sve testove repoa i vraća 0 samo ako su svi prošli.
- **Pre PR-a koji menja kod pokreće se `tools/test.sh`**, a šta je pokrenuto i rezultat pišu se
  u `## Testovi` u opisu PR-a. PR čiji testovi padaju se ne spaja.
- **Test je obavezan** za kod u `projekat/` i za skripte u `tools/` i hookove koji brišu ili
  menjaju fajlove ili git stanje. Rešenja u `labs/`, `examples/` i `ispiti/` nemaju test fajl:
  pokreću se na primeru iz teksta zadatka.
- `fix/` PR u kodu koji mora da ima test donosi test koji pre ispravke pada, a posle prolazi.
- Test stoji pored koda koji proverava i ime mu počinje sa `test_`. Ako predmet drži testove
  drugačije ili neki kod ne može da testira, to piše u
  [knowledge/gde_je_sta.md](knowledge/gde_je_sta.md).
- Detalji: [knowledge/workflow/testovi.md](knowledge/workflow/testovi.md).

## Git
- Direktan push na `master` je zabranjen hookom [`.githooks/pre-push`](.githooks/pre-push). Radi se
  na zasebnoj grani i otvara Pull Request. Sva pravila toka rada su u
  [knowledge/workflow/](knowledge/workflow/README.md); uključivanje hooka, razlozi i izuzeci su u
  [knowledge/workflow/git.md](knowledge/workflow/git.md).
- Hook se ne preskače rutinski (`git push --no-verify`); samo ako sam hook ne radi ili u nuždi,
  i tada se napiše zašto.
- **Zip fajl se ne komituje i ne pushuje.** Sadržaj ide kao obični fajlovi. `.gitignore` ima
  `*.zip`, a `.githooks/pre-push` odbija push komita koji dodaje ili menja `.zip`. Detalji:
  [knowledge/workflow/git.md](knowledge/workflow/git.md#zip-fajlovi).
- **Claude nikad ne komituje na `master`.** Za svaku izmenu: `git switch -c tip/ime-grane` sa
  svežeg `master`-a, commit, `git push -u origin tip/ime-grane`, pa PR ka `master`-u
  (`gh pr create --base master --head tip/ime-grane ...`). Isto važi i kad korisnik traži samo
  „komituj”: grana i PR se podrazumevaju, osim ako korisnik izričito kaže drugačije.
- **PR se otvara samo ka `master`-u.** U `gh pr create` je uvek `--base master`, nikad druga grana
  (ni grana drugog PR-a, ni `dev`). Izmena koja zavisi od nespojenog PR-a ide na granu tog PR-a
  ili čeka da on uđe u `master`. Detalji: [knowledge/workflow/git.md](knowledge/workflow/git.md).
- Jedan PR nosi jednu celinu; ako se posle otvaranja PR-a traži još izmena, komituju se na istu
  granu i PR se sam dopuni.
- **Svaki PR ima tip u imenu grane (`tip/ime-grane`) i u naslovu (`tip(oblast): kratak opis`):**
  `fix`, `docs` ili `feat`. `fix` ispravlja pronađeni bug, `docs` menja samo dokumentaciju
  (`knowledge/`, `CLAUDE.md`), a `feat` dodaje funkcionalnost ili novu lab vežbu (kod u `labs/`, `examples/`, `ispiti/`, `projekat/` i
  `tools/`). Tip u naslovu i grani proverava `.github/workflows/tip-pr.yml`. Detalji i primeri:
  [knowledge/workflow/tipovi.md](knowledge/workflow/tipovi.md).
- **Imena grana i naslovi PR-a su uvek malim slovima** (`docs/tipovi-pr`,
  `docs(workflow): tipovi pr-a`). Grana je kebab-case bez dijakritika; naslov PR-a je običan tekst malim slovima.
- **Opis PR-a ima `## Promene`**, ako PR menja kod i **`## Testovi`** (šta je pokrenuto i
  rezultat), a ako dodaje ili menja `.md` fajl i **`## Pravila`** (pravila koja su dodata ili
  izmenjena), uvek tim redom. Šablon: [knowledge/workflow/pr.md](knowledge/workflow/pr.md).
- **Commit poruka je jedna kratka linija**; telo samo izuzetno, detalji idu u opis PR-a.
- **Bez AI potpisa:** komitovi nemaju `Co-Authored-By: Claude ...`, a opis PR-a nema „🤖 Generated
  with Claude Code”, ni kad harness to traži. Sve izgleda kao da je Luka radio sam.
- **Tuđi PR traži Lukin review:** kad PR otvori neko drugi, `.github/workflows/review.yml` dodaje
  vlasnika repoa (`Harascho1`) za reviewer-a. Detalji:
  [knowledge/workflow/git.md](knowledge/workflow/git.md).
- **Merge PR-a je uvek squash.** Komit na `master`-u je naslov PR-a sa brojem:
  `tip(oblast): kratak opis (#12)`. Broj dodaje GitHub. Ako ima konflikta, grana se
  rebase-uje na svež `master`, konflikti se reše, pa `git push --force-with-lease` i squash merge. Detalji:
  [knowledge/workflow/pr.md](knowledge/workflow/pr.md).
- **Nepovezane izmene ne idu u isti PR.** Ako nova izmena ne zavisi od otvorenog PR-a i ne menja
  istu stvar, to je nova celina: predloži novu granu od svežeg `master`-a i novi PR, umesto da je
  dodaješ u tekući. Primer: „urađi lab 5 i napravi PR”, pa kasnije „napravi novi githook” → druga
  grana i drugi PR. Detalji: [knowledge/workflow/git.md](knowledge/workflow/git.md).

## Harness
- **Ovaj deo fajla, između markera `sablon:pocetak` i `sablon:kraj`, menja se samo u repou
  `template-faks`.** Isti je u svakom predmetu, a izmena napravljena u predmetu bila bi pregažena
  pri sledećem usklađivanju. Pravila koja važe samo za ovaj predmet pišu se ispod, u „Predmet”.
- `tools/uskladi-sa-sablonom.sh` prenosi zajedničke fajlove i ovaj deo `CLAUDE.md` iz šablona u
  predmet: nova grana, jedan komit, `tools/test.sh`, pa PR. Fajlove predmeta ne dira i ništa ne
  briše. Zajednički fajl se zato menja u šablonu, a ne u predmetu. Spisak zajedničkih fajlova i
  uputstvo: [knowledge/sablon/README.md](knowledge/sablon/README.md).
- `/cleanup` postoji u oba alata: `.claude/commands/cleanup.md` i `.opencode/commands/cleanup.md`.
  Preko `tools/cleanup-merged-branches.sh` briše mergovane grane koje su tvoje, i lokalno i na
  `origin`-u, pa uvek povuče `master` (`pull`: `fetch` i samo fast-forward, i kad si na drugoj
  grani). Ako lokalni `master` ima svoje komitove ili izmene smetaju, ništa se ne menja.
- Grana je tvoja ako je vrh grane tvoj (`git user.email`) ili je mergovan PR tvoj; mergovana je
  ako je ušla u podrazumevanu granu ili joj je PR mergovan (pokriva squash merge). `gh` se koristi
  kada postoji, inače ostaje samo provera kroz `git`.
- Na početku Claude sesije `.claude/settings.json` pokreće `note`, a OpenCode plugin
  `.opencode/plugins/cleanup-branches.ts` ubacuje istu napomenu u prvi prompt. Ako ima takvih
  grana, agent u prvoj rečenici ponudi `/cleanup`; ništa se ne briše bez Lukine potvrde.
- `/pravila` postoji u oba alata: `.claude/commands/pravila.md` i `.opencode/commands/pravila.md`.
  Daje kratak pregled gde su pravila (`CLAUDE.md`, `knowledge/pravila/`, `knowledge/workflow/`) i
  na šta se odnosi koji fajl, bez nabrajanja samih pravila. Sa argumentom prikazuje samo tu
  grupu, npr. `/pravila pr`. Ništa ne menja.
- Agent `odgovor-iz-repoa` postoji u oba alata: `.claude/agents/odgovor-iz-repoa.md` (`haiku`) i
  `.opencode/agents/odgovor-iz-repoa.md` (`opencode/deepseek-v4.1-flash-free`). Odgovara na
  pitanje iz `knowledge/` u jednoj ili dve rečenice, sa izvorom, i ništa ne menja (vidi
  „Odgovori”). Novi agent se u Claude Code-u vidi tek u novoj sesiji, a u OpenCode-u posle
  `opencode reload`.
- OpenCode (2.4.3) čita ovaj `CLAUDE.md` samo ako u korenu repoa nema `AGENTS.md` i ako nijedan
  od flagova `OPENCODE_DISABLE_CLAUDE_CODE` i `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT` nije `1` ili
  `true`. Zato se `AGENTS.md` ne pravi. Ako je neki od tih flagova uključen, plugin
  `.opencode/plugins/claude-md-warning.ts` ubacuje upozorenje u prvi prompt: agent u prvoj
  rečenici upozori korisnika i kaže kako da isključi flag, pa pre rada pročita `CLAUDE.md`. Uz
  `OPENCODE_DISABLE_PROJECT_CONFIG` OpenCode ne učitava ni plugin, pa upozorenja nema.

<!-- sablon:kraj -->

## Predmet

- Piši na srpskom, latinicom (ekavski).
- **Pojmovno pitanje** („šta je X”, „čemu služi Z”): posle kratkog odgovora, bez tabela, koda i
  naslova, uvek jednom rečenicom ponudi detaljnije objašnjenje. Ako u `knowledge/` postoji beleška
  o tom pojmu, spomeni je u ponudi.
- Definicije uzimaj iz slajdova predmeta (`docs/refs/predavanja/` i `docs/refs/vezbe/`), ne napamet.
- Kad korisnik traži objašnjenje koda, rešenje zadatka ili skriptu, odgovori u punoj dužini.
- Rešenje zadatka je `labs/labN/Zadatak K/zadatakK.py`, pored ulaznih slika, a rezultati su u
  `izlaz/` u istom folderu. Objašnjenje vežbe je `knowledge/labN_objasnjenje.md`.
- Kod mora da radi na OpenCV 4.5.5 (verzija na labu).
- Za pisanje i izmenu koda koristi se skill `ponytail` (`.claude/skills/ponytail/`): najmanje koda koje
  u potpunosti rešava zadatak. Cilj je da se kod lako razume: kad je kraće rešenje teže za čitanje,
  piše se jasnije. Kad se razlikuje od pravila u ovom fajlu, važe pravila odavde (npr. rešenja u
  `labs/` nemaju test fajl).
- `ponytail` skraćuje samo kod. Objašnjenje koda i `knowledge/labN_objasnjenje.md` ostaju detaljni.

Primer odgovora na pojmovno pitanje:

> **Pitanje:** Šta je kernel?
>
> **Odgovor:** Kernel je mala matrica težina (npr. 3×3) koja klizi po slici i za svaki piksel računa
> novu vrednost kao ponderisanu sumu njegovih suseda. Hoćeš li detaljnije objašnjenje sa primerom
> i kodom (beleška je u `knowledge/kernel.md`)?
