#!/usr/bin/env bash
# Prenosi zajedničke fajlove iz šablona (template-faks) u repo predmeta.
#
# Upotreba, iz repoa predmeta:
#   tools/uskladi-sa-sablonom.sh [--lokalno] [<sablon>]
#   tools/uskladi-sa-sablonom.sh --proveri-spisak <fajl>
#
# <sablon> je putanja ili URL repoa šablona. Bez njega se uzima folder ../template-faks pored
# repoa predmeta, a ako ga nema, git@github.com:Harascho1/template-faks.git. Uvek se čita
# komitovano stanje grane master, nikad nekomitovane izmene.
#
# Šta radi: na novoj grani od svežeg mastera kopira svaki fajl sa spiska
# knowledge/sablon/zajednicko.txt i menja tekst između markera sablon:pocetak i sablon:kraj
# u CLAUDE.md. Ako ima razlike: jedan komit, pa tools/test.sh, pa push grane i Pull Request.
# Sa --lokalno staje posle testova, bez push-a i PR-a. Ako testovi padnu, grana sa komitom
# ostaje lokalno i ništa se ne šalje.
#
# Šta nikad ne radi: ne menja nijedan fajl van spiska, ne briše ništa i ne radi ako radni
# prostor nije čist. Ako stane pre komita, vraća samo ono što je sama upisala.
#
# --proveri-spisak samo proverava da na spisku nema putanje koja ne sme da bude zajednička.
#
# USKLADI_GH: ime komande za gh (podrazumevano gh).
# Izlazni kod: 0 kad je predmet već usklađen ili je usklađivanje uspelo, inače 1.
# Pravila: knowledge/sablon/README.md
#
# Cela logika je u funkcijama, a poslednji red fajla poziva main i izlazi. Tako bash pročita
# ceo fajl pre nego što ga usklađivanje zameni novom verzijom.

set -u

POCETAK_RE='^<!-- sablon:pocetak'
KRAJ_RE='^<!-- sablon:kraj -->$'
PODRAZUMEVANI_URL='git@github.com:Harascho1/template-faks.git'
SPISAK='knowledge/sablon/zajednicko.txt'
VERZIJA='knowledge/sablon/verzija.txt'
PRIVREMENO=''

# Šta zavrsetak() vraća ako skripta stane pre nego što je komit napravljen.
POCETNA=''       # grana na koju se vraća; prazno znači da nema šta da se vraća
NOVA_GRANA=''    # grana koju je skripta napravila
DIRANO=()        # putanje na koje je skripta pisala
NOVI_FOLDERI=()  # folderi koje je skripta napravila

greska() {
    printf 'Greška: %s\n' "$*" >&2
}

# zavrsetak: poziva se na svakom izlazu iz skripte. Ako komit nije napravljen, vraća predmet
# u stanje pre pokretanja. Dira samo putanje koje je skripta sama upisala: u predmetu može da
# bude fajlova koje ignoriše samo početna grana, pa bi `git clean` ili `git add -A` zahvatili i
# njih.
zavrsetak() {
    if [ -n "$POCETNA" ]; then
        vrati_izmene
        vrati_na "$POCETNA" || greska "ne mogu da se vratim na granu $POCETNA"
        if [ -n "$NOVA_GRANA" ]; then
            git branch --quiet -D "$NOVA_GRANA" >/dev/null 2>&1
        fi
    fi
    if [ -n "$PRIVREMENO" ]; then
        rm -rf "$PRIVREMENO"
    fi
}

# putanje_sa_spiska <fajl>: redovi spiska bez komentara i praznih redova.
putanje_sa_spiska() {
    grep -v -E '^[[:space:]]*(#|$)' "$1" || true
}

# ne_sme_na_spisak <putanja>: vraća 0 ako putanja ne sme da bude zajednička. To su putanje
# van repoa, fajlovi koji pripadaju predmetu i putanje koje nisu napisane onako kako ih git
# piše (`./CLAUDE.md`, `tools//test.sh`, razmak na kraju), jer bi promakle poređenju ispod.
ne_sme_na_spisak() {
    case "/$1/" in
        *//* | */./* | */../*) return 0 ;;
    esac
    case "$1" in
        -* | [[:space:]]* | *[[:space:]] | *[[:cntrl:]]*) return 0 ;;
        CLAUDE.md | README.md | .gitignore | .gitattributes) return 0 ;;
        .claude/settings.json | tools/test.sh) return 0 ;;
        knowledge/README.md | knowledge/gde_je_sta.md | knowledge/reference.md) return 0 ;;
        knowledge/sablon/verzija.txt | knowledge/sablon/izuzeci.txt) return 0 ;;
        knowledge/pravila/* | knowledge/projekat/* | knowledge/slike/*) return 0 ;;
        docs/* | labs/* | examples/* | ispiti/* | projekat/* | .git/*) return 0 ;;
    esac
    return 1
}

# proveri_spisak <fajl>: ispiše putanje koje ne smeju da budu na spisku; vraća 1 ako ih ima.
proveri_spisak() {
    local lose=0 p
    [ -f "$1" ] || {
        greska "nema spiska: $1"
        return 1
    }
    while IFS= read -r p; do
        if ne_sme_na_spisak "$p"; then
            greska "na spisku je putanja koja ne sme da bude zajednička: $p"
            lose=1
        fi
    done < <(putanje_sa_spiska "$1")
    return $lose
}

# markeri_u_redu <fajl>: tačno jedan početni i jedan krajnji marker, tim redom.
markeri_u_redu() {
    local pocetak kraj
    [ -f "$1" ] || return 1
    pocetak=$(grep -n -E "$POCETAK_RE" "$1" | cut -d: -f1)
    kraj=$(grep -n -E "$KRAJ_RE" "$1" | cut -d: -f1)
    [ "$(printf '%s' "$pocetak" | grep -c .)" -eq 1 ] || return 1
    [ "$(printf '%s' "$kraj" | grep -c .)" -eq 1 ] || return 1
    [ "$pocetak" -lt "$kraj" ]
}

# zameni_blok <CLAUDE.md predmeta> <CLAUDE.md šablona>: ispiše CLAUDE.md predmeta u kom je
# tekst od početnog do krajnjeg markera zamenjen istim delom iz šablona.
zameni_blok() {
    awk -v pocetak="$POCETAK_RE" -v kraj="$KRAJ_RE" '
        FNR == NR {
            if ($0 ~ pocetak) u_bloku = 1
            if (u_bloku) blok[++n] = $0
            if ($0 ~ kraj) u_bloku = 0
            next
        }
        $0 ~ pocetak {
            for (i = 1; i <= n; i++) print blok[i]
            preskoci = 1
            next
        }
        preskoci {
            if ($0 ~ kraj) preskoci = 0
            next
        }
        { print }
    ' "$2" "$1"
}

# vrati_na <grana>: prelazak na granu, ako već nismo na njoj. Ne prelazi ako bi pregazio fajl
# koji trenutna grana ignoriše, a ciljna ga prati.
vrati_na() {
    if [ "$(git rev-parse --abbrev-ref HEAD)" != "$1" ]; then
        git switch --quiet --no-overwrite-ignore "$1"
    fi
}

# vrati_izmene: vraća putanje iz DIRANO na stanje iz HEAD-a, a one kojih tamo nema briše. To je
# bezbedno jer smeta_na_putanji() pre pisanja odbija fajl koji postoji, a nije u gitu.
vrati_izmene() {
    local p i
    for p in "${DIRANO[@]}"; do
        if git cat-file -e "HEAD:$p" 2>/dev/null; then
            git --literal-pathspecs restore --quiet --source=HEAD --staged --worktree -- "$p"
        else
            git --literal-pathspecs rm --quiet --cached --force --ignore-unmatch -- "$p"
            rm -f -- "$p"
        fi
    done
    for ((i = ${#NOVI_FOLDERI[@]} - 1; i >= 0; i--)); do
        rmdir -- "${NOVI_FOLDERI[i]}" 2>/dev/null
    done
}

# smeta_na_putanji <putanja>: vraća 0 i ispiše razlog ako skripta ne sme da piše na putanju:
# tu je link ili folder, folder na putu do nje je link, ili je tu fajl koji nije u gitu.
smeta_na_putanji() {
    local p=$1 folder='' ostatak=$1
    while [ "$ostatak" != "${ostatak#*/}" ]; do
        folder+=${ostatak%%/*}
        ostatak=${ostatak#*/}
        if [ -L "$folder" ] || { [ -e "$folder" ] && [ ! -d "$folder" ]; }; then
            greska "u predmetu $folder nije običan folder, a u njega ide $p"
            return 0
        fi
        folder+=/
    done
    if [ -L "$p" ] || { [ -e "$p" ] && [ ! -f "$p" ]; }; then
        greska "u predmetu je $p folder ili simbolički link, a treba da bude običan fajl"
        return 0
    fi
    if [ -e "$p" ] && ! git --literal-pathspecs ls-files --error-unmatch -- "$p" >/dev/null 2>&1; then
        greska "u predmetu postoji $p koji nije u gitu; skloni ga ili ga komituj na master"
        return 0
    fi
    return 1
}

# napravi_folder <folder>: kao mkdir -p, ali pamti koje je foldere napravio.
napravi_folder() {
    [ -d "$1" ] && return 0
    napravi_folder "$(dirname "$1")" || return 1
    mkdir "$1" && NOVI_FOLDERI+=("$1")
}

# telo_pr <izmenjene putanje> <pregaženi fajlovi predmeta>: opis Pull Requesta. Oba spiska su
# jedna putanja po redu.
telo_pr() {
    local p md
    printf '## Promene\n'
    while IFS= read -r p; do
        if printf '%s\n' "$2" | grep -Fxq -- "$p"; then
            printf -- '- `%s`: predmet je ovde imao svoj fajl, sad je zajednički\n' "$p"
        else
            printf -- '- `%s`\n' "$p"
        fi
    done <<<"$1"
    printf '\n## Testovi\n'
    printf -- '- `tools/test.sh`: prošli\n'
    md=$(printf '%s\n' "$1" | grep '\.md$' || true)
    if [ -n "$md" ]; then
        printf '\n## Pravila\n'
        while IFS= read -r p; do
            printf -- '- pravila iz šablona u `%s`\n' "$p"
        done <<<"$md"
    fi
}

main() {
    local lokalno=0 sablon='' arg

    if [ "${1:-}" = "--proveri-spisak" ]; then
        if [ $# -ne 2 ]; then
            greska "upotreba: --proveri-spisak <fajl>"
            return 1
        fi
        proveri_spisak "$2"
        return $?
    fi

    for arg in "$@"; do
        case "$arg" in
            --lokalno) lokalno=1 ;;
            -h | --help)
                sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'
                return 0
                ;;
            -*)
                greska "nepoznat argument: $arg"
                return 1
                ;;
            *)
                if [ -n "$sablon" ]; then
                    greska "šablon je naveden dva puta"
                    return 1
                fi
                sablon=$arg
                ;;
        esac
    done

    # Putanja šablona se računa od foldera iz kog je skripta pokrenuta.
    if [ -n "$sablon" ] && [ -d "$sablon" ]; then
        sablon=$(cd "$sablon" && pwd -P)
    fi

    local koren
    koren=$(git rev-parse --show-toplevel 2>/dev/null) || {
        greska "ovo nije git repo"
        return 1
    }
    cd "$koren" || return 1

    if [ -z "$sablon" ]; then
        if git -C ../template-faks rev-parse --git-dir >/dev/null 2>&1; then
            sablon=$(cd ../template-faks && pwd -P)
        else
            sablon=$PODRAZUMEVANI_URL
        fi
    fi

    # Preduslovi u predmetu.
    local pocetna
    pocetna=$(git symbolic-ref --quiet --short HEAD) || {
        greska "nisi ni na jednoj grani; pređi na granu pa pokreni ponovo"
        return 1
    }
    if [ -n "$(git status --porcelain --untracked-files=normal)" ]; then
        greska "radni prostor nije čist; komituj ili skloni izmene pa pokreni ponovo"
        return 1
    fi
    if ! git show-ref --verify --quiet refs/heads/master; then
        greska "predmet nema granu master"
        return 1
    fi

    # Šablon: komitovano stanje grane master.
    PRIVREMENO=$(mktemp -d) || return 1
    trap zavrsetak EXIT
    local s="$PRIVREMENO/sablon"
    if ! git clone --quiet --branch master "$sablon" "$s" 2>"$PRIVREMENO/clone.txt"; then
        greska "ne mogu da pročitam granu master šablona: $sablon"
        cat "$PRIVREMENO/clone.txt" >&2
        return 1
    fi
    local sha kratki
    sha=$(git -C "$s" rev-parse HEAD)
    kratki=$(git -C "$s" rev-parse --short=7 HEAD)

    # Preduslovi u šablonu.
    if [ ! -f "$s/$SPISAK" ]; then
        greska "šablon nema $SPISAK"
        return 1
    fi
    proveri_spisak "$s/$SPISAK" || return 1
    if ! markeri_u_redu "$s/CLAUDE.md"; then
        greska "CLAUDE.md šablona nema ispravne markere"
        return 1
    fi
    local p nevalja=0
    git -C "$s" -c core.quotePath=false ls-files >"$PRIVREMENO/fajlovi.txt"
    while IFS= read -r p; do
        if [ ! -f "$s/$p" ] || [ -L "$s/$p" ] || ! grep -Fxq -- "$p" "$PRIVREMENO/fajlovi.txt"; then
            greska "na spisku je putanja koja u šablonu nije običan fajl u gitu: $p"
            nevalja=1
        fi
    done < <(putanje_sa_spiska "$s/$SPISAK")
    [ "$nevalja" -eq 0 ] || return 1

    local g
    for g in "docs/uskladi-sablon-$kratki" "feat/uskladi-sablon-$kratki"; do
        if git show-ref --verify --quiet "refs/heads/$g"; then
            greska "grana $g već postoji od ranijeg pokretanja; spoji je ili obriši pa pokreni ponovo"
            return 1
        fi
    done

    # Svež master.
    local ima_origin=0
    if git remote get-url origin >/dev/null 2>&1; then
        ima_origin=1
        if ! git fetch --quiet origin; then
            greska "git fetch origin nije uspeo"
            return 1
        fi
    fi
    POCETNA=$pocetna
    if ! vrati_na master 2>"$PRIVREMENO/git.txt"; then
        greska "ne mogu da pređem na master:"
        cat "$PRIVREMENO/git.txt" >&2
        return 1
    fi
    if [ "$ima_origin" -eq 1 ] && git show-ref --verify --quiet refs/remotes/origin/master; then
        if ! git merge-base --is-ancestor master origin/master; then
            greska "lokalni master ima komitove kojih nema na origin/master; sredi master pa pokreni ponovo"
            return 1
        fi
        if ! git merge --quiet --ff-only --no-overwrite-ignore origin/master >"$PRIVREMENO/git.txt" 2>&1; then
            greska "ne mogu da povučem master sa origina:"
            cat "$PRIVREMENO/git.txt" >&2
            return 1
        fi
    fi

    # Provere predmeta idu tek ovde, na svežem masteru, jer se od njega pravi grana. Na početnoj
    # grani isti fajlovi mogu da izgledaju drugačije.
    if ! markeri_u_redu CLAUDE.md; then
        greska "CLAUDE.md na masteru predmeta mora da ima tačno jedan početni i jedan krajnji marker (sablon:pocetak, sablon:kraj), tim redom"
        return 1
    fi
    while IFS= read -r p; do
        if smeta_na_putanji "$p"; then
            nevalja=1
        fi
    done < <(
        putanje_sa_spiska "$s/$SPISAK"
        printf '%s\n' CLAUDE.md "$VERZIJA"
    )
    [ "$nevalja" -eq 0 ] || return 1

    # Stari spisak se pamti pre kopiranja, da se vidi šta je izbačeno.
    local stari="$PRIVREMENO/stari_spisak.txt"
    if [ -f "$SPISAK" ]; then
        putanje_sa_spiska "$SPISAK" >"$stari"
    else
        : >"$stari"
    fi

    # Kopiranje fajlova sa spiska; cp -p čuva prava, pa hook i skripte ostaju izvršni.
    local pregazeni=''
    while IFS= read -r p; do
        if [ -f "$p" ] && ! grep -Fxq -- "$p" "$stari" && ! cmp -s "$s/$p" "$p"; then
            pregazeni+="$p"$'\n'
        fi
        DIRANO+=("$p")
        if ! { napravi_folder "$(dirname "$p")" && cp -p "$s/$p" "$p"; }; then
            greska "ne mogu da kopiram $p"
            return 1
        fi
    done < <(putanje_sa_spiska "$s/$SPISAK")

    # Zajednički blok u CLAUDE.md. Ako se fajl nije završavao novim redom, ne dodaje se.
    local novi="$PRIVREMENO/CLAUDE.md" upisano=0
    if zameni_blok CLAUDE.md "$s/CLAUDE.md" >"$novi"; then
        DIRANO+=(CLAUDE.md)
        if [ -n "$(tail -c 1 CLAUDE.md)" ]; then
            printf '%s' "$(cat "$novi")" >CLAUDE.md && upisano=1
        else
            cat "$novi" >CLAUDE.md && upisano=1
        fi
    fi
    if [ "$upisano" -eq 0 ]; then
        greska "ne mogu da zamenim blok u CLAUDE.md"
        return 1
    fi

    # Razlika se gleda pre upisa verzije, da sama verzija ne bude razlika. U indeks idu samo
    # putanje koje je skripta upisala, i kad ih predmet ignoriše (-f): zajednički fajl mora da
    # bude u gitu. Imena se čitaju bez navodnika, da razmak ili naše slovo ne promeni tip grane.
    if ! git --literal-pathspecs add -f -- "${DIRANO[@]}"; then
        greska "git add nije uspeo"
        return 1
    fi
    local izmenjeni
    izmenjeni=$(git -c core.quotePath=false diff --cached --name-only)
    if [ -z "$izmenjeni" ]; then
        printf 'Predmet je već usklađen sa šablonom %s.\n' "$kratki"
        return 0
    fi

    local tip=docs
    while IFS= read -r p; do
        case "$p" in
            *.md) ;;
            *) tip=feat ;;
        esac
    done <<<"$izmenjeni"
    local grana="$tip/uskladi-sablon-$kratki"

    DIRANO+=("$VERZIJA")
    if ! { napravi_folder "$(dirname "$VERZIJA")" && printf '%s\n' "$sha" >"$VERZIJA" &&
        git add -f -- "$VERZIJA"; }; then
        greska "ne mogu da upišem $VERZIJA"
        return 1
    fi

    if ! git switch --quiet -c "$grana"; then
        greska "ne mogu da napravim granu $grana"
        return 1
    fi
    NOVA_GRANA=$grana
    if ! git commit --quiet -m "uskladi sa šablonom $kratki" >"$PRIVREMENO/komit.txt" 2>&1; then
        greska "komit nije uspeo, pa se izmene vraćaju:"
        cat "$PRIVREMENO/komit.txt" >&2
        return 1
    fi
    # Komit postoji: od sada se ostaje na novoj grani i ništa se ne vraća.
    POCETNA=''

    printf 'Grana %s, komit "uskladi sa šablonom %s". Izmenjeno:\n' "$grana" "$kratki"
    printf '%s\n' "$izmenjeni" | sed 's/^/  /'
    while IFS= read -r p; do
        if ! putanje_sa_spiska "$s/$SPISAK" | grep -Fxq -- "$p"; then
            printf 'Više nije zajednički (ostaje u predmetu): %s\n' "$p"
        fi
    done <"$stari"
    while IFS= read -r p; do
        if [ -n "$p" ]; then
            printf 'Predmet je ovde imao svoj fajl, sad je zajednički: %s\n' "$p"
        fi
    done <<<"$pregazeni"

    # Testovi predmeta.
    local test_kod=0
    if [ -x tools/test.sh ]; then
        tools/test.sh >"$PRIVREMENO/test.txt" 2>&1 || test_kod=$?
    elif [ -f tools/test.sh ]; then
        bash tools/test.sh >"$PRIVREMENO/test.txt" 2>&1 || test_kod=$?
    else
        echo "nema tools/test.sh" >"$PRIVREMENO/test.txt"
        test_kod=1
    fi
    if [ "$test_kod" -ne 0 ]; then
        cat "$PRIVREMENO/test.txt"
        greska "tools/test.sh nije prošao; grana $grana ostaje lokalno, ništa nije poslato"
        return 1
    fi
    echo "tools/test.sh: prošli"

    if [ "$ima_origin" -eq 0 ]; then
        echo "Predmet nema origin, pa grana nije poslata i PR nije otvoren."
        return 0
    fi
    if [ "$lokalno" -eq 1 ]; then
        echo "Grana je napravljena lokalno. Nije poslata i PR nije otvoren (--lokalno)."
        return 0
    fi

    if ! git push --quiet -u origin "$grana"; then
        greska "push grane $grana nije uspeo; grana ostaje lokalno"
        return 1
    fi

    local naslov="$tip(sablon): uskladi sa šablonom $kratki" telo gh
    telo=$(telo_pr "$izmenjeni
$VERZIJA" "$pregazeni")
    gh=${USKLADI_GH:-gh}
    if command -v "$gh" >/dev/null 2>&1; then
        if ! "$gh" pr create --base master --head "$grana" --title "$naslov" --body "$telo"; then
            greska "gh pr create nije uspeo; grana je poslata, PR otvori ručno"
            return 1
        fi
    else
        echo "Komande $gh nema. Grana je poslata, a PR se otvara ovako:"
        printf 'gh pr create --base master --head %s --title "%s" --body "<opis ispod>"\n\n' "$grana" "$naslov"
        printf '%s\n' "$telo"
    fi
    return 0
}

main "$@"; exit $?
