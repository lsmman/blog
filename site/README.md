# lsmman.com

Theo Lim 의 개인 사이트(사이트 제목 `Theo Lsmman Lim`). 글만 있는 미니멀한 사이트이고, Theo가 쓰는 모든 글의 원본을 여기에 둔다. 한국어 글과 영어 글을 따로 싣는다(번역본이 아니라 서로 다른 글).

Hugo 와 Hugo Bear Blog 테마로 만들고 GitHub Pages 로 `https://lsmman.com` 에 띄운다.

이 사이트는 `lsmman/blog` 레포의 `site/` 폴더다(2026-12-04 에 옛 레포 `lsmman/lsmman.com` 에서 옮겨 옴, [docs/DECISIONS.md](docs/DECISIONS.md) #19). 아래 경로는 모두 `site/` 기준이다. 예: `content/ko/blog/` 는 레포에서 `site/content/ko/blog/`.

- 개발 요청서: [docs/REQUEST.md](docs/REQUEST.md)
- 결정 기록(Theo가 한 말 그대로): [docs/DECISIONS.md](docs/DECISIONS.md)
- 템플릿 조사: [docs/research/template-candidates.md](docs/research/template-candidates.md)
- DNS 설정값: [docs/DNS.md](docs/DNS.md)
- 화면 미리보기(스크린샷): [docs/preview/](docs/preview/)

## 글 올리는 법

### 1. 파일 위치

| 언어 | 글 파일을 두는 곳 | 사이트 주소 |
|---|---|---|
| 한국어 | `content/ko/blog/<파일이름>.md` | `https://lsmman.com/ko/<slug>/` |
| 영어 | `content/en/blog/<파일이름>.md` | `https://lsmman.com/en/<slug>/` |

- 파일 하나가 글 하나다. 그림을 같이 쓰려면 `static/images/` 에 넣고 본문에서 `/images/파일이름.png` 로 부른다.
- **한국어 글과 영어 글의 파일 이름을 똑같이 짓지 않는다.** Hugo 는 `content/ko/blog/a.md` 와 `content/en/blog/a.md` 처럼 경로가 같으면 두 글을 서로의 번역본으로 묶는다. 이 사이트에서 두 언어 글은 서로 다른 글이라, 영어 글은 `a-en.md` 처럼 이름을 다르게 둔다(주소는 `slug` 로 정하므로 이름이 달라도 된다).

### 2. 프런트매터 (파일 맨 위)

```markdown
---
title: "글 제목"
slug: "url-slug"
date: 2026-12-04
description: "공유 미리보기와 검색 결과에 나오는 한두 문장 요약"
---

본문은 여기부터 Markdown 으로 쓴다.
```

| 항목 | 필수 | 설명 |
|---|---|---|
| `title` | 예 | 글 제목. 목록, 브라우저 탭, 링크드인·X 미리보기 제목에 나온다 |
| `slug` | 권장 | 주소의 마지막 부분. 영문 소문자와 `-` 만 쓴다. 없으면 제목으로 만들어져 한글 주소가 된다 |
| `date` | 예 | 글 날짜. 목록은 이 날짜 최신순 |
| `description` | 권장 | 미리보기 설명. 없으면 본문 앞부분이 잘려 들어간다 |
| `images` | 선택 | 이 글만 다른 미리보기 그림을 쓸 때 `images: ["images/파일.png"]` (1200x630 권장). 없으면 공통 그림 `static/images/og.png` |
| `draft` | 선택 | `draft: true` 면 사이트에 나가지 않는다. 확인 안 된 초안은 이걸로 막거나, 아예 이 레포에 넣지 않는다 |

### 3. 로컬에서 미리 보기

Hugo extended 가 필요하다(`brew install hugo`). 테마는 git submodule 이라 처음 받을 때 한 번 받아 둔다.

```sh
git submodule update --init      # 처음 한 번 (레포 루트 어디서든)
cd site                          # 이후 명령은 site/ 에서
hugo server                      # http://localhost:1313/ 에서 확인 (draft 글은 hugo server -D)
hugo                             # public/ 에 실제 사이트를 만든다. 경고 없이 끝나야 한다
```

`http://localhost:1313/` 는 브라우저 언어에 따라 `/ko/` 또는 `/en/` 으로 넘어간다. 바로 보려면 `http://localhost:1313/ko/`, `http://localhost:1313/en/` 을 연다.

### 4. 올리기

글 파일을 커밋하고 `main` 에 푸시하면 GitHub Actions(레포 루트의 `.github/workflows/site.yml`)가 `site/` 를 Hugo 로 빌드해 GitHub Pages 에 올린다. `site/` 아래가 바뀐 푸시에만 돈다. 진행은 https://github.com/lsmman/blog/actions/workflows/site.yml 에서 본다. 배포된 커밋은 https://lsmman.com/build.txt 로 확인한다. DNS 설정은 [docs/DNS.md](docs/DNS.md).

## 구조 메모 (고치는 사람용)

- 테마: `themes/hugo-bearblog` (git submodule, 원본 그대로. 레포 루트 `.gitmodules` 에 `site/themes/hugo-bearblog` 로 등록). 테마 파일은 직접 고치지 않고 같은 이름의 파일을 `layouts/` 에 두어 덮어쓴다.
  - `layouts/partials/header.html`: 맨 위 `한국어 · English` 전환 링크
  - `layouts/partials/custom_head.html`: Pretendard, 한글 줄바꿈(`keep-all`)·글자 크기·폭, 언어 선택 기억 스크립트, `/` 의 자동 이동 스크립트
  - `layouts/partials/seo_tags.html`: OG·트위터 태그(절대 주소, 언어별 `og:locale`)
  - `layouts/index.html`: 언어별 첫 화면 = 소개 한 줄 + 글 목록
  - `layouts/_default/root.html` + `content/ko/_root.md`: 사이트 맨 앞 `/` (언어 고르는 페이지)
  - `layouts/index.rss.xml`: 언어별 RSS (`/ko/index.xml`, `/en/index.xml`), 글만 담는다
- 글꼴: `static/fonts/pretendard/` (Pretendard 1.3.9 가변 글꼴 dynamic subset, SIL OFL 1.1, `LICENSE.txt` 동봉). 페이지에 필요한 글자 조각만 내려받는다.
- 사이트 제목: `hugo.toml` 의 `title` 한 곳에서 바꾼다. 머리 제목, 브라우저 탭, `og:site_name`, 기본 `og:title`, RSS 제목, `/` 페이지가 모두 이 값을 읽는다.
- 공유 미리보기 공통 그림: `static/images/og.png` (1200x630, 사이트 제목을 Pretendard Bold 로 그림). 제목을 바꾸면 그림도 다시 그린다: `site/` 에서 `tools/og-image/og.js` 맨 위 주석의 명령을 실행하면 `hugo.toml` 의 제목을 읽어 다시 만든다.
- 첫 화면 소개 한 줄(`content/*/_index.md`)과 소개 페이지(`content/*/about.md`)는 임시 문구다. Theo가 정한 뒤 바꾼다.
