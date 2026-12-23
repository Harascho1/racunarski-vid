#!/usr/bin/env bash
# Test za tools/uskladi-sa-sablonom.sh: prenos zajedničkih fajlova iz šablona u predmet.
# Svaki slučaj pravi svoj mali šablon i svoj mali predmet u privremenom folderu. Pravi repo
# se nikad ne kopira kao predmet (osim u pravi_repo_uskladjen), jer bi pravi tools/test.sh
# ponovo pokrenuo ovaj test.
# Pravila: knowledge/sablon/README.md

. "$(dirname "$0")/testlib.sh"

SKRIPTA="$KOREN/tools/uskladi-sa-sablonom.sh"
POCETAK='<!-- sablon:pocetak – ovaj deo dolazi iz template-faks i menja se samo tamo -->'
KRAJ='<!-- sablon:kraj -->'
IZLAZ="$TMP/izlaz.txt"
GH_LOG="$TMP/gh.log"
N=0

# Lažni gh: test nikad ne zove pravi.
mkdir -p "$TMP/bin"
cat >"$TMP/bin/gh" <<EOF
#!/bin/sh
echo "\$*" >>"$GH_LOG"
exit 0
EOF
chmod +x "$TMP/bin/gh"

komit() {
    git -C "$1" add -A && git -C "$1" commit -q -m "$2"
}

# Komit u predmetu koji odmah ide i na origin, da lokalni master ostane isti kao na originu.
komit_i_push() {
    komit "$1" "$2" && git -C "$1" push -q --no-verify origin master
}

# upisi_claude <dir> <naslov> <red u bloku> [red ispod "## Predmet"]
upisi_claude() {
    {
        printf '# %s\n\n' "$2"
        printf '%s\n' "$POCETAK"
        printf '%s\n' "$3"
        printf '%s\n\n' "$KRAJ"
        printf '## Predmet\n'
        if [ -n "${4:-}" ]; then
            printf '%s\n' "$4"
        fi
    } >"$1/CLAUDE.md"
}

napravi_sablon() {
    novi_repo "$1"
    mkdir -p "$1/knowledge/workflow" "$1/knowledge/sablon" "$1/.githooks"
    upisi_claude "$1" "Šablon" "zajednicko v1"
    echo "pravilo v1" >"$1/knowledge/workflow/git.md"
    printf '#!/bin/sh\nexit 0\n' >"$1/.githooks/pre-push"
    chmod +x "$1/.githooks/pre-push"
    printf '%s\n' '# spisak zajedničkih fajlova' 'knowledge/workflow/git.md' '.githooks/pre-push' \
        'knowledge/sablon/zajednicko.txt' >"$1/knowledge/sablon/zajednicko.txt"
    komit "$1" "šablon v1"
}

# napravi_predmet <dir> <sablon>
napravi_predmet() {
    git clone -q "$2" "$1"
    git -C "$1" config user.name "Test"
    git -C "$1" config user.email "test@primer.rs"
    git init -q --bare "$1.origin.git"
    git -C "$1" remote set-url origin "$1.origin.git"
    upisi_claude "$1" "Prevodioci" "zajednicko v1" "Java 8"
    mkdir -p "$1/knowledge/pravila" "$1/tools"
    echo "pravilo predmeta" >"$1/knowledge/pravila/kod.md"
    printf '#!/bin/sh\nexit 0\n' >"$1/tools/test.sh"
    chmod +x "$1/tools/test.sh"
    komit "$1" "predmet"
    git -C "$1" push -q --no-verify -u origin master
}

promeni_sablon() {
    echo "pravilo v2" >"$1/knowledge/workflow/git.md"
    upisi_claude "$1" "Šablon" "zajednicko v2"
    komit "$1" "šablon v2"
}

# par: nov šablon $S i nov predmet $P
par() {
    N=$((N + 1))
    S="$TMP/s$N"
    P="$TMP/p$N"
    napravi_sablon "$S"
    napravi_predmet "$P" "$S"
    : >"$GH_LOG"
}

sha() { git -C "$S" rev-parse --short=7 HEAD; }
grana() { git -C "$P" rev-parse --abbrev-ref HEAD; }
ima_granu() { git -C "$1" show-ref --verify --quiet "refs/heads/$2"; }
bez_grane_uskladi() { [ -z "$(git -C "$P" branch --list '*uskladi-sablon*')" ]; }
cist() { [ -z "$(git -C "$P" status --porcelain)" ]; }
sadrzaj() { [ "$(cat "$1")" = "$2" ]; }

# uskladi <argumenti...>: prava skripta u predmetu $P; izlaz ide u $IZLAZ; vraća njen kod.
uskladi() {
    (cd "$P" && USKLADI_GH="${USKLADI_GH:-$TMP/bin/gh}" "$SKRIPTA" "$@") >"$IZLAZ" 2>&1
}

# Otisak stanja predmeta: HEAD, tekuća grana, sve grane, status i sadržaj svih fajlova.
stanje() {
    (
        cd "$1" || exit
        git rev-parse HEAD
        git rev-parse --abbrev-ref HEAD
        git for-each-ref --format='%(refname) %(objectname)' refs/heads
        git status --porcelain
        git ls-files -z --cached --others --exclude-standard | xargs -0 sha1sum 2>/dev/null
    )
}

# odbija "<ime>" <argumenti za uskladi...>: skripta vrati 1 i ne promeni ništa u predmetu.
odbija() {
    local ime=$1 pre kod
    shift
    pre=$(stanje "$P")
    uskladi "$@"
    kod=$?
    provera "$ime: izlaz 1" test "$kod" -eq 1
    provera "$ime: ništa nije promenjeno" test "$(stanje "$P")" = "$pre"
}

# Delovi CLAUDE.md van bloka, u fajlove, za poređenje bajt po bajt.
van_bloka() {
    sed '/^<!-- sablon:pocetak/,$d' "$P/CLAUDE.md" >"$1.pre"
    sed '1,/^<!-- sablon:kraj -->$/d' "$P/CLAUDE.md" >"$1.posle"
}

# --- prenosi_zajednicko i tekst_van_bloka_isti ---
par
promeni_sablon "$S"
van_bloka "$TMP/ranije"
uskladi --lokalno "$S"
kod=$?
van_bloka "$TMP/sada"
provera "prenosi_zajednicko: izlaz 0" test "$kod" -eq 0
provera "prenosi_zajednicko: grana je docs/uskladi-sablon-SHA" test "$(grana)" = "docs/uskladi-sablon-$(sha)"
provera "prenosi_zajednicko: zajednički fajl je zamenjen" sadrzaj "$P/knowledge/workflow/git.md" "pravilo v2"
provera "prenosi_zajednicko: blok ima novi tekst" grep -qx "zajednicko v2" "$P/CLAUDE.md"
provera_ne "prenosi_zajednicko: blok nema stari tekst" grep -q "zajednicko v1" "$P/CLAUDE.md"
provera "prenosi_zajednicko: naslov predmeta je ostao" grep -qx "# Prevodioci" "$P/CLAUDE.md"
provera "prenosi_zajednicko: deo predmeta je ostao" grep -qx "Java 8" "$P/CLAUDE.md"
provera "prenosi_zajednicko: predmetov fajl nije dirnut" sadrzaj "$P/knowledge/pravila/kod.md" "pravilo predmeta"
provera "prenosi_zajednicko: verzija.txt je pun sha šablona" sadrzaj "$P/knowledge/sablon/verzija.txt" "$(git -C "$S" rev-parse HEAD)"
provera "prenosi_zajednicko: tačno jedan komit više od mastera" test "$(git -C "$P" rev-list --count master..HEAD)" = 1
provera "prenosi_zajednicko: poruka komita" test "$(git -C "$P" log -1 --format=%s)" = "uskladi sa šablonom $(sha)"
provera "prenosi_zajednicko: komit nema telo" test -z "$(git -C "$P" log -1 --format=%b)"
provera "prenosi_zajednicko: radni prostor je čist" cist
provera_ne "lokalno_ne_salje: grana nije na originu" ima_granu "$P.origin.git" "docs/uskladi-sablon-$(sha)"
provera "lokalno_ne_salje: gh nije pozvan" test ! -s "$GH_LOG"
provera "tekst_van_bloka_isti: pre početnog markera" cmp -s "$TMP/ranije.pre" "$TMP/sada.pre"
provera "tekst_van_bloka_isti: posle krajnjeg markera" cmp -s "$TMP/ranije.posle" "$TMP/sada.posle"

# --- bez_novog_reda_na_kraju: CLAUDE.md predmeta se ne završava novim redom ---
par
promeni_sablon "$S"
printf '# Prevodioci\n\n%s\nzajednicko v1\n%s\n\n## Predmet\nJava 8' "$POCETAK" "$KRAJ" >"$P/CLAUDE.md"
komit_i_push "$P" "bez novog reda"
van_bloka "$TMP/ranije"
uskladi --lokalno "$S"
van_bloka "$TMP/sada"
provera "bez_novog_reda_na_kraju: blok je zamenjen" grep -qx "zajednicko v2" "$P/CLAUDE.md"
provera "bez_novog_reda_na_kraju: kraj fajla je isti bajt po bajt" cmp -s "$TMP/ranije.posle" "$TMP/sada.posle"

# --- izvrsni_bit ---
par
promeni_sablon "$S"
printf '#!/bin/sh\n# v2\nexit 0\n' >"$S/.githooks/pre-push"
mkdir -p "$S/tools"
printf '#!/bin/sh\nexit 0\n' >"$S/tools/nova.sh"
chmod +x "$S/tools/nova.sh"
echo "tools/nova.sh" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "hook v2 i nova skripta"
uskladi --lokalno "$S"
provera "izvrsni_bit: grana je feat/uskladi-sablon-SHA" test "$(grana)" = "feat/uskladi-sablon-$(sha)"
provera "izvrsni_bit: hook je zamenjen" grep -qx "# v2" "$P/.githooks/pre-push"
provera "izvrsni_bit: hook je izvršan" test -x "$P/.githooks/pre-push"
provera "izvrsni_bit: nov fajl sa spiska je izvršan" test -x "$P/tools/nova.sh"

par
chmod -x "$P/.githooks/pre-push"
komit_i_push "$P" "hook bez izvršnog bita"
uskladi --lokalno "$S"
provera "izvrsni_bit: hook bez izvršnog bita ga dobija iz šablona" test -x "$P/.githooks/pre-push"
provera "izvrsni_bit: izmena prava je u komitu" test "$(git -C "$P" ls-tree HEAD .githooks/pre-push | cut -d' ' -f1)" = 100755

# --- ime_sa_razmakom: razmak i naša slova u imenu ne menjaju tip grane ---
N=$((N + 1))
S="$TMP/s$N"
P="$TMP/p$N"
napravi_sablon "$S"
echo "staro pravilo" >"$S/knowledge/workflow/dva dela š.md"
echo "knowledge/workflow/dva dela š.md" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "fajl sa razmakom u imenu"
napravi_predmet "$P" "$S"
echo "novo pravilo" >"$S/knowledge/workflow/dva dela š.md"
komit "$S" "izmena fajla sa razmakom u imenu"
uskladi --lokalno "$S"
provera "ime_sa_razmakom: grana je docs/uskladi-sablon-SHA" test "$(grana)" = "docs/uskladi-sablon-$(sha)"
provera "ime_sa_razmakom: fajl je prenet" sadrzaj "$P/knowledge/workflow/dva dela š.md" "novo pravilo"
provera "ime_sa_razmakom: ime je ispisano bez navodnika" grep -qx "  knowledge/workflow/dva dela š.md" "$IZLAZ"

# --- vec_uskladjeno ---
par
git -C "$P" switch -q -c docs/moja-grana
uskladi --lokalno "$S"
kod=$?
provera "vec_uskladjeno: izlaz 0" test "$kod" -eq 0
provera "vec_uskladjeno: poruka" grep -q "već usklađen" "$IZLAZ"
provera "vec_uskladjeno: tekuća grana je početna" test "$(grana)" = "docs/moja-grana"
provera "vec_uskladjeno: nema grane za usklađivanje" bez_grane_uskladi
provera_ne "vec_uskladjeno: verzija.txt nije napravljen" test -e "$P/knowledge/sablon/verzija.txt"
provera "vec_uskladjeno: radni prostor je čist" cist

# --- nov_komit_bez_zajednickih ---
par
echo "o šablonu" >"$S/README.md"
komit "$S" "readme"
uskladi --lokalno "$S"
kod=$?
provera "nov_komit_bez_zajednickih: izlaz 0" test "$kod" -eq 0
provera "nov_komit_bez_zajednickih: poruka" grep -q "već usklađen" "$IZLAZ"
provera "nov_komit_bez_zajednickih: nema grane za usklađivanje" bez_grane_uskladi
provera_ne "nov_komit_bez_zajednickih: verzija.txt nije napravljen" test -e "$P/knowledge/sablon/verzija.txt"

# --- prljav_radni_prostor ---
par
promeni_sablon "$S"
echo "nešto" >"$P/nepracen.txt"
odbija "prljav_radni_prostor" --lokalno "$S"

par
git -C "$P" config status.showUntrackedFiles no
echo "nešto" >"$P/nepracen.txt"
odbija "prljav_radni_prostor (git ne prikazuje nepraćene)" --lokalno "$S"

# --- ignorisano_samo_na_grani: fajl koji ignoriše samo početna grana na masteru je običan
# nepraćen fajl. Skripta ga ne sme ni komitovati, ni poslati, ni obrisati.
grana_sa_ignorisanim() {
    git -C "$P" switch -q -c feat/lab3
    mkdir -p "$P/labs/lab3/build"
    echo 'build/' >"$P/labs/lab3/.gitignore"
    echo 'kod' >"$P/labs/lab3/main.c"
    komit "$P" "lab 3"
    echo 'binarno' >"$P/labs/lab3/build/a.out"
}

par
grana_sa_ignorisanim
uskladi "$S"
kod=$?
provera "ignorisano_samo_na_grani (usklađen): izlaz 0" test "$kod" -eq 0
provera "ignorisano_samo_na_grani (usklađen): poruka" grep -q "već usklađen" "$IZLAZ"
provera "ignorisano_samo_na_grani (usklađen): nema grane za usklađivanje" bez_grane_uskladi
provera "ignorisano_samo_na_grani (usklađen): gh nije pozvan" test ! -s "$GH_LOG"
provera "ignorisano_samo_na_grani (usklađen): tekuća grana je početna" test "$(grana)" = "feat/lab3"
provera "ignorisano_samo_na_grani (usklađen): fajl je ostao" sadrzaj "$P/labs/lab3/build/a.out" "binarno"

par
promeni_sablon "$S"
grana_sa_ignorisanim
uskladi "$S"
provera "ignorisano_samo_na_grani (ima razlike): u komitu su samo zajednički fajlovi" test \
    "$(git -C "$P" show --name-only --format= "docs/uskladi-sablon-$(sha)" | sort | tr '\n' ' ')" = \
    "CLAUDE.md knowledge/sablon/verzija.txt knowledge/workflow/git.md "
provera "ignorisano_samo_na_grani (ima razlike): fajl je ostao" sadrzaj "$P/labs/lab3/build/a.out" "binarno"

par
promeni_sablon "$S"
grana_sa_ignorisanim
printf '#!/bin/sh\nexit 1\n' >"$P/.git/hooks/pre-commit"
chmod +x "$P/.git/hooks/pre-commit"
uskladi --lokalno "$S"
kod=$?
provera "ignorisano_samo_na_grani (komit ne uspe): izlaz 1" test "$kod" -eq 1
provera "ignorisano_samo_na_grani (komit ne uspe): fajl je ostao" sadrzaj "$P/labs/lab3/build/a.out" "binarno"
provera "ignorisano_samo_na_grani (komit ne uspe): tekuća grana je početna" test "$(grana)" = "feat/lab3"

# --- ignorisan_a_pracen_na_masteru: prelazak na master ne sme da pregazi fajl koji početna
# grana ignoriše, a master ga prati.
par
promeni_sablon "$S"
git -C "$P" switch -q -c feat/lab4
echo 'podaci.txt' >"$P/.gitignore"
komit "$P" "ignoriši podatke"
git -C "$P" switch -q master
echo "sa mastera" >"$P/podaci.txt"
komit_i_push "$P" "podaci na masteru"
git -C "$P" switch -q feat/lab4
echo "moji podaci" >"$P/podaci.txt"
odbija "ignorisan_a_pracen_na_masteru" --lokalno "$S"
provera "ignorisan_a_pracen_na_masteru: fajl je ostao" sadrzaj "$P/podaci.txt" "moji podaci"

# --- nepracen_na_putanji: na mestu novog zajedničkog fajla već stoji fajl koji nije u gitu ---
par
git -C "$P" switch -q -c feat/lab5
echo 'novo.md' >"$P/.gitignore"
komit "$P" "ignoriši novo.md"
echo "moj tekst" >"$P/knowledge/workflow/novo.md"
echo "zajednički tekst" >"$S/knowledge/workflow/novo.md"
echo "knowledge/workflow/novo.md" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "nov zajednički fajl"
odbija "nepracen_na_putanji" --lokalno "$S"
provera "nepracen_na_putanji: fajl je ostao" sadrzaj "$P/knowledge/workflow/novo.md" "moj tekst"
provera "nepracen_na_putanji: poruka navodi fajl" grep -q "knowledge/workflow/novo.md" "$IZLAZ"

# --- link_ili_folder: na putanji sa spiska je u predmetu link ili folder ---
par
promeni_sablon "$S"
echo "van repoa" >"$TMP/van.txt"
rm "$P/knowledge/workflow/git.md"
ln -s "$TMP/van.txt" "$P/knowledge/workflow/git.md"
komit_i_push "$P" "link umesto fajla"
odbija "link_ili_folder (link)" --lokalno "$S"
provera "link_ili_folder (link): fajl van repoa nije dirnut" sadrzaj "$TMP/van.txt" "van repoa"

par
promeni_sablon "$S"
rm "$P/knowledge/workflow/git.md"
mkdir "$P/knowledge/workflow/git.md"
echo "x" >"$P/knowledge/workflow/git.md/x.txt"
komit_i_push "$P" "folder umesto fajla"
odbija "link_ili_folder (folder)" --lokalno "$S"

par
promeni_sablon "$S"
mkdir "$TMP/van_folder"
echo "van repoa" >"$TMP/van_folder/git.md"
rm -r "$P/knowledge/workflow"
ln -s "$TMP/van_folder" "$P/knowledge/workflow"
komit_i_push "$P" "link umesto foldera"
odbija "link_ili_folder (roditeljski folder je link)" --lokalno "$S"
provera "link_ili_folder (roditeljski folder je link): fajl van repoa nije dirnut" \
    sadrzaj "$TMP/van_folder/git.md" "van repoa"

# --- predmet_ima_svoj_fajl: nov zajednički fajl dolazi na mesto predmetovog ---
par
mkdir -p "$P/.claude/commands" "$S/.claude/commands"
echo "predmetova komanda" >"$P/.claude/commands/test.md"
komit_i_push "$P" "komanda predmeta"
echo "zajednička komanda" >"$S/.claude/commands/test.md"
echo ".claude/commands/test.md" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "nova zajednička komanda"
uskladi "$S"
provera "predmet_ima_svoj_fajl: skripta to ispiše" grep -q "Predmet je ovde imao svoj fajl.*\.claude/commands/test\.md" "$IZLAZ"
provera "predmet_ima_svoj_fajl: piše i u opisu PR-a" grep -q "\.claude/commands/test\.md.*predmet je ovde imao svoj fajl" "$GH_LOG"
provera_ne "predmet_ima_svoj_fajl: ne piše za ostale fajlove" grep -q "zajednicko\.txt.*svoj fajl" "$GH_LOG"

# --- markeri_pogresni ---
par
promeni_sablon "$S"
printf '# Prevodioci\n\n%s\nzajednicko v1\n\n## Predmet\n' "$POCETAK" >"$P/CLAUDE.md"
komit_i_push "$P" "bez krajnjeg markera"
odbija "markeri_pogresni (bez krajnjeg)" --lokalno "$S"

par
promeni_sablon "$S"
printf '# Prevodioci\n\n%s\n%s\nzajednicko v1\n%s\n\n## Predmet\n' "$POCETAK" "$POCETAK" "$KRAJ" >"$P/CLAUDE.md"
komit_i_push "$P" "dva početna markera"
odbija "markeri_pogresni (dva početna)" --lokalno "$S"

par
promeni_sablon "$S"
printf '# Prevodioci\n\n%s\nzajednicko v1\n%s\n\n## Predmet\n' "$KRAJ" "$POCETAK" >"$P/CLAUDE.md"
komit_i_push "$P" "krajnji pre početnog"
odbija "markeri_pogresni (krajnji pre početnog)" --lokalno "$S"

# Markeri su ispravni na početnoj grani, a na masteru nisu. Radi se na masteru, pa važi on.
par
promeni_sablon "$S"
printf '# Prevodioci\n\n%s\nzajednicko v1\n\n## Predmet\nJava 8\n' "$POCETAK" >"$P/CLAUDE.md"
komit_i_push "$P" "master bez krajnjeg markera"
git -C "$P" switch -q -c docs/popravi-markere
upisi_claude "$P" "Prevodioci" "zajednicko v1" "Java 8"
komit "$P" "vrati marker"
odbija "markeri_pogresni (na masteru nema krajnjeg)" --lokalno "$S"

par
promeni_sablon "$S"
printf '# Prevodioci\n\n## Predmet\nJava 8\n' >"$P/CLAUDE.md"
komit_i_push "$P" "master bez markera"
git -C "$P" switch -q -c docs/dodaj-markere
upisi_claude "$P" "Prevodioci" "zajednicko v1" "Java 8"
komit "$P" "dodaj markere"
odbija "markeri_pogresni (na masteru ih nema)" --lokalno "$S"

par
promeni_sablon "$S"
printf '# Šablon\n\n%s\n%s\nzajednicko v2\n%s\n' "$POCETAK" "$POCETAK" "$KRAJ" >"$S/CLAUDE.md"
komit "$S" "šablon sa dva početna markera"
odbija "markeri_pogresni (u šablonu)" --lokalno "$S"

# --- sablon_na_drugoj_grani: čita se master šablona, ne grana koja je tamo otvorena ---
par
promeni_sablon "$S"
git -C "$S" switch -q -c docs/nespojeno
echo "pravilo koje nije spojeno" >"$S/knowledge/workflow/git.md"
komit "$S" "nespojena izmena"
uskladi --lokalno "$S"
provera "sablon_na_drugoj_grani: preneto je stanje sa mastera" sadrzaj "$P/knowledge/workflow/git.md" "pravilo v2"

# --- svez_master: lokalni master kasni za originom ---
par
promeni_sablon "$S"
git clone -q "$P.origin.git" "$P.drugi"
git -C "$P.drugi" config user.name "Test"
git -C "$P.drugi" config user.email "test@primer.rs"
echo "sa strane" >"$P.drugi/strana.txt"
komit "$P.drugi" "komit na originu"
git -C "$P.drugi" push -q origin master
uskladi --lokalno "$S"
provera "svez_master: nova grana ima komit sa origina" git -C "$P" merge-base --is-ancestor \
    "$(git -C "$P.origin.git" rev-parse master)" HEAD
provera "svez_master: grana je napravljena" test "$(grana)" = "docs/uskladi-sablon-$(sha)"

# --- nekomitovano_u_sablonu ---
par
promeni_sablon "$S"
echo "pravilo v3" >"$S/knowledge/workflow/git.md"
uskladi --lokalno "$S"
provera "nekomitovano_u_sablonu: prenosi se samo komitovano stanje" sadrzaj "$P/knowledge/workflow/git.md" "pravilo v2"

# --- testovi_padaju ---
par
promeni_sablon "$S"
printf '#!/bin/sh\necho "test pada"\nexit 1\n' >"$P/tools/test.sh"
komit_i_push "$P" "test koji pada"
uskladi "$S"
kod=$?
provera "testovi_padaju: izlaz 1" test "$kod" -eq 1
provera "testovi_padaju: grana sa komitom ostaje lokalno" ima_granu "$P" "docs/uskladi-sablon-$(sha)"
provera "testovi_padaju: izlaz testova je prikazan" grep -q "test pada" "$IZLAZ"
provera_ne "testovi_padaju: grana nije na originu" ima_granu "$P.origin.git" "docs/uskladi-sablon-$(sha)"
provera "testovi_padaju: gh nije pozvan" test ! -s "$GH_LOG"

# --- push_i_pr ---
par
promeni_sablon "$S"
uskladi "$S"
kod=$?
provera "push_i_pr: izlaz 0" test "$kod" -eq 0
provera "push_i_pr: grana je na originu" ima_granu "$P.origin.git" "docs/uskladi-sablon-$(sha)"
provera "push_i_pr: gh pr create" grep -q "pr create" "$GH_LOG"
provera "push_i_pr: PR ide ka masteru" grep -q -- "--base master" "$GH_LOG"
provera "push_i_pr: naslov sa tipom" grep -q "docs(sablon): uskladi sa šablonom $(sha)" "$GH_LOG"
provera "push_i_pr: opis ima Promene" grep -q "## Promene" "$GH_LOG"
provera "push_i_pr: opis ima Testovi" grep -q "## Testovi" "$GH_LOG"
provera "push_i_pr: opis ima Pravila" grep -q "## Pravila" "$GH_LOG"
provera "push_i_pr: opis navodi izmenjeni fajl" grep -q "knowledge/workflow/git.md" "$GH_LOG"

# --- bez_gh ---
par
promeni_sablon "$S"
USKLADI_GH=nema-takve-komande uskladi "$S"
kod=$?
provera "bez_gh: izlaz 0" test "$kod" -eq 0
provera "bez_gh: grana je na originu" ima_granu "$P.origin.git" "docs/uskladi-sablon-$(sha)"
provera "bez_gh: ispisana je komanda za PR" grep -q "gh pr create" "$IZLAZ"

# --- bez_origina ---
par
promeni_sablon "$S"
git -C "$P" remote remove origin
uskladi "$S"
kod=$?
provera "bez_origina: izlaz 0" test "$kod" -eq 0
provera "bez_origina: poruka" grep -q "nema origin" "$IZLAZ"
provera "bez_origina: komit je na novoj grani" test "$(git -C "$P" rev-list --count master..docs/uskladi-sablon-"$(sha)")" = 1

# --- master_ima_svoje_komitove ---
par
promeni_sablon "$S"
echo "lokalno" >"$P/lokalno.txt"
komit "$P" "komit samo na lokalnom masteru"
git clone -q "$P.origin.git" "$P.drugi"
git -C "$P.drugi" config user.name "Test"
git -C "$P.drugi" config user.email "test@primer.rs"
echo "sa strane" >"$P.drugi/strana.txt"
komit "$P.drugi" "komit na originu"
git -C "$P.drugi" push -q origin master
git -C "$P" switch -q -c docs/moja-grana
uskladi --lokalno "$S"
kod=$?
provera "master_ima_svoje_komitove: izlaz 1" test "$kod" -eq 1
provera "master_ima_svoje_komitove: tekuća grana je početna" test "$(grana)" = "docs/moja-grana"
provera "master_ima_svoje_komitove: nema grane za usklađivanje" bez_grane_uskladi
provera "master_ima_svoje_komitove: zajednički fajl nije promenjen" sadrzaj "$P/knowledge/workflow/git.md" "pravilo v1"

# --- izbacen_sa_spiska ---
par
git -C "$S" rm -q knowledge/workflow/git.md
printf '%s\n' '# spisak zajedničkih fajlova' '.githooks/pre-push' 'knowledge/sablon/zajednicko.txt' \
    >"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "git.md više nije zajednički"
uskladi --lokalno "$S"
kod=$?
provera "izbacen_sa_spiska: izlaz 0" test "$kod" -eq 0
provera "izbacen_sa_spiska: fajl ostaje u predmetu" sadrzaj "$P/knowledge/workflow/git.md" "pravilo v1"
provera "izbacen_sa_spiska: skripta ga navodi" grep -q "Više nije zajednički.*knowledge/workflow/git.md" "$IZLAZ"

# --- fali_u_sablonu ---
par
echo "knowledge/workflow/nema.md" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "spisak sa fajlom kog nema"
odbija "fali_u_sablonu" --lokalno "$S"

# --- los_spisak ---
provera "los_spisak: ispravan spisak prolazi proveru" "$SKRIPTA" --proveri-spisak "$TMP/s1/knowledge/sablon/zajednicko.txt"
for losa in "CLAUDE.md" "../x" "/etc/x" "labs/lab1/a.txt" \
    "./CLAUDE.md" "tools//test.sh" "knowledge/./README.md" "knowledge/../CLAUDE.md" \
    "./labs/lab1/a.txt" "./.git/config" ".git/config" "tools/" \
    " CLAUDE.md" "CLAUDE.md " "$(printf 'CLAUDE.md\r')" "-x"; do
    par
    mkdir -p "$S/labs/lab1" "$S/tools"
    echo "rešenje" >"$S/labs/lab1/a.txt"
    echo "iz šablona" >"$S/tools/test.sh"
    echo "iz šablona" >"$S/knowledge/README.md"
    printf '%s\n' "$losa" >>"$S/knowledge/sablon/zajednicko.txt"
    komit "$S" "loš spisak"
    odbija "los_spisak ($losa)" --lokalno "$S"
    provera "los_spisak ($losa): poruka navodi putanju" grep -q -F -- "$losa" "$IZLAZ"
    provera_ne "los_spisak ($losa): --proveri-spisak vraća 1" "$SKRIPTA" --proveri-spisak "$S/knowledge/sablon/zajednicko.txt"
done

# --- grana_vec_postoji ---
par
promeni_sablon "$S"
git -C "$P" branch "docs/uskladi-sablon-$(sha)"
odbija "grana_vec_postoji" --lokalno "$S"
provera "grana_vec_postoji: poruka navodi granu" grep -q "docs/uskladi-sablon-$(sha) već postoji" "$IZLAZ"

# --- grana_ne_moze: grana se zove "docs", pa git ne može da napravi "docs/..." ---
par
promeni_sablon "$S"
mkdir -p "$S/knowledge/novi/deo"
echo "nov" >"$S/knowledge/novi/deo/x.md"
echo "knowledge/novi/deo/x.md" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "nov fajl u novom folderu"
git -C "$P" branch docs
git -C "$P" branch feat
odbija "grana_ne_moze" --lokalno "$S"
provera_ne "grana_ne_moze: nov folder je uklonjen" test -e "$P/knowledge/novi"

# --- kopiranje_ne_uspe: folder predmeta u koji ide nov fajl nije upisiv ---
par
promeni_sablon "$S"
mkdir -p "$S/tools"
echo "nov" >"$S/tools/nov.txt"
echo "tools/nov.txt" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "nov fajl u tools"
chmod a-w "$P/tools"
odbija "kopiranje_ne_uspe" --lokalno "$S"
chmod u+w "$P/tools"

# --- komit_ne_uspe ---
par
promeni_sablon "$S"
printf '#!/bin/sh\nexit 1\n' >"$P/.git/hooks/pre-commit"
chmod +x "$P/.git/hooks/pre-commit"
git -C "$P" switch -q -c docs/moja-grana
uskladi --lokalno "$S"
kod=$?
provera "komit_ne_uspe: izlaz 1" test "$kod" -eq 1
provera "komit_ne_uspe: tekuća grana je početna" test "$(grana)" = "docs/moja-grana"
provera "komit_ne_uspe: radni prostor je čist" cist
provera "komit_ne_uspe: nema grane za usklađivanje" bez_grane_uskladi
provera "komit_ne_uspe: zajednički fajl je vraćen" sadrzaj "$P/knowledge/workflow/git.md" "pravilo v1"

# --- menja_samu_sebe ---
par
cp -p "$SKRIPTA" "$P/tools/uskladi-sa-sablonom.sh" 2>/dev/null
komit_i_push "$P" "skripta u predmetu"
mkdir -p "$S/tools"
{
    sed -n '1p' "$SKRIPTA" 2>/dev/null
    for i in $(seq 1 2000); do
        echo "# red $i koji pomera ostatak fajla"
    done
    sed '1d' "$SKRIPTA" 2>/dev/null
} >"$S/tools/uskladi-sa-sablonom.sh"
chmod +x "$S/tools/uskladi-sa-sablonom.sh"
echo "tools/uskladi-sa-sablonom.sh" >>"$S/knowledge/sablon/zajednicko.txt"
komit "$S" "duža skripta"
(cd "$P" && USKLADI_GH="$TMP/bin/gh" tools/uskladi-sa-sablonom.sh --lokalno "$S") >"$IZLAZ" 2>&1
kod=$?
provera "menja_samu_sebe: izlaz 0" test "$kod" -eq 0
provera "menja_samu_sebe: skripta u predmetu je ista kao u šablonu" cmp -s "$P/tools/uskladi-sa-sablonom.sh" "$S/tools/uskladi-sa-sablonom.sh"
provera "menja_samu_sebe: grana je feat/uskladi-sablon-SHA" test "$(grana)" = "feat/uskladi-sablon-$(sha)"
provera "menja_samu_sebe: radni prostor je čist" cist

# --- bez_argumenta: šablon je folder template-faks pored predmeta ---
mkdir -p "$TMP/susedi"
S="$TMP/susedi/template-faks"
P="$TMP/susedi/predmet"
napravi_sablon "$S"
napravi_predmet "$P" "$S"
promeni_sablon "$S"
uskladi --lokalno
kod=$?
provera "bez_argumenta: izlaz 0" test "$kod" -eq 0
provera "bez_argumenta: uzet je ../template-faks" sadrzaj "$P/knowledge/workflow/git.md" "pravilo v2"

# --- pravi_repo_uskladjen: pravi repo je usklađen sam sa sobom ---
S="$TMP/pravi_s"
P="$TMP/pravi_p"
git clone -q "$KOREN" "$S"
git -C "$S" checkout -q -B master
git clone -q "$S" "$P"
uskladi "$S"
kod=$?
provera "pravi_repo_uskladjen: izlaz 0" test "$kod" -eq 0
provera "pravi_repo_uskladjen: poruka" grep -q "već usklađen" "$IZLAZ"

zavrsi
