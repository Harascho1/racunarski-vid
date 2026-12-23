// Pitanja za kviz iz Lab 4. Svaka oblast je generator: isti oblik pitanja, svaki put drugi brojevi.
// Tačan odgovor se računa, ne prepisuje, pa ga test_pitanja.js proverava nezavisno.
// Radi i u pregledaču (window.Pitanja) i u Node-u (require).
(function (koren) {
"use strict";

const NIJEDAN = "Nijedan od ponuđenih odgovora";

// --- slučajnost: rnd() vraća broj iz [0, 1), sa semenom da test može da ponovi pitanje ---
function generator(seme) {
  let a = seme >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const ceo = (rnd, a, b) => a + Math.floor(rnd() * (b - a + 1));
const jedan = (rnd, niz) => niz[Math.floor(rnd() * niz.length)];
function mesaj(rnd, niz) {
  const n = niz.slice();
  for (let i = n.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [n[i], n[j]] = [n[j], n[i]];
  }
  return n;
}

// --- HTML pomoćnici ---
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const kod = (s) => `<pre>${esc(s)}</pre>`;
const c = (s) => `<code>${esc(s)}</code>`;
const razlomak = (g, d) => `<span class="raz"><span>${g}</span><span>${d}</span></span>`;
const matrica = (m) =>
  `<table class="mat">${m.map((r) => `<tr>${r.map((v) => `<td>${v}</td>`).join("")}</tr>`).join("")}</table>`;
const broj = (v, d = 4) => String(+v.toFixed(d));

// Opcija je {k, html}: k je vrednost po kojoj se opcije porede, html ono što se vidi.
const op = (k, html) => ({ k: String(k), html: html === undefined ? esc(k) : html });

// Sklapa pitanje. nijedan: dodaje opciju „Nijedan”; sansa je verovatnoća da baš ona bude tačna.
function sklopi(rnd, p) {
  const { tacna, nijedan = true, sansa = 0.12, najvise = 4 } = p;
  const vidjeno = new Set([tacna.k]);
  const pogresne = [];
  for (const o of p.pogresne) {
    if (!vidjeno.has(o.k)) { vidjeno.add(o.k); pogresne.push(o); }
  }
  let opcije, k = tacna.k;
  if (nijedan && pogresne.length >= 3 && rnd() < sansa) {
    opcije = mesaj(rnd, pogresne.slice(0, najvise));
    k = NIJEDAN;
  } else {
    opcije = mesaj(rnd, [tacna, ...pogresne.slice(0, najvise - 1)]);
  }
  if (nijedan) opcije.splice(ceo(rnd, 0, opcije.length), 0, op(NIJEDAN));
  return {
    vrsta: p.vrsta, tekst: p.tekst, opcije, tacno: opcije.findIndex((o) => o.k === k),
    objasnjenje: p.objasnjenje, siroko: !!p.siroko, podaci: p.podaci,
    resenje: tacna.html,
  };
}

// --- 1. pooling ---
const POOL = {
  Max: (a) => Math.max(...a),
  Min: (a) => Math.min(...a),
  Avg: (a) => a.reduce((s, v) => s + v, 0) / a.length,
  Median: (a) => {
    const s = a.slice().sort((x, y) => x - y), m = s.length >> 1;
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  },
};
function prozorVrednosti(m, i, j, kern) {
  const v = [];
  for (let a = 0; a < kern; a++) for (let b = 0; b < kern; b++) v.push(m[i + a][j + b]);
  return v;
}
function pooling(m, tip, kern, stride) {
  const izlaz = [];
  for (let i = 0; i + kern <= m.length; i += stride) {
    const red = [];
    for (let j = 0; j + kern <= m[0].length; j += stride) red.push(+POOL[tip](prozorVrednosti(m, i, j, kern)).toFixed(2));
    izlaz.push(red);
  }
  return izlaz;
}
const PRAVILO_POOL = {
  Max: "najveći broj u prozoru",
  Min: "najmanji broj u prozoru",
  Avg: "aritmetička sredina prozora",
  Median: "srednji član sortiranog prozora; kad je broj članova paran, sredina srednja dva",
};
function pitanjePooling(rnd) {
  const kern = rnd() < 0.8 ? 2 : 3;
  const tip = jedan(rnd, kern === 2 ? ["Max", "Max", "Min", "Avg", "Median"] : ["Max", "Min", "Median"]);
  const stride = kern === 2 ? ceo(rnd, 1, 2) : 1;
  const m = Array.from({ length: 4 }, () =>
    Array.from({ length: 4 }, () => (rnd() < 0.7 ? 5 * ceo(rnd, 0, 22) : ceo(rnd, 0, 99))));
  const mo = (t, k, s) => { const r = pooling(m, t, k, s); return op(JSON.stringify(r), matrica(r)); };
  const drugi = mesaj(rnd, ["Max", "Min", "Avg", "Median"].filter((t) => t !== tip && (kern === 2 || t !== "Avg")));
  const pogresne = kern === 2
    ? [mo(tip, 2, 3 - stride), mo(drugi[0], 2, stride), mo(drugi[0], 2, 3 - stride), mo(drugi[1], 2, stride), mo(drugi[2], 2, stride)]
    : [mo(drugi[0], 3, 1), mo(tip, 2, 2), mo(drugi[1], 3, 1), mo(tip, 2, 1), mo(drugi[0], 2, 2)];
  const prvi = prozorVrednosti(m, 0, 0, kern), drugiProzor = kern + stride <= 4 ? prozorVrednosti(m, 0, stride, kern) : null;
  const tacno = pooling(m, tip, kern, stride);
  return sklopi(rnd, {
    vrsta: "pooling", podaci: { m, tip, kern, stride },
    tekst: `<p>Ukoliko primenimo <b>${tip}Pooling</b> sloj (kernel = ${kern}x${kern}, stride = ${stride}) nad sledećim ulazom:</p>${matrica(m)}<p>Šta će biti na izlazu?</p>`,
    tacna: op(JSON.stringify(tacno), matrica(tacno)), pogresne,
    objasnjenje: `<p>${tip}Pooling: iz svakog prozora ${kern}x${kern} ostaje ${PRAVILO_POOL[tip]}. Stride ${stride} znači da se prozor pomera za ${stride}.</p>
      <p>Prvi prozor (${prvi.join(", ")}) daje <b>${tacno[0][0]}</b>${drugiProzor ? `, sledeći udesno (${drugiProzor.join(", ")}) daje <b>${tacno[0][1]}</b>` : ""}.
      Izlaz je ${tacno.length}x${tacno.length}, jer je (4 − ${kern})/${stride} + 1 = ${tacno.length}.</p>`,
  });
}

// --- 2. IoU ---
const povrsina = (b) => (b[2] - b[0]) * (b[3] - b[1]);
function presek(a, b) {
  const s = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), v = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
  return s > 0 && v > 0 ? s * v : 0;
}
const iou = (a, b) => { const p = presek(a, b); return p / (povrsina(a) + povrsina(b) - p); };
function crtezOkvira(a, b) {
  const x0 = Math.min(a[0], b[0]) - 15, y0 = Math.min(a[1], b[1]) - 15;
  const w = Math.max(a[2], b[2]) + 15 - x0, h = Math.max(a[3], b[3]) + 15 - y0;
  const r = (o, kl) => `<rect class="${kl}" x="${o[0]}" y="${o[1]}" width="${o[2] - o[0]}" height="${o[3] - o[1]}"/>`;
  return `<svg class="okviri" viewBox="${x0} ${y0} ${w} ${h}" role="img" aria-label="Pravi okvir i predikcija">${r(a, "pravi")}${r(b, "pred")}</svg>
    <p class="sitno"><span class="kljuc pravi"></span> pravi okvir <span class="kljuc pred"></span> predikcija</p>`;
}
function pitanjeIou(rnd) {
  const x = 10 * ceo(rnd, 2, 10), y = 10 * ceo(rnd, 2, 10), w = 20 * ceo(rnd, 3, 8), h = 20 * ceo(rnd, 3, 10);
  const a = [x, y, x + w, y + h];
  const slucaj = jedan(rnd, ["isti", "pomeren", "pomeren", "pomeren", "razlicit", "razlicit", "unutra", "razdvojen"]);
  let b;
  if (slucaj === "isti") b = a.slice();
  else if (slucaj === "pomeren") {
    const dx = jedan(rnd, [0, w / 4, w / 2]), dy = dx === 0 ? h / 2 : jedan(rnd, [0, h / 4, h / 2]);
    b = [x + dx, y + dy, x + w + dx, y + h + dy];
  } else if (slucaj === "razlicit") b = [x + w / 2, y + h / 4, x + w / 2 + 10 * ceo(rnd, 4, 14), y + h / 4 + 10 * ceo(rnd, 4, 14)];
  else if (slucaj === "unutra") b = [x + w / 4, y + h / 4, x + (3 * w) / 4, y + h];
  else b = [a[2] + 10 * ceo(rnd, 1, 4), y, a[2] + 50 + w, y + h];
  const conf = jedan(rnd, [0.5, 0.6, 0.7, 0.8, 0.9]), klasa = jedan(rnd, [0, 2]);
  const A = povrsina(a), B = povrsina(b), P = presek(a, b), t = iou(a, b);
  const o = (v) => op(broj(v));
  const pogresne = mesaj(rnd, [o(P / (A + B)), o(t * conf), o(conf), o(P / Math.min(A, B)), o(1 - t)])
    .concat([o(0.25), o(0.5), o(1), o(0), o(0.1667)]);
  return sklopi(rnd, {
    vrsta: "iou", podaci: { a, b },
    tekst: `<p>Neka je bounding box YOLO mreže dat u formatu: ${c("class, conf, x_left, y_top, x_right, y_bottom")}</p>
      <p>Pravi izlaz je <b>(${klasa}, 1, ${a.join(", ")})</b>, dok je predikcija YOLO mreže <b>(${klasa}, ${conf}, ${b.join(", ")})</b>.</p>
      <p>Koliko će iznositi IoU (zaokruženo na 4 decimale)?</p>`,
    tacna: o(t), pogresne,
    objasnjenje: `${crtezOkvira(a, b)}<p>IoU = presek / unija, a unija = A + B − presek. Pouzdanost (conf) ne utiče na IoU.</p>
      <p>A = ${a[2] - a[0]}·${a[3] - a[1]} = ${A}, B = ${b[2] - b[0]}·${b[3] - b[1]} = ${B}, presek = ${P}.<br>
      IoU = ${P} / (${A} + ${B} − ${P}) = ${P} / ${A + B - P} = <b>${broj(t)}</b></p>`,
  });
}

// --- 3. klase na slici ---
// Prave detekcije: yolo26s, imgsz=1920, iou=0.5, conf=0.25 nad slike/ulica.jpg (1000x564).
const DETEKCIJE = [
[0,570,355,680,552],[2,158,224,360,338],[2,665,145,761,202],[2,353,277,592,419],[2,388,168,549,263],
[0,775,228,830,353],[0,30,159,77,282],[0,167,157,204,254],[0,167,334,269,514],[0,79,170,120,281],
[0,876,187,917,282],[0,341,128,369,205],[0,248,145,276,220],[0,550,110,570,166],[0,303,131,329,207],
[2,824,115,890,163],[2,783,103,830,137],[0,526,113,546,167],[2,702,122,766,161],[0,973,109,992,158],
[24,303,142,319,168],[2,825,93,849,114],[1,880,229,915,300],[2,843,84,864,100],[24,586,390,616,453],
[0,943,147,967,204],[1,781,291,827,381],[0,726,87,739,121],[0,482,297,520,327],[0,697,91,705,113],
[0,738,87,747,117],[0,646,95,654,116],[0,586,106,601,140],[2,869,85,886,95],[0,689,89,698,111],
[2,859,80,872,93],[0,986,99,994,126],[9,911,84,922,111],[2,885,78,903,92],[0,656,92,664,117],
[0,750,90,761,117],[0,501,298,520,327],[9,607,79,623,101],[9,926,86,936,110]];
const COCO = { 0: "osoba", 1: "bicikl", 2: "automobil", 3: "motocikl", 4: "avion", 5: "autobus", 6: "voz", 7: "kamion", 8: "čamac / brod", 9: "semafor", 24: "ranac" };
function slikaKlasa(klase) {
  const r = DETEKCIJE.filter((d) => klase.includes(d[0]))
    .map(([k, x1, y1, x2, y2]) => `<rect class="k${k}" x="${x1}" y="${y1}" width="${x2 - x1}" height="${y2 - y1}"/>`).join("");
  return `<svg class="ulica" viewBox="0 0 1000 564" role="img" aria-label="Slika ulice sa okvirima"><image href="slike/ulica.jpg" width="1000" height="564"/>${r}</svg>`;
}
const imenaKlasa = (k) => k.map((i) => `${i} = ${COCO[i]}`).join(", ");
function pitanjeKlase(rnd) {
  const naSlici = [[0], [1], [2], [0, 1], [0, 2], [1, 2], [0, 1, 2], [9], [2, 9], [0, 9], [24]];
  const tac = jedan(rnd, naSlici);
  const visak = rnd() < 0.3 ? [jedan(rnd, [3, 4, 5, 6, 7, 8])] : [];   // klasa koje na slici nema
  const klase = tac.concat(visak).sort((p, q) => p - q);
  const razlika = (s) => s.filter((x) => !tac.includes(x)).length + tac.filter((x) => !s.includes(x)).length;
  const pogresne = mesaj(rnd, naSlici.filter((s) => s !== tac)).sort((p, q) => razlika(p) - razlika(q)).slice(0, 5);
  const o = (s) => op(s.join(","), slikaKlasa(s));
  return sklopi(rnd, {
    vrsta: "klase", siroko: true, sansa: 0, nijedan: false, podaci: { klase, tac },
    tekst: `<p>Data je sledeća slika:</p>${slikaKlasa([])}<p>Koja slika će biti rezultat detekcije ukoliko se nad ulaznom slikom primeni YOLO mreža sa sledećim parametrima?</p>
      ${kod(`results = model.track(\n    img,\n    persist=True,\n    classes=[${klase.join(", ")}],\n    imgsz=1920,\n    conf=0.25,\n    iou=0.5,\n    tracker="bytetrack.yaml",\n    verbose=False,\n)`)}`,
    tacna: o(tac), pogresne: mesaj(rnd, pogresne).map(o),
    objasnjenje: `<p>${c("classes")} zadržava samo navedene COCO klase: ${imenaKlasa(klase)}.${visak.length ? ` Klase ${visak[0]} (${COCO[visak[0]]}) na slici nema, pa za nju nema okvira.` : ""}</p>
      <p>Tačna slika ima okvire samo oko: <b>${tac.map((i) => COCO[i]).join(", ")}</b>. Vredi zapamtiti: 0 osoba, 1 bicikl, 2 automobil, 3 motocikl, 5 autobus, 7 kamion, 9 semafor.</p>`,
  });
}

// --- 4. veličina izlaza konvolucije ---
const izlazKonv = (n, k, s, p) => Math.floor((n + 2 * p - k) / s) + 1;
function pitanjeKonvolucija(rnd) {
  const kv = (v) => op(`${v}x${v}`);
  if (rnd() < 0.2) {
    const k = jedan(rnd, [3, 5, 7, 9]), n = jedan(rnd, [13, 28, 32, 64]);
    return sklopi(rnd, {
      vrsta: "konv-padding", podaci: { n, k },
      tekst: `<p>Na ulazu konvolucionog sloja je slika veličine ${n}x${n}. Koristi se kernel veličine ${k}x${k} sa stride 1. Koliki padding treba da bude da bi slika na izlazu ostala ${n}x${n}?</p>`,
      tacna: op((k - 1) / 2), pogresne: [op(0), op(k - 1), op((k + 1) / 2), op(k), op((k - 3) / 2)],
      objasnjenje: `<p>Iz (N + 2P − K)/1 + 1 = N sledi P = (K − 1)/2 = (${k} − 1)/2 = <b>${(k - 1) / 2}</b>.</p>`,
    });
  }
  let n, k, s, p;
  do {
    n = jedan(rnd, [7, 9, 11, 13, 16, 28, 32, 64, 224, 227]); k = jedan(rnd, [1, 3, 3, 3, 5, 7, 11]);
    s = jedan(rnd, [1, 2, 2, 3, 4]); p = ceo(rnd, 0, Math.min(3, k >> 1));
  } while (k >= n || (s > k && k > 1) || (k === 1 && s > 2));
  const t = izlazKonv(n, k, s, p), kolicnik = (n + 2 * p - k) / s;
  const pogresne = mesaj(rnd, [t - 1, izlazKonv(n, k, s, 0), izlazKonv(n, k, s, 2 * p), izlazKonv(n, k, 1, p), Math.ceil(kolicnik) + 1]
    .filter((v) => v > 0)).concat([t + 1, t + 2, t + 3]);
  return sklopi(rnd, {
    vrsta: "konv", najvise: 5, podaci: { n, k, s, p },
    tekst: `<p>Ako je na ulazu jednog sloja konvolucione neuronske mreže slika veličine <b>${n}x${n}</b> i ako se za konvoluciju koristi kernel veličine <b>${k}x${k}</b>, sa <b>stride ${s}</b> i <b>paddingom ${p}</b>, koje veličine će biti slika na izlazu tog sloja?</p>`,
    tacna: kv(t), pogresne: pogresne.map(kv),
    objasnjenje: `<p>Izlaz = ⌊(N + 2P − K) / S⌋ + 1 = ⌊(${n} + 2·${p} − ${k}) / ${s}⌋ + 1 = ⌊${broj(kolicnik, 2)}⌋ + 1 = <b>${t}</b>, dakle ${t}x${t}.</p>
      ${Number.isInteger(kolicnik) ? "" : "<p>Količnik nije ceo, pa se zaokružuje <b>naniže</b>.</p>"}`,
  });
}

// --- 5. smer kretanja ---
// dx, dy su u koordinatama slike: y raste naniže.
const SMEROVI = {
  desno: [1, 0], levo: [-1, 0], gore: [0, -1], dole: [0, 1],
  "gore desno": [1, -1], "gore levo": [-1, -1], "dole desno": [1, 1], "dole levo": [-1, 1],
};
const i_ = (s, n) => `<i>${s}</i><sub>${n}</sub>`;
const DX = `${i_("x", 2)} − ${i_("x", 1)}`, DY = `${i_("y", 2)} − ${i_("y", 1)}`;
const FORMULE = {
  gore: `${razlomak(DX, DY)} = 0 &nbsp;AND&nbsp; ${i_("y", 1)} &gt; ${i_("y", 2)}`,
  dole: `${razlomak(DX, DY)} = 0 &nbsp;AND&nbsp; ${i_("y", 2)} &gt; ${i_("y", 1)}`,
  desno: `${razlomak(DY, DX)} = 0 &nbsp;AND&nbsp; ${i_("x", 2)} &gt; ${i_("x", 1)}`,
  levo: `${razlomak(DY, DX)} = 0 &nbsp;AND&nbsp; ${i_("x", 1)} &gt; ${i_("x", 2)}`,
};
function strelica(smer) {
  const [dx, dy] = SMEROVI[smer], ugao = (Math.atan2(dy, dx) * 180) / Math.PI;
  return `<svg class="strelica" viewBox="-60 -60 120 120" role="img" aria-label="Strelica: ${smer}"><path transform="rotate(${ugao})" d="M-50-12H10V-32L50 0 10 32V12H-50Z"/></svg>`;
}
function pitanjeSmer(rnd) {
  const v = rnd();
  if (v < 0.6) {
    const smer = rnd() < 0.8 ? jedan(rnd, ["gore", "dole", "levo", "desno"]) : jedan(rnd, Object.keys(SMEROVI).slice(4));
    const koso = !FORMULE[smer];
    const sve = Object.keys(FORMULE).map((s) => op(s, FORMULE[s]));
    const q = sklopi(rnd, {
      vrsta: "smer-formula", sansa: 0, podaci: { smer },
      tekst: `<p>Na slici je dat smer kretanja automobila koji je potrebno prepoznati:</p>${strelica(smer)}<p>Koja od sledećih formula opisuje smer kretanja ovog automobila?</p>
        <p>${i_("x", 1)} i ${i_("y", 1)} je pozicija automobila u trenutku ${i_("t", 1)}, ${i_("x", 2)} i ${i_("y", 2)} je pozicija automobila u trenutku ${i_("t", 2)} &gt; ${i_("t", 1)}.</p>`,
      tacna: koso ? sve[0] : sve.find((o) => o.k === smer), pogresne: sve,
      objasnjenje: koso
        ? `<p>Kretanje je ukoso (${smer}), pa se menjaju i x i y. Nijedan količnik nije 0, a sve četiri formule traže da jedan bude 0. Zato je tačno „${NIJEDAN}”.</p>`
        : `<p>Smer je <b>${smer}</b>. ${smer === "levo" || smer === "desno"
          ? `Nema promene po y, pa je ${DY} = 0, a x ${smer === "desno" ? "raste" : "opada"}.`
          : `Nema promene po x, pa je ${DX} = 0, a y ${smer === "dole" ? "raste" : "opada"}. Na slici y osa ide <b>naniže</b>: gore znači manje y.`}</p>`,
    });
    if (koso) { q.tacno = q.opcije.findIndex((o) => o.k === NIJEDAN); q.resenje = NIJEDAN; }
    return q;
  }
  if (v < 0.8) {
    const smer = jedan(rnd, Object.keys(SMEROVI)), [dx, dy] = SMEROVI[smer];
    const x = 10 * ceo(rnd, 20, 50), y = 10 * ceo(rnd, 20, 40), d = 10 * ceo(rnd, 2, 9);
    const p1 = [x, y], p2 = [x + dx * d, y + dy * d];
    // Suprotno po y je najčešća greška, pa je uvek među ponuđenim.
    const obrnuto = Object.keys(SMEROVI).find((s) => SMEROVI[s][0] === dx && SMEROVI[s][1] === -dy);
    return sklopi(rnd, {
      vrsta: "smer-tacke", podaci: { p1, p2 },
      tekst: `<p>Centar bounding box-a automobila je u trenutku ${i_("t", 1)} u tački <b>(${p1.join(", ")})</b>, a u trenutku ${i_("t", 2)} &gt; ${i_("t", 1)} u tački <b>(${p2.join(", ")})</b>. Koordinate su u pikselima, kao u OpenCV-u. Kuda se automobil kreće na slici?</p>`,
      tacna: op(smer), pogresne: [op(obrnuto)].concat(mesaj(rnd, Object.keys(SMEROVI)).map((s) => op(s))),
      objasnjenje: `<p>${DX} = ${p2[0] - p1[0]}, ${DY} = ${p2[1] - p1[1]}. Koordinatni početak je gore levo, a y raste naniže, pa je smer <b>${smer}</b>.</p>`,
    });
  }
  const prema = rnd() < 0.5, y0 = 10 * ceo(rnd, 25, 45), k = ceo(rnd, 4, 9);
  const ys = [0, 1, 2, 3].map((t) => y0 + (prema ? 1 : -1) * k * t);
  const PREMA = op("prema", "Ide ka kameri, jer y raste"), OD = op("od", "Ide od kamere, jer y opada");
  return sklopi(rnd, {
    vrsta: "smer-kamera", sansa: 0, nijedan: false, podaci: { ys },
    tekst: `<p>Kamera miruje i gleda niz ulicu odozgo, kao na snimku iz Lab 4. Centar okvira istog automobila (isti ID) kroz četiri uzastopna frejma ima y koordinate: <b>${ys.join(", ")}</b>. Šta možemo reći o njegovom kretanju?</p>`,
    tacna: prema ? PREMA : OD,
    pogresne: [prema ? op("od2", "Ide od kamere, jer y raste") : op("prema2", "Ide ka kameri, jer y opada"),
      op("stoji", "Automobil stoji"), op("ne", "Ništa, jer je za smer potrebna x koordinata")],
    objasnjenje: `<p>y osa slike ide naniže, a delovi puta bliži kameri su niže na slici. y ${prema ? "raste" : "opada"}, pa automobil ide <b>${prema ? "ka kameri (PREMA)" : "od kamere (OD)"}</b>.</p>`,
  });
}

// --- 6. klizni prozor ---
const poOsi = (duz, prozor, korak) => (duz < prozor ? 0 : Math.floor((duz - prozor) / korak) + 1);
const pozicija = (W, H, w, dx, dy) => poOsi(W, w, dx) * poOsi(H, w, dy);
function crtezProzora(W, H, w) {
  const s = 240 / W, h = H * s, p = w * s;
  return `<svg class="crtez" viewBox="-62 -34 370 ${h + 68}" role="img" aria-label="Slika ${W}x${H}, prozor ${w}x${w}">
    <rect class="siva" width="240" height="${h}"/><rect class="zuta" width="${p}" height="${p}"/>
    <path class="crvena" d="M${p + 4} ${p / 2}h26m-8-6 8 6-8 6M${p / 2} ${p + 4}v22m-6-8 6 8 6-8"/>
    <text x="${p + 40}" y="${p / 2 + 5}">dx</text><text x="${p / 2 + 12}" y="${p + 22}" text-anchor="start">dy</text>
    <text x="${p / 2}" y="-12" text-anchor="middle">${w}px</text><text x="-8" y="${p / 2 + 5}" text-anchor="end">${w}px</text>
    <text x="120" y="${h + 24}" text-anchor="middle">${W}px</text><text x="248" y="${h / 2 + 5}">${H}px</text></svg>`;
}
function pitanjeProzor(rnd) {
  const [W, H] = jedan(rnd, [[200, 100], [200, 100], [300, 100], [200, 200], [400, 200], [300, 200]]);
  const w = 50, dx = jedan(rnd, [25, 50, 100]), dy = jedan(rnd, [25, 50, 100]);
  const a = pozicija(W, H, w, dx, dy), b = pozicija(W / 2, H / 2, w, dx, dy), t = a + b;
  const red = (W, H, n) => `${W}x${H}: po x ⌊(${W} − ${w})/${dx}⌋ + 1 = ${poOsi(W, w, dx)}, po y ⌊(${H} − ${w})/${dy}⌋ + 1 = ${poOsi(H, w, dy)}, ukupno ${n}`;
  return sklopi(rnd, {
    vrsta: "prozor", podaci: { W, H, w, dx, dy },
    tekst: `<p>Za izdvajanje delova slike koji se prosleđuju na ulaz konvolucione mreže koristi se <b>Sliding Window</b> tehnika sa parametrima kao na slici ispod. Neka su <b>dx=${dx}</b> i <b>dy=${dy}</b> ofseti za koje će se pomerati prozor. Za svaku poziciju prozora imaćemo i jedan poziv funkcije ${c("net.forward()")}.</p>
      ${crtezProzora(W, H, w)}<p>Nakon <b>prvog</b> prolaza izvršiće se smanjenje početne slike na dimenzije <b>dva puta manje</b> od početnih. Nakon toga će se izvršiti <b>još jedan prolaz</b> kroz sliku. Koliko će biti ukupno poziva funkcije ${c("net.forward()")} nakon oba prolaza?</p>`,
    tacna: op(t), pogresne: mesaj(rnd, [op(a), op(2 * a), op(a + Math.ceil(a / 4)), op(a * b)]).concat([op(t + 1), op(t + 2), op(t + 3), op(t + 4)]),
    objasnjenje: `<p>Prozor mora ceo da stane u sliku, a veličina prozora se u drugom prolazu ne menja.</p><p>${red(W, H, a)}<br>${red(W / 2, H / 2, b)}</p><p>${a} + ${b} = <b>${t}</b></p>`,
  });
}

// --- 7. isecanje regiona ---
function regioni(g, w, h) {   // [y1, y2, x1, x2]
  return {
    G: [0, g, 0, g], E: [0, g, g, g + 2 * w], F: [g, g + 2 * h, 0, g],
    A: [g, g + h, g, g + w], B: [g, g + h, g + w, g + 2 * w],
    C: [g + h, g + 2 * h, g, g + w], D: [g + h, g + 2 * h, g + w, g + 2 * w],
  };
}
function crtezRegiona(g, w, h) {
  const r = regioni(g, w, h), W = g + 2 * w, H = g + 2 * h;
  const polja = Object.entries(r).map(([ime, [y1, y2, x1, x2]]) =>
    `<rect class="reg r${ime}" x="${x1}" y="${y1}" width="${x2 - x1}" height="${y2 - y1}"/><text class="slovo" x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 + 8}" text-anchor="middle">${ime}</text>`).join("");
  return `<svg class="crtez" viewBox="-48 -24 ${W + 100} ${H + 48}" role="img" aria-label="Slika img podeljena na regione">${polja}
    <text x="${g / 2}" y="-8" text-anchor="middle">${g}px</text><text x="-6" y="${g / 2 + 5}" text-anchor="end">${g}px</text>
    <text x="${W + 6}" y="${g + h / 2 + 5}">${h}px</text><text x="${W + 6}" y="${g + 1.5 * h + 5}">${h}px</text>
    <text x="${g + w / 2}" y="${H + 18}" text-anchor="middle">${w}px</text><text x="${g + 1.5 * w}" y="${H + 18}" text-anchor="middle">${w}px</text></svg>`;
}
function pitanjeRegion(rnd) {
  const g = jedan(rnd, [50, 50, 40, 60]), w = jedan(rnd, [100, 100, 80, 120]), h = jedan(rnd, [50, 50, 40, 70]);
  const r = regioni(g, w, h), ime = jedan(rnd, Object.keys(r)), [y1, y2, x1, x2] = r[ime];
  const o = (a, b, d, e) => op(`${a}:${b},${d}:${e}`, c(`region = img[${a}:${b}, ${d}:${e}].copy()`));
  const komsije = mesaj(rnd, Object.keys(r).filter((k) => k !== ime)).map((k) => o(...r[k]));
  return sklopi(rnd, {
    vrsta: "region", podaci: { g, w, h, ime },
    tekst: `<p>Data je slika <b>img</b>:</p>${crtezRegiona(g, w, h)}<p>Na koji način možemo izdvojiti region <b>${ime}</b> u posebnu sliku?</p>`,
    tacna: o(y1, y2, x1, x2), pogresne: [o(x1, x2, y1, y2), o(y1, y2 - y1, x1, x2 - x1), ...komsije],
    objasnjenje: `<p>NumPy indeks je <b>img[y1:y2, x1:x2]</b>: prvo redovi (y), pa kolone (x), a druga granica je kraj, ne dužina.</p><p>Region ${ime}: y od ${y1} do ${y2}, x od ${x1} do ${x2}.</p>`,
  });
}

// --- 8. GoogLeNet i OpenCV DNN ---
const GOOGLENET = {
  "gn-fajl"(rnd) {
    const [f1, f2, f3, f4] = mesaj(rnd, ["bvlc_googlenet.caffemodel", "bvlc_googlenet.prototxt", "synset_words.txt", "beagle.jpg"]);
    const fajlovi = [f1, f2, f3, f4], gde = (ime) => `file${fajlovi.indexOf(ime) + 1}`;
    const [pitanje, ime, zasto] = jedan(rnd, [
      ["se nalaze konkretni nazivi klasa koje prepoznaje GoogLeNet", "synset_words.txt", "ima po jedan red za svaku od 1000 klasa: oznaku i naziv"],
      ["se nalaze naučene težine mreže", "bvlc_googlenet.caffemodel", "čuva težine naučene treniranjem"],
      ["je opisana arhitektura mreže (slojevi i njihovi parametri)", "bvlc_googlenet.prototxt", "je tekstualni opis slojeva"],
    ]);
    return {
      tekst: `<p>Dat je deo koda za inicijalizaciju GoogLeNet konvolucione neuronske mreže za klasifikaciju slika:</p>
        ${kod(fajlovi.map((f, i) => `file${i + 1} = "${f}"`).join("\n") + `\nrows = open(${gde("synset_words.txt")}).read().strip().split("\\n")\nclasses = [r[r.find(" ") + 1:].split(",")[0] for r in rows]\nnet = cv.dnn.readNetFromCaffe(${gde("bvlc_googlenet.prototxt")}, ${gde("bvlc_googlenet.caffemodel")})`)}
        <p>U kom fajlu ${pitanje}?</p>`,
      tacna: op(gde(ime)), pogresne: [1, 2, 3, 4].map((i) => op(`file${i}`)), nijedan: false,
      objasnjenje: `<p><b>${gde(ime)}</b>: ${c(ime)} ${zasto}. ${c("readNetFromCaffe")} prvo prima .prototxt (arhitektura), pa .caffemodel (težine).</p>`,
    };
  },
  "gn-224": () => ({
    tekst: `<p>Dat je deo koda:</p>${kod("blob = cv.dnn.blobFromImage(img, 1, (224, 224), (104, 117, 123))")}<p>Na osnovu čega je određena vrednost (224, 224)?</p>`,
    tacna: op("GoogLeNet očekuje na ulazu sliku dimenzija 224x224"), nijedan: false,
    pogresne: [op("Vrednost može biti proizvoljna"), op("Vrednost 224 je stepen dvojke"), op("Na osnovu parametra (104, 117, 123): 224 = 104 + 117 + 3")],
    objasnjenje: "<p>Mreža ima fiksnu veličinu ulaza, pa se svaka slika svodi na <b>224x224</b>. 224 nije stepen dvojke (to su 128 i 256).</p>",
  }),
  "gn-mean": () => ({
    tekst: `<p>Dat je deo koda:</p>${kod("blob = cv.dnn.blobFromImage(img, 1, (224, 224), (104, 117, 123))")}<p>Šta predstavlja vrednost (104, 117, 123)?</p>`,
    tacna: op("Srednje vrednosti kanala B, G i R, koje se oduzimaju od piksela"), nijedan: false,
    pogresne: [op("Boju kojom se dopunjuju ivice slike"), op("Pragove za detekciju objekata po kanalima"), op("Faktore kojima se množe kanali slike"), op("Dimenzije kernela u prva tri sloja")],
    objasnjenje: "<p>To je srednja boja skupa na kom je mreža trenirana. Oduzima se od svakog piksela da bi ulaz bio normalizovan kao pri treniranju. Redosled je BGR, kao u OpenCV-u.</p>",
  }),
  "gn-piksel"(rnd) {
    const p = [ceo(rnd, 0, 25) * 10, ceo(rnd, 0, 25) * 10, ceo(rnd, 0, 25) * 10], m = [104, 117, 123];
    const f = (a) => op(`(${a.join(", ")})`);
    return {
      podaci: { p },
      tekst: `<p>Cela slika je jedne boje, sa BGR vrednošću <b>(${p.join(", ")})</b>. Koje će vrednosti imati piksel u blob-u, redom po kanalima?</p>${kod("blob = cv.dnn.blobFromImage(img, 1, (224, 224), (104, 117, 123))")}`,
      tacna: f(p.map((v, i) => v - m[i])),
      pogresne: [f(p.map((v, i) => v + m[i])), f(p.map((v, i) => Math.max(0, v - m[i]))), f(p.map((v, i) => p[2 - i] - m[i])), f(p), f(p.map((v, i) => m[i] - v))],
      objasnjenje: `<p>Od svakog kanala se oduzme srednja vrednost: (${p.map((v, i) => `${v} − ${m[i]}`).join(", ")}). Rezultat je float, pa sme da bude negativan. ${c("swapRB")} je podrazumevano ${c("False")}, pa redosled ostaje BGR.</p>`,
    };
  },
  "gn-oblik"(rnd) {
    const n = jedan(rnd, [224, 224, 227, 300]), [W, H] = jedan(rnd, [[600, 400], [1280, 720], [640, 480]]);
    const f = (...a) => op(`(${a.join(", ")})`);
    return {
      podaci: { n },
      tekst: `<p>Slika ${c("img")} u boji ima širinu ${W} i visinu ${H}. Koju vrednost će imati ${c("blob.shape")}?</p>${kod(`blob = cv.dnn.blobFromImage(img, 1, (${n}, ${n}), (104, 117, 123))`)}`,
      tacna: f(1, 3, n, n), pogresne: [f(n, n, 3), f(1, n, n, 3), f(1, 3, H, W), f(3, n, n)],
      objasnjenje: `<p>Blob je NCHW: 1 slika, 3 kanala, visina ${n}, širina ${n}. Veličina originala nije važna, jer se slika svede na ${n}x${n}.</p>`,
    };
  },
  "gn-izlaz": () => ({
    tekst: "<p>Cilj GoogLeNet mreže je klasifikacija slike koja se dovodi na ulaz. Šta možemo reći za izlazne vrednosti GoogLeNet mreže?</p>",
    tacna: op("GoogLeNet ima 1000 izlaznih vrednosti, svaka u rasponu 0.0 .. 1.0 zavisno od verovatnoće klase. Vrednosti je potrebno naknadno sortirati po verovatnoći."), nijedan: false,
    pogresne: [op("GoogLeNet ima 1000 izlaznih vrednosti, svaka u rasponu 0.0 .. 1.0 zavisno od verovatnoće klase. Vrednosti su automatski već sortirane po verovatnoći u opadajućem redosledu."),
      op("GoogLeNet ima tačno 5 izlaza, zato što vraća 5 klasa sa najvećom verovatnoćom."), op("GoogLeNet ima jedan izlaz čija je vrednost jednaka indeksu prepoznate klase.")],
    objasnjenje: `<p>Izlaz ima 1000 verovatnoća, po jednu za svaku ILSVRC klasu, poređanih po <b>indeksu klase</b>. Zato kod posle radi ${c("np.argsort(preds[0])[::-1][:5]")}.</p>`,
  }),
  "gn-zbir"(rnd) {
    const sve = rnd() < 0.4;
    return {
      sansa: 0, podaci: { sve },
      tekst: `<p>Dat je sledeći kod:</p>${kod(`idxs = np.argsort(preds[0])[::-1]${sve ? "" : "[:5]"}\nzbir = 0\nfor idx in idxs:\n    zbir += preds[0][idx]`)}<p>Ako su ${c("preds")} verovatnoće iz konvolucione neuronske mreže sa 1000 klasa, koji broj će se nalaziti u promenljivoj ${c("zbir")}? (Greška zaokruživanja se zanemaruje.)</p>`,
      tacna: sve ? op("1") : op(NIJEDAN), pogresne: [op("99"), op("0.99"), op("1"), op("100")], najvise: 5, nijedan: sve,
      objasnjenje: sve
        ? "<p>Petlja prolazi kroz <b>sve</b> klase, a softmax daje verovatnoće čiji je zbir <b>1</b>.</p>"
        : "<p>Zbir <b>svih</b> 1000 verovatnoća je 1, a ovde se sabira samo 5 najvećih. Taj zbir zavisi od slike i ne može da se zna unapred.</p>",
    };
  },
  "gn-argsort"(rnd) {
    const v = mesaj(rnd, [0.02, 0.05, 0.08, 0.15, 0.25, 0.45]), n = ceo(rnd, 2, 3);
    const rast = v.map((_, i) => i).sort((a, b) => v[a] - v[b]), op_ = rast.slice().reverse();
    const f = (a) => op(`[${a.join(", ")}]`);
    return {
      podaci: { v, n },
      tekst: `<p>Šta će se nalaziti u promenljivoj ${c("idxs")}?</p>${kod(`preds = np.array([[${v.join(", ")}]])\nidxs = np.argsort(preds[0])[::-1][:${n}]`)}`,
      tacna: f(op_.slice(0, n)), pogresne: [f(rast.slice(0, n)), f(op_.slice(0, n).map((i) => v[i])), f(rast.slice(-n)), f(op_.slice(0, n).map((i) => i + 1))],
      objasnjenje: `<p>${c("argsort")} vraća <b>indekse</b> po rastućoj vrednosti, ${c("[::-1]")} ih obrne, a ${c(`[:${n}]`)} uzme prvih ${n}. Najveće vrednosti su ${op_.slice(0, n).map((i) => `${v[i]} (indeks ${i})`).join(", ")}.</p>`,
    };
  },
  "gn-klasa"(rnd) {
    const [oznaka, ostalo] = jedan(rnd, [["n01440764", ["tench", "Tinca tinca"]], ["n01443537", ["goldfish", "Carassius auratus"]], ["n01484850", ["great white shark", "white shark", "man-eater"]]]);
    const r = `${oznaka} ${ostalo.join(", ")}`;
    return {
      podaci: { r },
      tekst: `<p>Jedan red fajla ${c("synset_words.txt")} glasi:</p>${kod(r)}<p>Šta će se za taj red naći u listi ${c("classes")}?</p>${kod('classes = [r[r.find(" ") + 1:].split(",")[0] for r in rows]')}`,
      tacna: op(ostalo[0]), pogresne: [op(oznaka), op(ostalo.join(", ")), op(ostalo[1]), op(`${oznaka} ${ostalo[0]}`)],
      objasnjenje: `<p>${c('r[r.find(" ") + 1:]')} odbaci sve do prvog razmaka (oznaku ${oznaka}), a ${c('split(",")[0]')} uzme deo pre prvog zareza: <b>${ostalo[0]}</b>.</p>`,
    };
  },
};
function pitanjeGooglenet(rnd, vrsta) {
  const v = vrsta || jedan(rnd, Object.keys(GOOGLENET));
  return sklopi(rnd, { vrsta: v, ...GOOGLENET[v](rnd) });
}

// --- 9. aktivacione funkcije ---
const e_ = (s) => `<i>e</i><sup>${s}</sup>`, x_ = "<i>x</i>";
const AKT = {
  linearna: { ime: "linearnu aktivacionu funkciju", html: x_, f: (x) => x, opis: "Izlaz je isti kao ulaz." },
  relu: { ime: "Rectified Linear Unit (ReLU)", html: `max(0, ${x_})`, f: (x) => Math.max(0, x), opis: "Negativno postaje 0, pozitivno se ne menja." },
  sigmoid: { ime: "sigmoidalnu (logističku) funkciju", html: razlomak("1", `1 + ${e_("−x")}`), f: (x) => 1 / (1 + Math.exp(-x)), opis: "Izlaz je između 0 i 1, a u nuli je 0.5." },
  tanh: { ime: "hiperbolički tangens (tanh)", html: razlomak(`${e_("x")} − ${e_("−x")}`, `${e_("x")} + ${e_("−x")}`), f: Math.tanh, opis: "Izlaz je između −1 i 1, a u nuli je 0." },
  leaky: { ime: "Leaky ReLU", html: `max(0.1${x_}, ${x_})`, f: (x) => Math.max(0.1 * x, x), opis: "Kao ReLU, ali negativan ulaz daje mali negativan izlaz umesto 0." },
};
function pitanjeAktivacija(rnd) {
  const kljucevi = Object.keys(AKT), k = jedan(rnd, kljucevi), a = AKT[k];
  const formula = (n) => op(n, `<i>f</i>(${x_}) = ${AKT[n].html}`);
  const ostale = mesaj(rnd, kljucevi.filter((n) => n !== k));
  if (rnd() < 0.55) {
    return sklopi(rnd, {
      vrsta: `akt-formula-${k}`, podaci: { k },
      tekst: `<p>Koja od sledećih formula predstavlja <b>${a.ime}</b>?</p>`,
      tacna: formula(k), pogresne: ostale.map(formula),
      objasnjenje: `<p><i>f</i>(${x_}) = ${a.html}. ${a.opis}</p>`,
    });
  }
  const x = jedan(rnd, [-10, -5, -3, -2, 0, 2, 3, 5]), v = (n) => op(broj(n));
  return sklopi(rnd, {
    vrsta: `akt-vrednost-${k}`, podaci: { k, x },
    tekst: `<p>Neuron ima aktivacionu funkciju <i>f</i>(${x_}) = ${a.html}. Koliki je izlaz (zaokruženo na 4 decimale) za ${x_} = ${x}?</p>`,
    tacna: v(a.f(x)), pogresne: [...ostale.map((n) => v(AKT[n].f(x))), v(-x), v(1), v(0.5), v(-1), v(0), v(2)],
    objasnjenje: `<p>${a.opis} Za ${x_} = ${x} izlaz je <b>${broj(a.f(x))}</b>.</p>`,
  });
}

// --- 10. parametri YOLO mreže ---
// NMS: okviri po opadajućoj pouzdanosti; okvir otpada ako se sa već zadržanim preklapa više od praga.
function nms(okviri, preklop, prag) {
  const ostaju = [];
  for (const o of okviri.slice().sort((p, q) => q.s - p.s)) {
    if (ostaju.every((z) => (preklop[[z.ime, o.ime].sort().join("")] || 0) <= prag)) ostaju.push(o);
  }
  return ostaju.map((o) => o.ime).sort();
}
const YOLO = {
  "yolo-conf"(rnd) {
    const skor = mesaj(rnd, [0.95, 0.91, 0.84, 0.72, 0.62, 0.47, 0.38, 0.28, 0.19, 0.12]).slice(0, 6);
    const d = skor.map((s) => ({ s, k: jedan(rnd, [0, 0, 1, 2, 2]) }));
    const conf = jedan(rnd, [0.08, 0.25, 0.35, 0.5, 0.8]), klase = jedan(rnd, [[0], [2], [0, 1], [0, 2]]);
    const t = d.filter((o) => o.s > conf && klase.includes(o.k)).length;
    return {
      podaci: { d, conf, klase },
      tekst: `<p>Mreža je na slici našla sledeće objekte (klasa, pouzdanost), i nijedna dva se ne preklapaju:</p>${kod(d.map((o) => `(${o.k}, ${o.s})`).join("\n"))}<p>Koliko okvira vraća poziv ${c(`model.predict(img, classes=[${klase.join(", ")}], conf=${conf})`)}?</p>`,
      tacna: op(t), pogresne: mesaj(rnd, [op(d.filter((o) => o.s > conf).length), op(d.filter((o) => klase.includes(o.k)).length), op(6), op(6 - t)]).concat([t + 1, t + 2, t + 3, t + 4].map((n) => op(n))),
      objasnjenje: `<p>Okvir ostaje ako mu je klasa u [${klase.join(", ")}] <b>i</b> pouzdanost veća od ${conf}. Ostaje: ${d.filter((o) => o.s > conf && klase.includes(o.k)).map((o) => `(${o.k}, ${o.s})`).join(", ") || "ništa"}, ukupno <b>${t}</b>.</p>`,
    };
  },
  "yolo-nms"(rnd) {
    const s = mesaj(rnd, [0.92, 0.88, 0.75]), okviri = ["A", "B", "C"].map((ime, i) => ({ ime, s: s[i] }));
    const preklop = { AB: jedan(rnd, [0.85, 0.55, 0.3]), AC: jedan(rnd, [0.62, 0.45, 0.1]), BC: jedan(rnd, [0.78, 0.35, 0.05]) };
    const prag = jedan(rnd, [0.2, 0.4, 0.5, 0.7, 0.9]), t = nms(okviri, preklop, prag);
    const o = (a) => op(a.join(", "));
    return {
      podaci: { okviri, preklop, prag },
      tekst: `<p>Pre NMS-a (Non-Maximum Suppression) mreža ima tri okvira iste klase, sa pouzdanostima A = ${s[0]}, B = ${s[1]}, C = ${s[2]}. Preklapanja su IoU(A,B) = ${preklop.AB}, IoU(A,C) = ${preklop.AC}, IoU(B,C) = ${preklop.BC}. Koji okviri ostaju posle NMS-a sa pragom <b>iou=${prag}</b>?</p>`,
      tacna: o(t), pogresne: mesaj(rnd, [["A"], ["B"], ["C"], ["A", "B"], ["A", "C"], ["B", "C"], ["A", "B", "C"]]).map(o),
      objasnjenje: `<p>NMS uzima okvir najveće pouzdanosti i briše sve čiji je IoU sa njim veći od praga ${prag}, pa ponavlja za preostale. Redosled je ${okviri.slice().sort((p, q) => q.s - p.s).map((z) => z.ime).join(", ")}, a ostaje <b>${t.join(", ")}</b>. Već obrisan okvir ne briše druge.</p>`,
    };
  },
  "yolo-iou-smer": () => ({
    tekst: `<p>Kod mreže koja koristi NMS, šta se dešava kada <b>povećamo</b> parametar ${c("iou")} u pozivu ${c("model.predict")}?</p>`,
    tacna: op("Ostaje više okvira koji se preklapaju, pa jedan objekat može dobiti duple okvire"), nijedan: false,
    pogresne: [op("Briše se više okvira, pa dva bliska objekta mogu da se spoje u jedan"), op("Odbacuju se okviri sa malom pouzdanošću"), op("Ulazna slika se obrađuje u većoj rezoluciji")],
    objasnjenje: "<p>Okvir se briše tek kad je preklapanje <b>veće</b> od praga. Veći prag znači ređe brisanje: dobro za gužvu, ali uz rizik duplih okvira.</p>",
  }),
  "yolo-conf-smer"(rnd) {
    const vece = rnd() < 0.5;
    const V = op("Manje lažnih detekcija, ali više promašenih objekata"), M = op("Više detektovanih objekata, ali i više lažnih detekcija");
    return {
      tekst: `<p>Šta je očekivana posledica kada parametar ${c("conf")} <b>${vece ? "povećamo sa 0.25 na 0.8" : "smanjimo sa 0.25 na 0.08"}</b>?</p>`,
      tacna: vece ? V : M, pogresne: [vece ? M : V, op("Isti okviri, samo se brže računaju"), op("Svaki objekat dobija novi ID u svakom frejmu")], nijedan: false,
      objasnjenje: `<p>${c("conf")} je najmanja pouzdanost da bi detekcija ostala. ${vece ? "Visok prag propušta samo sigurne detekcije." : "Nizak prag propušta i nesigurne detekcije, i prave i lažne."}</p>`,
    };
  },
  "yolo-persist": () => ({
    tekst: `<p>Video se obrađuje frejm po frejm:</p>${kod("while True:\n    ok, frame = cap.read()\n    if not ok:\n        break\n    results = model.track(frame, persist=True)")}<p>Čemu služi ${c("persist=True")}?</p>`,
    tacna: op("Tracker pamti prethodne frejmove, pa isti objekat zadržava ID"), nijedan: false,
    pogresne: [op("Rezultati se trajno čuvaju na disku"), op("Zadržavaju se i detekcije male pouzdanosti"), op("Model se ne učitava ponovo za svaki frejm")],
    objasnjenje: `<p>Svaki poziv dobija samo jedan frejm. Sa ${c("persist=False")} tracker u svakom pozivu kreće ispočetka i ID-eve ponovo broji od 1, pa isti broj ne znači isti objekat.</p>`,
  }),
  "yolo-track": () => ({
    tekst: `<p>U čemu je razlika između ${c("model.predict")} i ${c("model.track")}?</p>`,
    tacna: op("predict daje okvire po slici, a track ih još povezuje kroz frejmove i dodeljuje ID"), nijedan: false,
    pogresne: [op("predict radi samo nad slikama, a track samo nad video fajlovima"), op("track daje i smer kretanja svakog objekta"), op("track ne koristi neuronsku mrežu, već samo Kalmanov filter")],
    objasnjenje: "<p>track = detekcija + praćenje (npr. ByteTrack). Smer ne daje: u Lab 4 ga računamo sami, iz položaja istog ID-a kroz frejmove.</p>",
  }),
  "yolo-imgsz": () => ({
    tekst: `<p>Na snimku ulice daleki automobili su široki dvadesetak piksela i mreža ih ne nalazi. Koju izmenu ima najviše smisla probati prvo?</p>`,
    tacna: op("Povećati imgsz, npr. sa 640 na 1280"), nijedan: false,
    pogresne: [op("Smanjiti imgsz, npr. sa 640 na 320"), op("Povećati conf, npr. sa 0.25 na 0.8"), op("Postaviti persist=False")],
    objasnjenje: "<p>Slika se pre mreže svodi na imgsz. Na manjoj veličini mali objekti nestanu. Na snimku iz Lab 4, sa 640 na 1280 broj automobila po frejmu je porastao sa 26,6 na 46,7. Cena je sporiji rad.</p>",
  }),
  "yolo-id"(rnd) {
    const izbor = mesaj(rnd, [0, 1, 2, 3, 5, 7, 9]), trazi = izbor.slice(0, 2).sort((a, b) => a - b);
    const f = (a) => op(`classes=[${a.join(", ")}]`, c(`classes=[${a.join(", ")}]`));
    const par = (i, j) => f([izbor[i], izbor[j]].sort((a, b) => a - b));
    return {
      podaci: { trazi },
      tekst: `<p>Mreža je trenirana na skupu COCO. Koji argument zadržava samo sledeće klase: <b>${trazi.map((i) => COCO[i]).join(" i ")}</b>?</p>`,
      tacna: f(trazi), pogresne: [par(0, 2), par(1, 3), par(2, 3), par(4, 5)],
      objasnjenje: `<p>COCO brojevi: ${imenaKlasa([0, 1, 2, 3, 5, 7, 9])}.</p>`,
    };
  },
};
function pitanjeYolo(rnd, vrsta) {
  const v = vrsta || jedan(rnd, [...Object.keys(YOLO), "yolo-conf", "yolo-nms", "yolo-nms"]);
  return sklopi(rnd, { vrsta: v, ...YOLO[v](rnd) });
}

const OBLASTI = [
  { id: "pooling", ime: "Pooling", opis: "Max, Min, Avg, Median", novo: pitanjePooling },
  { id: "iou", ime: "IoU", opis: "preklapanje dva okvira", novo: pitanjeIou },
  { id: "klase", ime: "Klase na slici", opis: "šta ostaje za classes=[…]", novo: pitanjeKlase },
  { id: "konvolucija", ime: "Veličina izlaza", opis: "kernel, stride, padding", novo: pitanjeKonvolucija },
  { id: "smer", ime: "Smer kretanja", opis: "formula, tačke, ka kameri ili od nje", novo: pitanjeSmer },
  { id: "yolo", ime: "YOLO parametri", opis: "conf, iou, persist, imgsz", novo: pitanjeYolo },
  { id: "prozor", ime: "Klizni prozor", opis: "broj poziva net.forward()", novo: pitanjeProzor },
  { id: "region", ime: "Isecanje regiona", opis: "img[y1:y2, x1:x2]", novo: pitanjeRegion },
  { id: "googlenet", ime: "GoogLeNet", opis: "blob, izlaz mreže, argsort", novo: pitanjeGooglenet },
  { id: "aktivacije", ime: "Aktivacije", opis: "linearna, ReLU, sigmoid, tanh", novo: pitanjeAktivacija },
];
// [oblast, vrsta]; vrsta je zadata samo tamo gde kviz ima baš to pitanje.
const TESTOVI = {
  novi: { ime: "Novi test", opis: "5 pitanja kao u VidLab4Pitanja.pdf: pooling, IoU, klase, konvolucija, smer",
    sastav: [["pooling"], ["iou"], ["klase"], ["konvolucija"], ["smer"]] },
  stari: { ime: "Stari test", opis: "5 pitanja kao u rvid_kviz4_mm.pdf: GoogLeNet, klizni prozor, isecanje",
    sastav: [["googlenet", "gn-fajl"], ["region"], ["prozor"], ["googlenet", "gn-224"], ["googlenet", "gn-izlaz"]] },
  sve: { ime: "Sve oblasti", opis: "10 pitanja, po jedno iz svake oblasti", sastav: OBLASTI.map((o) => [o.id]) },
};

function novo(oblast, rnd, vrsta) {
  const q = OBLASTI.find((o) => o.id === oblast).novo(rnd || Math.random, vrsta);
  q.oblast = oblast;
  return q;
}
const test = (id, rnd) => TESTOVI[id].sastav.map(([o, v]) => novo(o, rnd, v));

const izvoz = { OBLASTI, TESTOVI, NIJEDAN, GOOGLENET, YOLO, DETEKCIJE, generator, novo, test,
  racun: { pooling, iou, izlazKonv, pozicija, regioni, nms } };
if (typeof module !== "undefined") module.exports = izvoz; else koren.Pitanja = izvoz;
})(typeof window !== "undefined" ? window : globalThis);
