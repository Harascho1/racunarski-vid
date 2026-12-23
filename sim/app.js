// Interfejs kviza: početna, test (ocena na kraju) i vežbanje (odgovor odmah).
(() => {
"use strict";
const P = window.Pitanja;
const glavno = document.getElementById("glavno"), stanje = document.getElementById("stanje");
const SLOVA = "abcdefgh", KLJUC = "lab4-kviz-uspeh";
let naTaster = null;   // šta radi tastatura na trenutnoj strani

// Uspeh po oblasti: {oblast: [tačno, ukupno]}. Ako pregledač ne da čuvanje, važi do zatvaranja.
let uspeh = {};
try { uspeh = JSON.parse(localStorage.getItem(KLJUC)) || {}; } catch { /* bez čuvanja */ }
function sacuvaj() { try { localStorage.setItem(KLJUC, JSON.stringify(uspeh)); } catch { /* bez čuvanja */ } }
function upisi(oblast, tacno) {
  const u = uspeh[oblast] || (uspeh[oblast] = [0, 0]);
  u[0] += tacno ? 1 : 0; u[1]++;
  sacuvaj();
}

function el(tag, klasa, html) {
  const e = document.createElement(tag);
  if (klasa) e.className = klasa;
  if (html !== undefined) e.innerHTML = html;
  return e;
}
function dugme(tekst, klik, glavnoDugme) {
  const d = el("button", glavnoDugme ? "glavno" : "", tekst);
  d.type = "button"; d.onclick = klik;
  return d;
}
function strana(...delovi) { glavno.replaceChildren(...delovi); window.scrollTo(0, 0); }
const imeOblasti = (id) => P.OBLASTI.find((o) => o.id === id).ime;

// Karta jednog pitanja. naIzbor(i) se zove na svaki klik dok pitanje nije zaključano.
function karta(q, naslov, naIzbor) {
  const k = el("section", "pitanje" + (q.siroko ? " siroko" : ""));
  k.append(el("div", "naslov", naslov), el("div", "tekst", q.tekst));
  const lista = el("div", "opcije");
  const dugmad = q.opcije.map((o, i) => {
    const d = el("button", "opcija", `<span class="slovo">${SLOVA[i]}.</span><span class="sadrzaj">${o.html}</span><span class="znak"></span>`);
    d.type = "button"; d.setAttribute("aria-pressed", "false");
    d.onclick = () => izaberi(i);
    lista.append(d);
    return d;
  });
  k.append(lista);
  let izabrano = null;
  function izaberi(i) {
    if (!dugmad[i] || dugmad[i].disabled) return;
    izabrano = i;
    dugmad.forEach((d, j) => d.setAttribute("aria-pressed", String(j === i)));
    naIzbor(i);
  }
  function otkrij() {
    dugmad.forEach((d, i) => {
      d.disabled = true;
      const znak = d.querySelector(".znak");
      if (i === q.tacno) { d.classList.add("tacna"); znak.textContent = i === izabrano ? "Tačno" : "Tačan odgovor"; }
      else if (i === izabrano) { d.classList.add("pogresna"); znak.textContent = "Netačno"; }
    });
    let html = q.objasnjenje;
    if (q.opcije[q.tacno].k === P.NIJEDAN && q.resenje !== P.NIJEDAN) html += `<p>Tačan rezultat nije među ponuđenim. On je: ${q.resenje}</p>`;
    const o = el("div", "objasnjenje", html);
    if (izabrano === null) o.prepend(el("p", "tiho", "Ovo pitanje je ostalo bez odgovora."));
    k.append(o);
    return izabrano === q.tacno;
  }
  return { k, izaberi, otkrij };
}

function pocetna() {
  naTaster = null; stanje.textContent = "";
  const testovi = el("div", "izbor"), oblasti = el("div", "izbor");
  for (const [id, t] of Object.entries(P.TESTOVI)) {
    const d = el("button", "", `<b>${t.ime}</b><span>${t.opis}</span>`);
    d.onclick = () => test(id); testovi.append(d);
  }
  for (const o of P.OBLASTI) {
    const u = uspeh[o.id];
    const d = el("button", "", `<b>${o.ime}</b><span>${o.opis}</span><span class="uspeh">${u ? `tačno ${u[0]} od ${u[1]}` : "još nije vežbano"}</span>`);
    d.onclick = () => vezba(o.id); oblasti.append(d);
  }
  const delovi = [
    el("h1", "", "Kviz za Lab 4"),
    el("p", "tiho", "Oblici pitanja su sa ranijih kvizova, a brojevi su svaki put drugi."),
    el("h2", "", "Test"), testovi,
    el("h2", "", "Vežbanje po oblastima"), oblasti,
  ];
  if (Object.keys(uspeh).length) {
    const a = el("div", "akcije"); a.style.marginTop = "24px";
    a.append(dugme("Obriši uspeh", () => { uspeh = {}; sacuvaj(); pocetna(); }));
    delovi.push(a);
  }
  strana(...delovi);
}

function test(id) {
  naTaster = null;
  const pitanja = P.test(id), odgovoreno = new Set();
  const osvezi = () => { stanje.textContent = `odgovoreno ${odgovoreno.size} od ${pitanja.length}`; };
  const karte = pitanja.map((q, i) => karta(q, `Pitanje ${i + 1}`, () => { odgovoreno.add(i); osvezi(); }));
  const vrh = el("div", "rezultat"), akcije = el("div", "akcije");
  vrh.append(el("h1", "", P.TESTOVI[id].ime));
  akcije.append(dugme("Predaj test", () => {
    let tacnih = 0;
    karte.forEach((k, i) => { const t = k.otkrij(); if (t) tacnih++; upisi(pitanja[i].oblast, t); });
    const ispod = el("p", "", `Tačno ${tacnih} od ${pitanja.length} (${Math.round((100 * tacnih) / pitanja.length)}%). Objašnjenja su ispod svakog pitanja.`);
    vrh.append(ispod);
    stanje.textContent = `tačno ${tacnih} od ${pitanja.length}`;
    akcije.replaceChildren(dugme("Novi pokušaj", () => test(id), true), dugme("Početna", pocetna));
    window.scrollTo(0, 0);
  }, true));
  strana(vrh, ...karte.map((k) => k.k), akcije);
  osvezi();
}

function vezba(oblast) {
  let tacnih = 0, ukupno = 0, prethodno = "";
  function sledece() {
    let q, pokusaj = 0;
    do q = P.novo(oblast); while (q.tekst === prethodno && ++pokusaj < 20);   // ne isto dvaput zaredom
    prethodno = q.tekst;
    const akcije = el("div", "akcije");
    const k = karta(q, imeOblasti(oblast), () => {
      const t = k.otkrij();
      ukupno++; if (t) tacnih++;
      upisi(oblast, t); osvezi();
      const d = dugme("Sledeće pitanje", sledece, true);
      akcije.prepend(d);
      naTaster = (e) => { if (e.key === "Enter" && e.target.tagName !== "BUTTON") sledece(); };
    });
    akcije.append(dugme("Početna", pocetna), el("span", "sitno", "Tasteri: a–f za odgovor, Enter za sledeće."));
    naTaster = (e) => { const i = SLOVA.indexOf(e.key.toLowerCase()); if (e.key.length === 1 && i >= 0) k.izaberi(i); };
    strana(k.k, akcije);
  }
  const osvezi = () => { stanje.textContent = `tačno ${tacnih} od ${ukupno}`; };
  osvezi(); sledece();
}

document.addEventListener("keydown", (e) => { if (naTaster && !e.ctrlKey && !e.metaKey && !e.altKey) naTaster(e); });
document.getElementById("pocetna").onclick = (e) => { e.preventDefault(); pocetna(); };
pocetna();
})();
