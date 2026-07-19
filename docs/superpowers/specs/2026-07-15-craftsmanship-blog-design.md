# 장인정신 (匠心) — 다국어 도메인 심층 블로그 설계

- 작성일: 2026-07-15
- 상태: 설계 확정, 구현 계획 대기

## 1. 목적

하나의 도메인(화폐, 반도체, 항생제 …)을 골라 역사부터 현재·미래까지 깊게 파고드는 장문 해설을 쌓는 블로그. "오만가지 도메인"을 장인의 태도로 다룬다.

레퍼런스:
- 글의 종류·깊이: velog `@baeba1` "디지털 시대의 돈" — 프롤로그 → 8장 → 에필로그 + 참고문헌
- 요약 형식: GeekNews(news.hada.io) 요약 개요 블록
- 시각적 마감 기준: `cerebras.ai/blog/how-we-built-our-knowledge-base` — 넓은 여백, 정제된 아키텍처 다이어그램, 절제된 색

## 2. 정체성 / 다국어

사이트명은 언어별 관용 표현을 쓴다.

| 언어 | 사이트명 |
|---|---|
| ko | 장인정신 |
| en | Craftsmanship |
| ja | 職人気質 |
| zh | 匠心 |

- Hugo native i18n. `defaultContentLanguage = "ko"`.
- URL: `/` (ko), `/en/`, `/ja/`, `/zh/`.
- 한국어가 정본(source of truth). en/ja/zh는 번역본.
- 같은 글은 `translationKey`로 연결 → PaperMod 언어 스위처 자동 동작.
- 자동 언어 감지: GitHub Pages는 정적이라 서버 리다이렉트 불가. `layouts/partials/extend_head.html`에 짧은 JS로 첫 방문 시 `navigator.language`를 보고 1회 리다이렉트하고, 선택을 쿠키에 저장해 재방문 시 존중한다. 수동 전환은 PaperMod 스위처가 담당.

## 3. 콘텐츠 모델

도메인 = 시리즈(Hugo 섹션), 챕터 = 글.

```
content/
  ko/                          ← 정본
    domains/
      _index.md                ← 도메인 목록 (랜딩)
      money/
        _index.md              ← 시리즈 랜딩: 도메인 전체 요약 + 챕터 ToC
        01-what-is-money.md
        02-bank-of-england.md
        03-nixon-shock.md
        99-references.md       ← 참고문헌
  en/  ja/  zh/                ← ko와 동일 구조의 번역본
```

- 챕터 순서는 `weight`로 고정. 파일명 번호 접두사는 URL에서 제거한다.
- 챕터 URL 예: `/domains/money/nixon-shock/`, `/en/domains/money/nixon-shock/`
- 기존 `content/posts/`(잡글)는 그대로 둔다.

### 프론트매터 (챕터)

```yaml
---
title: "닉슨 쇼크"
domain: "money"
weight: 3
translationKey: "money-nixon-shock"
draft: true
summary:
  - "1971년 미국이 금태환을 정지했다"
  - "이후 모든 통화는 신용에 의존한다"
sources:
  - title: "..."
    url: "..."
images:
  - "money/nixon"      # static/img/money/nixon/{ko,en,ja,zh}.png
tags: ["화폐", "역사"]
---
```

`summary`는 3~6개 불릿. 모든 글(챕터 + 시리즈 랜딩) 맨 위에 요약 블록으로 렌더한다. 읽는 사람이 30초 안에 핵심을 잡을 수 있어야 한다.

## 4. 검수 단계 (업로드 전 게이트)

Hugo 네이티브 `draft` 플래그를 쓴다. 추가 디렉토리나 스크립트 없음.

1. AI가 생성한 초안은 항상 `draft: true`로 `content/` 안에 쓰인다.
2. `hugo server -D` 로컬 프리뷰에서 검수한다.
3. 통과한 글만 `draft: false`로 바꿔 커밋한다.
4. 프로덕션 빌드(`hugo`)는 draft를 자동 제외하므로, 검수 전 글이 사이트에 노출될 일이 없다.

## 5. 레이아웃

PaperMod는 git 서브모듈이므로 직접 수정하지 않는다. `layouts/`에 오버라이드만 얹는다.

| 파일 | 역할 |
|---|---|
| `layouts/partials/summary.html` | `summary` 배열을 요약 박스로 렌더 |
| `layouts/partials/sources.html` | `sources` 목록을 본문 하단에 렌더 |
| `layouts/partials/extend_head.html` | 언어 자동 감지 JS |
| `layouts/domains/single.html` | 챕터 페이지. 본문 위 summary, 아래 sources |
| `layouts/domains/list.html` | 시리즈 랜딩. 도메인 요약 + `weight` 순 챕터 ToC |
| `layouts/shortcodes/figure-i18n.html` | 현재 언어에 맞는 이미지를 자동 선택 |
| `assets/css/extended/craft.css` | 타이포그래피·여백·요약 박스·다이어그램 스타일 |

`layouts/_default/`는 건드리지 않는다. 기존 `posts`는 PaperMod 기본 그대로 간다.

### 시각 기준 (Cerebras 수준 마감)

- 본문 폭은 읽기 편한 길이로 제한하고 여백을 넉넉히 준다.
- 다이어그램은 본문 폭을 넘겨 전체 폭으로 배치하고 캡션을 붙인다.
- 색은 절제한다. 강조색 1~2개 + 무채색. 다크/라이트 양쪽에서 검증한다.
- 요약 박스는 본문과 시각적으로 분리하되 튀지 않게 한다.

## 6. 이미지 — 언어별 개별 생성

```
static/img/money/nixon/
  ko.png  en.png  ja.png  zh.png
```

- 프론트매터 `images: ["money/nixon"]` → `figure-i18n` 숏코드가 현재 언어 파일을 로드한다.
- 해당 언어 파일이 없으면 `ko.png`로 폴백한다.

**알려진 리스크**: 도형을 수정하면 4벌을 다시 만들어야 한다. 이미지가 쌓여 유지비가 부담이 되면, 도형을 공유하는 SVG 소스 하나에 `<text>`만 언어별로 치환해 빌드하는 방식으로 갈아탄다. 지금은 자유도를 택하고 이 전환 여지를 남겨둔다.

## 7. `/domain` 커맨드

`.claude/commands/domain.md` 하나에 서브커맨드 3개.

### `/domain outline <주제>`
1. `deep-research` 스킬로 웹 리서치. 출처를 교차 검증한다.
2. `content/ko/domains/<slug>/_index.md`를 생성한다 — `draft: true`, 도메인 전체 요약, 챕터 구성안, 출처 목록.
3. **멈춘다.** 사람이 챕터 구성을 승인하거나 고친다.

아웃라인이 글 품질의 대부분을 결정하고, 여기가 틀리면 이후 작업을 통째로 버리게 된다. 그래서 게이트를 둔다.

### `/domain write <slug>`
1. `_index.md`의 승인된 챕터 목록을 읽는다.
2. 챕터별 병렬 서브에이전트가 각각 `NN-<slug>.md`를 쓴다 (`draft: true`, summary 불릿, sources).
3. 사실 검증 패스: 연도·수치·인명 주장에 출처가 매칭되지 않으면 플래그를 세운다.
4. 챕터별 이미지 프롬프트를 산출한다.
5. 검증 결과를 리포트한다.

### `/domain translate <slug>`
1. ko 정본을 읽어 en/ja/zh 번역본을 생성한다.
2. `translationKey`로 원문과 연결하고 `draft: true`로 둔다.
3. 고유명사·수치는 원문과 대조 검증한다.

발행은 항상 수동이다. `draft: false`로 바꾸고 커밋한다.

## 8. 배포

`.github/workflows/hugo.yml` — `main` push 시 Hugo 빌드 후 GitHub Pages 배포.

- `public/`는 `.gitignore`에 넣는다. 현재 저장소에 커밋되지 않은 상태이므로 그대로 제외한다.
- `.hugo_build.lock`도 무시 대상이다.
- 서브모듈(PaperMod) 체크아웃이 필요하므로 워크플로에서 `submodules: recursive`를 켠다.
- `baseURL`은 `https://lsmman.github.io/blog/`를 유지한다.

## 9. 범위 밖

- 댓글 시스템
- 검색의 다국어 인덱스 분리 (PaperMod 기본 검색으로 시작한다)
- 뉴스레터·RSS 커스터마이징
- ja/zh 번역 품질 검수 자동화 (사람이 본다)
