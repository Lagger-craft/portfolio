#!/usr/bin/env python3
"""Chequeos del sitio: autocontenido, accesibilidad estructural y no-fuga de identificadores.

Corre sin red y sin dependencias. La identidad pixel a pixel de los 6 PNG publicados contra un
render del PDF original solo se mide si existe el vault (`GENTLE_CERT_SRC`, por defecto
`~/vault-privado/certificados`), que NO forma parte del repo público; en su ausencia el chequeo se
informa como SKIP y no como paso.

Uso:  python3 verify/site_check.py        (exit 0 = todo verde)
"""
import html.parser
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Los PDF originales viven en el vault privado, fuera de este repo. Se leen solo si existen;
# GENTLE_CERT_SRC permite apuntarlos sin hardcodear la ruta de una máquina.
SRC = Path(os.environ.get("GENTLE_CERT_SRC", str(Path.home() / "vault-privado/certificados")))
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
def cert_policy(src: str) -> bool:
    """S6 (odd/tasks/portfolio-web.md, S6 y L45): los seis certificados se publican como originales,
    sin cajas ni redacción; un nombre `-redacted` sería una mentira sobre lo que hay en el archivo."""
    if "certificados/" not in src:
        return True
    return not src.endswith("-redacted.png")


check(all(cert_policy(i.get("src", "")) for i in scan.imgs),
      "S6 los seis certificados se publican sin redacción",
      str([i.get("src") for i in scan.imgs if not cert_policy(i.get("src", ""))]))
check(all(a in scan.ids for a in scan.anchors), "S8 anclas internas resueltas",
      str(sorted(set(scan.anchors) - scan.ids)))
check(not [u for u in scan.local if not (ROOT / u[2:]).exists()], "S8 assets locales presentes",
      str([u for u in scan.local if not (ROOT / u[2:]).exists()]))
check(all(tag == "a" and (v.startswith("https://github.com/") or v.startswith("https://lagger-craft.github.io/") or v.startswith("https://ofertas-telefonos.vercel.app")) for tag, v in scan.external),
      "S7 sin recursos externos salvo enlaces a github.com, Pages propio o la demo en Vercel", str(scan.external))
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
title_pngs = sorted(p.name for p in certs
                    if p.name.startswith("duocuc-titulo") and p.suffix == ".png")
check(len(certs) == 6, "S6 exactamente 6 archivos de certificados publicados", str([p.name for p in certs]))
check(title_pngs == ["duocuc-titulo-ingenieria-informatica.png"],
      "S6 el titulo se publica completo, sin caja ni sufijo -redacted", str(title_pngs))
fonts = sorted(p.name for p in (ROOT / "assets" / "fonts").iterdir() if p.is_file())
check(len(fonts) == 5, "S14 cuatro woff2 auto-hospedados + nota de licencia", str(fonts))
check("ServersLocal" in html_text and not re.search(r"/mnt/[\w-]+", html_text) and not re.search(r"/home/[\w.-]+", html_text),
      "S10 servidores mencionados sin exponer rutas de montaje ni de home")

# ---------- S6: los 6 PNG publicados son idénticos a su origen (requiere el vault) ----------
# Política (odd/tasks/portfolio-web.md, S6 y registro L45): ya no se publica ningún redactado. El
# título de DuocUC sale completo —RUT, número de registro y QR a la vista— porque el usuario decidió
# que vale más mostrarlo entero que mandarlo por aparte; los Hixec siempre salieron completos. La
# referencia es un render fresco del PDF del vault (GENTLE_CERT_SRC), no un PNG suelto: así el
# chequeo prueba que lo publicado sale del PDF oficial y no de una imagen manipulada.
PDFS = {
    "duocuc-titulo-ingenieria-informatica": "Certificado-Titulo.pdf",
    "hixec-cyber-privacidad-101": "lagger-Ciberseguridad-y-Privacidad-101-HXC-3388-Hixec.pdf",
    "hixec-cyber-privacidad-202": "lagger-Ciberseguridad-y-Privacidad-202-HXC-3388-Hixec.pdf",
    "hixec-cyber-privacidad-303": "lagger-Ciberseguridad-y-Privacidad-303-HXC-3388-Hixec.pdf",
    "hixec-malware-deteccion-proteccion": "lagger-Deteccion-y-Proteccion-Contra-Malware-HXC-3388-Hixec.pdf",
    "hixec-redes-hacking-etico": "lagger-Redes-para-Hacking-Etico-HXC-1133-Hixec.pdf",
}

if SRC.is_dir() and shutil.which("pdftoppm") and shutil.which("magick"):
    def region_geom(a: int, b: int, c: int, d: int) -> str:
        return f"{c - a}x{d - b}+{a}+{b}"

    def diff_pct(a: Path, b: Path, geom: str) -> float:
        """Porcentaje de píxeles de la región que difieren entre las dos imágenes."""
        o = subprocess.run(["magick", str(a), str(b), "-crop", geom, "+repage",
                            "-compose", "difference", "-composite", "-colorspace", "Gray",
                            "-threshold", "2%", "-format", "%[fx:mean*100]", "info:"],
                           capture_output=True, text=True).stdout
        return float(o)

    with tempfile.TemporaryDirectory(prefix="cert-orig-") as td:
        for slug, pdf in PDFS.items():
            src, pub = SRC / pdf, ROOT / "assets" / "certificados" / f"{slug}.png"
            if not src.is_file():
                check(False, f"S6 {pdf} presente en el vault", str(src))
                continue
            out = Path(td) / slug
            subprocess.run(["pdftoppm", "-png", "-r", "150", "-singlefile", str(src), str(out)],
                           check=True, capture_output=True)
            W, H = (int(v) for v in subprocess.run(
                ["magick", "identify", "-format", "%w %h", str(pub)],
                capture_output=True, text=True).stdout.split())
            d = diff_pct(pub, out.with_suffix(".png"), region_geom(0, 0, W, H))
            check(d == 0.0, f"S6 {slug} publicado idéntico al render del PDF",
                  f"{d}% de pixeles distintos")
else:
    skips.append("S6 identidad contra el vault: sin GENTLE_CERT_SRC ni pdftoppm/magick (esperable en CI)")

# ---------- S6: el QR que se publica es el que se quiere publicar ----------
# Las cajas ya no existen: se decodifica de verdad, porque una imagen manipulada podria dejar un QR
# legible donde no deberia haberlo. El QR ES el codigo de validacion que el usuario eligio mostrar:
# el titulo debe apuntar al endpoint de Duoc UC y cada Hixec al del emisor, uno por imagen.
ZBAR = shutil.which("zbarimg")
if ZBAR:
    def qr_payloads(img: Path) -> list[str]:
        o = subprocess.run([ZBAR, "--quiet", "--raw", str(img)], capture_output=True, text=True)
        return [ln.strip() for ln in o.stdout.splitlines() if ln.strip()]

    title_qr = qr_payloads(ROOT / "assets" / "certificados"
                           / "duocuc-titulo-ingenieria-informatica.png")
    check(len(title_qr) == 1
          and title_qr[0].startswith("https://certificadovalida.duoc.cl/ValidacionQr?id="),
          "S6 el titulo publicado decodifica el QR de validacion de Duoc UC",
          f"{len(title_qr)} simbolos")

    hixec_qr = {p.name: qr_payloads(p)
                for p in sorted((ROOT / "assets" / "certificados").glob("hixec-*.png"))}
    check(len(hixec_qr) == 5 and all(len(v) == 1 and v[0].startswith("https://hixec.com/verificar-certificado/")
                                     for v in hixec_qr.values()),
          "S6 cada Hixec publicado decodifica un unico QR al endpoint de verificacion del emisor",
          str({k: len(v) for k, v in hixec_qr.items()}))
else:
    skips.append("S6 decodificacion de QR: sin zbarimg en el PATH (esperable en CI)")

# ---------- S6: la afirmacion falsa sobre el QR de Hixec no vuelve como hecho ----------
# El QR de Hixec existe y se publica a proposito. Donde aparezca "no llevan / no tienen / sin RUT ni
# QR" tiene que haber una retractacion cerca (la prosa esta envuelta en varias lineas, asi que se mira
# una ventana de texto y no una sola linea): si no, el repo publicado vuelve a mentir sobre algo que
# cualquier visitante puede escanear.
QR_MYTH = re.compile(r"(?:no llevan|no tienen|sin) RUT ni QR", re.I)
RETRACTION = re.compile(r"fals[ao]|corregid|retractad|erronea|inexact", re.I)
MYTH_WINDOW = 160


def myth_hits(rel: str) -> list[str]:
    body = (ROOT / rel).read_text(encoding="utf-8")
    out = []
    for m in QR_MYTH.finditer(body):
        if not RETRACTION.search(body[max(0, m.start() - MYTH_WINDOW): m.end() + MYTH_WINDOW]):
            out.append(f"{rel}:{body.count(chr(10), 0, m.start()) + 1}")
    return out


for myth_file in ("README.md", "index.html", "verify/site_check.py", "odd/tasks/portfolio-web.md"):
    stale = myth_hits(myth_file)
    check(not stale, f"S6 {myth_file}: ninguna afirmacion 'RUT ni QR' sin retractar", str(stale))

# ---------- S23: la nota del promedio y los honores no vuelven al sitio ----------
# Se prohíben las frases, no el número: escribir "5,6" en un archivo público sería otra manera de
# publicarlo. La nota queda solo dentro de la imagen del certificado, que es el documento.
GRADE_PHRASES = ("nota de titulación", "escala chilena", "promedio", "honores", "mención", "distinción")
readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
check(not [p for p in GRADE_PHRASES if p in html_text], "S23 el sitio sin nota de promedio ni honores",
      str([p for p in GRADE_PHRASES if p in html_text]))
check(not [p for p in GRADE_PHRASES if p in readme_text], "S23 el README sin nota de promedio ni honores",
      str([p for p in GRADE_PHRASES if p in readme_text]))

# ---------- S6: nombres publicados, un PNG por política ----------
hixec_pub = sorted(p.name for p in certs if p.name.startswith("hixec-") and p.suffix == ".png")
check(len(hixec_pub) == 5 and not [n for n in hixec_pub if n.endswith("-redacted.png")],
      "S6 los 5 Hixec se publican como originales, sin sufijo -redacted", str(hixec_pub))
redacted_pub = sorted(n for n in (p.name for p in certs) if n.endswith("-redacted.png"))
check(redacted_pub == [],
      "S6 ningún PNG publicado conserva el sufijo -redacted", str(redacted_pub))
check("solo los 6 `-redacted.png`" not in readme_text,
      "S6 el README no afirma que los 6 certificados estén redactados")

for s in skips:
    print(f"SKIP {s}")
print()
if fails:
    print(f"RESULTADO: {len(fails)} fallo(s)")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("RESULTADO: todo verde")
