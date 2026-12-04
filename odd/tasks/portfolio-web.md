# Feature: public portfolio / curriculum web + GitHub profile README refresh

Controla el trabajo grande de dos frentes: (1) el sitio estático de curriculum en
`<repo del portafolio>` (repo público con GitHub Pages) y (2) el
`README.md` del repo de perfil `Lagger-craft/Lagger-craft`.

## Specs

S1 (perfil · IA). Quitar OpenWebUI del README de perfil: ya no se usa. Trabajar con IA
es exclusivamente desde la terminal. Texto exacto del usuario: "hay que cambiar que ya no
uso OpenWebUI ya que no lo uso, uso exclusivamente terminal para trabajar con IA".

S2 (perfil · Tailscale). La mención de Tailscale se mantiene: "Sobre tailscale se mantiene
lo seguire usando".

S3 (perfil · Linux). Indicar 4 años de experiencia con Linux a nivel usuario, pasando por
ArchLinux, CachyOS, Nobara, Fedora, Linux Mint, Ubuntu ("esas son las que mas tiempo llegue
a usar"). Motivos declarados: Ubuntu y Fedora se dejaron por telemetría; Linux Mint se dejó
porque "me parecia aburrido"; Nobara y otras distros inmutables como Bazzite se dejaron "por
su misma arquitectura, no es personalizable"; se quedó con Arch y derivadas; Void Linux se
probó "y me encanto su bajo consumo y su manera de manejar los servicios ya que no consumen
tanto como con systemd"; hubo que volver a CachyOS "para probar y jugar al [título que pide systemd] ya que
pide Systemd".

S4 (proyectos · estado real). En el portafolio y en el README de perfil los proyectos
aparecen con su estado actual, según el texto exacto del usuario:
- `Ana` — activo.
- `OfertasTelefonos` — activo.
- `mango-desktop` -> "Cambie a hyprland y no recivira mantenimiento hasta nuevo aviso." →
  estado: sin mantenimiento (migração a Hyprland).
- `MusicServer-Local` -> "debe de cambiarse por otro, como el de immichGallery, ya que deje
  de lado el reproductor de musica por web." → sale del portafolio destacado; entra
  `immichGallery`.
- `mi_boleta` -> "Este esta en beta cerrada para publicar en la playstore, pero se puede
  probar en celular y es funcional." → estado: beta cerrada, funcional en celular, APK por
  solicitud.
- `immichGallery` — proyecto local (aún sin repo público); se muestra con placeholder y
  nota "privado / local" hasta que suba el código.

S5 (certificados). Mostrar los certificados que viven en
`<vault privado>/certificados` para comunicar conocimiento
básico de ciberseguridad, además del título profesional. Datos leídos de los PDF (los números de
registro / ID de certificado se omiten de este documento porque el repo es público; viven solo en
el vault):
- DuocUC — Certificado de Título, título de Ingeniero en Informática, Nota de Titulación 5,6,
  emitido en Santiago de Chile el 2026-10-03, validable por QR en el sitio de Duoc.
- Hixec — Ciberseguridad y Privacidad 101 (2026-03-05), 202 (2026-05-05), 303 (2026-05-10).
- Hixec — Detección y Protección contra Malware (2026-05-20).
- Hixec — Redes para Hacking Ético (2026-09-03).

S6 (privacidad de los assets). Ningún asset publicado puede llevar identificadores que
permitan reconstruir el RUT completo o validar el certificado sin consentimiento: el RUT
verificado por módulo 11 hace que el número de documento + dígito verificador no puedan quedar
visibles. Los PNG publicados se generan de una versión redactada (RUT, número de registro,
ID de certificado y QR cubiertos); el PDF original queda solo en el vault privado.

S7 (web como curriculum). El sitio es una sola página estática servida por GitHub Pages,
autocontenida: sin CDNs, sin fuentes remotas, sin analítica. Debe presentar: presentación,
stack, proyectos con imágenes, ciberseguridad/certificados, experiencia Linux, y cómo
contactar. Idioma del sitio: español (convención existente del README de perfil).

S8 (accesibilidad y tamaño). Marcado semántico con landmarks, contraste WCAG AA, foco visible,
`prefers-reduced-motion` respetado, imágenes con `alt` descriptivo y `width`/`height`
declarados. El HTML va en un solo `index.html` con CSS inline; total del sitio < 400 KB de
HTML/CSS excluyendo imágenes.

S9 (IA usada). Indicar qué modelos y agentes de IA se usan. Texto exacto del usuario:
"Tambien hay que indicar que IA ocupo, ya que utilizo varias, como Qwen3.8-flash, glm-5.3-flash,
mimo-v2.6-flash. Antiguamente ocupaba mimo-v2.6-pro pero lo deje por cambiarme del plan de xiaomi
por el de opencode. Como agente de IA utilizo Pi antiguamente opencode. Sobre pi utilizo la
configuracion de gentlemman programming." → se listan los modelos tal como los escribió el usuario
(`Qwen3.8-flash`, `glm-5.3-flash`, `mimo-v2.6-flash`), el cambio histórico desde `mimo-v2.6-pro`
(plan de Xiaomi al de OpenCode), el agente actual `Pi` (antes OpenCode) y la configuración
`gentleman programming` sobre Pi.

S10 (servidores locales). Mostrar los servidores locales que corren hoy, desde
`ServersLocal`, con la meta declarada por el usuario: "tengo que configurarlos y
adaptarlos para que funcionen en todos mis dispositivos independiente de su direccion ip".
Publicable solo con nombres de servicio y propósito: sin IPs, sin hostnames públicos, sin puertos
expuestos, sin secretos.

### Blobs con datos personales en el historial local (resuelto como disposición, no como tarea)

El commit base `c54f5aad8d36478e65052816de724456ccd634d7` tiene las versiones defectuosas de los
6 PNG de certificados (RUT, número de registro, ID de certificado y QR visibles); el fix
`07d1ec459df6414992e286c7c13aa38e20ef52e3` regeneró el árbol de trabajo. Nada fue pusheado.
Hallazgo advisory de la revisión nativa (lineage `review-2cc8ab74cb5cfa4f`, `R1-HISTORY-EXPOSURE`,
lente risk, severity WARNING): los blobs del historial quedan recuperables para cualquiera con
acceso al repo.

Decisión explícita del usuario, consultado con las tres opciones (re-init con un commit limpio /
limpiar con filter-repo / no tocar): **no tocar el historial**. Consecuencia operada y acordada:
el repo `portfolio` NO se publica público con esta historia. Antes de cualquier publicación hay
que crear un repo sin el historial actual (nuevo `git init` con un solo commit, o
`git filter-repo`), y eso es una decisión nueva del usuario, no una tarea automática.

S11 (compositores). Corregir el historial de entornos. Texto exacto del usuario: "Sobre
habilidades tecnicas de Linux & Shell, uso wayland preferiblemente y entornos como Hyprland, Niri,
Umbriel que estoy probando actualmente y Kde Plasma 6, labwc nunca lo ocupe." → Wayland
preferentemente; Hyprland y KDE Plasma 6 en el día a día; Niri y Umbriel en prueba; **labwc nunca
se usó** y no debe aparecer como experiencia propia en ningún artefacto.

S12 (configuración real de IA). Documentar el ruteo con la config de Gentle-Shell. Texto exacto:
"Sobre la IA que uso y cuando la uso para que cosa, podrias ver como tengo configurado los modelos
de gentle-shell y su profile para poder documentar esa area. Ya que qwen3.8-flash lo ocupo como el
'orquestador'." y "hay que indicar que pago por opencode Go y utilizo la api key para usarlo en
Gentle-Shell que es Pi basicamente." → OpenCode Go es un plan pago; su API key entra en
Gentle-Shell (la capa sobre Pi); `qwen3.8-flash` es el orquestador (sesión principal).
Evidencia leída del runtime por el padre (la config del harness está bloqueada por el gate de
permisos, así que se documentó desde el entorno y los recibos, no desde los archivos):
`PI_PROVIDER=opencode-go`, `PI_MODEL=qwen3.8-flash`, `PI_REASONING_LEVEL=medium`, y en los dos
recibos de revisión nativa de esta sesión `reviewerModel: opencode-go/mimo-v2.6-flash` con
`provider: opencode-go`. Los roles de `glm-5.3-flash` y `mimo-v2.6-flash` salen del texto del
usuario (S9), no de la config.

S13 (presentación del motivo de CachyOS y preferencia de init). Texto exacto del usuario: "Sobre la
explicacion de porque volvi a CachyOS podria dejarse mas profesional y no un motivo exclusivo de juegos,
tambien que mis self-host usan preferiblemente systemd." → el motivo se reescribe como necesidad
técnica (units y timers de systemd para los stacks, y software cuyo soporte está atado a systemd, entre
él juegos con anticheat) sin nombrar el juego como razón única; y queda explícito en el sitio y en el
README de perfil que para self-hosting la preferencia es **systemd**, con runit solo como adaptación del
host Void. La corrección anterior de S3 ("tuve que volver a Cachy para probar y jugar al [título que pide systemd] ya
que pide Systemd") se conserva en este Log como origen, pero el texto publicado cambia.

S14 (personalidad visual con tipografía propia). Texto exacto del usuario: "Mi idea es seguir con el
estilo minimalista que lleva. Pero agregarle mas personalidad. Con animaciones suaves y con fuentes
como Iosevka, hack-nerd-fonts." → se mantienen las reglas S7/S8 (una sola página, CSS inline, sin
recursos externos) y se agregan las fuentes **auto-hospedadas** en `assets/fonts/` (woff2 de Iosevka
para display/texto y Hack Nerd Font Mono para código), con `font-display: swap` y la pila del sistema
como fallback, más una nota de licencia. Animaciones suaves: micro-interacciones en hover/focus,
revelado al hacer scroll, `prefers-reduced-motion` respetado (sin movimiento si el usuario lo pide).

S15 (galería interactiva de certificados). Texto exacto: "en la seccion de ciberseguridad, mi idea es
que puedan hacer click en las imagenes y se abra como una carta en donde le puedan hacer zoom a la
imagen" → cada certificado se abre en un visor tipo carta con zoom (acercar/alejar y desplazar),
cierre con Escape y con botón, foco devuelto al disparador, y **sin JS la página sigue siendo usable**
(la imagen queda visible en su tarjeta). El HTML estático mantiene exactamente 6 `<img>`.

S16 (descargas y capturas: qué se puede y qué no). Texto exacto: "hay que bloquear la opcion de
descargar imagenes del portafolio y si se puede bloquear el uso de screenshot seria genial." → la
franja técnica real es esta: una imagen que el navegador puede pintar en pantalla la puede guardar
cualquiera (ver código fuente, pestaña Network, arrastrar desde la pestaña, captura de pantalla del
sistema operativo, o una segunda foto de la pantalla). Ninguna técnica web bloquea de verdad la
descarga ni la captura; no existe el bloqueo de screenshot en HTML/JS. Lo que sí se implementa, como
**disuasión y atribución**, no como protección: `draggable="false"`, `user-select:none` sobre las
imágenes, bloqueo del menú contextual en las figuras, visor con marca de agua de dominio, resolución
limitada (150 dpi) y el dato más fuerte: los identificadores personales ya están redactados y los
originales no están en el repo. En el README se aclara que un PDF o una constancia verificable se
entregan por fuera del sitio.

S17 (grilla de Habilidades técnicas 3x2). Texto exacto: "acomodar las tarjetas del portafolio que esta
en el area Habilidades tecnicas. Tienen que mostrarse 3x2 (considerar el 3x2 como matriz) ya que la
primera linea se ven 4 y la segunda 2, entonces la idea es que se mantenga de manera homogenea a la
vista." → `#habilidades .skills` usa exactamente 3 columnas por 2 filas en escritorio (6 tarjetas),
2 columnas en tablet y 1 en móvil; no se agrega ni se quita ninguna tarjeta.

S18 (mi_boleta sale de lo público). Texto exacto del usuario: "Sobre el portfolio que se muestra
la seccion de Proyectos hay que quitar el enlace y hacer el repositorio privado de mi_boleta. Ademas de
indicarlo." → el repo se pasó a privado (`gh api -X PATCH repos/Lagger-craft/mi_boleta -f private=true`,
verificado: `github.com/Lagger-craft/mi_boleta` responde 404 sin sesión) y en el sitio y en el README de
perfil no queda ningún enlace a él; la tarjeta indica "Repositorio privado · demostración y código, a
solicitud".

S19 (nota de certificados, registro profesional). Texto exacto: "Sobre la 4 seccion de Ciberseguridad hay
una nota general sobre la descarga y captura, hay que agregar profesionalismo y remplazar el mensaje,
Solo indicar que en el caso de requerir los archivos originales se adjuntaran al enviar el CV.
(Obviamente hazlo con un lenguaje profesional, de momento aqui te estoy anotando ideas)." → la nota
visible deja de explicar el mecanismo de protección y pasa a decir: las constancias son imágenes de
referencia con los datos personales y códigos de validación cubiertos, y **los archivos originales se
adjuntan junto con el CV** cuando hace falta verificarlos. La explicación técnica se mueve al README del
repo, para quien mantenga el sitio.

S20 (experiencia vigente). Texto exacto: "En la seccion 5 Experiencia hay que remplazar la ultima seccion
de Desarrollador Full Stack - Perimetros Maitenrehue Ltda. Ya que esta la fecha desde 2023 y debe de ser
hasta el dia de hoy, indicando que todavia se le esta dando mantencion." → el rango pasa a
"Marzo 2023 – actualidad · con mantención vigente" y se agrega la línea de mantención continua de la
plataforma.

S21 (registro de la sección Linux). Texto exacto: "En la seccion 6 Linux: Hay que mejorar ese titulo para
hacerlo sonar mas serio y cambiar el lenguaje con el que se esta indicando mi experiencia ya que suena
muy casual. Ademas eso de que lo deje por aburrido deberia ser algo mas como que me limitaba el uso diario
o no era muy diferente al uso continuo de Windows." → el título pasa a "Linux: cuatro años de uso diario",
la cabecera de la tabla a "Qué me llevó a cambiar", y el motivo de Linux Mint se reformula como la
falta de diferencia real frente a Windows en el uso diario y la imposibilidad de intervenir las capas que
quería entender; se elimina el "me resultaba aburrido" y el "me encantó" del registro casual, en el sitio
y en el README de perfil.

S22 (eufemismo del ocio digital). Texto exacto del usuario: "Sobre la mencion que se hace a cachy os y
que entre todo el trabajo que hago y que indica juegos con anticheat, se podria remplazar por el osio.
Alguna otra palabra que mencione indirectamente los videojuegos." → "(entre él, juegos con anticheat)"
se reemplaza por "(entre él, entretenimiento interactivo que exige validación a nivel de kernel)":
menciona el uso real sin nombrar videojuegos ni juegos, y sigue siendo técnicamente cierto (anti-cheat
de kernel, que es lo que ata ese soporte a systemd). Aplica al sitio y al README de perfil.

## Tasks

- T1 — Reescribir `README.md` del repo de perfil según S1, S2, S3, S4, S5, S9, y enlazar al
  sitio. Ruta: `<checkout del repo de perfil>/README.md`. Commit en la
  rama del repo de perfil.
- T2 — Sitio: `index.html` + `assets/` en `<repo del portafolio>`, según
  S4-S10. Spec: este documento, T2, S4-S10.
- T3 — Assets de certificados redactados (S5, S6). Hecho por el padre; están en
  `portfolio/assets/certificados/*.png` (cada certificado tiene su par `*-redacted.png`).
- T4 — `README.md` del repo portfolio con instrucciones de publicación en Pages, la regla de
  reemplazo de capturas en `assets/projects/` y la nota de que las imágenes publicadas son las
  redactadas.
- T5 — Sección `#servidores` del sitio y línea de homelab en el README de perfil (S10), con el
  mapa que devolvió la exploración de `ServersLocal`. Status: done (commits `c54f5aa`,
  y el aviso de no-publicar-IPs como nota del sitio).
- T6 — Sección `#ia` del sitio con el ruteo real y su glosario de agentes/modelos (S9, S12).
  Status: done (commits `db5918c`, `34ade1b`; la sección se reescribió entera en este mismo slice).
- T8 — Tipografía auto-hospedada + personalidad + animaciones suaves (S14), visor de certificados con
  zoom accesible y sin degradación (S15), disuasión de descarga con la nota honesta de límites (S16),
  y grilla 3x2 de Habilidades (S17). Route: writer con superficies `portfolio/index.html`,
  `portfolio/assets/fonts/**`, `portfolio/LICENSE-fonts.txt`. Spec: este documento, T8, S14-S17.
- T7 — Correcciones de entornos y de init: Wayland/Hyprland/KDE/Niri/Umbriel sin labwc (S11) y
  systemd como preferencia de self-hosting con el motivo de CachyOS reformulado (S13), en el sitio
  y en el README de perfil. Status: done en este slice — commits: ver Log L18/L20.

## Log

L1 — Pedido original del usuario: revisar proyectos con mantenimiento reciente y en memoria,
indicar los más interesantes para seguir y mostrarlos como portafolio, públicos y privados
(https://github.com/Lagger-craft?tab=repositories).
L2 — Decisión del usuario: "Solo lo público por ahora" para el acceso a GitHub (sin token ni
`gh auth`); Engram aparece deshabilitado en esta instalación, así que la evidencia de
actividad sale de `git log` local y `pushed_at` de la API pública.
L3 — Pedido de actualización: proyectos con estado real (Ana, OfertasTelefonos, mango-desktop
sin mantenimiento por cambio a Hyprland, MusicServer-Local reemplazado por immichGallery,
mi_boleta en beta cerrada), quitar OpenWebUI del README de perfil (IA solo en terminal),
mantener Tailscale, sumar 4 años de Linux con el historial de distros y sus motivos, anotar
que hay que hacer una web-curriculum con imágenes de los proyectos, y mostrar los certificados
de `MyBrain-obsidian/certificados` para comunicar conocimiento de ciberseguridad.
L4 — Decisiones del usuario: immichGallery existe solo en local (sin ruta encontrada en la
máquina), la web-curriculum va como repo público con GitHub Pages, y se autorizó leer los PDF
de certificados y derivar imágenes a `portfolio/assets/certificados/`.
L5 — Evidencia de privacidad: el certificado de título expone un RUT válido por módulo 11,
número de registro, ID de certificado y QR de validación → se publican solo versiones
redactadas (S6) y estos identificadores se omiten de la documentación del repo público.
L6 — El usuario agregó: experiencia real leída de `CV-FranciscoArriagada.md` con permiso
explícito, contacto = GitHub + email del CV, imágenes = solo certificados (sin capturas de
proyectos), y los servidores locales de `ServersLocal` (S10).
L7 — El usuario pidió además indicar qué IA usa (S9). Defecto corregido durante la redacción del
HTML: dos fragmentos con caracteres CJK (`自動化`, `还在`) metidos en texto en español; el archivo
final se verificó con 0 caracteres sobre U+2FFF.
L8 — El usuario pidió indicar qué IA usa: modelos `Qwen3.8-flash`, `glm-5.3-flash`,
`mimo-v2.6-flash`; antes `mimo-v2.6-pro` (dejado al cambiar del plan de Xiaomi al de OpenCode);
agente actual Pi (antes OpenCode) con configuración gentleman programming → S9, sección `#ia`.
L9 — El usuario sumó los servidores locales de `ServersLocal` → S10, sección
`#servidores`. Evidencia leída por el padre (el explorador delegado no pudo acceder: la política
de rutas bloquea `/un montaje externo` a los hijos): stacks `Immich`, `ImmichGallery`, `Syncthing`,
`wg-easy`; `ImmichGallery` es Flask + gunicorn con login scrypt, lockout, rate limiting, CSRF,
revalidación SSRF y 14/14 tests; los docs de tarea dicen que el acceso remoto está migrando de
Tailscale a WireGuard propio con DDNS y que falta la verificación desde fuera de casa. Los `.env`,
`.fernet.key`, `.secret.key`, `config.json`, `rate_limits.db` y `server.log` quedan fuera del sitio.
L10 — Privacidad del repo público: se borraron de esta documentación los números de registro/ID de
certificado y el RUT (S5, S6); los PNG originales no redactados se movieron fuera del repo a
`../certificados-src/`.
L11 — Verificación de la redacción (métricas de imagen, `pdftotext -bbox` + `magick
-std`/`%k`): la primera versión del redactado del título de DuocUC estaba MAL ubicada (cajas
calculadas con las coordenadas de otro PDF) y dejaba visibles el RUT, el número de registro y el
ID de certificado; los QR de los 6 certificados tampoco estaban cubiertos. Regenerado con cajas
recalculadas desde el propio PDF (escala 150/72) y los QR localizados por proyección de módulos
claros. Estado medido: las 6 imágenes publicadas dan desvío ~0 y ≤2 colores en cada caja
sensible, mientras el mismo recorte en el original conserva su variedad. Follow-up: la verificación
del redactado es métrica, no visual; conviene que una persona lo mire antes de publicar.
L12 — Recibos de revisión nativa (RDD encendido). Portfolio, candidato `c54f5aa..07d1ec4`:
lineage `review-2cc8ab74cb5cfa4f`, outcome closed/approved, authority burned
(`gentle-ai.review-acknowledged/v1`), lentes risk + readability (2 model runs, transporte
`pi_host_relay`). Perfil, candidato `21a3039..0810271`: lineage `review-449e649544c0f2ea`, closed
/approved, authority burned, mismos lentes.
L13 — Hallazgos advisory cerrados en el commit de pulido siguiente (no reabren la revisión):
`R1-HISTORY-EXPOSURE` queda como disposición documentada (el usuario eligió no tocar el historial);
`R2-STALE-STACK-COUNT` (README prometía "tres stacks" con siete bullets) se resolvió nombrando
cuáles son los tres; `R2-UNDEFINED-JARGON` define gentleman programming como set de reglas de
trabajo sobre Pi; `R2-UNEXPLAINED-GRADE` aclara que 5,6 es de la escala chilena de 1 a 7, sin
inventar umbrales de mención o distinción.
L14 — Pulido posterior a la revisión (candidatos nuevos, ya no bloquean el recibo anterior):
`db5918c` aclara escala de nota / qué es la configuración de Pi / receipts de revisión; `5e073dc`
hace que la impresión sea un curriculum corto (grillas a dos columnas, sin forzar salto por
sección, galería de certificados reemplazada por lista de texto): de 10 a 7 páginas carta, medido
con `chromium --print-to-pdf` + `pdfinfo`; `29187f8` corrige un bug real de CSS descubierto por ese
mismo chequeo: la regla base `.print-only{display:none}` estaba declarada DESPUES del `@media
print`, así que ganaba por orden y la lista de certificados nunca salía en papel. Verificación:
`pdftotext` del PDF contiene ahora la lista, y el HTML en pantalla no la muestra.
L15 — Estado final verificado por el padre antes del verificador independiente: render en 1440
(desktop), 390 y 360 (móvil, sin desborde horizontal: la captura del viewport coincide con el ancho
y las tarjetas apilan a una columna); impresión carta en 7 páginas; integridad del HTML sin errores
de apilado de etiquetas, 0 caracteres fuera del rango latino, 0 referencias externas salvo enlaces
`github.com`, 6 imágenes con `alt`+`width`+`height`, 6 referencias locales presentes, todas las
anclas `#` resueltas, 29 KB (bajo el tope de 400 KB de S8); barrido de identificadores personales e
infraestructura (RUT, registro, ID, IPs de tailnet/LAN, hostname del homelab, puertos WireGuard,
MAC, teléfono del CV) sin coincidencias en `index.html`, `README.md` ni `odd/**`, con el correo
electrónico como única dato de contacto intencional.
L16 — El usuario corrigió los entornos (S11): quitar labwc de cualquier artefacto y reflejar
Hyprland + KDE Plasma 6 como uso diario, Niri y Umbriel como lo que está probando ahora.
L17 — El usuario sumó el detalle del plan pago y el orquestador (S12). La config de Gentle-Shell
no se pudo leer (el gate de permisiones bloquea `models.json`, `profiles.json` y `settings.json`
del harness: "Permission configuration is human-controlled"); la sección `#ia` se documentó con las
variables de entorno de la sesión y con los recibos de revisión nativa, y el read-only de `/mnt/
externo` para los servidores siguió normal.
L18 — Se reescribió la fila de CachyOS y la de Void en `#linux` del sitio, y las tablas equivalentes
del README de perfil: el motivo publicado es técnico (systemd para units/timers y soporte atado a
systemd), no "jugar a [un título concreto]". Además quedó explícita la preferencia de systemd para self-hosting en
la tarjeta `Arranque y recuperación` del sitio, en la skill `Self-hosting` y en el README de perfil.
L19 — Durante la redacción de S12 la sección `#ia` quedó con dos filas huérfanas y una tabla sin cerrar
por ediciones encimadas; se reescribió la sección completa y se reverificó con el parseador de HTML
(0 etiquetas sin cerrar, 3 tablas abiertas/cerradas pareadas, 9 secciones, 0 anclas huérfanas).

L20 — El usuario pidió que el README público de github.com/Lagger-craft/Lagger-craft se actualice
porque hoy muestra información anticada frente al portafolio. Estado real: el README ya está
reescrito en la rama local `profile-refresh` (commits `0810271`, `3620936` + el slice de S11/S13),
pero el repo de perfil apunta a `https://github.com/Lagger-craft/Lagger-craft.git` y **no hay
credenciales en esta sesión** (`gh auth status` = sin sesión, sin `GH_TOKEN`/`GITHUB_TOKEN`), así
que la rama no se puede pushear desde acá. Publicar es decisión y acción del usuario.

L21 — Slice T8 entregado e implementado: tipografía auto-hospedada con `@font-face` y tokens de pila,
personalidad (numeración de sección, marcador de prompt, hairlines), animaciones solo dentro de
`prefers-reduced-motion` y revelado que nunca usa opacidad (para que ningún bloque quede invisible sin
JS), visor de certificados con `<dialog>` + zoom por rueda, arrastre, botones −/+/Ajustar/Tamaño real,
Escape, foco atrapado y devuelto, y disuasión de descarga con la nota honesta de S16. La grilla de
Habilidades quedó en matriz 3x2 (2 columnas angosta, 1 en móvil). Commits: `f6c0039` (diseño) y
`4e4be39` (tablas desplazables en lugar de cortar la tercera columna a 390 px).
L22 — Evidencia del visor, medida y no supuesta: con una copia de trabajo del HTML y un script que
abre el primer disparador, `naturalWidth/Height = 1650x1275`, `open = true` y la marca de agua presente.
El render negro de una prueba anterior fue artefacto de haber servido la copia desde `/tmp` (las rutas
`./assets/...` no resolvían), no del sitio; la copia en el directorio del repo pinta bien.
L23 — Región de tablas en 390 px: tres contenedores `.scroll-x` con `tabindex=0` y `aria-label`;
medición en headless: contenido 544 px vs visible 430 px, desplazable, y `document.scrollWidth (485) <
innerWidth (500)` sin desborde global. Impresión: 9 páginas letter, sin el visor ni el prompt.

L24 — La revisión nativa del slice de diseño (518 líneas de diff, prompt materializado de ~54 KB)
no se pudo cerrar: el relay del host agotó su tope dos veces (`pi-host-relay-timeout` a 946.360 ms en
la corrida grupal de 3 lentes y a 946.331 ms en la corrida de un solo lente, `mutation_performed:
false`), con el diagnóstico del proveedor pidiendo subir `GENTLE_PI_REVIEW_RELAY_PI_TIMEOUT_MS` o
achicar el candidato. Decisión del usuario: achicar el alcance. Se revisó y aprobó el rango chico
(lineage `review-bdf416061b05adf9`, tier high por escalada S6, lentes readability + reliability,
`authority: burned`), y el slice grande quedó cubierto por un verificador independiente en lugar de
por un recibo nativo. El lineage `review-d4f907a48c32b57d` queda abierto en `collecting` sobre
`f6c0039`: no hay que reintentar ese capture hasta poder agrandar el tope del relay o particionar el
candidato.

L25 — Cerrados los advisories de esa revisión en `553b465`: `R2-global-table-min-width` y
`R3-SCOPEMINWIDTH` (el `min-width` estaba en el elemento `table` y ahora vive en `.scroll-x table`,
con el origen del valor documentado), `R2-hardcoded-table-ordinals` (las etiquetas dicen ahora
"Tabla i de n" con el total leído del documento, y cada región conserva un nombre estático para
funcionar sin JS) y `R2-merged-log-entry`/`R3-LOGENTRY-GLUE` (entradas de Log pegadas al párrafo
anterior, separadas). Medido en 500/700/1000 px: sin desborde horizontal global y las tres tablas
dentro de su región.

L26 — Defectos encontrados al revisar los renders del slice de diseño:
- Real y corregido (`06a8e7f`): el comentario de cabecera y el footer del sitio atribuían las dos
  fuentes a SIL OFL 1.1; Hack es MIT (Source Foundry, con ascendencia Bitstream Vera) y solo Iosevka
  es OFL-1.1, como dice `assets/fonts/LICENSE-fonts.txt`.
- Falso alarma, descartado con evidencia: en un recorte chico me pareció leer `replto.not_rol_abajo`
  en la tarjeta "IA aplicada". Una página aislada con las dos woff2, con y sin
  `font-variant-ligatures: none`, y el recorte del sitio ampliado muestran que el texto se pinta
  correcto (`reparto por rol, abajo`). No hay problema de ligaduras; no se cambió nada por eso.
  Lección operativa: medir antes de "arreglar" un render borroso.

L27 — Regla angosta para las tablas: `min-width:34rem` dentro de `.scroll-x table` hacia deslizar en
360/390 px; se agregó `@media (max-width:34rem){ .scroll-x table{ min-width:0 } }` para que en celular
la tabla se comprima y haga wrap, y el scroll quede solo para tablets. Medición: a 500/700 px las tres
tablas miden 430/614 px dentro de regiones de 430/614 px (sin deslizar) y el documento no desborda.
Caveat honesto del método: Chromium headless informa `innerWidth` mínimo 500 px aunque la captura salga
a 390 px, y un iframe de `file://` queda opaco aunque se pase `--allow-file-access-from-files`, así que
la verificación a 360/320 px reales queda pendiente de un navegador con emulación device-emulation o de
prueba en dispositivo. Las media queries son `max-width`, así que un viewport más angosto que el medido
activa la misma regla.

L28 — Tablas en viewport angosto: con `min-width:0` la tercera columna quedaba de ~100 px (una
palabra por línea, medido en el render a 360). Cada `<td>` tomó `data-label` del encabezado de su
columna y, bajo 34rem, las filas se apilan como bloques con la etiqueta delante (`::before`), el
`thead` queda visualmente oculto pero sigue en el DOM, y las celdas vacías de las filas de
continuación se marcan con `data-label=""` para no leer una etiqueta sobre la nada. Medido a 500 px
(el mínimo que reporta Chromium headless): `display:block` en las celdas, `position:absolute` en el
`thead`, `::before` = "Rol ·", y `document.scrollWidth (485) <= innerWidth (500)`.

L29 — Publicación. `github.com/Lagger-craft/portfolio` se creó **público** desde un snapshot sin
historial (`git archive HEAD` en un directorio de trabajo aparte, un solo commit `d57cc3e`), con Pages
en `main` / `(root)`: `https://lagger-craft.github.io/portfolio/` responde 200 y `status: built`. El
repo de trabajo local conserva su historial (con los blobs defectuosos de `c54f5aa`) y **no tiene
remoto configurado**, así que nada de eso se subió. El README de perfil se pusheó a `main`
(`21a3039..b7c0600`) y el raw público coincide byte a byte con el local; la rama
`profile-refresh` se borró después del fast-forward. Verificación del árbol publicado: solo los 6
`*-redacted.png`, cero coincidencias de rutas privadas/IPs/IDs/teléfono/MAC en los 17 archivos de
texto del snapshot (el único hit es el propio patrón `ghp_` dentro del barrido de
`verify/site_check.py`), y el correo sigue siendo el único dato de contacto intencional.

L30 — El usuario pidió cuatro correcciones de contenido y registro (S18-S21): mi_boleta sin enlace y con
repo privado (hecho por el padre vía API), la nota de certificados reescrita en registro profesional con
"los originales se adjuntan junto con el CV", la experiencia de Perímetros Mainterehue Ltda. como
2023–actualidad con mantención vigente, y la sección Linux retitulada y redactada en serio, con el motivo
de Mint reformulado. Las mismas correcciones se aplicaron al README de perfil para que GitHub y el
portafolio no se contradigan.

L31 — Aplicado S22 en `index.html` y en el README de perfil. Además el usuario pidió cerrar el verifier
que seguía corriendo sobre el slice de diseño (2 horas de corrida): se canceló la tarea `mx8e0bh3-5-471h`
sin veredicto. Consecuencia registrada: S14-S17 quedan verificados por el checker determinista, los
probes de DOM/foco/zoom y los renders medidos por el padre, **sin** verifier independiente y **sin**
recibo de revisión nativa para `f6c0039` (lineage `review-d4f907a48c32b57d` sigue abierto en
`collecting`). Eso es disposición del usuario, no un paso pendiente que el padre vaya a reintentar.

L32 — Suavizado de citas en este documento, por decisión explícita del usuario al ver que el repo público
nombraba el juego: las tres ocurrencias del nombre propio de un videojuego se reemplazaron por
"[título que pide systemd]" y "[un título concreto]". Esto **rompe deliberadamente la regla de cita
textual** de S3, de L1 y de L18 en ese punto: la frase del usuario seguía diciendo que volvió a CachyOS
para probar y jugar a un juego que exige systemd, y ese sentido se conserva. Las menciones genéricas a
"juegos"/"videojuegos" que son parte del propio pedido (S13, S22) se dejan como están porque describen la
instrucción, no el producto.
