// out/skripta.src.html -> (KaTeX) -> out/skripta.html -> (Chrome, 2 prolaza zbog sadržaja) -> out/skripta.pdf
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const katex = require("katex");
const puppeteer = require("puppeteer-core");

const B = __dirname;
const OUT = path.join(B, "out");

function copyDir(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const f of fs.readdirSync(src)) {
    const s = path.join(src, f), d = path.join(dst, f);
    if (fs.statSync(s).isDirectory()) copyDir(s, d); else fs.copyFileSync(s, d);
  }
}

const dekod = (s) => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");

function renderMath(html) {
  const opts = (display) => ({ displayMode: display, throwOnError: true, strict: "ignore", output: "html" });
  // (?:(?!<\/M>)[\s\S])* = bilo šta, ali ne preko kraja ovog izraza
  html = html.replace(/<M>((?:(?!<\/M>)[\s\S])*)<\/M>/g, (_, tex) =>
    `<div class="math-display">${katex.renderToString(dekod(tex.trim()), opts(true))}</div>`);
  // inline matematika; interpunkcija odmah iza nje ne sme da se prelomi u novi red
  html = html.replace(/(\(?)<m>((?:(?!<\/m>)[\s\S])*)<\/m>([.,:;)!?]*)/g, (_, pre, tex, p) => {
    const k = katex.renderToString(dekod(tex.trim()), opts(false));
    return pre || p ? `<span class="nobr">${pre}${k}${p}</span>` : k;
  });
  if (/<\/?[mM]>/.test(html)) throw new Error("ostala neobrađena matematika");
  return html;
}

const norm = (s) => s.replace(/\s+/g, " ").trim();

async function main() {
  // resursi
  const kdist = path.join(B, "node_modules", "katex", "dist");
  fs.mkdirSync(path.join(OUT, "katex"), { recursive: true });
  fs.copyFileSync(path.join(kdist, "katex.min.css"), path.join(OUT, "katex", "katex.min.css"));
  copyDir(path.join(kdist, "fonts"), path.join(OUT, "katex", "fonts"));
  fs.copyFileSync(path.join(B, "style.css"), path.join(OUT, "style.css"));

  const src = fs.readFileSync(path.join(OUT, "skripta.src.html"), "utf8");
  fs.writeFileSync(path.join(OUT, "skripta.html"), renderMath(src));

  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome",
    headless: true,
    args: ["--allow-file-access-from-files", "--font-render-hinting=none"],
  });
  try {
    const page = await browser.newPage();
    page.on("console", (m) => console.log("[page]", m.text()));
    page.on("requestfailed", (r) => console.log("[requestfailed]", r.url()));
    await page.goto("file://" + path.join(OUT, "skripta.html"), { waitUntil: "load" });
    await page.evaluate(async () => { await document.fonts.ready; });
    // provera prelivanja u širini sadržaja A4 (210 - 2*14 mm = 182 mm = 688 px)
    await page.setViewport({ width: 688, height: 1000 });
    await page.emulateMediaType("print");
    await page.evaluate(async () => { await document.fonts.ready; });
    const prelivi = await page.evaluate(() => {
      const out = [];
      const W = document.documentElement.clientWidth;
      for (const el of document.querySelectorAll("body *")) {
        if (el.closest("svg")) continue;   // KaTeX SVG delovi su ionako isečeni svojim okvirom
        const r = el.getBoundingClientRect();
        if (r.width && r.right > W + 0.5) out.push(`van strane (+${(r.right - W).toFixed(1)}px): <${el.tagName.toLowerCase()} class="${el.className}"> ${el.textContent.slice(0, 50)}`);
        if ((el.matches("pre, .katex-display, td, .card, .box") ) && el.scrollWidth > el.clientWidth + 1)
          out.push(`odsečeno (+${el.scrollWidth - el.clientWidth}px): <${el.tagName.toLowerCase()} class="${el.className}"> ${el.textContent.slice(0, 50)}`);
      }
      return out;
    });
    if (prelivi.length) { console.log("PRELIVANJE:\n  " + prelivi.slice(0, 30).join("\n  ")); }

    // sadržaj (TOC) iz naslova
    const naslovi = await page.evaluate(() => {
      const toc = document.getElementById("toc");
      const ol = document.createElement("ol");
      const lista = [];
      for (const h of document.querySelectorAll("h1.ch, h2[id]")) {
        const num = h.querySelector(".num")?.textContent.trim() || "";
        const clone = h.cloneNode(true);
        clone.querySelectorAll(".num, small").forEach((e) => e.remove());
        const title = clone.textContent.replace(/\s+/g, " ").trim();
        const li = document.createElement("li");
        li.className = h.tagName === "H1" ? "ch" : "sec";
        li.innerHTML = `<a href="#${h.id}"><span class="n">${num}</span><span class="tt"></span><span class="dots"></span><span class="pg">00</span></a>`;
        li.querySelector(".tt").textContent = title;
        li.dataset.target = h.id;
        ol.appendChild(li);
        lista.push({ id: h.id, num, title });
      }
      toc.appendChild(ol);
      return lista;
    });

    const pdfOpts = { preferCSSPageSize: true, printBackground: true, outline: true, tagged: true, timeout: 180000 };
    const pass1 = path.join(OUT, "pass1.pdf");
    fs.writeFileSync(pass1, await page.pdf(pdfOpts));

    const nadjiStrane = (pdfPath) => {
      const txt = execFileSync("pdftotext", ["-layout", pdfPath, "-"], { encoding: "utf8", maxBuffer: 64 << 20 });
      const strane = txt.split("\f").map(norm);
      const mapa = {};
      let p = 1; // strana 0 je naslovna sa sadržajem
      for (const h of naslovi) {
        const reci = h.title.split(" ").slice(0, 3).join(" ");
        const kljuc = norm((h.num ? h.num + " " : "") + reci);
        let i = p;
        while (i < strane.length && !strane[i].includes(kljuc)) i++;
        if (i >= strane.length) throw new Error("nije nađen naslov: " + kljuc);
        mapa[h.id] = i + 1;
        p = i;
      }
      return { mapa, ukupno: strane.filter((s) => s.length).length };
    };

    const r1 = nadjiStrane(pass1);
    await page.evaluate((mapa) => {
      for (const [id, pg] of Object.entries(mapa))
        document.querySelector(`#toc li[data-target="${id}"] .pg`).textContent = pg;
    }, r1.mapa);
    const finalPdf = path.join(OUT, "skripta.pdf");
    fs.writeFileSync(finalPdf, await page.pdf(pdfOpts));
    const r2 = nadjiStrane(finalPdf);
    const razlika = Object.keys(r1.mapa).filter((k) => r1.mapa[k] !== r2.mapa[k]);
    if (razlika.length) throw new Error("strane su se pomerile posle upisa sadržaja: " + razlika.join(", "));
    console.log("strana:", r2.ukupno);
    console.log(naslovi.map((h) => `${String(r2.mapa[h.id]).padStart(2)}  ${h.num} ${h.title}`).join("\n"));
  } finally {
    await browser.close();
  }
}

main().catch((e) => { console.error(e); process.exit(1); });
