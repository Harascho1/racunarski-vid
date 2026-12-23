// Test generatora pitanja: node sim/test_pitanja.js
// 1) poznati odgovori iz PDF-ova sa kviza; 2) hiljade nasumičnih pitanja čiji se tačan
// odgovor računa drugim putem (brojanjem, simulacijom), a ne formulom iz pitanja.js.
const assert = require("assert");
const P = require("./pitanja.js");
const R = P.racun;
const BROJ = 4000;
let proslo = 0;
function provera(ime, f) { f(); proslo++; console.log(`ok   ${ime}`); }

provera("odgovori iz VidLab4Pitanja.pdf", () => {
  const m = [[20, 15, 30, 40], [50, 65, 71, 85], [9, 10, 50, 60], [100, 110, 70, 0]];
  assert.deepStrictEqual(R.pooling(m, "Max", 2, 1), [[65, 71, 85], [65, 71, 85], [110, 110, 70]]);
  // Računato ručno: opcija a u PDF-u ima 45.5 i 38.5 umesto 45.25 i 33.5, pa nije tačan AvgPooling.
  assert.deepStrictEqual(R.pooling(m, "Avg", 2, 1), [[37.5, 45.25, 56.5], [33.5, 49, 66.5], [57.25, 60, 45]]);
  assert.strictEqual(R.pooling(m, "Median", 2, 1)[0][1], 47.5);
  assert.strictEqual(R.iou([50, 100, 150, 300], [50, 100, 150, 300]), 1);
  assert.strictEqual(R.izlazKonv(9, 3, 2, 1), 5);
});

provera("odgovori iz rvid_kviz4_mm.pdf", () => {
  const n = (dx, dy) => R.pozicija(200, 100, 50, dx, dy) + R.pozicija(100, 50, 50, dx, dy);
  assert.deepStrictEqual([n(50, 50), n(100, 25), n(50, 25)], [10, 7, 14]);
  const r = R.regioni(50, 100, 50);
  assert.deepStrictEqual([r.A, r.F, r.C], [[50, 100, 50, 150], [50, 150, 0, 50], [100, 150, 50, 150]]);
});

provera("veličine izlaza AlexNet slojeva sa predavanja [P08b]", () => {
  assert.deepStrictEqual([[227, 11, 4, 0], [55, 3, 2, 0], [27, 5, 1, 2], [13, 3, 1, 1]].map((a) => R.izlazKonv(...a)), [55, 27, 27, 13]);
});

// Nezavisno rešenje: vraća ključ očekivane opcije, ili null ako vrsta nema šta da se računa.
const zaokruzi = (v) => String(+v.toFixed(4));
function resi(q) {
  const d = q.podaci;
  switch (q.vrsta) {
    case "iou": {   // brojanje polja mreže 5x5 px; sve koordinate su deljive sa 5
      let p = 0, u = 0;
      const u_ = (b, x, y) => x > b[0] && x < b[2] && y > b[1] && y < b[3];
      for (let x = 2.5; x < 700; x += 5) for (let y = 2.5; y < 700; y += 5) {
        const a = u_(d.a, x, y), b = u_(d.b, x, y);
        p += a && b; u += a || b;
      }
      return zaokruzi(p / u);
    }
    case "pooling": {
      const izlaz = [];
      for (let i = 0; i <= 4 - d.kern; i += d.stride) {
        izlaz.push([]);
        for (let j = 0; j <= 4 - d.kern; j += d.stride) {
          const v = d.m.slice(i, i + d.kern).flatMap((r) => r.slice(j, j + d.kern)).sort((a, b) => a - b), n = v.length;
          izlaz[izlaz.length - 1].push({ Min: v[0], Max: v[n - 1], Avg: v.reduce((a, b) => a + b) / n,
            Median: (v[Math.floor((n - 1) / 2)] + v[Math.ceil((n - 1) / 2)]) / 2 }[d.tip]);
        }
      }
      return JSON.stringify(izlaz);
    }
    case "konv": { let n = 0; for (let x = 0; x + d.k <= d.n + 2 * d.p; x += d.s) n++; return `${n}x${n}`; }
    case "konv-padding": for (let p = 0; ; p++) if (d.n + 2 * p - d.k + 1 === d.n) return String(p);
    case "prozor": {
      let n = 0;
      for (const f of [1, 2]) for (let y = 0; y + d.w <= d.H / f; y += d.dy) for (let x = 0; x + d.w <= d.W / f; x += d.dx) n++;
      return String(n);
    }
    case "smer-tacke": {
      const [x1, y1] = d.p1, [x2, y2] = d.p2;
      return [y2 < y1 ? "gore" : y2 > y1 ? "dole" : "", x2 > x1 ? "desno" : x2 < x1 ? "levo" : ""].filter(Boolean).join(" ");
    }
    case "smer-formula": return ["gore", "dole", "levo", "desno"].includes(d.smer) ? d.smer : P.NIJEDAN;
    case "smer-kamera": return d.ys[3] > d.ys[0] ? "prema" : "od";
    case "klase": return [...new Set(P.DETEKCIJE.map((x) => x[0]))].filter((k) => d.klase.includes(k)).sort((a, b) => a - b).join(",");
    case "region": {   // oboji svako polje mape slovom, pa nađi granice regiona
      const W = d.g + 2 * d.w, H = d.g + 2 * d.h, tacke = [];
      const slovo = (y, x) => (y < d.g ? (x < d.g ? "G" : "E") : x < d.g ? "F" : (y < d.g + d.h ? "AB" : "CD")[x < d.g + d.w ? 0 : 1]);
      for (let y = 0; y < H; y += 5) for (let x = 0; x < W; x += 5) if (slovo(y, x) === d.ime) tacke.push([y, x]);
      const ys = tacke.map((t) => t[0]), xs = tacke.map((t) => t[1]);
      return `${Math.min(...ys)}:${Math.max(...ys) + 5},${Math.min(...xs)}:${Math.max(...xs) + 5}`;
    }
    case "yolo-conf": return String(d.d.reduce((n, o) => n + (o.s > d.conf && d.klase.indexOf(o.k) >= 0 ? 1 : 0), 0));
    case "yolo-nms": {
      let red = d.okviri.slice().sort((a, b) => b.s - a.s).map((o) => o.ime);
      const ostaju = [];
      while (red.length) {
        const z = red.shift(); ostaju.push(z);
        red = red.filter((o) => d.preklop[z < o ? z + o : o + z] <= d.prag);
      }
      return ostaju.sort().join(", ");
    }
    case "yolo-id": return `classes=[${d.trazi.join(", ")}]`;
    case "gn-zbir": return d.sve ? "1" : P.NIJEDAN;
    case "gn-piksel": return `(${d.p[0] - 104}, ${d.p[1] - 117}, ${d.p[2] - 123})`;
    case "gn-oblik": return `(1, 3, ${d.n}, ${d.n})`;
    case "gn-klasa": return /^\S+ ([^,]+)/.exec(d.r)[1];
    case "gn-argsort": {
      const v = d.v.slice(), t = [];
      for (let i = 0; i < d.n; i++) { const k = v.indexOf(Math.max(...v)); t.push(k); v[k] = -1; }
      return `[${t.join(", ")}]`;
    }
  }
  if (q.vrsta.startsWith("akt-vrednost-")) {
    const x = d.x, E = Math.E;
    return zaokruzi({ linearna: x, relu: x > 0 ? x : 0, leaky: x > 0 ? x : x / 10, sigmoid: E ** x / (E ** x + 1), tanh: (E ** (2 * x) - 1) / (E ** (2 * x) + 1) }[d.k]);
  }
  if (q.vrsta.startsWith("akt-formula-")) return d.k;
  return null;
}

for (const o of P.OBLASTI) {
  provera(`${o.id}: ${BROJ} pitanja`, () => {
    let racunato = 0;
    const mesta = new Set();
    for (let s = 0; s < BROJ; s++) {
      const q = P.novo(o.id, P.generator(s)), gde = `${o.id}, seme ${s}, ${q.vrsta}`;
      const k = q.opcije.map((x) => x.k);
      assert.ok(q.opcije.length >= 4, `${gde}: manje od 4 opcije`);
      assert.strictEqual(new Set(k).size, k.length, `${gde}: dve iste opcije`);
      assert.strictEqual(new Set(q.opcije.map((x) => x.html)).size, k.length, `${gde}: dve opcije izgledaju isto`);
      assert.ok(q.tacno >= 0 && q.tacno < k.length, `${gde}: nema tačne opcije`);
      assert.ok(!/undefined|NaN|\[object/.test(q.tekst + q.objasnjenje + q.opcije.map((x) => x.html).join("")), `${gde}: neispravan tekst`);
      mesta.add(q.tacno);
      const t = resi(q);
      if (t === null) continue;
      racunato++;
      // Ako tačnog odgovora nema među ponuđenim, tačno mora da bude „Nijedan”.
      assert.strictEqual(k[q.tacno], k.includes(t) ? t : P.NIJEDAN, `${gde}: očekivano ${t}`);
    }
    assert.ok(mesta.size >= 4, `${o.id}: tačan odgovor je uvek na istom mestu`);
    assert.ok(racunato > 0, `${o.id}: ništa nije nezavisno provereno`);
  });
}

provera("testovi imaju svoj sastav", () => {
  for (const [id, n] of [["novi", 5], ["stari", 5], ["sve", 10]]) {
    const t = P.test(id, P.generator(1));
    assert.strictEqual(t.length, n);
    P.TESTOVI[id].sastav.forEach(([o, v], i) => { assert.strictEqual(t[i].oblast, o); if (v) assert.strictEqual(t[i].vrsta, v); });
  }
});
console.log(`test_pitanja.js: prošlo ${proslo}`);
