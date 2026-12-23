#!/usr/bin/env bash
# Test za .githooks/pre-push: odbija push na master i push komita koji dodaje ili menja .zip.
# Pravila: knowledge/workflow/git.md

. "$(dirname "$0")/testlib.sh"

R="$TMP/r"
IZLAZ="$TMP/push.txt"

git init -q --bare "$TMP/origin.git"
# Bez ovoga bi brisanje mastera odbio sam origin, pa test ne bi proveravao hook.
git -C "$TMP/origin.git" config receive.denyDeleteCurrent ignore
novi_repo "$R"
git -C "$R" remote add origin "$TMP/origin.git"
git -C "$R" push -q --no-verify -u origin master
git -C "$R" config core.hooksPath "$KOREN/.githooks"

# komit <fajl>: napravi fajl i komituj ga na tekućoj grani.
komit() {
    echo "sadržaj" >"$R/$1"
    git -C "$R" add -A
    git -C "$R" commit -q -m "dodaj $1"
}

# push <argumenti...>: git push u test repou; izlaz ide u $IZLAZ.
push() {
    git -C "$R" push "$@" >"$IZLAZ" 2>&1
}

komit a.txt
provera_ne "master_odbijen: push na master je odbijen" push origin master
provera "master_odbijen: poruka kaže zašto" grep -q "direktan push na master nije dozvoljen" "$IZLAZ"
git -C "$R" reset -q --hard origin/master

git -C "$R" switch -q -c docs/x
komit b.txt
provera "grana_prolazi: push grane sa običnim komitom prolazi" push -u origin docs/x

git -C "$R" switch -q -c docs/zip master
komit a.zip
provera_ne "zip_odbijen: push komita sa .zip je odbijen" push -u origin docs/zip
provera "zip_odbijen: poruka navodi fajl" grep -q "a.zip" "$IZLAZ"

git -C "$R" switch -q -c docs/zip2 master
komit B.ZIP
provera_ne "zip_velika_slova: push komita sa .ZIP je odbijen" push -u origin docs/zip2

git -C "$R" switch -q docs/zip
git -C "$R" push -q --no-verify -u origin docs/zip
git -C "$R" rm -q a.zip
git -C "$R" commit -q -m "obriši a.zip"
provera "brisanje_zipa_prolazi: komit koji briše zip prolazi" push origin docs/zip

provera "brisanje_grane_prolazi: brisanje grane na originu prolazi" push origin --delete docs/x

provera_ne "brisanje_mastera_odbijeno: brisanje mastera je odbijeno" push origin --delete master
provera "brisanje_mastera_odbijeno: odbio ga je hook" grep -q "direktan push na master nije dozvoljen" "$IZLAZ"

zavrsi
