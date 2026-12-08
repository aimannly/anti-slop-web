<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../assets/icons/brand/anti-slop-badge-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="../../assets/icons/brand/anti-slop-badge-moss.svg">
  <img src="../../assets/icons/brand/anti-slop-badge-moss.svg" width="64" height="64" alt="Logo anti-slop-web">
</picture>

# anti-slop-web

**Berhenti merilis website yang langsung terasa "buatan AI."**

Skill agen AI, sistem ikon SVG kustom, linter deterministik, auditor kontras WCAG 2.1, pengaman redesign, dan skrip deploy Vercel berpenjaga lint — ditulis dalam Python tanpa dependensi eksternal.

[![CI](https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg)](../../.github/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-2.5.0-1f5c45)](../../CHANGELOG.md)
[![Lint Rules](https://img.shields.io/badge/rules-72%20lint%20%2B%206%20redesign-0f172a)](../../scripts/slop_lint.py)
[![SVG Icons](https://img.shields.io/badge/custom%20SVGs-52-a63d20)](../../references/icon-system.md)
[![Python](https://img.shields.io/badge/python-3.11%2B-1d4ed8)](../../scripts/slop_lint.py)
[![Dependencies](https://img.shields.io/badge/dependencies-0-14532d)](../../scripts/slop_lint.py)
[![Vercel](https://img.shields.io/badge/deploy-Vercel%20ready-black)](../../references/vercel-deploy.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569)](../../LICENSE)

[English](../../README.md) · **Bahasa Indonesia** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md) · [한국어](README.ko.md)

</div>

---

## Before & After: Dari AI Slop ke Website Profesional

Website buatan AI umumnya gagal melalui dua pola yang mudah ditebak: **template klasik** (hero gradasi ungu–merah muda, tumpukan kartu kaca, *"Solusi terbaik di era digital yang serba cepat"*, deretan logo fiktif, `href="#"`) dan **template reaksi balik (*rebound*)** (latar krem hangat, judul serif miring, dan warna hijau hutan yang diulang di semua situs tanpa memandang industrinya).

Berikut perbandingan hasil dari *brief* yang sama persis **sebelum** dan **sesudah** menjalankan `anti-slop-web` pada tiga industri, bahasa, dan paket warna terverifikasi WCAG:

![Kasus 1 Before dan After: SaaS Penjadwalan Staf Klinik (0.0/100 menjadi 100.0/100)](../before-after-clinic.png)

<p align="center">
  <em>Kasus 1 (Bahasa Inggris · Kit A: Warm Paper &amp; Moss) — <a href="../../examples/slop-landing.html"><code>slop-landing.html</code></a> (<strong>0.0/100</strong>, 48 temuan) → <a href="../../examples/clean-landing.html"><code>clean-landing.html</code></a> (<strong>100.0/100</strong>, 0 temuan, 28/28 lulus WCAG AA)</em>
</p>

| Kasus 2 · Bengkel Motor Indonesia (`lang="id"`, Kit B: Limestone & Terracotta) | Kasus 3 · API Webhook Developer (Tailwind, Kit C: Cool Chalk & Cobalt) |
|---|---|
| [![Kasus 2 Before dan After: NotaBengkel](../before-after-bengkel-id.png)](../before-after.md#case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [![Kasus 3 Before dan After: HookLog](../before-after-devtool.png)](../before-after.md#case-3-developer-webhook-api-tool-tailwind--english) |
| [`slop-landing-id.html`](../../examples/slop-landing-id.html) **14.0/100** → [`clean-landing-id.html`](../../examples/clean-landing-id.html) **100.0/100** (21/21 AA) | [`slop-tailwind.html`](../../examples/slop-tailwind.html) **18.0/100** → [`clean-devtool.html`](../../examples/clean-devtool.html) **100.0/100** (25/25 AA) |

Rincian lengkap, perbandingan *copy*, tangkapan layar penuh desktop, dan perintah reproduksi tersedia di [**`docs/before-after.md`**](../before-after.md).

---

## Ringkasan perbandingan

`anti-slop-web` memadukan alur kerja *content-first*, dua mode eksplisit (**Build** dan **Audit / Redesign**), protokol belajar situs nyata (`DESIGN.md`), 6 paket warna terverifikasi WCAG, katalog 22 pola *slop*, **dua utilitas Python offline** (`slop_lint.py` dan `token_contrast.py`), serta **satu skrip deploy otomatis ke Vercel** (`deploy_vercel.py`).

| Aspek | Prompt AI bawaan (*"buatkan situs modern"*) | Dengan `anti-slop-web` |
|---|---|---|
| Arah visual | Gradasi ungu/merah muda, `backdrop-blur`, efek *glow*, `rounded-3xl` | 6 palet sesuai domain yang terverifikasi WCAG (tidak terjebak ungu atau krem monoton) |
| Kualitas teks | Kata klise generik + tautan mati `href="#"` | Naskah teks polos lebih dulu; **72 aturan deterministik EN/ID** menyaring klise |
| Ikon | Emoji kilau, roket, ketebalan garis tidak seragam | **48 ikon SVG kustom 24×24** dalam 4 gaya monokrom/`currentColor` + *sprite* |
| Aksesibilitas | Teks redup berkontras rendah, tanpa `:focus-visible`, navigasi seluler tersembunyi | Pemeriksa **kontras WCAG 2.1 AA** otomatis (`--suggest`) + gerbang fokus/gerak |
| Keamanan redesign | Menghapus rute aktif, input, atau *event handler* tanpa pemberitahuan | Snapshot **`--before` / `--kept`** mengunci tautan, formulir, input, handler, dan `#id` |
| Rilis ke produksi | Unggah ZIP manual atau konfigurasi statis bermasalah | **`deploy_vercel.py`** mewajibkan skor `>= 85`, membuat slug `.vercel.app` otomatis, atau menautkan domain kustom |

---

## Fitur utama

- **Tanpa dependensi, linting 100% offline.** Murni pustaka standar Python 3.11+ — tanpa API key, tanpa panggilan LLM saat linting, dan tanpa telemetri.
- **Mendukung *stack* frontend modern.** Memindai `.html`, `.htm`, `.css`, `.scss`, `.sass`, `.less`, `.vue`, `.svelte`, `.astro`, `.jsx`, dan `.tsx`, termasuk kelas utilitas Tailwind CSS (`bg-purple-600`, `bg-clip-text text-transparent`, `backdrop-blur-xl`, `rounded-3xl`, `text-center`).
- **Sadar komponen & aman untuk dokumentasi.** Otomatis memperlakukan `.vue`, `.svelte`, `.jsx`, dan `.tsx` sebagai komponen parsial (tanpa *false positive* akibat tidak adanya `<html lang>` atau `<title>`), serta melewatkan teks di dalam `<code>`/`<pre>` secara bawaan (gunakan `--lint-code` untuk menyertakannya).
- **Aturan teks bilingual (EN & ID).** Mendeteksi Bahasa Indonesia secara otomatis (`copy.id.*`), termasuk inkonsistensi sapaan formal vs. santai (`Anda` vs. `kamu`).
- **Berbasis referensi nyata.** Dilengkapi [22 website inspirasi terverifikasi](../../references/inspiration-sources.md), [17 repositori GitHub anti-slop sumber terbuka](../../references/github-references.md), dan [templat `DESIGN.md`](../../assets/design-md-template.md) berisi 9 bagian.
- **Deploy ujung-ke-ujung ke Vercel.** Mendeteksi framework secara otomatis, membuat slug proyek *kebab-case* bersih bila domain tidak diisi, membuat `vercel.json` dengan header keamanan, serta membantu konfigurasi domain kustom dan verifikasi DNS.

---

## Sistem ikon SVG kustom

[`assets/icons/`](../../assets/icons) menyediakan **48 ikon SVG kustom 24×24** dalam 4 gaya serasi (`mono-line`, `solid-geometric`, `hairline-editorial`, `duotone-ink`), **3 logo mark arsitektural**, dan satu berkas [`sprite-mono-line.svg`](../../assets/icons/sprite-mono-line.svg) — seluruhnya memakai `currentColor` tanpa kilau, roket, atau gradasi bawaan. Panduan lengkap dan contoh penggunaan tersedia di [`references/icon-system.md`](../../references/icon-system.md).

![Spesimen Sistem Ikon SVG Kustom Non-Slop](../icon-specimen.png)

---

## Instalasi sebagai skill agen

Repositori ini **adalah** direktori skill itu sendiri (`SKILL.md` berada di root):

```bash
# Claude Code (personal)
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code (per proyek)
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Gemini / Cursor / Codex / Dola / runner Agent Skills lainnya
cp -R anti-slop-web /path/to/workspace/skills/anti-slop-web
```

Kompatibel dengan **Claude Code**, **Gemini**, **Cursor**, **Codex CLI**, **Windsurf**, **OpenCode**, **GitHub Copilot**, dan runner lain yang mendukung `SKILL.md` tanpa tahap *build* atau `pip install`.

---

## Panduan cepat CLI

```bash
# Pindai direktori atau berkas (ambang lulus bawaan: 85/100)
python3 scripts/slop_lint.py .
python3 scripts/slop_lint.py dist --min-score 90 --check-contrast

# Format output: text, json, markdown (komentar PR), sarif (GitHub Code Scanning)
python3 scripts/slop_lint.py examples/slop-landing.html --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif

# Paket bahasa: auto (bawaan), en, id, all
python3 scripts/slop_lint.py examples/slop-landing-id.html --lang id

# Nonaktifkan aturan untuk warna merek asli, atau cek ambang per berkas
python3 scripts/slop_lint.py src --disable css.purple --per-file

# Tampilkan seluruh 72 aturan lint + 6 aturan pengaman redesign
python3 scripts/slop_lint.py --list-rules

# Auditor kontras WCAG 2.1 mandiri dengan saran hex terdekat yang lulus
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest
```

Auditor kontras menelusuri rantai `:root var()`, menghitung komposisi alfa `rgba()`/`hsla()`, memeriksa AA/AAA, dan menyarankan warna hex terdekat yang memenuhi standar.

Kode keluar: `0` lulus (atau snapshot `--before` tersimpan), `1` gagal, `2` kesalahan argumen/konfigurasi/IO.

---

## Pengaman redesign (`--before` / `--kept`)

Saat meredesain halaman yang sudah berjalan, agen AI sering tanpa sengaja menghapus tautan aktif, input formulir, token CSRF tersembunyi, anchor `#id`, atau *event handler*. Kunci elemen fungsional penting (*wiring*) terlebih dahulu:

```bash
# 1. Rekam kondisi awal sebelum mengedit (selalu keluar 0 meski skor awal 0/100)
python3 scripts/slop_lint.py site/ --before .slop-before.json

# 2. Redesign situs, lalu verifikasi skor + kontras WCAG + elemen yang dipertahankan
python3 scripts/slop_lint.py site/ --kept .slop-before.json --check-contrast

# 3. Setujui penghapusan yang memang disengaja dengan pola glob
python3 scripts/slop_lint.py site/ --kept .slop-before.json --allow-drop "/legacy-*"
```

- **Dilacak otomatis:** tautan `<a href>` nyata (tautan mati `#` diabaikan agar pembersihan tidak memblokir), atribut `action`/`id` pada `<form>`, bidang `<input>`/`<textarea>`/`<select>`, *event handler* (HTML `on*`, React, Vue, Svelte, HTMX), anchor `#id` yang direferensikan, serta heading `h1`–`h3`.
- **Peringatan anti-curang:** memantau `suppression_delta` dan memberi peringatan jika jumlah direktif `slop-ignore` bertambah dibanding baseline.

---

## Deploy langsung ke Vercel

`scripts/deploy_vercel.py` menjalankan gerbang `slop_lint.py --check-contrast` terlebih dahulu, mendeteksi framework Anda (`Next.js`, `Vite`, `Astro`, `SvelteKit`, `Nuxt`, `Create React App`, atau HTML statis), membuat `vercel.json` bila diminta, lalu melakukan deploy ke Vercel.

### Yang perlu Anda siapkan sekali saja

1. **Akun Vercel** gratis atau berbayar (`vercel.com`).
2. **Autentikasi:** jalankan `vercel login` sekali di mesin lokal, **atau** atur `export VERCEL_TOKEN=<token>` (`deploy_vercel.py` tidak pernah mencetak atau menyimpan token ke disk).
3. **Node.js 18+** (`npm i -g vercel`, atau `npx` tersedia di `PATH`).
4. **Pilihan domain (opsional):** berikan domain kustom seperti `roster.id`, **atau kosongkan** agar AI otomatis membuat slug bersih (`https://roster.vercel.app`) dari `<title>`, `<h1>`, `package.json`, atau nama folder.

### Perintah yang dijalankan AI

```bash
# 1. Cek kesiapan lokal (offline, aman)
python3 scripts/deploy_vercel.py ./site --doctor

# 2. Pratinjau rencana perintah + jalankan gerbang lint & kontras (tanpa perubahan jarak jauh)
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# 3. Deploy dengan subdomain *.vercel.app otomatis
python3 scripts/deploy_vercel.py ./site --prod --write-config

# 4. Deploy dengan domain kustom (+ www) dan cetak langkah verifikasi DNS
python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www

# 5. Deploy aman untuk redesign (memeriksa snapshot --kept sebelum rilis)
python3 scripts/deploy_vercel.py ./site --prod --kept .slop-before.json
```

Tabel konfigurasi DNS lengkap (`A` / `CNAME` / `TXT`, keamanan `MX` email) dan templat GitHub Actions tersedia di [`references/vercel-deploy.md`](../../references/vercel-deploy.md) dan [`assets/github-deploy-vercel.yml`](../../assets/github-deploy-vercel.yml).

---

## GitHub Action

Pasang [`action.yml`](../../action.yml) bawaan pada workflow repositori Anda:

```yaml
- uses: aimannly/anti-slop-web@v2.5.0
  with:
    paths: dist
    min-score: "85"
    check-contrast: "true"
    format: markdown
```

---

## Konfigurasi & pengecualian inline

Salin [`.sloplint.example.json`](../../.sloplint.example.json) menjadi `.sloplint.json` di root proyek, atau gunakan komentar inline terarah:

```html
<!-- slop-ignore-next-line: copy.unlock (menekan aturan untuk kata "Unlock" pada konteks harfiah) -->
<p>Unlock the clinic front door with a PIN.</p>
```

Direktif CSS (`/* slop-ignore: rule */`) dan JS/JSX (`// slop-ignore-next-line: rule`) juga didukung.

---

## Sistem skor

| Kategori | Batas pengurangan | Contoh |
|---|---|---|
| `copy` | 45 | kata klise EN/ID, Lorem ipsum, placeholder, CTA generik, campur `Anda`/`kamu`, judul retoris |
| `visual` | 32 | teks gradasi, palet ungu bawaan (CSS + Tailwind), tumpukan kartu kaca, efek *glow*, radius 22–40px |
| `structure` | 25 | gambar placeholder, duplikat `<h1>`, tautan mati, `#id` rusak, tanpa `<main>` / viewport |
| `proof` | 16 | *"trusted by thousands"*, *"dipercaya ribuan"*, klaim *uptime* tanpa periode, deretan lima bintang |
| `a11y` | 18 | tanpa `lang`/`alt`, tombol kosong, input tanpa label, tanpa ring fokus, kontras rendah |

Setiap temuan **critical** (`copy.lorem`, `copy.placeholder`, `html.placeholder-img`) membatasi skor maksimal di **55** dan langsung menggagalkan pemeriksaan. Peringkat: `A >= 90`, `B >= 80`, `C >= 65`, `D >= 50`, `F < 50`.

---

## Pengujian & kontribusi

```bash
make check-all
```

Baca [`CONTRIBUTING.md`](../../CONTRIBUTING.md), [`SECURITY.md`](../../SECURITY.md), [`CODE_OF_CONDUCT.md`](../../CODE_OF_CONDUCT.md), dan [`CHANGELOG.md`](../../CHANGELOG.md). Dokumentasi referensi utama dan `README.md` root selalu dipelihara dalam [Bahasa Inggris](../../README.md).

## Lisensi

MIT. Lihat [`LICENSE`](../../LICENSE).
