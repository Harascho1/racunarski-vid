#!/usr/bin/env bash
# Proverava raspored repoa: spisak zajedničkih fajlova, markere u CLAUDE.md, mesto i imena
# .md fajlova, linkove i da u zajedničkim fajlovima nema sadržaja jednog predmeta.
# Pravila: knowledge/workflow/beleske.md i knowledge/sablon/README.md

. "$(dirname "$0")/testlib.sh"

SPISAK="$KOREN/knowledge/sablon/zajednicko.txt"

# Izuzeci koje je predmet upisao: jedna putanja po redu, a folder se završava sa /.
IZUZECI="$KOREN/knowledge/sablon/izuzeci.txt"

# Reči koje pripadaju jednom predmetu i ne smeju da budu u zajedničkim fajlovima.
ZABRANJENO='vestacka|veštačk|Veštačk|VEŠTAČK|a_star|a-star|pretraga/|dunder|lab6_pojmovi|pitanja_|skriptica_|borba za teritoriju'

# Putanje sa spiska, bez komentara i praznih redova.
spisak() {
    grep -v -E '^[[:space:]]*(#|$)' "$SPISAK"
}

# izuzet <putanja>: putanja je na spisku izuzetaka, sama ili kroz svoj folder. Folder se
# prosleđuje sa / na kraju.
izuzet() {
    local i
    [ -f "$IZUZECI" ] || return 1
    while IFS= read -r i; do
        case "$i" in
            */) [[ $1 == "$i"* ]] && return 0 ;;
            *) [ "$1" = "$i" ] && return 0 ;;
        esac
    done < <(grep -v -E '^[[:space:]]*(#|$)' "$IZUZECI")
    return 1
}

spisak_postoji() {
    local lose=0 p
    [ -f "$SPISAK" ] || { echo "nema knowledge/sablon/zajednicko.txt"; return 1; }
    while IFS= read -r p; do
        [ -f "$KOREN/$p" ] || { echo "nema fajla sa spiska: $p"; lose=1; }
    done < <(spisak)
    return $lose
}

markeri() {
    local f="$KOREN/CLAUDE.md" pocetak kraj
    [ -f "$f" ] || { echo "nema CLAUDE.md"; return 1; }
    pocetak=$(grep -n '^<!-- sablon:pocetak' "$f" | cut -d: -f1)
    kraj=$(grep -n '^<!-- sablon:kraj -->$' "$f" | cut -d: -f1)
    [ "$(printf '%s' "$pocetak" | grep -c .)" -eq 1 ] || { echo "početni marker: treba tačno jedan"; return 1; }
    [ "$(printf '%s' "$kraj" | grep -c .)" -eq 1 ] || { echo "krajnji marker: treba tačno jedan"; return 1; }
    [ "$pocetak" -lt "$kraj" ] || { echo "krajnji marker je pre početnog"; return 1; }
}

md_mesto() {
    local lose=0 f
    while IFS= read -r f; do
        case "$f" in
            knowledge/* | docs/refs/* | .claude/* | .opencode/* | CLAUDE.md | README.md) ;;
            *)
                izuzet "$f" && continue
                echo ".md van dozvoljenih mesta: $f"
                lose=1
                ;;
        esac
    done < <(git -C "$KOREN" ls-files --cached --others --exclude-standard -- '*.md')
    return $lose
}

imena_beleski() {
    local lose=0 p ime
    [ -d "$KOREN/knowledge" ] || { echo "nema foldera knowledge/"; return 1; }
    while IFS= read -r p; do
        ime=$(basename "$p")
        if [ -d "$KOREN/$p" ]; then
            izuzet "$p/" && continue
            [[ $ime =~ ^[a-z0-9_]+$ ]] || { echo "ime foldera: $p"; lose=1; }
        elif [ "$ime" != README.md ] && ! izuzet "$p"; then
            [[ $ime =~ ^[a-z0-9_]+\.md$ ]] || { echo "ime beleške: $p"; lose=1; }
        fi
    done < <(cd "$KOREN" && find knowledge -mindepth 1 \( -type d -o -name '*.md' \))
    return $lose
}

# Ispisuje ciljeve linkova ](cilj) iz jednog .md fajla. Preskače ograđene blokove koda i
# tekst između obrnutih apostrofa, jer je link tamo samo primer.
izvuci_linkove() {
    awk '
        /^[[:space:]]*```/ { u_kodu = !u_kodu; next }
        u_kodu { next }
        {
            red = $0
            gsub(/`[^`]*`/, "", red)
            while (match(red, /\]\(([^()]|\([^()]*\))*\)/)) {
                print substr(red, RSTART + 2, RLENGTH - 3)
                red = substr(red, RSTART + RLENGTH)
            }
        }
    ' "$1"
}

linkovi() {
    local lose=0 f cilj dir razmak='%20'
    while IFS= read -r f; do
        izuzet "$f" && continue
        dir=$(dirname "$KOREN/$f")
        while IFS= read -r cilj; do
            cilj=${cilj%%#*}
            cilj=${cilj//$razmak/ }
            [ -n "$cilj" ] || continue
            case "$cilj" in
                http://* | https://* | mailto:*) continue ;;
            esac
            [ -e "$dir/$cilj" ] || { echo "pokvaren link u $f: $cilj"; lose=1; }
        done < <(izvuci_linkove "$KOREN/$f")
    done < <(
        cd "$KOREN" || exit
        [ -d knowledge ] && find knowledge -name '*.md'
        for f in CLAUDE.md README.md; do
            [ -f "$f" ] && echo "$f"
        done
    )
    return $lose
}

bez_tudjeg_sadrzaja() {
    local lose=0 p u_bloku
    [ -f "$SPISAK" ] || { echo "nema knowledge/sablon/zajednicko.txt"; return 1; }
    while IFS= read -r p; do
        [ "$p" = tools/test_sablon.sh ] && continue
        [ -f "$KOREN/$p" ] || continue
        if grep -q -i -E "$ZABRANJENO" "$KOREN/$p"; then
            grep -n -i -E "$ZABRANJENO" "$KOREN/$p" | sed "s|^|$p:|"
            lose=1
        fi
    done < <(spisak)
    if [ -f "$KOREN/CLAUDE.md" ]; then
        u_bloku=$(sed -n '/^<!-- sablon:pocetak/,/^<!-- sablon:kraj -->$/p' "$KOREN/CLAUDE.md" |
            grep -i -E "$ZABRANJENO")
        if [ -n "$u_bloku" ]; then
            printf '%s\n' "$u_bloku" | sed 's|^|CLAUDE.md, zajednički blok: |'
            lose=1
        fi
    fi
    return $lose
}

nema_agents_md() {
    [ ! -e "$KOREN/AGENTS.md" ] || { echo "AGENTS.md ne sme da postoji u korenu"; return 1; }
}

# Agent koji odgovara iz beleški mora da radi na malom modelu, i u Claude Code-u i u OpenCode-u.
modeli_agenta() {
    local lose=0
    grep -qx 'model: haiku' "$KOREN/.claude/agents/odgovor-iz-repoa.md" 2>/dev/null || {
        echo ".claude/agents/odgovor-iz-repoa.md nema red: model: haiku"
        lose=1
    }
    grep -qx 'model: opencode/deepseek-v4.1-flash-free' "$KOREN/.opencode/agents/odgovor-iz-repoa.md" 2>/dev/null || {
        echo ".opencode/agents/odgovor-iz-repoa.md nema red: model: opencode/deepseek-v4.1-flash-free"
        lose=1
    }
    return $lose
}

# Na spisku nema putanje koja pripada predmetu ili izlazi iz repoa.
spisak_ispravan() {
    "$KOREN/tools/uskladi-sa-sablonom.sh" --proveri-spisak "$SPISAK"
}

provera "spisak_postoji: svaki fajl sa spiska postoji" spisak_postoji
provera "spisak_ispravan: na spisku nema fajlova predmeta" spisak_ispravan
provera "markeri: CLAUDE.md ima tačno jedan početni i jedan krajnji marker" markeri
provera "md_mesto: svaki .md je na dozvoljenom mestu" md_mesto
provera "imena_beleski: mala slova i donje crte u knowledge/" imena_beleski
provera "linkovi: relativni linkovi pokazuju na postojeće fajlove" linkovi
provera "bez_tudjeg_sadrzaja: zajednički fajlovi nemaju sadržaj jednog predmeta" bez_tudjeg_sadrzaja
provera "nema_agents_md: u korenu nema AGENTS.md" nema_agents_md
provera "modeli_agenta: agent odgovor-iz-repoa koristi mali model" modeli_agenta

zavrsi
