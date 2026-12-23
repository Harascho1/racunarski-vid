#!/usr/bin/env bash
# Pokreće sve testove repoa. Vraća 0 samo ako su svi prošli.
# Pravila: knowledge/workflow/testovi.md
# Ovaj fajl je predmetov: testovi predmeta se dodaju u označeni deo ispod.

koren=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$koren" || exit 1
palo=0

# Zajednički testovi, koji dolaze iz šablona: tools/test_*.sh
for t in tools/test_*.sh; do
    [ -e "$t" ] || continue
    echo "== $t"
    bash "$t" || palo=1
done

# --- testovi predmeta ---
# Ovde idu komande koje pokreću testove predmeta, svaka u ovom obliku:
#   echo "== opis"; komanda || palo=1
# Kad predmet dobije testove, red ispod se briše.
echo "Testovi predmeta: nema (dodaj ih u tools/test.sh)"
# --- kraj testova predmeta ---

if [ "$palo" -eq 0 ]; then
    echo "Svi testovi su prošli."
else
    echo "Neki testovi su pali."
fi
exit "$palo"
