const fs = require("fs");
const path = require("path");

// Subsetting reproducible de las fuentes auto-hospedadas del sitio.
// No corre en CI: necesita red y npm. Se documenta para que el subset sea regenerable.
//
//   cd portfolio
//   npm i subset-font@2.10.0            # trae harfbuzz + brotli, sin binarios del sistema
//   node verify/build_fonts.js          # escribe en assets/fonts/
//
// Entradas (se descargan a .fontsrc/ si faltan):
//   - Iosevka latin 400/700 desde @fontsource/iosevka (OFL-1.1)
//   - Hack Nerd Font Mono 400/700 desde el release Hack.tar.xz de nerd-fonts (OFL-1.1 + glyphs
//     de powerline), que es la base parchada de "hack-nerd-fonts"
//
// El charset es la union de: los caracteres que ya usa index.html + latín básico/acento +
// puntuación, monedas, flechas, formas geometricas y los separadores de powerline (U+E0B0..) que
// usa Nerd Fonts. Si aggregate texto nuevo con glifos raros, regenere.

const ROOT = path.resolve(__dirname, "..");
const CACHE = path.join(ROOT, ".fontsrc");
const OUT = path.join(ROOT, "assets", "fonts");

const SOURCES = {
  "iosevka-latin-400.woff2": "https://cdn.jsdelivr.net/npm/@fontsource/iosevka@5.3.0/files/iosevka-latin-400-normal.woff2",
  "iosevka-latin-700.woff2": "https://cdn.jsdelivr.net/npm/@fontsource/iosevka@5.3.0/files/iosevka-latin-700-normal.woff2",
  "HackNerdFontMono-Regular.ttf": null, // viene de Hack.tar.xz de nerd-fonts, ver ensureHack()
  "HackNerdFontMono-Bold.ttf": null,
};
const HACK_TARBALL = "https://github.com/ryanoasis/nerd-fonts/releases/download/v3.5.1/Hack.tar.xz";

const range = (a, b) =>
  Array.from({ length: b - a + 1 }, (_, i) => String.fromCodePoint(a + i)).join("");

function charset() {
  const used = [...new Set(fs.readFileSync(path.join(ROOT, "index.html"), "utf8"))].join("");
  const common =
    range(0x20, 0x7e) +
    range(0xa0, 0x17f) +
    range(0x2000, 0x206f) +
    range(0x20a0, 0x20cf) +
    range(0x2190, 0x21ff) +
    range(0x25a0, 0x25ff) +
    "\u2713\u2714\u2026\u2192\u2190\u2191\u2193";
  const powerline = range(0xe0b0, 0xe0d5);
  return { latin: used + common, mono: used + common + powerline };
}

async function fetch(url, dest) {
  if (fs.existsSync(dest)) return dest;
  fs.mkdirSync(CACHE, { recursive: true });
  const r = await fetch(url);
  if (!r.ok) throw new Error(`descarga fallida ${url}: HTTP ${r.status}`);
  fs.writeFileSync(dest, Buffer.from(await r.arrayBuffer()));
  return dest;
}

async function ensureHack() {
  const reg = path.join(CACHE, "HackNerdFontMono-Regular.ttf");
  const bold = path.join(CACHE, "HackNerdFontMono-Bold.ttf");
  if (fs.existsSync(reg) && fs.existsSync(bold)) return [reg, bold];
  const tar = await fetch(HACK_TARBALL, path.join(CACHE, "Hack.tar.xz"));
  const { execFileSync } = require("child_process");
  for (const name of ["HackNerdFontMono-Regular.ttf", "HackNerdFontMono-Bold.ttf"]) {
    if (!fs.existsSync(path.join(CACHE, name))) {
      execFileSync("tar", ["-xJf", tar, "-C", CACHE, name], { stdio: "inherit" });
    }
  }
  return [reg, bold];
}

(async () => {
  const subsetFont = require("subset-font");
  const { latin, mono } = charset();
  fs.mkdirSync(OUT, { recursive: true });
  const jobs = [
    [await fetch(SOURCES["iosevka-latin-400.woff2"], path.join(CACHE, "iosevka-latin-400.woff2")), "iosevka-latin-400.woff2", latin],
    [await fetch(SOURCES["iosevka-latin-700.woff2"], path.join(CACHE, "iosevka-latin-700.woff2")), "iosevka-latin-700.woff2", latin],
  ];
  const [hackReg, hackBold] = await ensureHack();
  jobs.push([hackReg, "hack-nerd-mono-400.woff2", mono], [hackBold, "hack-nerd-mono-700.woff2", mono]);

  let total = 0;
  for (const [src, dst, text] of jobs) {
    const input = fs.readFileSync(src);
    const out = await subsetFont(input, text, { targetFormat: "woff2" });
    fs.writeFileSync(path.join(OUT, dst), out);
    total += out.length;
    console.log(`${dst}: ${Math.round(input.length / 1024)} KB -> ${Math.round(out.length / 1024)} KB`);
  }
  console.log(`total auto-hospedado: ${Math.round(total / 1024)} KB`);
})().catch((e) => {
  console.error("ERROR:", e.message);
  process.exit(1);
});
