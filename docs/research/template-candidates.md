# 개인 사이트 템플릿 후보 조사 (2026-12-03)

목표: Karpathy(karpathy.bearblog.dev)·Sam Altman 블로그처럼 글만 있는 미니멀 개인 사이트. 한국어 에세이와 영어 글을 서로 다른 글로 싣고, 언어별 목록을 따로 보여 주며, 글마다 공유 미리보기(OG)가 제대로 나와야 한다.

이 문서의 저장소 정보(별 수·라이선스·최근 커밋)는 2026-12-03에 GitHub API로 직접 조회한 값이다. 데모 주소는 같은 날 직접 열어 HTTP 200과 OG 태그를 확인했다.

## 0. 지금 이 레포의 상태 (요약)

- OSMU 블로그 모노레포다. 한글 원본(`_source/ko/`)을 엔진(`engine/`)이 Jekyll `_posts/`와 Medium 검수 큐로 나눠 보낸다.
- Jekyll 사이트 2개(`sites/tech-ko` 기술, `sites/asset` 자산)가 minima 테마로 잡혀 있다. 두 사이트의 `_posts/`는 아직 비어 있다. 원본은 `_source/ko/tech/money/03-nixon-shock.md` 1편뿐이다.
- `.github/workflows/pages.yml`이 main 푸시 때 두 사이트를 빌드해 GitHub Pages 한 곳(`/blog/tech-ko`, `/blog/asset`)으로 합쳐 배포한다.
- KCIF 리포트 크롤러(`crawlers/kcif`, PDF 다운로드 포함), 증권사 CSV import, `private/` 커밋 차단 훅이 있다.
- 참고: 엔진 설정(`engine/config.py`)의 base_url은 `lsmman.github.io/tech-ko`인데 워크플로는 `/blog/tech-ko`로 빌드한다. 경로가 서로 다르다(기존 문제, 이번 범위 밖).

## 1. 조사 범위

GitHub API로 다음을 확인했다. 최종 3개 외에는 아래 이유로 뺐다.

| 저장소 | 별 | 최근 커밋 | 뺀 이유 |
|---|---|---|---|
| adityatelange/hugo-PaperMod | 14,072 | 2026-10-25 | 인기는 가장 많지만 카드·커버 중심이라 "글만 있는" 느낌에서 멀다 |
| jktrn/astro-erudite | 883 | 2026-10-19 | 저자 카드·시리즈·사이드바 등 기능이 많아 미니멀 취지와 안 맞는다 |
| 11ty/eleventy-base-blog | 1,550 | 2026-12-01 | 유지보수는 활발하지만 공식 스타터라 디자인이 거의 없다. OG 자동 생성 없음 |
| markhorn-dev/astro-nano | 957 | 2025-06-16 | 1년 반 가까이 커밋이 없다. 후속 포크 astro-micro로 대체 |
| harleyjwilson/astro-bearblog | 7 | 2026-08-18 | 별이 너무 적어 유지보수를 믿기 어렵다 |

Next.js 계열은 블로그 스타터가 대부분 무겁고(Tailwind 대시보드형), 정적 미니멀 블로그에서 Astro보다 나은 점을 찾지 못해 넣지 않았다.

## 2. 최종 후보 3개

### 후보 1. AstroPaper (Astro)

- 저장소: https://github.com/satnaing/astro-paper
- 데모: https://astro-paper.pages.dev/
- 최근 커밋: 2026-11-21 / 별 5,241 / 라이선스 MIT
- 버전: package.json 기준 v7.2.1, Astro ^7.4.12

**느낌.** 상단 메뉴(Posts·Tags·About·검색·다크모드)가 있는 깔끔한 글 목록형 블로그다. 기본 글꼴이 고정폭(Google Sans Code)이라 개발자 블로그 느낌이 강하다. Karpathy 사이트보다는 장식이 조금 더 있지만 정돈돼 있고, 목차·검색(Pagefind)·태그가 기본으로 들어 있다.

**한국어/영어 분리.** `src/i18n`이 있지만 메뉴 같은 UI 문구 번역용이고 언어 파일도 `en.ts` 하나뿐이다. 글을 언어별로 나누는 기능은 없다. `src/content/posts/ko/`, `en/` 폴더로 나누고 `/ko/`, `/en/` 목록 페이지를 직접 만들어야 한다(Astro 콘텐츠 컬렉션 필터 정도의 작업).

**OG 이미지.** 가장 강하다. 프런트매터에 `ogImage`가 없으면 빌드 때 Satori + Sharp로 글마다 제목·저자·사이트명이 들어간 PNG를 자동 생성한다(`src/pages/og.png.ts`). 데모 글에서 `og:image`가 글별 주소(`/posts/<slug>/index.png`)로 나오는 것을 확인했다. 단, 공식 문서에 "비라틴 문자 제목은 기본 상태로는 제대로 안 나온다"는 경고가 있다. 한글 제목이 나오려면 한글 글꼴(예: Noto Sans KR 400·700 둘 다)을 Astro Fonts 설정에 넣어야 한다.

**RSS·Markdown.** `src/pages/rss.xml.ts` 있음. Markdown·MDX 지원.

**걸리는 점.**
- 기본 글꼴이 고정폭이라 한글 본문이 어색할 것이다. 본문 글꼴을 Pretendard 같은 한글 글꼴로 바꿔야 한다.
- 미니멀 기준으로는 기능이 많다(태그·아카이브·검색·목차). 일부는 꺼야 한다.
- 메이저 버전이 자주 오른다(v6 → v7). 포크 후 업스트림 따라가기가 부담일 수 있다.

### 후보 2. Hugo Bear Blog (Hugo)

- 저장소: https://github.com/janraasch/hugo-bearblog
- 데모: https://janraasch.github.io/hugo-bearblog/
- 최근 커밋: 2026-11-19 / 별 1,532 / 라이선스 MIT

**느낌.** Karpathy가 쓰는 Bear Blog(bearblog.dev)를 Hugo로 옮긴 테마라, 요청한 느낌에 가장 가깝다. 사이트 이름, 링크 몇 개, 본문만 있다. 페이지 하나가 약 5KB이고 시스템 글꼴을 쓴다.

**한국어/영어 분리.** Hugo 자체에 다국어 기능이 있어(언어별 콘텐츠 폴더·언어별 목록·hreflang) 이 셋 중 언어 분리가 가장 자연스럽다. 다만 테마 쪽에 언어 전환 UI는 없어서 헤더에 "한국어 / English" 링크 정도는 직접 넣어야 한다. (Hugo 다국어 설정은 이번에 실제로 돌려 보지 않았다.)

**OG 이미지.** Hugo 내장 OG·트위터 카드 템플릿(`_internal/opengraph.html`)을 쓴다. 글 프런트매터에 `images`를 주면 그 이미지가, 없으면 사이트 공통 이미지(`images/share.png`)가 나간다. 데모 글에서도 공통 이미지가 나오는 것을 확인했다. 자동 생성은 없다. 글마다 그림을 직접 넣거나, Hugo 이미지 처리 기능으로 제목을 얹는 템플릿을 직접 만들어야 한다(이 방법은 이번에 검증하지 않았다).

**RSS·Markdown.** RSS 있음(`/blog/index.xml`). Markdown만 지원하고 MDX는 없다.

**걸리는 점.**
- 글별 OG 이미지 자동 생성이 없다. 링크드인·X 미리보기를 글마다 다르게 보이려면 손이 간다.
- Hugo 템플릿(Go 템플릿)은 TS/React 스택과 다르다. 고칠 때 익숙하지 않을 수 있다.
- 너무 단순해서 한글 본문용 줄 간격·글꼴·`word-break: keep-all`을 직접 손봐야 한다.

### 후보 3. Astro Micro (Astro)

- 저장소: https://github.com/trevortylerlee/astro-micro
- 데모: https://astro-micro.vercel.app/
- 최근 커밋: 2026-08-13 / 별 541 / 라이선스 MIT
- Astro ^6.1.3

**느낌.** 인기 테마 Astro Nano의 포크다. 회색 배경에 소개 문단과 최근 글 몇 개가 있는 조용한 첫 화면이다. 본문 글꼴이 산세리프라 AstroPaper보다 에세이 읽기에 편해 보인다. 검색(Pagefind)·댓글(Giscus)·목차가 들어 있고 프레임워크 의존이 없다.

**한국어/영어 분리.** 다국어 기능이 없다. `blog`, `projects` 두 컬렉션 구조를 본떠 `ko`, `en` 컬렉션(또는 폴더)과 목록 페이지를 직접 만들어야 한다.

**OG 이미지.** `Head.astro`가 페이지별 `image` 값을 받아 og·twitter 태그를 만든다. 값이 없으면 공통 이미지(`/astro-micro.jpg`)가 나간다. 데모 글에서도 공통 이미지가 나왔다. 자동 생성은 없어서 AstroPaper의 Satori 방식을 옮겨 오는 작업이 필요하다.

**RSS·Markdown.** `@astrojs/rss`로 RSS 있음. Markdown·MDX 지원.

**걸리는 점.**
- 최근 커밋이 약 4개월 전이고 별이 셋 중 가장 적다. 유지보수가 느려질 수 있다.
- Astro 6 기반이라 AstroPaper(Astro 7)보다 한 버전 뒤다.
- 다국어·OG 자동 생성 둘 다 직접 만들어야 한다.

## 3. 한눈에 비교

| | AstroPaper | Hugo Bear Blog | Astro Micro |
|---|---|---|---|
| Karpathy식 미니멀 느낌 | 보통 | 가장 가까움 | 가까움 |
| 언어별 목록 | 직접 구현 | Hugo 기본 기능 | 직접 구현 |
| 글별 OG 자동 생성 | 있음(한글 글꼴 설정 필요) | 없음 | 없음 |
| 한글 본문 손볼 양 | 많음(고정폭 글꼴 교체) | 보통 | 적음 |
| RSS / MDX | 있음 / 있음 | 있음 / 없음 | 있음 / 있음 |
| 최근 커밋 | 2026-11-21 | 2026-11-19 | 2026-08-13 |
| 스택 친숙도(TS) | 높음 | 낮음(Go 템플릿) | 높음 |

## 4. 추천: AstroPaper

이유:
1. 이번 요구 중 가장 손이 많이 가는 부분은 "글마다 다른 공유 미리보기"다. 셋 중 이것이 이미 돌아가는 것은 AstroPaper뿐이다. 한글 글꼴 설정만 하면 된다.
2. 가장 활발하게 유지보수된다(별 5.2k, 11월 말 커밋).
3. TypeScript·Astro라 Theo의 평소 스택과 맞고, 나중에 발행 엔진과 붙일 때도 다루기 쉽다.

대신 처음 한 번 "덜어내기" 작업이 필요하다. 본문 글꼴을 한글 글꼴(예: Pretendard)로 바꾸고, 태그·아카이브 같은 메뉴를 줄이고, `ko`·`en` 목록 페이지 두 개를 만든다.

생김새가 무엇보다 중요하고 OG 이미지를 글마다 직접 넣어도 괜찮다면 Hugo Bear Blog가 대안이다. 스크린샷을 나란히 보고 고르는 것을 권한다.

## 5. 스크린샷

모두 2026-12-03에 각 데모 사이트에서 Playwright(Chromium)로 찍었다. 데스크톱은 1280×800, 모바일은 390×844(2배 해상도)이며 첫 화면 높이만 담았다. 12장 모두 찍혔다.

| 후보 | 첫 화면 | 글 본문 |
|---|---|---|
| AstroPaper | `astropaper-home-desktop.png`, `astropaper-home-mobile.png` | `astropaper-post-desktop.png`, `astropaper-post-mobile.png` (글: /posts/adding-new-posts-in-astropaper-theme/) |
| Hugo Bear Blog | `hugo-bearblog-home-desktop.png`, `hugo-bearblog-home-mobile.png` | `hugo-bearblog-post-desktop.png`, `hugo-bearblog-post-mobile.png` (글: /markdown-syntax-guide/) |
| Astro Micro | `astro-micro-home-desktop.png`, `astro-micro-home-mobile.png` | `astro-micro-post-desktop.png`, `astro-micro-post-mobile.png` (글: /blog/01-getting-started) |

데모는 모두 영어 글이라 한글 렌더링은 스크린샷으로 확인할 수 없다. 한글 타이포그래피는 포크 후 샘플 글로 따로 봐야 한다.

---

## 기존 blog 레포에 넣는 방법

### 안 A. 새 폴더 `site/`로 나란히 두기 (추천)

```
site/                 새 개인 사이트 (Astro, Node 빌드)
  src/content/posts/ko/   한국어 글 원본
  src/content/posts/en/   영어 글 원본
sites/tech-ko, sites/asset   기존 Jekyll 그대로
engine/, crawlers/, _source/  그대로
```

- 미리보기는 Vercel에서 Root Directory를 `site/`로 잡아 배포한다. 기존 GitHub Pages 워크플로는 손대지 않는다.

부딪히는 점:
- **GitHub Pages.** 레포 하나에 Pages 사이트는 하나뿐이고, 지금 `pages.yml`이 그 자리를 쓰고 있다. 새 사이트까지 GitHub Pages로 내려면 기존 "Combine sites" 단계에 Node 빌드를 추가해 `/blog/site/` 같은 하위 경로로 합쳐야 한다. 그래서 미리보기는 Vercel이 간단하다. 둘 다 GitHub Pages를 쓰려면 워크플로 수정이 필요하다.
- **`pages.yml` 경로 필터.** 지금은 `sites/**`, `_source/**` 변경만 배포를 일으킨다. `site/`는 `sites/`와 이름이 달라 기존 배포를 일으키지 않는다. 반대로 새 사이트가 `_source/`를 읽게 바꾸면 그때부터 Jekyll 배포도 같이 돈다.
- **발행 엔진과 원본 위치.** 엔진은 "`_source/ko`가 정본, `_source/en`은 번역 파생" 모델이다. 새 사이트의 영어 글은 번역이 아닌 별도 원본이라 이 모델과 맞지 않는다. 처음에는 새 사이트 글을 `site/src/content/`에 두고 엔진과 연결하지 않는다. "모든 글의 원본"을 한 곳에 모으는 작업은 자동화 단계에서 정한다. 예를 들어 엔진에 `site` 어댑터를 추가하거나 `_source/`를 새 사이트의 콘텐츠 폴더로 삼는 방법이 있다.
- **`private/` 훅.** `private/` 경로만 막으므로 충돌 없다. 다만 `.gitignore`에 `site/node_modules`, `site/dist`, `site/.astro`를 추가해야 한다.
- 레포에 Python(엔진)과 Node(사이트) 도구 체인이 함께 있게 된다. 폴더가 분리돼 있어 서로 영향은 없다.

### 안 B. 기존 Jekyll `sites/tech-ko`를 새 사이트로 대체

새 Astro 사이트가 개인 사이트이자 기술 블로그 역할을 맡고, `sites/tech-ko`는 없앤다. `sites/asset`은 성격이 달라 Jekyll로 남긴다.

부딪히는 점:
- **엔진.** `engine/adapters/jekyll.py`와 `engine/config.py`의 `tech` 섹션이 `sites/tech-ko/_posts`를 출력 대상으로 쓴다. Astro 콘텐츠 폴더용 어댑터를 새로 만들고 `tests/`도 고쳐야 한다. Medium 큐의 canonical 주소 규칙(`site.base_url/slug/`)도 새 사이트 주소로 바꿔야 한다.
- **`pages.yml`.** tech-ko Jekyll 빌드 단계를 Node 빌드로 바꾸고, Combine 단계와 루트 `index.html` 링크도 고쳐야 한다. Ruby와 Node 빌드가 한 워크플로에 섞인다.
- **콘텐츠 모델.** "한글 정본 → 영어 번역 파생" 구조를 "언어별 독립 원본"으로 바꾸는 결정이 함께 따라온다. 범위가 커서 이번 단계(조사·미리보기)에 비해 과하다.
- 아직 `_posts/`가 비어 있어 옮길 글은 거의 없다. 실제 비용은 글 이전이 아니라 엔진·워크플로 수정이다.

### 추천: 안 A

이유: 기존 엔진·Jekyll·Pages 워크플로를 하나도 건드리지 않고 새 사이트를 Vercel 미리보기로 바로 띄울 수 있다. 원본 위치를 하나로 합치는 일과 엔진 연결은 자동화 단계에서 안 B 쪽으로 옮길지 다시 정하면 된다. 그때 정할 것은 두 가지다. 첫째, `_source/`와 `site/src/content/` 중 어디를 정본으로 할지. 둘째, 기존 tech-ko를 유지할지.
