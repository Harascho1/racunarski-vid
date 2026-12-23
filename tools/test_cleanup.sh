#!/usr/bin/env bash
# Test za tools/cleanup-merged-branches.sh: lista i briše mergovane grane koje su moje,
# i lokalno i na originu, i povlači podrazumevanu granu samo fast-forward-om.
# Proverava se rad preko gita; lažni gh vraća grešku, pa test nikad ne zove GitHub.

. "$(dirname "$0")/testlib.sh"

SKRIPTA="$KOREN/tools/cleanup-merged-branches.sh"
R="$TMP/r"
R2="$TMP/r2"
ORIGIN="$TMP/origin.git"
IZLAZ="$TMP/izlaz.txt"

mkdir -p "$TMP/bin"
printf '#!/bin/sh\nexit 1\n' >"$TMP/bin/gh"
chmod +x "$TMP/bin/gh"
PATH="$TMP/bin:$PATH"

# komit <repo> <fajl> [email]: napravi fajl i komituj ga; email menja autora komita.
komit() {
    echo "sadržaj" >"$1/$2"
    git -C "$1" add -A
    if [ -n "${3:-}" ]; then
        git -C "$1" -c user.email="$3" commit -q -m "dodaj $2"
    else
        git -C "$1" commit -q -m "dodaj $2"
    fi
}

# pokreni <argumenti...>: skripta u test repou; izlaz ide u $IZLAZ.
pokreni() {
    (cd "$R" && "$SKRIPTA" "$@") >"$IZLAZ" 2>&1
}

# postoji <repo> <grana>
postoji() {
    git -C "$1" show-ref --verify --quiet "refs/heads/$2"
}

# prvo_polje <vrednost>: neki red izlaza počinje tim poljem.
prvo_polje() {
    cut -f1 "$IZLAZ" | grep -qx "$1"
}

isti_master() {
    [ "$(git -C "$R" rev-parse master)" = "$(git -C "$ORIGIN" rev-parse master)" ]
}

git init -q --bare "$ORIGIN"
novi_repo "$R"
git -C "$R" remote add origin "$ORIGIN"
git -C "$R" push -q -u origin master

# docs/a: moja i mergovana
git -C "$R" switch -q -c docs/a
komit "$R" a.txt
git -C "$R" push -q -u origin docs/a
git -C "$R" switch -q master
git -C "$R" merge -q --ff-only docs/a

# docs/c: mergovana, ali vrh nije moj
git -C "$R" switch -q -c docs/c
komit "$R" c.txt drugi@primer.rs
git -C "$R" push -q -u origin docs/c
git -C "$R" switch -q master
git -C "$R" merge -q --ff-only docs/c
git -C "$R" push -q origin master

# docs/b: moja, nije mergovana
git -C "$R" switch -q -c docs/b
komit "$R" b.txt
git -C "$R" push -q -u origin docs/b
git -C "$R" switch -q master

pokreni list --fetch
provera "lista_mergovanu_moju: lokalna grana" grep -qx "$(printf 'local\tdocs/a')" "$IZLAZ"
provera "lista_mergovanu_moju: grana na originu" grep -qx "$(printf 'remote\tdocs/a')" "$IZLAZ"
provera_ne "ne_lista_nemergovanu: docs/b nije na listi" grep -q "docs/b" "$IZLAZ"
provera_ne "ne_lista_tudju: docs/c nije na listi" grep -q "docs/c" "$IZLAZ"

pokreni note
provera "note_navodi_grane: poruka pominje docs/a" grep -q "docs/a" "$IZLAZ"

pokreni delete
provera_ne "brise_lokalno_i_na_originu: docs/a nema lokalno" postoji "$R" docs/a
provera_ne "brise_lokalno_i_na_originu: docs/a nema na originu" postoji "$ORIGIN" docs/a
provera "brise_lokalno_i_na_originu: docs/b ostaje lokalno" postoji "$R" docs/b
provera "brise_lokalno_i_na_originu: docs/b ostaje na originu" postoji "$ORIGIN" docs/b
provera "brise_lokalno_i_na_originu: docs/c ostaje lokalno" postoji "$R" docs/c
provera "brise_lokalno_i_na_originu: docs/c ostaje na originu" postoji "$ORIGIN" docs/c
provera "brise_lokalno_i_na_originu: master ostaje lokalno" postoji "$R" master
provera "brise_lokalno_i_na_originu: master ostaje na originu" postoji "$ORIGIN" master

pokreni note
provera "note_prazan_bez_grana: bez mojih mergovanih grana nema poruke" test ! -s "$IZLAZ"

# origin/master dobija komit više preko drugog klona
git clone -q "$ORIGIN" "$R2"
git -C "$R2" config user.name "Test"
git -C "$R2" config user.email "test@primer.rs"
komit "$R2" d.txt
git -C "$R2" push -q origin master

pokreni pull
provera "pull_premotava: prvo polje je pulled" prvo_polje pulled
provera "pull_premotava: lokalni master je isti kao na originu" isti_master

# lokalni master i origin/master se razilaze
komit "$R" lokalno.txt
pre=$(git -C "$R" rev-parse master)
komit "$R2" e.txt
git -C "$R2" push -q origin master

pokreni pull
provera "pull_preskace: prvo polje je skipped" prvo_polje skipped
provera "pull_preskace: lokalni master nije promenjen" test "$(git -C "$R" rev-parse master)" = "$pre"

zavrsi
