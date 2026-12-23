#!/usr/bin/env bash
# Lista i briše lokalne i origin grane koje su mergovane i čije su.
# Zajednički tool za /cleanup u Claude Code-u i OpenCode-u.
#
# Upotreba:
#   tools/cleanup-merged-branches.sh list [--fetch]   # samo prikaži
#   tools/cleanup-merged-branches.sh delete [--fetch] # obriši lokalno i na originu
#   tools/cleanup-merged-branches.sh pull             # povuci podrazumevanu granu
#   tools/cleanup-merged-branches.sh note             # tekst za početak sesije
#
# Grana je "tvoja" ako je vrh grane tvoj (git user.email) ili ako je
# mergovan Pull Request čiji si autor. Grana je mergovana ako je ušla u
# podrazumevanu granu ili ako joj je PR mergovan (pokriva squash merge).
# Podrazumevana grana se nikad ne briše. Tekuća grana se briše samo ako je
# mergovana, tvoja i radni prostor je čist, pa se prvo pređe na podrazumevanu.
# pull uvek radi fetch i samo fast-forward lokalne podrazumevane grane; ako ona
# ima svoje komitove ili izmene smetaju, preskače se i ništa se ne menja.

set -uo pipefail

mode="list"
fetch=0

for arg in "$@"; do
    case "$arg" in
        list) mode="list" ;;
        delete) mode="delete" ;;
        pull) mode="pull" ;;
        note) mode="note" ;;
        --fetch) fetch=1 ;;
        --no-fetch) fetch=0 ;;
        -h|--help)
            sed -n '2,/^[^#]/{/^#/p}' "$0" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *)
            echo "Nepoznat argument: $arg" >&2
            exit 2
            ;;
    esac
done

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    exit 0
fi

root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$root" || exit 0

if [ "$mode" = "pull" ]; then
    fetch=1
fi

if [ "$fetch" = 1 ]; then
    git fetch --prune --quiet origin >/dev/null 2>&1 || true
fi

default=""
if remote_head=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null); then
    default=${remote_head#origin/}
fi
if [ -z "$default" ]; then
    for candidate in master main; do
        if git show-ref --verify --quiet "refs/remotes/origin/$candidate"; then
            default=$candidate
            break
        fi
    done
fi
if [ -z "$default" ]; then
    default=$(git rev-parse --abbrev-ref HEAD 2>/dev/null) || default=""
fi

base="origin/$default"
if ! git rev-parse --verify --quiet "$base" >/dev/null 2>&1; then
    base="$default"
fi

current=$(git rev-parse --abbrev-ref HEAD 2>/dev/null) || current=""

if [ "$mode" = "pull" ]; then
    if ! git rev-parse --verify --quiet "refs/remotes/origin/$default" >/dev/null 2>&1; then
        printf 'skipped\tpull\t%s\tnema origin/%s\n' "$default" "$default"
        exit 0
    fi
    if ! git show-ref --verify --quiet "refs/heads/$default"; then
        printf 'skipped\tpull\t%s\tnema lokalne grane %s\n' "$default" "$default"
        exit 0
    fi
    old=$(git rev-parse "refs/heads/$default")
    new=$(git rev-parse "refs/remotes/origin/$default")
    if [ "$old" = "$new" ]; then
        printf 'uptodate\tpull\t%s\n' "$default"
        exit 0
    fi
    if ! git merge-base --is-ancestor "$old" "$new" 2>/dev/null; then
        printf 'skipped\tpull\t%s\tlokalni %s ima komite kojih nema na origin/%s\n' \
            "$default" "$default" "$default"
        exit 0
    fi
    count=$(git rev-list --count "$old..$new")
    if [ "$current" = "$default" ]; then
        if ! git merge --ff-only --quiet "origin/$default" >/dev/null 2>&1; then
            printf 'skipped\tpull\t%s\tizmene u radnom prostoru smetaju fast-forward-u\n' "$default"
            exit 0
        fi
    elif ! git fetch --quiet . "refs/remotes/origin/$default:refs/heads/$default" >/dev/null 2>&1; then
        printf 'skipped\tpull\t%s\tfast-forward nije uspeo\n' "$default"
        exit 0
    fi
    printf 'pulled\tpull\t%s\t%s\t%s..%s\n' "$default" "$count" \
        "$(git rev-parse --short "$old")" "$(git rev-parse --short "$new")"
    exit 0
fi

my_email=$(git config user.email 2>/dev/null | tr '[:upper:]' '[:lower:]') || my_email=""
my_login=""
if command -v gh >/dev/null 2>&1; then
    my_login=$(timeout 8 gh api user --jq .login 2>/dev/null) || my_login=""
fi

origin_url=$(git remote get-url origin 2>/dev/null) || origin_url=""
owner=""
if [ -n "$origin_url" ]; then
    owner=$(printf '%s' "$origin_url" \
        | sed -E 's#^git@[^:]+:##; s#^ssh://git@[^/]+/##; s#^https?://[^/]+/##; s#/[^/]+$##; s#\.git$##')
fi

merged_prs=$(mktemp)
merged_local=$(mktemp)
merged_remote=$(mktemp)
trap 'rm -f "$merged_prs" "$merged_local" "$merged_remote"' EXIT

if [ -n "$my_login" ] && command -v gh >/dev/null 2>&1; then
    jq_filter=".[] | select(.author.login == \"$my_login\""
    if [ -n "$owner" ]; then
        jq_filter="$jq_filter and .headRepositoryOwner.login == \"$owner\""
    fi
    jq_filter="$jq_filter) | .headRefName"
    timeout 12 gh pr list --state merged --limit 500 \
        --json headRefName,author,headRepositoryOwner \
        --jq "$jq_filter" >"$merged_prs" 2>/dev/null || true
fi

git for-each-ref --merged="$base" --format='%(refname:short)' refs/heads 2>/dev/null >"$merged_local" || true
if [ -n "$default" ] && git show-ref --verify --quiet "refs/heads/$default"; then
    git for-each-ref --merged="$default" --format='%(refname:short)' refs/heads 2>/dev/null >>"$merged_local" || true
fi
sort -u -o "$merged_local" "$merged_local" 2>/dev/null || true
git for-each-ref --merged="$base" --format='%(refname:short)' refs/remotes/origin 2>/dev/null \
    | sed 's#^origin/##' | grep -v '^HEAD$' >"$merged_remote" || true

in_file() {
    grep -Fxq -- "$1" "$2" 2>/dev/null
}

tip_email() {
    git log -1 --format='%ae' "$1" 2>/dev/null | tr '[:upper:]' '[:lower:]'
}

is_mine() {
    local branch="$1" ref="$2" email
    email=$(tip_email "$ref")
    if [ -n "$my_email" ] && [ "$email" = "$my_email" ]; then
        return 0
    fi
    in_file "$branch" "$merged_prs"
}

is_merged_local() {
    local branch="$1"
    in_file "$branch" "$merged_local" || in_file "$branch" "$merged_prs"
}

is_merged_remote() {
    local branch="$1"
    in_file "$branch" "$merged_remote" || in_file "$branch" "$merged_prs"
}

locals=()
remotes=()

while IFS= read -r branch; do
    [ -n "$branch" ] || continue
    [ "$branch" = "$default" ] && continue
    [ "$branch" = "$current" ] && continue
    if is_mine "$branch" "refs/heads/$branch" && is_merged_local "$branch"; then
        locals+=("$branch")
    fi
done < <(git for-each-ref --format='%(refname:short)' refs/heads 2>/dev/null)

while IFS= read -r ref; do
    branch=${ref#origin/}
    [ -n "$branch" ] || continue
    [ "$branch" = "HEAD" ] && continue
    [ "$branch" = "$default" ] && continue
    if is_mine "$branch" "$ref" && is_merged_remote "$branch"; then
        remotes+=("$branch")
    fi
done < <(git for-each-ref --format='%(refname:short)' refs/remotes/origin 2>/dev/null)

current_candidate=0
if [ -n "$current" ] && [ "$current" != "$default" ] \
    && is_mine "$current" "refs/heads/$current" \
    && is_merged_local "$current"; then
    current_candidate=1
fi

if [ "$mode" = "note" ]; then
    if [ "$current_candidate" -eq 0 ] && [ ${#locals[@]} -eq 0 ] && [ ${#remotes[@]} -eq 0 ]; then
        exit 0
    fi
    parts=()
    if [ "$current_candidate" -eq 1 ]; then
        parts+=("tekuća grana: $current")
    fi
    if [ ${#locals[@]} -gt 0 ]; then
        parts+=("lokalno: ${locals[*]}")
    fi
    if [ ${#remotes[@]} -gt 0 ]; then
        parts+=("na originu: ${remotes[*]}")
    fi
    joined=$(printf '%s; ' "${parts[@]}")
    joined=${joined%; }
    printf '[cleanup] Mergovane grane koje su tvoje i nisu obrisane: %s. Na početku odgovora ponudi Luki /cleanup (srpski latinica) i ne briši ništa bez njegove potvrde.\n' "$joined"
    exit 0
fi

if [ "$mode" = "list" ]; then
    if [ "$current_candidate" -eq 1 ]; then
        printf 'current\t%s\n' "$current"
    fi
    for branch in "${locals[@]}"; do
        printf 'local\t%s\n' "$branch"
    done
    for branch in "${remotes[@]}"; do
        printf 'remote\t%s\n' "$branch"
    done
    exit 0
fi

# delete
deleted_local=0
deleted_remote=0
failed=0

if [ "$current_candidate" -eq 1 ]; then
    if [ -n "$(git status --porcelain 2>/dev/null)" ]; then
        printf 'skipped\tcurrent\t%s\tima izmena; pređi na %s pa pokreni /cleanup\n' "$current" "$default"
    elif git show-ref --verify --quiet "refs/heads/$default" \
        && git switch --quiet "$default" >/dev/null 2>&1; then
        if git branch -D "$current" >/dev/null 2>&1; then
            printf 'deleted\tlocal\t%s\n' "$current"
            deleted_local=$((deleted_local + 1))
        else
            printf 'failed\tlocal\t%s\n' "$current"
            failed=$((failed + 1))
        fi
    else
        printf 'skipped\tcurrent\t%s\tne mogu da pređem na %s\n' "$current" "$default"
    fi
fi

for branch in "${locals[@]}"; do
    if git branch -D "$branch" >/dev/null 2>&1; then
        printf 'deleted\tlocal\t%s\n' "$branch"
        deleted_local=$((deleted_local + 1))
    else
        printf 'failed\tlocal\t%s\n' "$branch"
        failed=$((failed + 1))
    fi
done

for branch in "${remotes[@]}"; do
    if git push origin --delete "$branch" >/dev/null 2>&1; then
        printf 'deleted\tremote\t%s\n' "$branch"
        deleted_remote=$((deleted_remote + 1))
    else
        printf 'failed\tremote\t%s\n' "$branch"
        failed=$((failed + 1))
    fi
done

if [ "$deleted_remote" -gt 0 ]; then
    git fetch --prune --quiet origin >/dev/null 2>&1 || true
fi

if [ "$deleted_local" -eq 0 ] && [ "$deleted_remote" -eq 0 ] && [ "$failed" -eq 0 ] \
    && [ "$current_candidate" -eq 0 ]; then
    printf 'empty\tništa za brisanje\n'
fi

exit 0
