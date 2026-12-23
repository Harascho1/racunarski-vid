---
description: Obriši mergovane grane koje su tvoje, i lokalno i na originu, i povuci master
---

Očisti radni prostor repozitorijuma od grana koje su mergovane i tvoje su. Briše i lokalne grane i istoimene grane na `origin`-u, a na kraju povlači promene sa podrazumevane grane (`master`).

1. Pokreni `"$(git rev-parse --show-toplevel)/tools/cleanup-merged-branches.sh" list --fetch` iz korena repozitorijuma i pokaži Luki kratku listu: tekuća grana, lokalne grane i grane na `origin`-u.
2. Ako lista nije prazna, pokreni `"$(git rev-parse --show-toplevel)/tools/cleanup-merged-branches.sh" delete` (bez `--fetch`, da se lista ne menja između koraka). Briši samo ono što skripta prijavi; ne diraj podrazumevanu granu, tekuću granu dok je radni prostor prljav, ni grane koje nisu na listi.
3. Ako skripta preskoči tekuću granu zbog izmena, reci Luki da komituje ili stash-uje izmene pa da ponovi `/cleanup`.
4. Uvek, i kad je lista prazna, pokreni `"$(git rev-parse --show-toplevel)/tools/cleanup-merged-branches.sh" pull`. Skripta radi `fetch` i samo fast-forward lokalnog `master`-a, bez merge komita i bez prelaska na drugu granu. Ako prijavi `skipped`, ne popravljaj ništa sam, nego Luki prenesi razlog.
5. Odgovori na srpskom latinici, u jednoj ili dve linije: šta je obrisano lokalno, šta na `origin`-u, šta je preskočeno i da li je `master` povučen (koliko komita) ili je već bio ažuran. Ako nije bilo ničega za brisanje, reci da je radni prostor čist i šta je bilo sa `master`-om.
