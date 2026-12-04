#!/usr/bin/env python3
"""Chequeos del sitio: autocontenido, accesibilidad estructural y no-fuga de identificadores.

Corre sin red y sin dependencias. Las cajas de redacción de los certificados solo se miden si
existe el directorio de origen (../certificados-src), que NO forma parte del repo público; en su
ausencia el chequeo se informa como SKIP y no como paso.

Uso:  python3 verify/site_check.py        (exit 0 = todo verde)
"""
import html.parser
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Los PDF originales viven en el vault privado, fuera de este repo. Se leen solo si existen;
# GENTLE_CERT_SRC permite apuntarlos sin hardcodear la ruta de una máquina.
SRC = Path(os.environ.get("GENTLE_CERT_SRC", str(Path.home() / "vault-privado/certificados")))
ORIG = ROOT.parent / "certificados-src"
fails: list[str] = []
skips: list[str] = []


def check(cond: bool, label: str, detail: str = "") -> None:
    print(f"{'ok  ' if cond else 'FAIL'} {label}" + (f" — {detail}" if detail else ""))
    if not cond:
        fails.append(label)


# ---------- S7/S8: estructura y autocontenido ----------
VOID = set("area base br col embed hr img input link meta param source track wbr".split())


class Scan(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.mismatch: list[str] = []
        self.imgs: list[dict] = []
        self.anchors: list[str] = []
        self.ids: set[str] = set()
        self.local: list[str] = []
        self.external: list[tuple[str, str]] = []
        self.in_pre = 0

    def handle_starttag(self, tag, attrs):  # noqa: ANN001
        d = dict(attrs)
        if "id" in d:
            self.ids.add(d["id"])
        if tag == "img":
            self.imgs.append(d)
        if tag == "a" and d.get("href", "").startswith("#"):
            self.anchors.append(d["href"][1:])
        if tag == "pre":
            self.in_pre += 1
        for key in ("src", "href"):
            v = d.get(key, "")
            if v.startswith("./"):
                self.local.append(v)
            elif v.startswith(("http://", "https://")):
                self.external.append((tag, v))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "pre":
            self.in_pre = max(0, self.in_pre - 1)
        if tag in VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            self.mismatch.append(f"cierre desbalanceado </{tag}>")
        else:
            self.mismatch.append(f"cierre huérfano </{tag}>")


html_text = (ROOT / "index.html").read_text(encoding="utf-8")
scan = Scan()
scan.feed(html_text)
scan.close()
check(not scan.mismatch and not scan.stack, "S7 HTML balanceado",
      str(scan.mismatch[:3] or "") + (f" sin cerrar: {scan.stack}" if scan.stack else ""))
check(len(scan.imgs) == 6, "S8 seis imágenes de certificados", f"hay {len(scan.imgs)}")
check(all(i.get("alt") and i.get("width") and i.get("height") for i in scan.imgs),
      "S8 cada img con alt + width + height")
check(all(i.get("loading") == "lazy" for i in scan.imgs), "S8 todas lazy")
check(not [i for i in scan.imgs if "certificados/" in i.get("src", "") and "-redacted" not in i.get("src", "")],
      "S6 solo se referencian los PNG redactados")
check(all(a in scan.ids for a in scan.anchors), "S8 anclas internas resueltas",
      str(sorted(set(scan.anchors) - scan.ids)))
check(not [u for u in scan.local if not (ROOT / u[2:]).exists()], "S8 assets locales presentes",
      str([u for u in scan.local if not (ROOT / u[2:]).exists()]))
check(all(tag == "a" and v.startswith("https://github.com/") for tag, v in scan.external),
      "S7 sin recursos externos salvo enlaces a github.com", str(scan.external))
check("@import" not in html_text and not re.search(r"url\(\s*['\"]?https?://", html_text),
      "S7 sin @import ni url(http")
check(len(html_text.encode()) < 400 * 1024, "S8 tamaño < 400 KB", f"{len(html_text.encode())} B")
check(not [c for c in html_text if ord(c) > 0x2FFF], "S8 sin caracteres fuera del rango latino/español")
for landmark in ("<header", "<nav", "<main", "<footer"):
    check(landmark in html_text, f"S8 landmark {landmark}>")
check("prefers-reduced-motion" in html_text, "S8 respeta prefers-reduced-motion")
check(":focus-visible" in html_text, "S8 foco visible")
check('lang="es"' in html_text, "S7 idioma declarado")

# ---------- S6/S7/S8: contraste WCAG AA sobre los tokens declarados ----------
def rel_lum(hexs: str) -> float:
    h = hexs.lstrip("#")
    chans = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in chans]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a: str, b: str) -> float:
    la, lb = rel_lum(a), rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


TOKENS = {
    "dark": {"bg": "#0e1116", "elev": "#161b23", "elev2": "#1d242e", "fg": "#e8edf4",
             "dim": "#b3bdc9", "mute": "#8b97a6", "accent": "#5ad1b0", "link": "#7aa2f7",
             "warn": "#f0b45a", "btn_text": "#06231b"},
    "light": {"bg": "#f7f8fa", "elev": "#ffffff", "elev2": "#eef1f5", "fg": "#14181f",
              "dim": "#3c4653", "mute": "#5b6674", "accent": "#0f7a5f", "link": "#2a5bbf",
              "warn": "#8a5a10", "btn_text": "#ffffff"},
}
PAIRS = [("fg", "bg"), ("dim", "bg"), ("mute", "bg"), ("accent", "bg"), ("link", "bg"),
         ("warn", "bg"), ("fg", "elev"), ("dim", "elev"), ("mute", "elev"), ("mute", "elev2"),
         ("accent", "elev"), ("warn", "elev"), ("btn_text", "accent")]
for theme, tk in TOKENS.items():
    # cada par debe existir como literal en el CSS declarado
    for fg, bg in PAIRS:
        check(contrast(tk[fg], tk[bg]) >= 4.5, f"S8 contraste AA {theme} {fg}/{bg}",
              f"{contrast(tk[fg], tk[bg]):.2f}:1")
    for name, val in tk.items():
        check(val in html_text, f"S8 token {theme}.{name} == el del CSS", val)

# ---------- S3: texto versionable sin identificadores ----------
LEAK = re.compile(
    r"(?<!\d)\d{7,8}-[\dK](?!\d)"        # RUT con DV
    r"|(?<![\d.])100\.\d{1,3}\.\d{1,3}\.\d{1,3}"   # tailnet
    r"|(?<![\d.])192\.168\.\d{1,3}\.\d{1,3}"       # LAN
    r"|9\s?2984\s?7990"                 # teléfono del CV
    r"|(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}"       # MAC
    r"|ghp_[A-Za-z0-9]{20,}|[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{16,}"  # tokens
    r"\b5182\d\b"                       # rango de puertos WireGuard
)
EMAIL = "franciscoarriagada.css@gmail.com"   # único dato de contacto intencional
tracked = ["index.html", "README.md"] + [str(p.relative_to(ROOT)) for p in (ROOT / "odd").rglob("*.md")]
for f in tracked:
    text = (ROOT / f).read_text(encoding="utf-8")
    for n, line in enumerate(text.splitlines(), 1):
        hits = LEAK.findall(line)
        if hits and EMAIL not in line:
            fails.append(f"S3 posible fuga en {f}:{n}")
            print(f"FAIL S3 posible fuga en {f}:{n} — {[h for h in hits if h][:2]}")
check("S3 barrido de identificadores sobre " + str(len(tracked)) + " archivos", True)
where = [f for f in tracked if EMAIL in (ROOT / f).read_text(encoding="utf-8")]
check(where == ["index.html"], "S3 el correo aparece solo en index.html", str(where))

# ---------- S6/S10: el repo no contiene material sensible ----------
certs = [p for p in (ROOT / "assets" / "certificados").iterdir() if p.is_file()]
bad = [p.name for p in certs if p.suffix == ".png" and not p.name.endswith("-redacted.png")]
check(len(certs) == 6, "S6 exactamente 6 archivos de certificados publicados", str([p.name for p in certs]))
check(not bad, "S6 ningún PNG de certificado sin redactar en el repo", str(bad))
fonts = sorted(p.name for p in (ROOT / "assets" / "fonts").iterdir() if p.is_file())
check(len(fonts) == 5, "S14 cuatro woff2 auto-hospedados + nota de licencia", str(fonts))
check("ServersLocal" in html_text and not re.search(r"/mnt/[\w-]+", html_text) and not re.search(r"/home/[\w.-]+", html_text),
      "S10 servidores mencionados sin exponer rutas de montaje ni de home")

# ---------- S6: medición de las cajas sensibles (requiere el origen, fuera del repo) ----------
if ORIG.is_dir() and SRC.is_dir():
    SENS = re.compile(r"^(?:\d{7,8}-[\dK]|\d{6,}|[0-9A-F-]{18,})$")
    PAIRS = [
        ("Certificado-Titulo.pdf", "duocuc-titulo-ingenieria-informatica"),
        ("lagger-Ciberseguridad-y-Privacidad-101-HXC-3388-Hixec.pdf", "hixec-cyber-privacidad-101"),
        ("lagger-Ciberseguridad-y-Privacidad-202-HXC-3388-Hixec.pdf", "hixec-cyber-privacidad-202"),
        ("lagger-Ciberseguridad-y-Privacidad-303-HXC-3388-Hixec.pdf", "hixec-cyber-privacidad-303"),
        ("lagger-Deteccion-y-Proteccion-Contra-Malware-HXC-3388-Hixec.pdf", "hixec-malware-deteccion-proteccion"),
        ("lagger-Redes-para-Hacking-Etico-HXC-1133-Hixec.pdf", "hixec-redes-hacking-etico"),
    ]
    for pdf, slug in PAIRS:
        bbox = subprocess.run(["pdftotext", "-bbox", str(SRC / pdf), "-"],
                              capture_output=True, text=True).stdout
        pw = float(re.search(r'width="([\d.]+)"', bbox).group(1))
        ph = float(re.search(r'height="([\d.]+)"', bbox).group(1))
        pub = ROOT / "assets" / "certificados" / f"{slug}-redacted.png"
        W, H = (int(v) for v in subprocess.run(["magick", "identify", "-format", "%w %h", str(pub)],
                                               capture_output=True, text=True).stdout.split())
        sx, sy = W / pw, H / ph
        regions = [(int(float(a) * sx), int(float(b) * sy), int(float(c) * sx) + 1, int(float(d) * sy) + 1, t)
                   for a, b, c, d, t in re.findall(
                       r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', bbox)
                   if SENS.match(t)]
        orig = ORIG / f"{slug}.png"
        for x0, y0, x1, y1, tok in regions:
            geom = f"{x1 - x0}x{y1 - y0}+{x0}+{y0}"

            def stat(img: Path) -> tuple[float, int]:
                o = subprocess.run(["magick", str(img), "-crop", geom, "+repage",
                                    "-format", "%[fx:standard_deviation] %k", "info:"],
                                   capture_output=True, text=True).stdout.split()
                return float(o[0]), int(o[1])

            sd_p, u_p = stat(pub)
            sd_o, u_o = stat(orig)
            check(sd_p < 0.6 and u_p <= 2 and sd_o > 0.05 and u_o > 2,
                  f"S6 {slug} caja de {tok[:14]} cubierta", f"pub sd={sd_p} uniq={u_p} · orig sd={sd_o} uniq={u_o}")
else:
    skips.append("S6 medición de cajas: sin ../certificados-src ni PDFs de origen (esperable en CI)")

for s in skips:
    print(f"SKIP {s}")
print()
if fails:
    print(f"RESULTADO: {len(fails)} fallo(s)")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("RESULTADO: todo verde")
