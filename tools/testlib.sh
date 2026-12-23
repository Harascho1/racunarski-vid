#!/usr/bin/env bash
# Zajedničke funkcije za tools/test_*.sh. Test ga učitava sa:
#   . "$(dirname "$0")/testlib.sh"
# Testovi rade u privremenom folderu $TMP i ne menjaju pravi repo.

# Git hook i `git rebase -x` prosleđuju GIT_DIR i slične promenljive. Dok su postavljene, i
# `git -C "$TMP/..."` radi nad pravim repoom, pa se brišu pre svega ostalog.
# shellcheck disable=SC2046
unset $(git rev-parse --local-env-vars)

# Koren repoa u kom je test fajl.
KOREN=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)

# Privremeni folder; briše se na izlazu.
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Podešavanja gita sa ovog računara ne smeju da utiču na test. HOME se menja zbog globalnog
# spiska ignorisanih fajlova (~/.config/git/ignore), koji git čita i bez globalnog config-a.
export GIT_CONFIG_GLOBAL=/dev/null
export GIT_CONFIG_SYSTEM=/dev/null
export HOME="$TMP" XDG_CONFIG_HOME="$TMP/.config"

# Test ne ide na mrežu.
export GIT_SSH_COMMAND=false
export GIT_TERMINAL_PROMPT=0

_proslo=0
_palo=0

# provera "<opis>" <komanda...>: prolazi ako komanda vrati 0.
# Kad padne, ispod opisa ispiše šta je komanda napisala.
provera() {
    local opis=$1
    shift
    if "$@" >"$TMP/.izlaz" 2>&1; then
        _proslo=$((_proslo + 1))
        printf 'ok   %s\n' "$opis"
    else
        _palo=$((_palo + 1))
        printf 'PAO  %s\n' "$opis"
        sed 's/^/       /' "$TMP/.izlaz"
    fi
}

# provera_ne "<opis>" <komanda...>: prolazi ako komanda vrati nešto osim 0.
provera_ne() {
    local opis=$1
    shift
    if "$@" >"$TMP/.izlaz" 2>&1; then
        _palo=$((_palo + 1))
        printf 'PAO  %s\n' "$opis"
        sed 's/^/       /' "$TMP/.izlaz"
    else
        _proslo=$((_proslo + 1))
        printf 'ok   %s\n' "$opis"
    fi
}

# novi_repo <dir>: git repo na grani master, sa test identitetom i jednim praznim komitom.
novi_repo() {
    git init -q -b master "$1" &&
        git -C "$1" config user.name "Test" &&
        git -C "$1" config user.email "test@primer.rs" &&
        git -C "$1" commit -q --allow-empty -m "prvi komit"
}

# zavrsi: ispiše zbir i izađe sa 1 ako je neka provera pala.
zavrsi() {
    printf '%s: prošlo %d, palo %d\n' "$(basename "$0")" "$_proslo" "$_palo"
    [ "$_palo" -eq 0 ] || exit 1
    exit 0
}
