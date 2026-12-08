<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../../assets/icons/brand/anti-slop-badge-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="../../assets/icons/brand/anti-slop-badge-moss.svg">
  <img src="../../assets/icons/brand/anti-slop-badge-moss.svg" width="64" height="64" alt="anti-slop-web 로고 마크">
</picture>

# anti-slop-web

**"AI가 만든 티"가 나는 웹사이트 배포를 멈추세요.**

에이전트 스킬, 커스텀 SVG 아이콘 시스템, 결정론적 린터, WCAG 2.1 대비 감사 도구, 리디자인 보호 안전장치, 품질 게이트 기반 Vercel 자동 배포 도구를 외부 의존성 없는 Python으로 구현했습니다.

[![CI](https://github.com/aimannly/anti-slop-web/actions/workflows/ci.yml/badge.svg)](../../.github/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-2.4.0-1f5c45)](../../CHANGELOG.md)
[![Lint Rules](https://img.shields.io/badge/rules-69%20lint%20%2B%206%20redesign-0f172a)](../../scripts/slop_lint.py)
[![SVG Icons](https://img.shields.io/badge/custom%20SVGs-52-a63d20)](../../references/icon-system.md)
[![Python](https://img.shields.io/badge/python-3.12%2B-1d4ed8)](../../scripts/slop_lint.py)
[![Dependencies](https://img.shields.io/badge/dependencies-0-14532d)](../../scripts/slop_lint.py)
[![Vercel](https://img.shields.io/badge/deploy-Vercel%20ready-black)](../../references/vercel-deploy.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569)](../../LICENSE)

[English](../../README.md) · [Bahasa Indonesia](README.id.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md) · **한국어**

</div>

---

## Before & After: AI 슬롭에서 전문 웹사이트로

AI가 생성한 웹사이트는 흔히 두 가지 패턴으로 실패합니다. **고전 템플릿**(보라–핑크 그라데이션 히어로, 겹겹이 쌓인 글래스 카드, 공허한 마케팅 유행어, 가짜 로고 나열, `href="#"`)과 **반작용 템플릿(*rebound*)**(업종과 무관하게 반복되는 따뜻한 베이지 배경, 이탤릭 세리프 제목, 포레스트 그린 색상)입니다.

아래는 세 가지 서로 다른 업종, 언어, WCAG 검증 색상 키트에서 완전히 동일한 요구사항에 `anti-slop-web`을 적용한 **전후** 비교입니다.

![사례 1 Before & After: 클리닉 근무표 관리 SaaS (0.0/100 → 100.0/100)](../before-after-clinic.png)

<p align="center">
  <em>사례 1(영어 · Kit A: Warm Paper &amp; Moss) — <a href="../../examples/slop-landing.html"><code>slop-landing.html</code></a>(<strong>0.0/100</strong>, 검출 48건) → <a href="../../examples/clean-landing.html"><code>clean-landing.html</code></a>(<strong>100.0/100</strong>, 검출 0건, WCAG AA 28/28 통과)</em>
</p>

| 사례 2 · 인도네시아 오토바이 정비소(`lang="id"`, Kit B: Limestone & Terracotta) | 사례 3 · 개발자 Webhook API(Tailwind, Kit C: Cool Chalk & Cobalt) |
|---|---|
| [![사례 2 Before & After: NotaBengkel](../before-after-bengkel-id.png)](../before-after.md#case-2-motorcycle-workshop--bengkel-bahasa-indonesia) | [![사례 3 Before & After: HookLog](../before-after-devtool.png)](../before-after.md#case-3-developer-webhook-api-tool-tailwind--english) |
| [`slop-landing-id.html`](../../examples/slop-landing-id.html) **14.0/100** → [`clean-landing-id.html`](../../examples/clean-landing-id.html) **100.0/100**(21/21 AA) | [`slop-tailwind.html`](../../examples/slop-tailwind.html) **18.0/100** → [`clean-devtool.html`](../../examples/clean-devtool.html) **100.0/100**(25/25 AA) |

전체 분석, 문구 변경 비교, 데스크톱 전체 화면 스크린샷, 재현 명령은 [**`docs/before-after.md`**](../before-after.md)에서 확인할 수 있습니다.

---

## 한눈에 비교하기

`anti-slop-web`은 콘텐츠 우선 워크플로, 두 가지 명시적 모드(**Build** 및 **Audit / Redesign**), 실제 웹사이트 학습 프로토콜(`DESIGN.md`), WCAG 검증 6종 색상 키트, 22개 슬롭 패턴 카탈로그, **오프라인 Python 도구 2종**(`slop_lint.py`, `token_contrast.py`), 그리고 **품질 게이트 기반 Vercel 자동 배포 스크립트**(`deploy_vercel.py`)를 제공합니다.

| 항목 | 기본 AI 프롬프트(*"모던한 사이트 만들어 줘"*) | `anti-slop-web` 적용 시 |
|---|---|---|
| 시각 방향 | 보라/핑크 그라데이션, `backdrop-blur`, 글로우 그림자, `rounded-3xl` | WCAG 검증 업종별 6종 팔레트(보라·베이지 획일화 방지) |
| 문구 품질 | 공허한 AI 유행어 + 무효한 `href="#"` 링크 | 일반 텍스트 카피 먼저 작성; **69개 결정론적 EN/ID 규칙**으로 상투어 차단 |
| 아이콘 | 반짝이 이모지, 로켓, 제각각인 선 두께 | **커스텀 24×24 SVG 48종**(단색/`currentColor` 4개 스타일) + 스프라이트 |
| 접근성 | 저대비 텍스트, `:focus-visible` 누락, 모바일 메뉴 숨김 | 자동 **WCAG 2.1 AA 대비** 검사(`--suggest`) + 포커스/모션 게이트 |
| 리디자인 안전성 | 정상 라우트, 입력 필드, 클릭 핸들러를 예고 없이 삭제 | **`--before` / `--kept`** 스냅샷으로 링크·폼·입력·핸들러·`#id` 보호 |
| 배포 | 수동 ZIP 업로드 또는 잘못된 정적 호스팅 설정 | **`deploy_vercel.py`**가 `>= 85`점 검증 후 `.vercel.app` 생성 또는 커스텀 도메인 연결 |

---

## 핵심 기능

- **의존성 제로, 100% 오프라인 검사.** Python 3.12+ 표준 라이브러리만 사용하며 API 키, 검사 시 LLM 호출, 텔레메트리가 전혀 없습니다.
- **최신 프론트엔드 스택 지원.** `.html`, `.htm`, `.css`, `.scss`, `.sass`, `.less`, `.vue`, `.svelte`, `.astro`, `.jsx`, `.tsx`와 Tailwind 유틸리티 클래스(`bg-purple-600`, `bg-clip-text text-transparent`, `backdrop-blur-xl`, `rounded-3xl`, `text-center`)를 직접 검사합니다.
- **컴포넌트 인식 & 문서 친화적.** `.vue`, `.svelte`, `.jsx`, `.tsx` 파일은 자동으로 부분 컴포넌트로 처리해 `<html lang>`이나 `<title>` 누락 오탐을 방지하며, `<code>`/`<pre>` 내부 텍스트는 기본 제외합니다(`--lint-code`로 포함 가능).
- **이중 언어(EN/ID) 문구 규칙.** 인도네시아어(`copy.id.*`)를 자동 감지하며 존칭/반말 혼용(`Anda`와 `kamu`)까지 잡아냅니다.
- **실제 레퍼런스 기반.** [검증된 영감 웹사이트 22곳](../../references/inspiration-sources.md), [오픈소스 안티슬롭 GitHub 저장소 17곳](../../references/github-references.md), 9개 섹션으로 구성된 [`DESIGN.md` 템플릿](../../assets/design-md-template.md)을 포함합니다.
- **Vercel 엔드투엔드 자동 배포.** 프레임워크를 자동 감지하고, 도메인을 생략하면 깔끔한 케밥 케이스 슬러그를 생성하며, 보안 헤더가 포함된 `vercel.json` 생성과 커스텀 도메인 DNS 검증 안내를 지원합니다.

---

## 커스텀 SVG 아이콘 시스템

[`assets/icons/`](../../assets/icons)에는 일관된 4가지 스타일(`mono-line`, `solid-geometric`, `hairline-editorial`, `duotone-ink`)의 **24×24 커스텀 SVG 아이콘 48종**, **건축적 브랜드 마크 3종**, 단일 파일 [`sprite-mono-line.svg`](../../assets/icons/sprite-mono-line.svg)가 들어 있습니다. 모두 `currentColor` 기반으로 동작하며 반짝이, 로켓, 하드코딩된 그라데이션이 없습니다. 자세한 규칙과 사용 예시는 [`references/icon-system.md`](../../references/icon-system.md)를 참고하세요.

![커스텀 SVG 아이콘 시스템 견본](../icon-specimen.png)

---

## 에이전트 스킬 설치

이 저장소 자체가 스킬 디렉터리입니다(루트에 `SKILL.md` 위치).

```bash
# Claude Code (개인)
git clone https://github.com/aimannly/anti-slop-web.git ~/.claude/skills/anti-slop-web

# Claude Code (프로젝트별)
git clone https://github.com/aimannly/anti-slop-web.git .claude/skills/anti-slop-web

# Gemini / Cursor / Codex / Dola 등 범용 Agent Skills 러너
cp -R anti-slop-web /path/to/workspace/skills/anti-slop-web
```

**Claude Code**, **Gemini**, **Cursor**, **Codex CLI**, **Windsurf**, **OpenCode**, **GitHub Copilot** 등 `SKILL.md`를 지원하는 모든 환경에서 별도 빌드나 `pip install` 없이 동작합니다.

---

## CLI 빠른 시작

```bash
# 디렉터리 또는 파일 스캔 (기본 통과 점수: 85/100)
python3 scripts/slop_lint.py .
python3 scripts/slop_lint.py dist --min-score 90 --check-contrast

# 출력 형식: text, json, markdown(PR 댓글), sarif(GitHub Code Scanning)
python3 scripts/slop_lint.py examples/slop-landing.html --format markdown
python3 scripts/slop_lint.py src --format sarif > slop.sarif

# 언어 팩: auto(기본), en, id, all
python3 scripts/slop_lint.py examples/slop-landing-id.html --lang id

# 실제 브랜드 색상이 보라색이면 해당 규칙만 비활성화하거나 파일별로 기준 적용
python3 scripts/slop_lint.py src --disable css.purple --per-file

# 전체 69개 린트 규칙 + 6개 리디자인 보호 규칙 확인
python3 scripts/slop_lint.py --list-rules

# 단독 WCAG 2.1 대비 감사 및 가장 가까운 통과 HEX 제안
python3 scripts/token_contrast.py examples/clean-landing.html --suggest
python3 scripts/token_contrast.py --pair "#a49e8f" "#fffdf7" --suggest
```

대비 감사 도구는 `:root var()` 변수 참조를 해석하고 `rgba()`/`hsla()` 알파 합성을 계산해 기준을 통과하는 가장 가까운 HEX 색상을 제안합니다.

종료 코드: `0` 통과(또는 `--before` 스냅샷 저장 완료), `1` 실패, `2` 사용법/설정/IO 오류.

---

## 리디자인 보호 스냅샷(`--before` / `--kept`)

기존 페이지를 개편할 때 AI 에이전트가 유효한 링크, 폼 입력 필드, 숨겨진 CSRF 토큰, `#id` 앵커, 이벤트 핸들러를 실수로 삭제하는 경우가 많습니다. 먼저 기존 연결(wiring)을 고정하세요.

```bash
# 1. 수정 전 기준선 기록 (점수가 0/100이어도 종료 코드 0으로 저장)
python3 scripts/slop_lint.py site/ --before .slop-before.json

# 2. 개편 후 점수 + WCAG 대비 + 기존 기능 유지 검증
python3 scripts/slop_lint.py site/ --kept .slop-before.json --check-contrast

# 3. 의도적인 삭제는 glob 패턴으로 명시적 허용
python3 scripts/slop_lint.py site/ --kept .slop-before.json --allow-drop "/legacy-*"
```

- **자동 추적 대상:** 실제 `<a href>` 링크(무효한 `#` 링크는 제외되어 정리를 방해하지 않음), `<form>`의 `action`/`id`, `<input>`/`<textarea>`/`<select>` 필드, 이벤트 핸들러(HTML `on*`, React, Vue, Svelte, HTMX), 참조되는 `#id` 앵커, `h1`–`h3` 제목.
- **우회 방지 경고:** `suppression_delta`를 추적해 기준선보다 `slop-ignore` 지시문이 늘어나면 경고합니다.

---

## Vercel 바로 배포

`scripts/deploy_vercel.py`는 먼저 `slop_lint.py --check-contrast` 게이트를 통과한 뒤 프레임워크(`Next.js`, `Vite`, `Astro`, `SvelteKit`, `Nuxt`, `Create React App` 또는 정적 HTML)를 자동 감지하고, 요청 시 보안이 강화된 `vercel.json`을 생성해 Vercel에 바로 배포합니다.

### 사용자가 한 번만 준비할 항목

1. 무료 또는 유료 **Vercel 계정**(`vercel.com`).
2. **인증:** 로컬에서 `vercel login`을 한 번 실행하거나 `export VERCEL_TOKEN=<token>`을 설정합니다(`deploy_vercel.py`는 토큰을 출력하거나 디스크에 저장하지 않습니다).
3. **Node.js 18+**(`npm i -g vercel` 설치 또는 `PATH`에 `npx` 존재).
4. **도메인 선택(선택 사항):** `roster.id` 같은 커스텀 도메인을 지정하거나 **비워 두면** AI가 `<title>`, `<h1>`, `package.json`, 폴더 이름에서 깔끔한 슬러그(`https://roster.vercel.app`)를 자동 생성합니다.

### AI가 실행하는 명령

```bash
# 1. 로컬 준비 상태 확인 (오프라인, 안전)
python3 scripts/deploy_vercel.py ./site --doctor

# 2. 실행 계획 미리보기 + 린트/대비 게이트 검사 (원격 변경 없음)
python3 scripts/deploy_vercel.py ./site --dry-run --prod

# 3. 자동 생성 *.vercel.app 서브도메인으로 배포
python3 scripts/deploy_vercel.py ./site --prod --write-config

# 4. 커스텀 도메인(+ www)을 연결하고 DNS 설정 가이드를 출력
python3 scripts/deploy_vercel.py ./site --prod --domain roster.id --with-www

# 5. 리디자인 보호 배포 (푸시 전 --kept 스냅샷도 함께 검증)
python3 scripts/deploy_vercel.py ./site --prod --kept .slop-before.json
```

전체 DNS 설정표(`A` / `CNAME` / `TXT`, 이메일 `MX` 레코드 보호)와 GitHub Actions 템플릿은 [`references/vercel-deploy.md`](../../references/vercel-deploy.md) 및 [`assets/github-deploy-vercel.yml`](../../assets/github-deploy-vercel.yml)에서 확인할 수 있습니다.

---

## GitHub Action 사용

```yaml
- uses: aimannly/anti-slop-web@v2.4.0
  with:
    paths: dist
    min-score: "85"
    check-contrast: "true"
    format: markdown
```

---

## 설정 및 인라인 예외 처리

[`.sloplint.example.json`](../../.sloplint.example.json)을 프로젝트 루트에 `.sloplint.json`으로 복사하거나, 필요한 줄에만 인라인 주석을 추가하세요(아래 예시는 `copy.unlock` 규칙과 일치하도록 영문 문장을 유지했습니다).

```html
<!-- slop-ignore-next-line: copy.unlock -->
<p>Unlock the clinic front door with a PIN.</p>
```

CSS(`/* slop-ignore: rule */`)와 JS/JSX(`// slop-ignore-next-line: rule`) 지시문도 지원합니다.

---

## 점수 산정 방식

| 카테고리 | 감점 상한 | 예시 |
|---|---|---|
| `copy` | 45 | 영어/인도네시아어 상투어, Lorem ipsum, 플레이스홀더, 일반적 CTA, `Anda`/`kamu` 혼용, 수사적 제목 |
| `visual` | 32 | 그라데이션 텍스트, 기본 보라 팔레트(CSS + Tailwind), 겹친 글래스, 글로우, 22–40px 둥근 모서리 |
| `structure` | 25 | 플레이스홀더 이미지, 중복 `<h1>`, 깨진 링크, 잘못된 `#id` 앵커, `<main>` / viewport 누락 |
| `proof` | 16 | 근거 없는 "수천 팀이 신뢰", 기준 기간 없는 uptime, 별 다섯 개 나열 |
| `a11y` | 18 | `lang`/`alt` 누락, 빈 버튼, 라벨 없는 입력 필드, 포커스 링 누락, 저대비 |

**critical** 항목(`copy.lorem`, `copy.placeholder`, `html.placeholder-img`)이 하나라도 발견되면 총점 상한이 **55**점으로 제한되며 검사를 실패로 처리합니다. 등급: `A >= 90`, `B >= 80`, `C >= 65`, `D >= 50`, `F < 50`.

---

## 테스트 및 기여

```bash
make check-all
```

자세한 내용은 [`CONTRIBUTING.md`](../../CONTRIBUTING.md), [`SECURITY.md`](../../SECURITY.md), [`CODE_OF_CONDUCT.md`](../../CODE_OF_CONDUCT.md), [`CHANGELOG.md`](../../CHANGELOG.md) 및 [영문 기본 README](../../README.md)를 참고하세요.

## 라이선스

MIT([`LICENSE`](../../LICENSE)).
