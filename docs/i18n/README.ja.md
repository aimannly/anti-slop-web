<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../assets/icons/brand/anti-slop-badge-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="../../assets/icons/brand/anti-slop-badge-moss.svg">
  <img src="../../assets/icons/brand/anti-slop-badge-moss.svg" width="64" height="64" alt="anti-slop-web ロゴマーク">
</picture>

# anti-slop-web

**「いかにも AI 製」な Web サイトの公開を終わらせる。**

エージェントスキル、カスタム SVG アイコンシステム、決定論的リンター、WCAG 2.1 コントラスト監査、リデザイン保護機能、そして品質ゲート付き Vercel 自動デプロイツールを、外部依存ゼロの Python で実装しました。

[![CI](https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg)](../../.github/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-2.4.0-1f5c45)](../../CHANGELOG.md)
[![Lint Rules](https://img.shields.io/badge/rules-69%20lint%20%2B%206%20redesign-0f172a)](../../scripts/slop_lint.py)
[![SVG Icons](https://img.shields.io/badge/custom%20SVGs-52-a63d20)](../../references/icon-system.md)
[![Python](https://img.shields.io/badge/python-3.12%2B-1d4ed8)](../../scripts/slop_lint.py)
[![Dependencies](https://img.shields.io/badge/dependencies-0-14532d)](../../scripts/slop_lint.py)
[![Vercel](https://img.shields.io/badge/deploy-Vercel%20ready-black)](../../references/vercel-deploy.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569)](../../LICENSE)

[English](../../README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · **日本語** · [Español](README.es.md) · [한국어](README.ko.md)

</div>

---

## Before & After：AI スロップからプロ品質の Web サイトへ

AI が生成する Web サイトは、主に 2 つのパターンに陥りがちです。**定番テンプレート型**（紫〜ピンクのグラデーション、多用されたすりガラスカード、抽象的なバズワード、架空のロゴ一覧、`href="#"`）と、**反動テンプレート型（*rebound*）**（業種を問わず使い回される暖色ベージュ背景、イタリック体のセリフ見出し、フォレストグリーン配色）です。

以下は、3 つの異なる業種・言語・WCAG 検証済みカラーキットで、まったく同じ要件から `anti-slop-web` を適用した**前後**の比較です。

![ケース 1 Before / After：クリニック向けシフト管理 SaaS（0.0/100 → 100.0/100）](../before-after-clinic.png)

<p align="center">
  <em>ケース 1（英語・Kit A: Warm Paper &amp; Moss）— <a href="../../examples/slop-landing.html"><code>slop-landing.html</code></a>（<strong>0.0/100</strong>、検出 48 件）→ <a href="../../examples/clean-landing.html"><code>clean-landing.html</code></a>（<strong>100.0/100</strong>、検出 0 件、WCAG AA 28/28 合格）</em>
</p>

| ケース 2 · インドネシアのバイク整備工場（`lang="id"`、Kit B: Limestone & Terracotta） | ケース 3 · 開発者向け Webhook API（Tailwind、Kit C: Cool Chalk & Cobalt） |
|---|---|
| [![ケース 2 Before / After：NotaBengkel](../before-after-bengkel-id.png)](../before-after.md#case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [![ケース 3 Before / After：HookLog](../before-after-devtool.png)](../before-after.md#case-3-developer-webhook-api-tool-tailwind--english) |
| [`slop-landing-id.html`](../../examples/slop-landing-id.html) **14.0/100** → [`clean-landing-id.html`](../../examples/clean-landing-id.html) **100.0/100**（21/21 AA） | [`slop-tailwind.html`](../../examples/slop-tailwind.html) **18.0/100** → [`clean-devtool.html`](../../examples/clean-devtool.html) **100.0/100**（25/25 AA） |

詳細な解説、コピー差分、デスクトップ全画面スクリーンショット、再現コマンドは [**`docs/before-after.md`**](../before-after.md) をご覧ください。

---

## 比較概要

`anti-slop-web` は、コンテンツ優先のワークフロー、2 つの明示モード（**Build** と **Audit / Redesign**）、実サイト学習プロトコル（`DESIGN.md`）、WCAG 検証済み 6 種のカラーキット、22 種のスロップパターン集、**2 つのオフライン Python ツール**（`slop_lint.py` / `token_contrast.py`）、そして**品質ゲート付き Vercel 自動デプロイスクリプト**（`deploy_vercel.py`）を備えています。

| 観点 | 通常の AI プロンプト（*「モダンなサイトを作って」*） | `anti-slop-web` 導入後 |
|---|---|---|
| ビジュアル設計 | 紫〜ピンクのグラデーション、`backdrop-blur`、発光シャドウ、`rounded-3xl` | WCAG 検証済み 6 種のドメイン別パレット（紫やベージュ一辺倒を回避） |
| コピー品質 | 空虚な AI バズワード＋無効な `href="#"` リンク | プレーンテキストのコピーを先に作成。**69 の決定論的 EN/ID ルール**で常套句を遮断 |
| アイコン | キラキラ絵文字、ロケット、線幅のばらつき | **カスタム 24×24 SVG 48 種**（`currentColor` 対応 4 スタイル）＋スプライト |
| アクセシビリティ | 低コントラスト文字、`:focus-visible` 欠落、モバイルナビ非表示 | **WCAG 2.1 AA コントラスト**自動監査（`--suggest`）＋フォーカス／モーション検査 |
| リデザイン安全性 | 有効なルート、入力欄、クリックハンドラーを無言で削除 | **`--before` / `--kept`** スナップショットでリンク・フォーム・ハンドラー・`#id` を保護 |
| デプロイ | 手動 ZIP 作業や不完全な静的サイト設定 | **`deploy_vercel.py`** がスコア `>= 85` を検証し、`.vercel.app` 生成または独自ドメイン設定を実行 |

---

## 主な機能

- **依存関係ゼロ・完全オフライン検査。** Python 3.12+ 標準ライブラリのみで動作し、API キー、実行時 LLM 呼び出し、テレメトリは一切不要です。
- **モダンなフロントエンドに対応。** `.html` / `.htm` / `.css` / `.scss` / `.sass` / `.less` / `.vue` / `.svelte` / `.astro` / `.jsx` / `.tsx` に加え、Tailwind ユーティリティクラス（`bg-purple-600`、`bg-clip-text text-transparent`、`backdrop-blur-xl`、`rounded-3xl`、`text-center`）を直接解析します。
- **コンポーネント認識＆ドキュメント安全。** `.vue` / `.svelte` / `.jsx` / `.tsx` は自動的に部分コンポーネントとして扱われ、`<html lang>` や `<title>` 欠落の誤検知を防ぎます。`<code>` / `<pre>` 内も既定でスキップされます（対象に含めるには `--lint-code`）。
- **バイリンガル（英語・インドネシア語）ルール。** インドネシア語（`copy.id.*`）を自動検出し、敬語とカジュアル表現の混在（`Anda` と `kamu`）も検知します。
- **実在リファレンスに立脚。** [検証済み参考サイト 22 件](../../references/inspiration-sources.md)、[OSS アンチスロップ GitHub リポジトリ 17 件](../../references/github-references.md)、9 セクション構成の [`DESIGN.md` テンプレート](../../assets/design-md-template.md)を同梱しています。
- **Vercel へのエンドツーエンド自動デプロイ。** フレームワークを自動検出し、ドメイン未指定時はクリーンなケバブケースのスラッグを生成します。セキュリティヘッダー付き `vercel.json` の出力や、カスタムドメインの DNS 検証手順案内にも対応します。

---

## カスタム SVG アイコンシステム

[`assets/icons/`](../../assets/icons) には、統一感のある 4 スタイル（`mono-line` / `solid-geometric` / `hairline-editorial` / `duotone-ink`）の **24×24 SVG アイコン 48 種**、**ブランドマーク 3 種**、単一アセットの [`sprite-mono-line.svg`](../../assets/icons/sprite-mono-line.svg) を収録しています。すべて `currentColor` で制御でき、キラキラ表現やロケット、固定グラデーションは含みません。詳細は [`references/icon-system.md`](../../references/icon-system.md) を参照してください。

![カスタム SVG アイコンシステム見本](../icon-specimen.png)

---

## エージェントスキルとして導入

このリポジトリ自体がスキルフォルダーです（ルートに `SKILL.md` を配置しています）。

```bash
# Claude Code（個人用）
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code（プロジェクト単位）
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Gemini / Cursor / Codex / Dola など汎用 Agent Skills ランナー
cp -R anti-slop-web /path/to/workspace/skills/anti-slop-web
```

**Claude Code**、**Gemini**、**Cursor**、**Codex CLI**、**Windsurf**、**OpenCode**、**GitHub Copilot** など `SKILL.md` 対応環境で利用できます。ビルドや `pip install` は不要です。

---

## CLI クイックスタート

```bash
# プロジェクトをスキャン（既定の合格ライン: 85/100）
python3 scripts/slop_lint.py .
python3 scripts/slop_lint.py dist --min-score 90 --check-contrast

# 出力形式: text / json / markdown（PR コメント）/ sarif（GitHub Code Scanning）
python3 scripts/slop_lint.py examples/slop-landing.html --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif

# 言語パック: auto（既定）/ en / id / all
python3 scripts/slop_lint.py examples/slop-landing-id.html --lang id

# ブランドカラーが紫の場合は該当ルールのみ無効化、またはファイル単位で判定
python3 scripts/slop_lint.py src --disable css.purple --per-file

# 全 69 リントルール＋6 リデザイン保護ルールを表示
python3 scripts/slop_lint.py --list-rules

# WCAG 2.1 コントラスト監査（単体実行・最も近い合格 HEX を提案）
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest
```

コントラスト監査ツールは `:root var()` の参照解決と `rgba()` / `hsla()` のアルファ合成を行い、基準未達の色に対して最も近い合格 HEX 値を提案します。

終了コード：`0` 合格（または `--before` 保存完了）、`1` 不合格、`2` 引数・設定・IO エラー。

---

## リデザイン保護スナップショット（`--before` / `--kept`）

既存ページを改修する際、AI エージェントが有効なリンクやフォーム入力欄、隠し CSRF トークン、`#id` アンカー、イベントハンドラーを誤って削除することがあります。改修前に現行の配線を固定してください。

```bash
# 1. 編集前にベースラインを取得（スコア 0/100 でも終了コード 0 で保存）
python3 scripts/slop_lint.py site/ --before .slop-before.json

# 2. リデザイン後、スコア＋WCAG コントラスト＋既存機能の維持を検証
python3 scripts/slop_lint.py site/ --kept .slop-before.json --check-contrast

# 3. 意図的な削除を glob パターンで明示許可
python3 scripts/slop_lint.py site/ --kept .slop-before.json --allow-drop "/legacy-*"
```

- **自動追跡対象：** 有効な `<a href>` リンク（無効な `#` は除外されるため整理を妨げません）、`<form>` の `action`/`id`、`<input>` / `<textarea>` / `<select>`、イベントハンドラー（HTML `on*` / React / Vue / Svelte / HTMX）、参照されている `#id` アンカー、`h1`–`h3` 見出し。
- **回避防止警告：** `suppression_delta` を記録し、ベースラインより `slop-ignore` が増えた場合に警告します。

---

## Vercel へ直接デプロイ

`scripts/deploy_vercel.py` は `slop_lint.py --check-contrast` ゲートを先に実行し、フレームワーク（`Next.js` / `Vite` / `Astro` / `SvelteKit` / `Nuxt` / `Create React App` / 静的 HTML）を自動検出して、必要ならセキュリティ強化済みの `vercel.json` を生成したうえで Vercel へデプロイします。

### ユーザーが事前に一度だけ準備するもの

1. 無料または有料の **Vercel アカウント**（`vercel.com`）。
2. **認証：** ローカルで `vercel login` を一度実行するか、`export VERCEL_TOKEN=<token>` を設定します（`deploy_vercel.py` はトークンを出力・保存しません）。
3. **Node.js 18+**（`npm i -g vercel`、または `PATH` 上に `npx` が必要）。
4. **ドメイン（任意）：** `roster.id` のような独自ドメインを指定するか、**省略**すると `<title>`・`<h1>`・`package.json`・フォルダー名から `https://roster.vercel.app` 形式のスラッグを自動生成します。

### AI が実行するコマンド

```bash
# 1. ローカル環境の準備状況を確認（オフライン・安全）
python3 scripts/deploy_vercel.py ./site --doctor

# 2. 実行計画のプレビュー＋リント／コントラスト検査（リモート変更なし）
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# 3. 自動生成 *.vercel.app サブドメインへデプロイ
python3 scripts/deploy_vercel.py ./site --prod --write-config

# 4. カスタムドメイン（＋ www）を関連付け、DNS 検証手順を出力
python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www

# 5. リデザイン保護付きデプロイ（プッシュ前に --kept も検証）
python3 scripts/deploy_vercel.py ./site --prod --kept .slop-before.json
```

DNS 設定表（`A` / `CNAME` / `TXT`、メール用 `MX` レコード保護）と GitHub Actions テンプレートは [`references/vercel-deploy.md`](../../references/vercel-deploy.md) および [`assets/github-deploy-vercel.yml`](../../assets/github-deploy-vercel.yml) にあります。

---

## GitHub Action として利用

```yaml
- uses: aimannly/anti-slop-web@v2.4.0
  with:
    paths: dist
    min-score: "85"
    check-contrast: "true"
    format: markdown
```

---

## 設定とインライン除外

[`.sloplint.example.json`](../../.sloplint.example.json) をプロジェクトルートに `.sloplint.json` としてコピーするか、ピンポイントでインラインコメントを指定します（下の例では `copy.unlock` ルールに一致させるため英文を記載しています）。

```html
<!-- slop-ignore-next-line: copy.unlock -->
<p>Unlock the clinic front door with a PIN.</p>
```

CSS（`/* slop-ignore: rule */`）および JS/JSX（`// slop-ignore-next-line: rule`）のディレクティブにも対応しています。

---

## スコアリング方式

| カテゴリ | 減点上限 | 例 |
|---|---|---|
| `copy` | 45 | 英語・インドネシア語の常套句、Lorem ipsum、プレースホルダー、汎用 CTA、`Anda`/`kamu` 混在、修辞的な見出し |
| `visual` | 32 | グラデーション文字、既定の紫パレット（CSS + Tailwind）、すりガラス多用、発光効果、22–40px 角丸 |
| `structure` | 25 | プレースホルダー画像、複数の `<h1>`、リンク切れ、壊れた `#id` アンカー、`<main>` / viewport 欠落 |
| `proof` | 16 | 根拠のない「数千社が信頼」、集計期間のない uptime 表記、五つ星アイコン列 |
| `a11y` | 18 | `lang` / `alt` 欠落、空ボタン、ラベルなし入力欄、フォーカスリング欠落、低コントラスト |

**critical** 判定（`copy.lorem` / `copy.placeholder` / `html.placeholder-img`）が 1 件でもあると、合計スコアの上限が **55** に制限され不合格となります。評価基準：`A >= 90`、`B >= 80`、`C >= 65`、`D >= 50`、`F < 50`。

---

## テストとコントリビュート

```bash
make check-all
```

詳細は [`CONTRIBUTING.md`](../../CONTRIBUTING.md)・[`SECURITY.md`](../../SECURITY.md)・[`CODE_OF_CONDUCT.md`](../../CODE_OF_CONDUCT.md)・[`CHANGELOG.md`](../../CHANGELOG.md)、および[英語版のメイン README](../../README.md) を参照してください。

## ライセンス

MIT。[`LICENSE`](../../LICENSE) を参照してください。
