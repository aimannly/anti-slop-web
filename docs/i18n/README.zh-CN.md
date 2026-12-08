<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../assets/icons/brand/anti-slop-badge-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="../../assets/icons/brand/anti-slop-badge-moss.svg">
  <img src="../../assets/icons/brand/anti-slop-badge-moss.svg" width="64" height="64" alt="anti-slop-web 标志">
</picture>

# anti-slop-web

**别再发布一眼就能看出“AI 生成感”的网站。**

面向 AI 智能体的网站设计技能、自定义 SVG 图标系统、确定性静态检查器、WCAG 2.1 对比度审计工具、重构保护机制以及带质量门禁的 Vercel 自动部署工具——完全基于零依赖 Python 编写。

[![CI](https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg)](../../.github/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-2.5.0-1f5c45)](../../CHANGELOG.md)
[![Lint Rules](https://img.shields.io/badge/rules-72%20lint%20%2B%206%20redesign-0f172a)](../../scripts/slop_lint.py)
[![SVG Icons](https://img.shields.io/badge/custom%20SVGs-52-a63d20)](../../references/icon-system.md)
[![Python](https://img.shields.io/badge/python-3.11%2B-1d4ed8)](../../scripts/slop_lint.py)
[![Dependencies](https://img.shields.io/badge/dependencies-0-14532d)](../../scripts/slop_lint.py)
[![Vercel](https://img.shields.io/badge/deploy-Vercel%20ready-black)](../../references/vercel-deploy.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569)](../../LICENSE)

[English](../../README.md) · [Bahasa Indonesia](README.id.md) · **简体中文** · [日本語](README.ja.md) · [Español](README.es.md) · [한국어](README.ko.md)

</div>

---

## 改造前后对比：从 AI 模板味到专业网站

AI 生成的网站通常有两种可预测的通病：**经典模板味**（紫粉渐变首屏、堆叠毛玻璃卡片、空洞的“AI 赋能工作流”套话、虚假 Logo 墙、`href="#"`）以及**反向模板味（rebound）**（不区分行业，一律套用暖米色背景、斜体衬线标题与森林绿配色）。

以下展示了在三个不同行业、语言和通过 WCAG 校验的配色方案中，使用完全相同的需求说明运行 `anti-slop-web` **前后**的效果：

![案例 1 改造前后对比：诊所员工排班 SaaS（0.0/100 提升至 100.0/100）](../before-after-clinic.png)

<p align="center">
  <em>案例 1（英文 · Kit A：Warm Paper &amp; Moss）—— <a href="../../examples/slop-landing.html"><code>slop-landing.html</code></a>（<strong>0.0/100</strong>，48 项问题）→ <a href="../../examples/clean-landing.html"><code>clean-landing.html</code></a>（<strong>100.0/100</strong>，0 项问题，28/28 项通过 WCAG AA）</em>
</p>

| 案例 2 · 印尼摩托车维修店（`lang="id"`，Kit B：Limestone & Terracotta） | 案例 3 · 开发者 Webhook API（Tailwind，Kit C：Cool Chalk & Cobalt） |
|---|---|
| [![案例 2 改造前后对比：NotaBengkel](../before-after-bengkel-id.png)](../before-after.md#case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [![案例 3 改造前后对比：HookLog](../before-after-devtool.png)](../before-after.md#case-3-developer-webhook-api-tool-tailwind--english) |
| [`slop-landing-id.html`](../../examples/slop-landing-id.html) **14.0/100** → [`clean-landing-id.html`](../../examples/clean-landing-id.html) **100.0/100**（21/21 AA） | [`slop-tailwind.html`](../../examples/slop-tailwind.html) **18.0/100** → [`clean-devtool.html`](../../examples/clean-devtool.html) **100.0/100**（25/25 AA） |

完整拆解、文案差异对比、桌面端整页截图与本地复现命令请参见 [**`docs/before-after.md`**](../before-after.md)。

---

## 效果对比一览

`anti-slop-web` 结合内容优先工作流、两种显式模式（**Build 新建** 与 **Audit / Redesign 审查与重构**）、真实网站学习协议（`DESIGN.md`）、6 套通过 WCAG 校验的配色方案、22 种模板化模式目录、**两个离线 Python 工具**（`slop_lint.py` 与 `token_contrast.py`），以及**一个带质量门禁的 Vercel 自动部署脚本**（`deploy_vercel.py`）。

| 维度 | 默认 AI 提示词（*“做一个现代网站”*） | 使用 `anti-slop-web` |
|---|---|---|
| 视觉方向 | 紫粉渐变、`backdrop-blur`、霓虹发光阴影、`rounded-3xl` | 6 套通过 WCAG 校验的行业配色（不陷入紫色或单调米色） |
| 文案质量 | 空洞的 AI 营销套话 + 无效的 `href="#"` 链接 | 先写纯文本 copy deck；**72 条确定性英/印尼语规则**拦截陈词滥调 |
| 图标系统 | 闪烁表情符号、火箭图标、描边粗细不统一 | **48 个自定义 24×24 SVG 图标**（4 套单色/`currentColor` 风格）+ 雪碧图 |
| 无障碍性 | 低对比度浅灰文字、缺少 `:focus-visible`、隐藏移动端导航 | 自动 **WCAG 2.1 AA 对比度**检查（`--suggest`）+ 焦点与减弱动效门禁 |
| 重构安全 | 悄悄删掉有效路由、表单输入框或点击事件处理器 | **`--before` / `--kept`** 快照锁定链接、表单、输入框、事件处理器与 `#id` |
| 上线部署 | 手动打包 ZIP 或静态站点配置出错 | **`deploy_vercel.py`** 强制评分 `>= 85`，自动生成 `.vercel.app` 域名或绑定自定义域名 |

---

## 核心特性

- **零依赖，100% 离线检查。** 仅使用 Python 3.11+ 标准库——无需 API Key，检查时不调用大模型，无任何遥测。
- **适配主流前端技术栈。** 扫描 `.html`、`.htm`、`.css`、`.scss`、`.sass`、`.less`、`.vue`、`.svelte`、`.astro`、`.jsx` 与 `.tsx`，直接识别 Tailwind 原子类（`bg-purple-600`、`bg-clip-text text-transparent`、`backdrop-blur-xl`、`rounded-3xl`、`text-center`）。
- **组件感知与文档安全。** 自动将 `.vue`、`.svelte`、`.jsx`、`.tsx` 识别为组件片段（不会误报缺少 `<html lang>` 或 `<title>`），默认跳过 `<code>`/`<pre>` 代码块（如需检查可加 `--lint-code`）。
- **英/印尼双语文案规则。** 自动识别印度尼西亚语（`copy.id.*`），并检测敬语与非正式称谓混用（`Anda` 与 `kamu`）。
- **以真实参考为依据。** 内置 [22 个经过验证的灵感网站](../../references/inspiration-sources.md)、[17 个开源反模板化 GitHub 仓库](../../references/github-references.md)以及包含 9 个章节的 [`DESIGN.md` 模板](../../assets/design-md-template.md)。
- **端到端 Vercel 部署。** 自动检测前端框架，未指定域名时自动生成规范的 kebab-case 项目别名，按需生成加固安全头的 `vercel.json`，并支持可选自定义域名及 DNS 验证指引。

---

## 自定义 SVG 图标系统

[`assets/icons/`](../../assets/icons) 提供 **48 个定制 24×24 SVG 图标**（涵盖 `mono-line`、`solid-geometric`、`hairline-editorial`、`duotone-ink` 四种统一风格）、**3 个几何品牌标志**以及单文件雪碧图 [`sprite-mono-line.svg`](../../assets/icons/sprite-mono-line.svg)——全部基于 `currentColor` 渲染，不含闪烁星标、火箭或硬编码渐变。详细规范与内联/雪碧图代码片段见 [`references/icon-system.md`](../../references/icon-system.md)。

![自定义非模板化 SVG 图标系统样本图](../icon-specimen.png)

---

## 作为 Agent Skill 安装

本仓库本身即是一个完整的技能目录（`SKILL.md` 位于根目录）：

```bash
# Claude Code（个人全局）
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code（单个项目）
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Gemini / Cursor / Codex / Dola 等通用 Agent Skills 运行器
cp -R anti-slop-web /path/to/workspace/skills/anti-slop-web
```

兼容 **Claude Code**、**Gemini**、**Cursor**、**Codex CLI**、**Windsurf**、**OpenCode**、**GitHub Copilot** 以及所有支持 `SKILL.md` 的运行器，无需构建步骤或 `pip install`。

---

## 命令行快速开始

```bash
# 扫描目录或文件（默认及格线：85/100）
python3 scripts/slop_lint.py .
python3 scripts/slop_lint.py dist --min-score 90 --check-contrast

# 输出格式：text、json、markdown（PR 评论）、sarif（GitHub 代码扫描）
python3 scripts/slop_lint.py examples/slop-landing.html --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif

# 语言包：auto（默认）、en、id、all
python3 scripts/slop_lint.py examples/slop-landing-id.html --lang id

# 若品牌主色本身为紫色可单独关闭规则，或按单文件卡控分数
python3 scripts/slop_lint.py src --disable css.purple --per-file

# 查看全部 72 条检查规则 + 6 条重构保护规则
python3 scripts/slop_lint.py --list-rules

# 独立 WCAG 2.1 对比度审计并推荐最接近的合规 HEX 色值
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest
```

对比度审计工具会解析 `:root var()` 变量链、计算 `rgba()`/`hsla()` 的 Alpha 合成结果，并给出最接近的 AA/AAA 合规十六进制色值建议。

退出码：`0` 通过（或 `--before` 快照已保存），`1` 未通过，`2` 参数/配置/IO 错误。

---

## 重构保护快照（`--before` / `--kept`）

改版现有页面时，AI 智能体常常会意外删除有效链接、表单输入项、隐藏的 CSRF Token、锚点 `#id` 或点击/提交事件处理器。建议先锁定现有交互绑定：

```bash
# 1. 修改前记录基线（即使页面得分为 0/100 也会以退出码 0 完成保存）
python3 scripts/slop_lint.py site/ --before .slop-before.json

# 2. 完成改版后，同时核验得分、WCAG 对比度与既有交互绑定
python3 scripts/slop_lint.py site/ --kept .slop-before.json --check-contrast

# 3. 使用通配符显式批准有意移除的旧路径
python3 scripts/slop_lint.py site/ --kept .slop-before.json --allow-drop "/legacy-*"
```

- **自动追踪：** 真实的 `<a href>` 链接（会忽略无效的 `#` 占位链接，清理它们不会触发报错）、`<form>` 的 `action`/`id`、`<input>`/`<textarea>`/`<select>` 字段、事件处理器（HTML `on*`、React、Vue、Svelte、HTMX）、结构性/被引用的 `#id` 锚点，以及 `h1`–`h3` 标题。
- **防绕过提醒：** 统计 `suppression_delta`，若相较基线新增了 `slop-ignore` 豁免注释则会发出警告。

---

## 直接部署到 Vercel

`scripts/deploy_vercel.py` 会先执行 `slop_lint.py --check-contrast` 质量门禁，自动识别项目框架（`Next.js`、`Vite`、`Astro`、`SvelteKit`、`Nuxt`、`Create React App` 或纯静态 HTML），按需生成安全加固的 `vercel.json`，随后直接部署到 Vercel。

### 用户仅需提前准备一次

1. 一个免费或付费的 **Vercel 账号**（`vercel.com`）。
2. **身份认证：** 在本地运行一次 `vercel login`，**或**设置环境变量 `export VERCEL_TOKEN=<token>`（`deploy_vercel.py` 绝不会打印或向磁盘写入令牌）。
3. **Node.js 18+**（已安装 `npm i -g vercel`，或 `PATH` 中可用 `npx`）。
4. **域名选择（可选）：** 提供自定义域名（例如 `roster.id`），**或留空**由 AI 根据 `<title>`、`<h1>`、`package.json` 或目录名自动生成干净的子域名（`https://roster.vercel.app`）。

### AI 自动执行的命令

```bash
# 1. 检查本地环境就绪状态（离线、安全）
python3 scripts/deploy_vercel.py ./site --doctor

# 2. 预览完整命令计划并运行检查与对比度门禁（不做任何远程变更）
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# 3. 使用自动生成的 *.vercel.app 子域名部署
python3 scripts/deploy_vercel.py ./site --prod --write-config

# 4. 绑定自定义域名（含 www）并输出 DNS 验证步骤
python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www

# 5. 重构安全部署（推送前同时校验 --kept 快照）
python3 scripts/deploy_vercel.py ./site --prod --kept .slop-before.json
```

完整的 DNS 配置表（`A` / `CNAME` / `TXT` 与邮件 `MX` 记录保护）以及 GitHub Actions 持续部署模板见 [`references/vercel-deploy.md`](../../references/vercel-deploy.md) 与 [`assets/github-deploy-vercel.yml`](../../assets/github-deploy-vercel.yml)。

---

## 作为 GitHub Action 使用

```yaml
- uses: aimannly/anti-slop-web@v2.5.0
  with:
    paths: dist
    min-score: "85"
    check-contrast: "true"
    format: markdown
```

---

## 配置与行内豁免

将 [`.sloplint.example.json`](../../.sloplint.example.json) 复制为项目根目录下的 `.sloplint.json`，或使用精准的行内注释（以下示例保留英文原句以触发 `copy.unlock` 规则）：

```html
<!-- slop-ignore-next-line: copy.unlock -->
<p>Unlock the clinic front door with a PIN.</p>
```

同时支持 CSS（`/* slop-ignore: rule */`）与 JS/JSX（`// slop-ignore-next-line: rule`）注释指令。

---

## 评分机制

| 类别 | 扣分上限 | 示例 |
|---|---|---|
| `copy` | 45 | 英/印尼语营销套话、Lorem ipsum、占位文本、泛化 CTA、混用 `Anda`/`kamu`、反问式标题 |
| `visual` | 32 | 渐变文字、默认紫色系（CSS + Tailwind）、堆叠毛玻璃、霓虹发光、22–40px 大圆角 |
| `structure` | 25 | 占位图 URL、多个 `<h1>`、死链、失效 `#id` 锚点、缺少 `<main>` / viewport |
| `proof` | 16 | “深受数千团队信赖”、无统计周期的可用性（uptime）承诺、五星图标行 |
| `a11y` | 18 | 缺少 `lang`/`alt`、空按钮、无标签表单、缺少焦点环、低对比度 |

任何 **critical** 级别问题（`copy.lorem`、`copy.placeholder`、`html.placeholder-img`）都会将总分上限锁定在 **55** 并导致检查失败。评级标准：`A >= 90`、`B >= 80`、`C >= 65`、`D >= 50`、`F < 50`。

---

## 测试与贡献

```bash
make check-all
```

详见 [`CONTRIBUTING.md`](../../CONTRIBUTING.md)、[`SECURITY.md`](../../SECURITY.md)、[`CODE_OF_CONDUCT.md`](../../CODE_OF_CONDUCT.md) 与 [`CHANGELOG.md`](../../CHANGELOG.md)。完整权威文档请参见[英文主 README](../../README.md)。

## 许可证

MIT。详见 [`LICENSE`](../../LICENSE)。
