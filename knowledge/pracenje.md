# Praćenje objekata: Kalmanov i čestični filter

Izvor: `docs/refs/vezbe/Калманов и честични филтер.pdf` [V7]. Primeri: `examples/ParticleKalman/`.

**Problem.** Položaj objekta merimo u svakom frejmu, ali merenje ima grešku. Filter spaja prethodno znanje sa novim merenjem, pa je
rezultat pouzdaniji od samog merenja. [V7, 3–6]

## Kalmanov filter

Pretpostavlja da je položaj Gausova raspodela: srednja vrednost μ (gde mislimo da je) i σ (koliko smo sigurni). I merenje je Gausova raspodela.
Rezultat je njihov proizvod [V7, 7–8]:

```
μ  = (σ1²·μ2 + σ2²·μ1) / (σ1² + σ2²)
σ² = 1 / (1/σ1² + 1/σ2²)
```

Primer: procena μ1 = 100, σ1 = 10 i merenje μ2 = 110, σ2 = 5 daju μ = 108 i σ ≈ 4,5. Rezultat je bliži preciznijem merenju, a
sigurniji od oba. Zato je dovoljno da jedna od dve raspodele bude uska [V7, 10].

**Greška u primeru sa vežbi:** `kalman.py` u `update_mean_and_sigma` vraća 1/(1/σ1² + 1/σ2²), a to je **σ²**, ne σ. Nedostaje koren
(`** 0.5`).

## Čestični filter

Ne pretpostavlja oblik raspodele. Po prostoru se raspe npr. 1000 čestica, svaka sa položajem, brzinom i smerom. U svakom koraku [V7, 11]:

1. svaka čestica se pomeri po svojoj brzini i smeru;
2. uporedi se sa merenjem i dobije verovatnoću;
3. loše čestice se uklone, a dobre umnože.

## Koji kada

| | Kalman | Čestični |
|---|---|---|
| Raspodela | samo Gausova (jedan vrh) | bilo kakva |
| Više objekata liči na traženi | može biti neprecizan | podnosi bolje |
| Cena | mala | raste sa brojem čestica |

**Veza sa Lab 4:** ByteTrack Kalmanovim filtrom predviđa gde će biti okvir svakog automobila, pa predviđanje uparuje sa novim
YOLO detekcijama.
