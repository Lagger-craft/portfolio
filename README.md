# Portafolio / curriculum web

Sitio estático de una página: <https://lagger-craft.github.io/portfolio/>

Sin build, sin frameworks, sin CDN y sin analítica. `index.html` lleva todo el CSS y el JS inline;
las tipografías se sirven desde el propio repo (`assets/fonts/`) con fallbacks del sistema. Se sirve
tal cual desde la rama `main` con GitHub Pages.

## Estructura

```
index.html                     la página completa (HTML + CSS + JS inline)
assets/certificados/           solo las versiones publicadas, redactadas (*-redacted.png)
assets/fonts/                  Iosevka y Hack Nerd Font Mono, subconjuntos woff2 + nota de licencia
verify/site_check.py           cheque determinista (estructura, accesibilidad, no-fugas)
verify/build_fonts.js          regeneración de los subconjuntos (necesita red y npm)
odd/tasks/portfolio-web.md     especificación (S#), tareas (T#) y log (L#) del trabajo
```

## Cheque antes de subir cualquier cambio

```sh
TMPDIR=/tmp python3 verify/site_check.py
```

Tiene que terminar en `RESULTADO: todo verde` (exit 0). Cubre: HTML balanceado, las seis imágenes de
certificados con `alt`/`width`/`height`/`lazy` y solo desde `-redacted.png`, anclas internas resueltas,
assets locales presentes, cero recursos externos salvo enlaces `github.com`, contraste WCAG AA
calculado sobre los tokens declarados en los dos esquemas, presupuesto de tamaño, barrido de
identificadores personales e infraestructura sobre el texto versionable, y —si existen los originales
fuera del repo— la medición de cada caja redactada contra el PDF.

Los renders se miran aparte:

```sh
export TMPDIR=/tmp   # Chromium aborta con "Socket path too long" si TMPDIR es muy largo
chromium --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --window-size=1440,10600 --screenshot=/tmp/portfolio.png "file://$PWD/index.html"
chromium --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --window-size=390,844 --screenshot=/tmp/portfolio-mobile.png "file://$PWD/index.html"
chromium --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=/tmp/portfolio.pdf "file://$PWD/index.html"   # 9 páginas carta, sin visor ni prompt
```

## Publicar los certificados

El repo **solo** contiene los `.png` terminados en `-redacted.png`: sobre ellos se cubrieron el RUT,
el número de registro, el ID de certificado y el QR de validación. Los originales con datos personales
viven fuera del repo (`../certificados-src/`), y los PDF adentro del vault privado.

Comprobación rápida de que no se cuelen originales:

```sh
grep -o 'assets/certificados/[^"]*' index.html | grep -v -- '-redacted' \
  && echo "HAY originales referenciados" || echo "ok: solo redactados"
```

Si agregás o cambiás un certificado, el redactado se regenera desde el PDF con `pdftoppm -png -r 150`
y cajas dibujadas con `magick -draw "rectangle x0,y0 x1,y1"`, calculadas sobre `pdftotext -bbox` del
propio PDF (multiplicando por `150/72`) y sobre la ubicación de los módulos del QR. Después,
`verify/site_check.py` mide que cada caja sensible sea uniforme en la imagen publicada y variada en el
original: si una caja quedó mal ubicada, el chequeo lo muestra. El PDF original nunca va al repo.

## Tipografías

El sitio usa Iosevka (texto y títulos) y Hack Nerd Font Mono (etiquetas, chips, `code`),
auto-hospedadas en `assets/fonts/` como subconjuntos woff2: no hay CDN, ni Google Fonts, ni `@import`.
Las pilas del CSS declaran fallbacks del sistema, así que si un woff2 no carga la página se ve bien
igual.

Para regenerar los subconjuntos (necesita red y npm; no corre en CI):

```sh
npm i subset-font@2.10.0
node verify/build_fonts.js
```

Regenerá cuando agregues texto con caracteres que no estén en el subset: el navegador muestra el
fallback para el glifo faltante, así que no se rompe nada, pero se ve otra fuente. Las licencias y su
procedencia están en `assets/fonts/LICENSE-fonts.txt` (Iosevka OFL-1.1; Hack MIT de Source Foundry con
ascendente Bitstream Vera, parcheado por Nerd Fonts).

## Visor de certificados

Cada certificado se abre en una carta con zoom: rueda para acercar, arrastre para desplazar, botones
`−` / `+` / Ajustar / Tamaño real, teclado `+` `−` `0`, `Escape` para cerrar, foco atrapado mientras
está abierto y devuelto al disparador al cerrar. Sin JavaScript la página sigue completa: las seis
imágenes quedan visibles dentro de sus tarjetas y el visor —que vive en un `<dialog>`— simplemente no
se muestra.

**Nota para quien mantenga el sitio (no aparece en la página):** las medidas de `draggable=false`,
`user-select:none`, menú contextual restringido en figuras y visor, marca de agua y 150 dpi son
**fricción y atribución**, no protección: lo que el navegador pinta se puede guardar, y desde HTML/JS
no existe forma de bloquear una captura de pantalla del sistema operativo. Por eso el texto visible no
promete protección: dice que las imágenes son de referencia, que los datos personales están cubiertos y
que **los archivos originales se adjuntan junto con el CV**. El repo tampoco contiene los originales:
solo los 6 `-redacted.png`.

## Capturas de proyectos

Hoy las tarjetas de proyecto son de solo texto. Para sumar capturas, ponelas en
`assets/projects/<slug>.png` (`ana`, `ofertas-telefonos`, `mi-boleta`, `immich-gallery`,
`mango-desktop`) y agregá en la tarjeta:

```html
<img src="./assets/projects/ana.png" width="1280" height="800" loading="lazy" decoding="async"
     alt="Captura de Ana: <qué se ve en la imagen>">
```

Reglas: `alt` descriptivo de verdad, `width`/`height` declarados (evita el salto de layout) y nada de
capturas con datos de producción, tokens, IPs o correos.

## GitHub Pages

Repo público → Settings → Pages → Source: **Deploy from a branch** → `main` / `/ (root)`.
`.nojekyll` desactiva el procesamiento de Jekyll (no hay `_posts`, pero evita que se ignoren archivos
que empiezan con `_`).

## Documentación del trabajo

`odd/tasks/portfolio-web.md` es la fuente de verdad: requisitos numerados (`S#`) con el texto del
usuario, tareas (`T#`) con su estado y commit, y un `Log` (`L#`) con las decisiones y la evidencia.
Ahí está explicado, por ejemplo, por qué el motivo publicado del regreso a CachyOS es técnico y no
"un juego", o por qué la primera pasada de redacción de certificados estaba mal y cómo se midió.
