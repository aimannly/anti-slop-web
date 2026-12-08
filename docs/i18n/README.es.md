<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../assets/icons/brand/anti-slop-badge-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="../../assets/icons/brand/anti-slop-badge-moss.svg">
  <img src="../../assets/icons/brand/anti-slop-badge-moss.svg" width="64" height="64" alt="Logotipo de anti-slop-web">
</picture>

# anti-slop-web

**Deja de publicar sitios web que gritan «generado por IA».**

Skill para agentes, sistema de iconos SVG personalizados, linter determinista, auditor de contraste WCAG 2.1, red de seguridad para rediseños y desplegador automático en Vercel con control de calidad — escrito en Python sin dependencias externas.

[![CI](https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg)](../../.github/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-2.5.0-1f5c45)](../../CHANGELOG.md)
[![Lint Rules](https://img.shields.io/badge/rules-72%20lint%20%2B%206%20redesign-0f172a)](../../scripts/slop_lint.py)
[![SVG Icons](https://img.shields.io/badge/custom%20SVGs-52-a63d20)](../../references/icon-system.md)
[![Python](https://img.shields.io/badge/python-3.11%2B-1d4ed8)](../../scripts/slop_lint.py)
[![Dependencies](https://img.shields.io/badge/dependencies-0-14532d)](../../scripts/slop_lint.py)
[![Vercel](https://img.shields.io/badge/deploy-Vercel%20ready-black)](../../references/vercel-deploy.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569)](../../LICENSE)

[English](../../README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **Español** · [한국어](README.ko.md)

</div>

---

## Antes y después: de «AI slop» a sitio web profesional

Los sitios web generados por IA suelen fallar de dos formas predecibles: la **plantilla clásica** (degradado violeta-rosa, tarjetas de vidrio apiladas, frases vacías de marketing, muros de logotipos ficticios, `href="#"`) y la **plantilla de reacción inversa (*rebound*)** (fondo beige cálido, tipografía serif en cursiva y verde bosque repetidos en cualquier sector).

Así lucen exactamente los mismos requisitos **antes** y **después** de aplicar `anti-slop-web` en tres sectores, idiomas y kits de color verificados bajo WCAG:

![Caso 1 Antes y Después: SaaS de gestión de turnos para clínicas (0.0/100 a 100.0/100)](../before-after-clinic.png)

<p align="center">
  <em>Caso 1 (Inglés · Kit A: Warm Paper &amp; Moss) — <a href="../../examples/slop-landing.html"><code>slop-landing.html</code></a> (<strong>0.0/100</strong>, 48 hallazgos) → <a href="../../examples/clean-landing.html"><code>clean-landing.html</code></a> (<strong>100.0/100</strong>, 0 hallazgos, 28/28 WCAG AA aprobados)</em>
</p>

| Caso 2 · Taller de motos en Indonesia (`lang="id"`, Kit B: Limestone & Terracotta) | Caso 3 · API de webhooks para desarrolladores (Tailwind, Kit C: Cool Chalk & Cobalt) |
|---|---|
| [![Caso 2 Antes y Después: NotaBengkel](../before-after-bengkel-id.png)](../before-after.md#case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [![Caso 3 Antes y Después: HookLog](../before-after-devtool.png)](../before-after.md#case-3-developer-webhook-api-tool-tailwind--english) |
| [`slop-landing-id.html`](../../examples/slop-landing-id.html) **14.0/100** → [`clean-landing-id.html`](../../examples/clean-landing-id.html) **100.0/100** (21/21 AA) | [`slop-tailwind.html`](../../examples/slop-tailwind.html) **18.0/100** → [`clean-devtool.html`](../../examples/clean-devtool.html) **100.0/100** (25/25 AA) |

Consulta el desglose completo, las diferencias de redacción, las capturas completas de escritorio y los comandos de reproducción en [**`docs/before-after.md`**](../before-after.md).

---

## Comparativa general

`anti-slop-web` combina un flujo centrado en el contenido, dos modos explícitos (**Build** y **Audit / Redesign**), un protocolo para estudiar sitios reales (`DESIGN.md`), 6 kits de color verificados bajo WCAG, un catálogo de 22 patrones *slop*, **dos herramientas Python sin conexión** (`slop_lint.py` y `token_contrast.py`) y **un desplegador automático en Vercel** (`deploy_vercel.py`).

| Aspecto | Prompt de IA por defecto (*«haz un sitio moderno»*) | Con `anti-slop-web` |
|---|---|---|
| Dirección visual | Degradado púrpura/rosa, `backdrop-blur`, sombras brillantes, `rounded-3xl` | 6 paletas por sector verificadas bajo WCAG (sin monotonía púrpura ni beige) |
| Calidad de textos | Clichés vacíos de IA + enlaces rotos `href="#"` | Borrador en texto plano primero; **72 reglas deterministas EN/ID** bloquean clichés |
| Iconos | Emojis de destellos, cohetes, grosores de trazo inconsistentes | **48 SVG personalizados de 24×24** en 4 familias `currentColor` + *sprite* |
| Accesibilidad | Texto apagado de bajo contraste, sin `:focus-visible`, menú móvil oculto | Auditoría automática de **contraste WCAG 2.1 AA** (`--suggest`) + control de foco y movimiento |
| Seguridad en rediseño | Elimina en silencio rutas activas, campos o manejadores de eventos | Instantáneas **`--before` / `--kept`** bloquean enlaces, formularios, campos, manejadores y `#id` |
| Publicación | Manejo manual de ZIP o configuración estática defectuosa | **`deploy_vercel.py`** exige puntuación `>= 85`, genera `.vercel.app` o vincula tu dominio |

---

## Características principales

- **Cero dependencias, análisis 100 % sin conexión.** Solo utiliza la biblioteca estándar de Python 3.11+ — sin claves API, sin llamadas a LLM durante el análisis y sin telemetría.
- **Compatible con *stacks* modernos.** Analiza `.html`, `.htm`, `.css`, `.scss`, `.sass`, `.less`, `.vue`, `.svelte`, `.astro`, `.jsx` y `.tsx`, incluidas las clases utilitarias de Tailwind CSS (`bg-purple-600`, `bg-clip-text text-transparent`, `backdrop-blur-xl`, `rounded-3xl`, `text-center`).
- **Consciente de componentes y seguro para documentación.** Trata `.vue`, `.svelte`, `.jsx` y `.tsx` como fragmentos (sin falsos positivos por falta de `<html lang>` o `<title>`) y omite bloques `<code>`/`<pre>` por defecto (`--lint-code` para incluirlos).
- **Reglas bilingües EN e ID.** Detecta automáticamente el indonesio (`copy.id.*`), incluida la mezcla de registros formal e informal (`Anda` frente a `kamu`).
- **Basado en referencias reales.** Incluye [22 sitios web de inspiración verificados](../../references/inspiration-sources.md), [17 repositorios GitHub anti-slop de código abierto](../../references/github-references.md) y una [plantilla `DESIGN.md`](../../assets/design-md-template.md) de 9 secciones.
- **Despliegue integral en Vercel.** Detecta el framework automáticamente, genera un *slug* en *kebab-case* cuando no se indica dominio, crea un `vercel.json` reforzado y guía la configuración DNS de dominios personalizados.

---

## Sistema de iconos SVG personalizados

[`assets/icons/`](../../assets/icons) incluye **48 iconos SVG de 24×24** en 4 estilos coherentes (`mono-line`, `solid-geometric`, `hairline-editorial`, `duotone-ink`), **3 isotipos arquitectónicos** y un archivo [`sprite-mono-line.svg`](../../assets/icons/sprite-mono-line.svg) — todos impulsados por `currentColor`, sin destellos, cohetes ni degradados fijos. Las reglas completas y ejemplos de inserción se encuentran en [`references/icon-system.md`](../../references/icon-system.md).

![Muestrario del sistema de iconos SVG personalizados](../icon-specimen.png)

---

## Instalación como skill

Este repositorio **es** la carpeta del skill (`SKILL.md` se encuentra en la raíz):

```bash
# Claude Code (personal)
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code (por proyecto)
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Gemini / Cursor / Codex / Dola u otros ejecutores de Agent Skills
cp -R anti-slop-web /path/to/workspace/skills/anti-slop-web
```

Funciona con **Claude Code**, **Gemini**, **Cursor**, **Codex CLI**, **Windsurf**, **OpenCode**, **GitHub Copilot** y cualquier ejecutor compatible con `SKILL.md`. No requiere compilación ni `pip install`.

---

## Uso rápido por CLI

```bash
# Analizar un proyecto o archivo (umbral por defecto: 85/100)
python3 scripts/slop_lint.py .
python3 scripts/slop_lint.py dist --min-score 90 --check-contrast

# Formatos: text, json, markdown (comentarios PR), sarif (GitHub Code Scanning)
python3 scripts/slop_lint.py examples/slop-landing.html --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif

# Paquetes de idioma: auto (por defecto), en, id, all
python3 scripts/slop_lint.py examples/slop-landing-id.html --lang id

# Desactivar una regla para colores de marca reales o validar cada archivo por separado
python3 scripts/slop_lint.py src --disable css.purple --per-file

# Listar las 72 reglas de análisis + 6 reglas de preservación de rediseño
python3 scripts/slop_lint.py --list-rules

# Auditoría WCAG 2.1 independiente con sugerencias de color hexadecimal accesible
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest
```

El auditor resuelve cadenas `:root var()`, calcula la composición alfa de `rgba()`/`hsla()` y sugiere el color hexadecimal accesible más cercano.

Códigos de salida: `0` aprobado (o instantánea `--before` guardada), `1` fallido, `2` error de uso, configuración o E/S.

---

## Protección de rediseño (`--before` / `--kept`)

Al rediseñar una página existente, los agentes de IA suelen eliminar sin querer enlaces activos, campos de formulario, tokens CSRF ocultos, anclajes `#id` o manejadores de eventos. Bloquea primero la estructura funcional:

```bash
# 1. Guardar la línea base antes de editar (siempre devuelve 0 aunque la puntuación sea 0/100)
python3 scripts/slop_lint.py site/ --before .slop-before.json

# 2. Rediseñar y verificar puntuación + contraste WCAG + elementos preservados
python3 scripts/slop_lint.py site/ --kept .slop-before.json --check-contrast

# 3. Aprobar eliminaciones intencionales mediante patrones glob
python3 scripts/slop_lint.py site/ --kept .slop-before.json --allow-drop "/legacy-*"
```

- **Rastrea automáticamente:** enlaces `<a href>` reales (ignora `#` vacíos para no bloquear su limpieza), acciones/ID de `<form>`, campos `<input>`/`<textarea>`/`<select>`, manejadores de eventos (HTML `on*`, React, Vue, Svelte, HTMX), anclajes `#id` referenciados y encabezados `h1`–`h3`.
- **Alerta antitrampas:** mide `suppression_delta` y avisa si se añadieron nuevas directivas `slop-ignore` respecto a la línea base.

---

## Despliegue directo en Vercel

`scripts/deploy_vercel.py` ejecuta primero `slop_lint.py --check-contrast`, detecta el framework (`Next.js`, `Vite`, `Astro`, `SvelteKit`, `Nuxt`, `Create React App` o HTML estático), genera un `vercel.json` seguro si se solicita y despliega directamente en Vercel.

### Qué prepara el usuario una sola vez

1. Una **cuenta de Vercel** gratuita o de pago (`vercel.com`).
2. **Autenticación:** ejecutar `vercel login` una vez en local, **o** definir `export VERCEL_TOKEN=<token>` (`deploy_vercel.py` nunca imprime ni guarda tokens en disco).
3. **Node.js 18+** (`npm i -g vercel`, o `npx` disponible en `PATH`).
4. **Dominio (opcional):** indicar un dominio propio como `roster.id`, **u omitirlo** para que la IA genere automáticamente un *slug* limpio (`https://roster.vercel.app`) a partir de `<title>`, `<h1>`, `package.json` o el nombre de la carpeta.

### Comandos que ejecuta la IA

```bash
# 1. Comprobar requisitos locales (sin conexión, seguro)
python3 scripts/deploy_vercel.py ./site --doctor

# 2. Previsualizar comandos y ejecutar control de lint/contraste (sin cambios remotos)
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# 3. Desplegar con subdominio *.vercel.app generado automáticamente
python3 scripts/deploy_vercel.py ./site --prod --write-config

# 4. Desplegar con dominio personalizado (+ www) y mostrar pasos de verificación DNS
python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www

# 5. Despliegue seguro tras rediseño (valida también la instantánea --kept)
python3 scripts/deploy_vercel.py ./site --prod --kept .slop-before.json
```

La tabla DNS completa (`A` / `CNAME` / `TXT`, protección de registros `MX` de correo) y la plantilla de GitHub Actions están en [`references/vercel-deploy.md`](../../references/vercel-deploy.md) y [`assets/github-deploy-vercel.yml`](../../assets/github-deploy-vercel.yml).

---

## GitHub Action

```yaml
- uses: aimannly/anti-slop-web@v2.5.0
  with:
    paths: dist
    min-score: "85"
    check-contrast: "true"
    format: markdown
```

---

## Configuración y supresión en línea

Copia [`.sloplint.example.json`](../../.sloplint.example.json) como `.sloplint.json` en la raíz del proyecto, o usa comentarios en línea precisos (el ejemplo conserva la frase en inglés para coincidir con la regla `copy.unlock`):

```html
<!-- slop-ignore-next-line: copy.unlock -->
<p>Unlock the clinic front door with a PIN.</p>
```

También se admiten directivas en CSS (`/* slop-ignore: rule */`) y JS/JSX (`// slop-ignore-next-line: rule`).

---

## Sistema de puntuación

| Categoría | Límite de penalización | Ejemplos |
|---|---|---|
| `copy` | 45 | clichés EN/ID, Lorem ipsum, marcadores de posición, CTA genéricos, mezcla `Anda`/`kamu`, titulares retóricos |
| `visual` | 32 | texto con degradado, paleta púrpura por defecto (CSS + Tailwind), vidrio apilado, brillo, radio 22–40px |
| `structure` | 25 | imágenes de relleno, múltiples `<h1>`, enlaces vacíos (`#`), anclajes `#id` rotos, falta `<main>` / viewport |
| `proof` | 16 | *«trusted by thousands»*, disponibilidad (*uptime*) sin periodo ni fuente, filas de cinco estrellas |
| `a11y` | 18 | falta `lang`/`alt`, botones vacíos, campos sin etiqueta, sin anillo de foco, bajo contraste |

Cualquier hallazgo **critical** (`copy.lorem`, `copy.placeholder`, `html.placeholder-img`) limita la puntuación máxima a **55** y hace fallar la comprobación. Calificaciones: `A >= 90`, `B >= 80`, `C >= 65`, `D >= 50`, `F < 50`.

---

## Pruebas y contribución

```bash
make check-all
```

Consulta [`CONTRIBUTING.md`](../../CONTRIBUTING.md), [`SECURITY.md`](../../SECURITY.md), [`CODE_OF_CONDUCT.md`](../../CODE_OF_CONDUCT.md), [`CHANGELOG.md`](../../CHANGELOG.md) y el [README principal en inglés](../../README.md).

## Licencia

MIT. Ver [`LICENSE`](../../LICENSE).
