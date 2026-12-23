#!/usr/bin/env bash
# Test za same testove: tools/testlib.sh ne sme da dira pravi repo ni da čita podešavanja sa
# ovog računara, a tools/test_sablon.sh mora da poštuje izuzetke koje je predmet upisao.
# Pravila: knowledge/workflow/testovi.md i knowledge/workflow/beleske.md

. "$(dirname "$0")/testlib.sh"

# --- ne_dira_pravi_repo: git hook i `git rebase -x` prosleđuju GIT_DIR, pa bi bez zaštite svaka
# git komanda u testu radila nad pravim repoom. Ovde je „pravi” repo takođe privremen.
novi_repo "$TMP/pravi"
cat >"$TMP/unutra.sh" <<KRAJ
. "$KOREN/tools/testlib.sh"
novi_repo "\$TMP/proba"
echo x >"\$TMP/proba/a.txt"
git -C "\$TMP/proba" status --porcelain
git -C "\$TMP/proba" config user.email "drugi@primer.rs"
KRAJ
otisak() {
    git -C "$TMP/pravi" rev-parse HEAD
    git -C "$TMP/pravi" config --local --list
}
pre=$(otisak)
(
    cd "$TMP/pravi" || exit
    GIT_DIR="$TMP/pravi/.git" GIT_WORK_TREE="$TMP/pravi" GIT_INDEX_FILE="$TMP/pravi/.git/index" \
        bash "$TMP/unutra.sh"
) >"$TMP/unutra.txt" 2>&1
provera "ne_dira_pravi_repo: komiti i podešavanja su isti" test "$(otisak)" = "$pre"

# --- ne_cita_podesavanja: globalni spisak ignorisanih fajlova ne utiče na test ---
mkdir -p "$TMP/kuca/.config/git"
echo '*.txt' >"$TMP/kuca/.config/git/ignore"
env -u XDG_CONFIG_HOME HOME="$TMP/kuca" bash "$TMP/unutra.sh" >"$TMP/unutra.txt" 2>&1
provera "ne_cita_podesavanja: fajl iz globalnog ignore-a se vidi" grep -qx '?? a.txt' "$TMP/unutra.txt"

# --- izuzeci: predmet upisuje izuzetak u svoj fajl, a ne menja zajedničku proveru ---
R="$TMP/predmet"
novi_repo "$R"
mkdir -p "$R/tools" "$R/knowledge/sablon" "$R/knowledge/Alat" "$R/examples/projekat"
cp -p "$KOREN/tools/testlib.sh" "$KOREN/tools/test_sablon.sh" "$R/tools/"
echo "opis primera" >"$R/examples/projekat/README.md"
echo "beleška" >"$R/knowledge/Alat/Lose-Ime.md"
echo 'Funkcija $f[i](x)$ iz zadatka.' >"$R/knowledge/formula.md"

raspored() { bash "$R/tools/test_sablon.sh" >"$TMP/raspored.txt" 2>&1; }
raspored
for ime in md_mesto imena_beleski linkovi; do
    provera "izuzeci: bez izuzetka $ime pada" grep -q "^PAO  $ime" "$TMP/raspored.txt"
done

printf '%s\n' '# razlog: podeljeno na vežbama' 'examples/projekat/' '' 'knowledge/Alat/' \
    'knowledge/formula.md' >"$R/knowledge/sablon/izuzeci.txt"
raspored
for ime in md_mesto imena_beleski linkovi; do
    provera "izuzeci: sa izuzetkom $ime prolazi" grep -q "^ok   $ime" "$TMP/raspored.txt"
done

echo "opis" >"$R/examples/README.md"
echo "beleška" >"$R/knowledge/Drugo-Ime.md"
raspored
provera "izuzeci: drugi fajl van mesta i dalje pada" grep -q "van dozvoljenih mesta: examples/README.md" "$TMP/raspored.txt"
provera "izuzeci: drugo loše ime i dalje pada" grep -q "ime beleške: knowledge/Drugo-Ime.md" "$TMP/raspored.txt"

zavrsi
